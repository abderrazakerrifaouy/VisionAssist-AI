"""YOLO26s on the published VisionAssist v1 train/val splits, without another cleaning pass."""
import argparse
import csv
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import time

for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"
os.environ["WANDB_MODE"] = "disabled"
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import cv2
import numpy as np
import torch
import ultralytics
import yaml
from ultralytics import YOLO, settings

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = "yolo26s_kaggle_v1_5090"
COUNTS = {"train": 39767, "val": 9565}
cv2.setNumThreads(0)

def configure_data(run):
    cfg = yaml.safe_load((ROOT / "data_final.yaml").read_text(encoding="utf-8-sig"))
    names = cfg["names"]
    if len(names) != 34 or len(set(names)) != 34:
        raise ValueError("Check dataset classes")
    base = ROOT / "data/row"
    paths = {"train": "images/train", "val": "images/validation"}
    for split, rel in paths.items():
        images = [p.stem for p in (base/rel).glob("*") if p.suffix.lower() in (".jpg",".png",".jpeg",".webp")]
        labels = {p.stem for p in (base/rel.replace("images/", "labels/")).glob("*.txt")}
        if len(images) != COUNTS[split] or len(labels) != len(images) or set(images) != labels:
            raise ValueError(f"Unexpected {split} pairs. Run prepare.py first.")
    inputs = run/"input"
    inputs.mkdir(parents=True, exist_ok=True)
    data = inputs/"data.yaml"
    data.write_text(yaml.safe_dump(dict(path=base.as_posix(), **paths, nc=34, names=names), sort_keys=False))
    return data, names

def check_loaders(t):
    for split, loader in (("train", t.train_loader), ("val", t.test_loader)):
        ds = loader.dataset
        ids = np.concatenate([item["cls"].reshape(-1) for item in ds.labels]).astype(int)
        if len(ds) != COUNTS[split] or set(ids) != set(range(34)):
            raise RuntimeError(f"Loader changed {split} counts or classes")
        print(f"{split}: {len(ds)} images, {len(ids)} boxes, cache={ds.cache}, workers={loader.num_workers}", flush=True)

def save_state(t):
    # Ultralytics strips the optimizer from last.pt at the end. Keep a resumable copy.
    dst = Path(t.last).with_name("resume.pt")
    tmp = dst.with_suffix(".tmp")
    shutil.copyfile(t.last, tmp)
    tmp.replace(dst)

class Speed:
    def start(self, t):
        self.n = 0
        self.mark = time.monotonic()

    def batch(self, t):
        self.n += 1
        if self.n % 100:
            return
        torch.cuda.synchronize()
        now = time.monotonic()
        rate = t.batch_size * 100 / (now - self.mark)
        self.mark = now
        path = Path(t.save_dir) / "speed.csv"
        new = not path.exists()
        with path.open("a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["epoch","batch","images_per_second","peak_vram_gib"])
            w.writerow([t.epoch+1, self.n, round(rate, 2), round(torch.cuda.max_memory_allocated()/2**30, 3)])

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--batch", type=int, help="Default 64 on fresh runs, previous value on resume")
    p.add_argument("--workers", type=int, help="Default 12 on fresh runs, previous value on resume")
    p.add_argument("--name", default=DEFAULT)
    p.add_argument("--no-cache", action="store_true")
    p.add_argument("--resume", action="store_true")
    args = p.parse_args()
    if not torch.cuda.is_available() or ultralytics.__version__ != "8.4.63":
        raise RuntimeError("Use CUDA PyTorch and ultralytics==8.4.63")
    if Path(args.name).name != args.name or args.name in (".", "..", ""):
        raise ValueError("Invalid run name")
    settings.update({k: False for k in ("wandb","mlflow","comet","clearml","dvc","hub","tensorboard")
                     if k in settings})
    os.chdir(ROOT)
    torch.set_float32_matmul_precision("high")
    torch.backends.cudnn.benchmark = True
    run = ROOT/"runs"/args.name
    if not args.resume and run.exists() and any(run.iterdir()):
        raise FileExistsError("Use --resume or choose a new --name")
    data, names = configure_data(run)
    train = dict(data=str(data), device=0, epochs=50, patience=10, imgsz=640,
                 batch=args.batch or 64, workers=args.workers or 12, cache=False if args.no_cache else "ram",
                 amp=True, seed=42, deterministic=False, optimizer="auto", cls_pw=0., fraction=1.,
                 mosaic=0., close_mosaic=0, mixup=0., cutmix=0., copy_paste=0.,
                 val=True, plots=True, save=True, project=str(run.parent), name=args.name, exist_ok=True)
    if args.resume:
        path = run/"weights"/"resume.pt"
        model = YOLO(path)
        if model.ckpt.get("optimizer") is None:
            raise ValueError("Cannot resume stripped weights")
        # Resume is intended for interruptions under the same output path.
        old = model.ckpt["train_args"]
        if Path(old["save_dir"]) != run or Path(old["data"]) != data:
            raise ValueError("Use original workspace path for exact training resume")
        overrides = dict(resume=True, device=0, batch=args.batch or old["batch"], workers=args.workers or old["workers"])
        with (run/"input"/"resumes.jsonl").open("a") as log:
            log.write(json.dumps(dict(after_epoch=model.ckpt["epoch"]+1, **overrides))+"\n")
    else:
        info = {"dataset":"abderrazakerrifaouy/visionassist-yolo26s-1c9b07496b/versions/1",
                "splits":COUNTS, "names":names, "model":"yolo26s.pt", "settings":train,
                "python":platform.python_version(), "torch":torch.__version__, "cuda":torch.version.cuda,
                "ultralytics":ultralytics.__version__, "gpu":torch.cuda.get_device_name(0),
                "commit": subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip()}
        (run/"input"/"identity.json").write_text(json.dumps(info, indent=2))
        model = YOLO("yolo26s.pt")
    speed = Speed()
    for event, cb in (("on_train_start", check_loaders), ("on_model_save", save_state),
                      ("on_train_epoch_start", speed.start), ("on_train_batch_end", speed.batch)):
        model.add_callback(event, cb)
    model.train(**(overrides if args.resume else train))
    if not (run/"weights/best.pt").exists():
        raise RuntimeError("No best checkpoint")
    print("TRAINING_COMPLETE", run)

if __name__ == "__main__":
    main()
