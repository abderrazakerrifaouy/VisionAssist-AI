# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["ultralytics==8.4.63"]
# ///
"""Run the restored detector. With no image, just test a forward pass on a blank frame."""
import argparse
from pathlib import Path

import numpy as np
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/"runs"/"yolo26s_kaggle_v1_5090"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", nargs="?", type=Path, help="Local image file")
    parser.add_argument("--device", default="cpu", help="cpu or CUDA device index, e.g. 0")
    parser.add_argument("--conf", type=float, default=0.25, help="Detection confidence threshold")
    parser.add_argument("--save", action="store_true", help="Save an annotated copy locally")
    args = parser.parse_args()
    weights = RUN/"weights"/"best.pt"
    if not weights.is_file():
        parser.error("Run python training/visionassist/restore.py first")
    if args.image and not args.image.is_file():
        parser.error(f"Missing local image: {args.image}")
    net = YOLO(weights)
    if len(net.names) != 34:
        raise ValueError("Unexpected class map")
    source = str(args.image.resolve()) if args.image else np.zeros((640, 640, 3), dtype=np.uint8)
    result = net.predict(source=source, imgsz=640, device=args.device, verbose=False,
                         conf=args.conf, save=False)[0]
    if not args.image:
        print("OK: YOLO26s loaded, 34 classes, inference completed on", args.device)
        return
    print(len(result.boxes), "detections")
    for box in result.boxes:
        print(net.names[int(box.cls.item())], f"{box.conf.item():.3f}", box.xyxy[0].round().int().tolist())
    if args.save:
        destination = ROOT/"runs"/"predictions"
        destination.mkdir(parents=True, exist_ok=True)
        path = destination/(args.image.stem + "_prediction.jpg")
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite {path}")
        result.save(filename=str(path))
        print("Saved", path)

if __name__ == "__main__":
    main()
