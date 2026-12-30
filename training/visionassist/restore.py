"""Restore the released VisionAssist training run on Windows, Linux or macOS. Python 3.11+."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
RUN = "yolo26s_kaggle_v1_5090"
TAG = "yolo26s-v1-5090"
ASSET = "VisionAssist-YOLO26s-v1.zip"
URL = f"https://github.com/abderrazakerrifaouy/VisionAssist-AI/releases/download/{TAG}/{ASSET}"
SHA = "ff79b11974e52b54f9d60550fa0b3ffae0b58bf2b36f7e5d8933a2d9054fbe8d"

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def unpack(source, work, expected):
    if digest(source) != expected:
        raise ValueError("Unexpected archive checksum. Download the release again.")
    with ZipFile(source) as z:
        names = z.namelist()
        checksums = json.loads(z.read("checksums.json"))
        if len(names) != len(set(names)) or set(names) != set(checksums) | {"checksums.json"}:
            raise ValueError("Archive file list mismatch")
        if not {"weights/best.pt","weights/last.pt","weights/resume.pt","summary.json","results.csv"} <= set(checksums):
            raise ValueError("Missing weights or evaluation files")
        for name in names:
            parts = PurePosixPath(name).parts
            if not parts or name.startswith("/") or ".." in parts or "\\" in name or ":" in name:
                raise ValueError("Unsafe archive name")
            out = work.joinpath(*parts)
            out.parent.mkdir(parents=True, exist_ok=True)
            with z.open(name) as src, out.open("xb") as dest:
                shutil.copyfileobj(src, dest)
            if name in checksums and digest(out) != checksums[name]:
                raise ValueError(f"Corrupt file: {name}")
    return checksums

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--zip", type=Path, help="Already downloaded official release ZIP")
    p.add_argument("--verify", action="store_true", help="Compare the restored files against the release")
    args = p.parse_args()
    parent = ROOT/"runs"
    parent.mkdir(exist_ok=True)
    target = parent/RUN
    if target.exists() and not args.verify:
        raise FileExistsError(f"Existing run left untouched: {target}. Use --verify to check it.")
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        work = Path(tmp)/"checked"
        source = args.zip
        if source is None:
            source = Path(tmp)/ASSET
            print("Downloading", ASSET, flush=True)
            with urlopen(URL, timeout=120) as remote, source.open("xb") as dest:
                shutil.copyfileobj(remote, dest)
        manifest = unpack(source, work, SHA)
        if args.verify:
            for name, sha in manifest.items():
                if digest(target/name) != sha:
                    raise ValueError(f"Local copy differs: {name}")
        else:
            if target.exists():
                raise FileExistsError(target)
            work.rename(target)
    print("Verified",len(manifest),"files")
    print("Model",target/"weights"/"best.pt")
    print((target/"summary.json").read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
