"""
Currency Recognition Demo — YOLOv8
-----------------------------------
Loads your trained YOLOv8 weights (one model for notes, one for coins)
and runs detection on an image or webcam feed, drawing bounding boxes
and denomination labels on the result.

Setup:
    pip install ultralytics opencv-python

Usage:
    # Detect on a single image using the currency (notes) model
    python currency_detector_demo.py --weights currency.pt --source path/to/image.jpg

    # Detect on a single image using the coins model
    python currency_detector_demo.py --weights best_1.pt --source path/to/image.jpg

    # Run both models on the same image and merge results (default behavior)
    python currency_detector_demo.py --weights currency.pt best_1.pt --source path/to/image.jpg

    # Live detection from your webcam (press 'q' to quit)
    python currency_detector_demo.py --weights currency.pt best_1.pt --source 0

By default this script looks for 'currency.pt' (notes model) and 'best_1.pt'
(coins model) in the current folder. Pass different paths via --weights if
your files are named or located differently.
"""

import argparse
import sys
from pathlib import Path

import cv2
from ultralytics import YOLO


def load_models(weight_paths):
    """Load one or more YOLOv8 models from their .pt weight files."""
    models = []
    for wp in weight_paths:
        if not Path(wp).exists():
            print(f"[ERROR] Weight file not found: {wp}")
            sys.exit(1)
        model = YOLO(wp)
        models.append(model)

        # Friendly label so it's clear which model is which in the printed output
        wp_name = Path(wp).name
        if wp_name.lower().startswith("currency") or "note" in wp_name.lower():
            label = "Currency"
        elif wp_name.lower().startswith("coin") or "best_1" in wp_name.lower():
            label = "Coins"
        else:
            label = "Model"

        print(f"{label:<8} : {wp_name:<20} | {list(model.names.values())}")
    return models


def run_on_image(models, image_path, conf_threshold, save_path=None, show=True):
    """Run all loaded models on a single image and draw combined detections."""
    image = cv2.imread(str(image_path))
    if image is None:
        print(f"[ERROR] Could not read image: {image_path}")
        return

    annotated = image.copy()
    total_detections = 0

    for model in models:
        results = model.predict(source=image, conf=conf_threshold, verbose=False)
        result = results[0]
        annotated = result.plot(img=annotated)  # draws boxes/labels on top of annotated
        total_detections += len(result.boxes)

        for box in result.boxes:
            cls_id = int(box.cls[0])
            label = model.names[cls_id]
            confidence = float(box.conf[0])
            print(f"  Detected: {label}  (confidence: {confidence:.2f})")

    print(f"[INFO] Total detections: {total_detections}")

    if save_path:
        cv2.imwrite(str(save_path), annotated)
        print(f"[INFO] Saved annotated image to: {save_path}")

    if show:
        cv2.imshow("Currency Detection", annotated)
        print("[INFO] Press any key to close the window.")
        cv2.waitKey(0)
        cv2.destroyAllWindows()


def run_on_webcam(models, conf_threshold, camera_index=0):
    """Run live detection from a webcam feed."""
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"[ERROR] Could not open camera index {camera_index}")
        return

    print("[INFO] Starting webcam feed. Press 'q' to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            print("[WARNING] Failed to grab frame.")
            break

        annotated = frame.copy()
        for model in models:
            results = model.predict(source=frame, conf=conf_threshold, verbose=False)
            annotated = results[0].plot(img=annotated)

        cv2.imshow("Currency Detection (Live)", annotated)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description="Currency Recognition Demo — YOLOv8")
    parser.add_argument(
        "--weights",
        nargs="+",
        default=["currency.pt", "best_1.pt"],
        help="Path(s) to trained YOLOv8 weight file(s), e.g. currency.pt best_1.pt",
    )
    parser.add_argument(
        "--source",
        default="0",
        help="Image path, or '0' (or other camera index) for a live webcam feed",
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.4,
        help="Confidence threshold for detections (default: 0.4)",
    )
    parser.add_argument(
        "--save",
        default=None,
        help="Optional path to save the annotated output image",
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Don't open a display window (useful for headless/servers)",
    )
    args = parser.parse_args()

    models = load_models(args.weights)

    # If source looks like an integer, treat it as a webcam index
    if args.source.isdigit():
        run_on_webcam(models, args.conf, camera_index=int(args.source))
    else:
        run_on_image(
            models,
            args.source,
            args.conf,
            save_path=args.save,
            show=not args.no_show,
        )


if __name__ == "__main__":
    main()