"""Re-evaluate best.pt and build a verified, image-free archive of a completed run."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from train import DEFAULT, ROOT, YOLO, configure_data, torch, ultralytics, yaml

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")

def evaluate(run, data, names, device):
    net = YOLO(run/"weights"/"best.pt")
    if list(net.names.values()) != names:
        raise ValueError("Wrong checkpoint classes")
    metrics = net.val(data=str(data), split="val", imgsz=640, batch=32, workers=6,
                      device=device, plots=True, half=device != "cpu", conf=0.001,
                      project=str(run), name="validation", exist_ok=True)
    cm = np.array(metrics.confusion_matrix.matrix, dtype=np.int64)
    support = cm[:, :-1].sum(axis=0)
    if cm.shape != (35, 35) or int(support.sum()) != 47148 or not np.array_equal(support, metrics.nt_per_class):
        raise ValueError("Check validation labels, class order or missing samples")
    tp = cm.diagonal()[:-1]
    fp = cm[:-1].sum(axis=1) - tp
    fn = support - tp
    ps = tp / np.maximum(tp+fp, 1)
    rs = tp / np.maximum(support, 1)
    fs = 2*tp / np.maximum(2*tp+fp+fn, 1)
    ap = {int(c): metrics.box.class_result(i)[2:] for i,c in enumerate(metrics.box.ap_class_index)}
    with (run/"per_class.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["class","boxes","TP","FP","FN","precision_025","recall_025","F1_025","AP50","AP50_95"])
        for i,name in enumerate(names):
            w.writerow([name,support[i],tp[i],fp[i],fn[i],ps[i],rs[i],fs[i],*ap[i]])
    with (run/"confusion_matrix.csv").open("w", newline="") as f:
        w = csv.writer(f)
        labels = [*names, "background"]
        w.writerow(["predicted / actual", *labels])
        w.writerows([[name, *row] for name,row in zip(labels,cm)])
    return dict(model="YOLO26s", dataset_version=1, split="val", images=9565, boxes=int(support.sum()),
                weights="weights/best.pt", imgsz=640, batch=32, half=device!="cpu", device=device,
                precision=float(metrics.box.mp), recall=float(metrics.box.mr),
                mAP50=float(metrics.box.map50), mAP50_95=float(metrics.box.map),
                matrix_confidence=0.25, matrix_iou=0.45, matrix_macro_precision=float(ps.mean()),
                matrix_macro_recall=float(rs.mean()), matrix_macro_F1=float(fs.mean()),
                matrix_FN=int(fn.sum()), matrix_FP=int(fp.sum()),
                speed_ms_per_image={k:float(v) for k,v in metrics.speed.items()})

def archive(run, target):
    required = ["weights/best.pt","weights/last.pt","weights/resume.pt","results.csv",
                "args.yaml","input/identity.json","input/data.yaml","speed.csv","summary.json",
                "per_class.csv","confusion_matrix.csv","results.png"]
    optional = ["gpu.csv","input/resumes.jsonl","labels.jpg","labels_correlogram.jpg"]
    for prefix in ("","validation/"):
        optional.extend(prefix + name for name in ("confusion_matrix.png","confusion_matrix_normalized.png",
                         "BoxP_curve.png","BoxR_curve.png","BoxF1_curve.png","BoxPR_curve.png"))
    files = required + [s for s in optional if (run/s).is_file()]
    for name in files:
        if not (run/name).is_file() or (run/name).is_symlink() or (run/name).stat().st_size == 0:
            raise ValueError(name)
    dump(run/"checksums.json", {s:sha(run/s) for s in files})
    with ZipFile(target, "x", compression=ZIP_DEFLATED, compresslevel=3) as z:
        for name in [*files, "checksums.json"]:
            z.write(run/name, name)
    with ZipFile(target) as z:
        if z.testzip() is not None:
            raise IOError("Archive validation failed")
    print("ARCHIVE", target.name, target.stat().st_size, "SHA256", sha(target))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--name", default=DEFAULT)
    p.add_argument("--gpu-log", type=Path)
    p.add_argument("--device", default="0")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if ultralytics.__version__ != "8.4.63":
        raise RuntimeError("Use ultralytics==8.4.63")
    run = ROOT/"runs"/args.name
    data, names = configure_data(run)
    with (run/"results.csv").open() as f:
        rows = list(csv.DictReader(f))
    epochs = int(rows[-1]["epoch"])
    if len(rows) != epochs:
        raise ValueError("Training history is incomplete")
    for file in ["last.pt","resume.pt","best.pt"]:
        ck = YOLO(run/"weights"/file)
        if list(ck.names.values()) != names:
            raise ValueError("Invalid checkpoint " + file)
        if file == "resume.pt":
            if ck.ckpt["epoch"]+1 != epochs or ck.ckpt.get("optimizer") is None:
                raise ValueError("Optimizer checkpoint mismatch")
        del ck
    summary = evaluate(run, data, names, args.device)
    resumes = run/"input/resumes.jsonl"
    ends = {epochs}
    if resumes.is_file():
        ends.update(json.loads(line)["after_epoch"] for line in resumes.read_text().splitlines())
    summary.update(epochs=epochs, training_seconds=sum(float(rows[i-1]["time"]) for i in ends))
    with (run/"speed.csv").open() as f:
        speeds = [float(row["images_per_second"]) for row in csv.DictReader(f) if int(row["batch"])>100]
    summary["median_train_images_per_second_after_batch_100"] = float(np.median(speeds))
    if args.gpu_log:
        # Includes startup, epoch validation and checkpoint I/O up to export.
        lines = args.gpu_log.read_text().splitlines()
        good = [line for line in lines[1:] if len(line.split(",")) == 6 and line.split(",")[1].strip().isdigit()]
        (run/"gpu.csv").write_text("\n".join([lines[0],*good])+"\n")
        util = [int(line.split(",")[1]) for line in good]
        summary.update(gpu_samples=len(util),gpu_util_mean=float(np.mean(util)),gpu_util_max=max(util))
    dump(run/"summary.json", summary)
    print(json.dumps(summary, indent=2))
    archive(run, args.output)

if __name__ == "__main__":
    main()
