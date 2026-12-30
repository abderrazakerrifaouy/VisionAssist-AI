"""Restore just the pinned Kaggle train and validation pairs. No resampling or test access."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import tempfile
import time

import kagglehub
import pyarrow.parquet as pq
import yaml

ROOT = Path(__file__).resolve().parents[2]
HANDLE = "abderrazakerrifaouy/visionassist-yolo26s-1c9b07496b/versions/1"
SHA = "7460ee168140a3e93e6df0f634c9010a100123ccf0ac16fa413a3ef774c99859"
SPLITS = {"train": "train", "val": "validation"}
COUNTS = {"train": 39767, "val": 9565}

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def fetch(name, checksum, folder):
    if not re.fullmatch(r"[\w.\-]+\.(parquet|txt)", name):
        raise ValueError(name)
    for n in range(5):
        try:
            target = folder / str(n)
            target.mkdir()
            p = Path(kagglehub.dataset_download(HANDLE, path=name, output_dir=str(target)))
            if p.is_dir():
                p = p / name
            if digest(p) != checksum:
                raise ValueError("SHA256 mismatch")
            return p
        except Exception as e:
            if n == 4:
                raise
            print("Retry", name, type(e).__name__, flush=True)
            time.sleep(2 ** (n + 1))

def write_once(p, data):
    if p.is_symlink():
        raise ValueError(f"Unsafe link {p}")
    if p.exists():
        if p.read_bytes() != data:
            raise FileExistsError(f"Refusing to overwrite {p}")
        return
    with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
        f.write(data)
    tmp = Path(f.name)
    try:
        p.hardlink_to(tmp)
    finally:
        tmp.unlink(missing_ok=True)

def unpack(part, base, cache):
    split = SPLITS[part["split"]]
    receipt = cache / (part["sha256"] + ".json")
    def pair(name):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}\.(jpg|jpeg|png|webp)", name, re.I):
            raise ValueError(name)
        return (base/"images"/split/name, base/"labels"/split/(Path(name).stem + ".txt"))
    if receipt.is_file():
        previous = json.loads(receipt.read_text())
        if len(previous) == part["count"] and all(
            p.is_file() and digest(p) == sha
            for name, *hashes in previous for p, sha in zip(pair(name), hashes, strict=True)
        ):
            return
    rows, size = [], 0
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        p = fetch(part["file"], part["sha256"], Path(tmp))
        with pq.ParquetFile(p) as reader:
            if reader.schema_arrow.names != ["filename", "image", "label"]:
                raise ValueError("Invalid schema")
            for batch in reader.iter_batches(batch_size=8, use_threads=False):
                for row in batch.to_pylist():
                    name = row["filename"]
                    record = [name]
                    for path, raw in zip(pair(name), (row["image"], row["label"])):
                        write_once(path, raw)
                        size += len(raw)
                        record.append(hashlib.sha256(raw).hexdigest())
                    rows.append(record)
    if len(rows) != part["count"] or size != part["bytes"]:
        raise ValueError("Unexpected part size")
    write_once(receipt, json.dumps(rows).encode())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=5, choices=range(1, 9))
    args = parser.parse_args()
    cache = ROOT/"data"/".va-v1"
    base = ROOT/"data"/"row"
    cache.mkdir(parents=True, exist_ok=True)
    for split in SPLITS.values():
        for kind in ("images", "labels"):
            (base/kind/split).mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(cache).free < 5 * 10**9:
        raise OSError("Insufficient scratch space")
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        idx = json.loads(fetch("visionassist.txt", SHA, Path(tmp)).read_bytes())
    cfg = yaml.safe_load((ROOT/"data_final.yaml").read_text())
    if idx["config"]["names"] != cfg["names"] or len(cfg["names"]) != 34:
        raise ValueError("Check class order")
    parts = [p for p in idx["parts"] if p["split"] in SPLITS]
    for s, n in COUNTS.items():
        if sum(p["count"] for p in parts if p["split"] == s) != n:
            raise ValueError(s)
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        pending = [pool.submit(unpack, p, base, cache) for p in parts]
        for n, result in enumerate(as_completed(pending), 1):
            result.result()
            print(f"Verified {n}/{len(parts)} parts in {time.monotonic()-start:.1f}s", flush=True)
    for s, folder in SPLITS.items():
        images = [p.stem for p in (base/"images"/folder).iterdir() if p.is_file()]
        labels = {p.stem for p in (base/"labels"/folder).glob("*.txt")}
        if len(images) != COUNTS[s] or set(images) != labels or len(labels) != COUNTS[s]:
            raise ValueError(f"Unexpected pairs in {folder}")
    print("READY", COUNTS)

if __name__ == "__main__":
    main()
