
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

# Support both package imports and direct script execution.
try:
    from .lane_deviation import LaneDeviationDetector
except ImportError:
    from lane_deviation import LaneDeviationDetector


# ============================================================
# 1. PATHS AND CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_CONFIG = BASE_DIR / "lane_dataset.yaml"

MODEL_PATH = (
    BASE_DIR
    / "runs"
    / "lane_segmentation"
    / "sentra_lane_model"
    / "weights"
    / "best.pt"
)

MODEL_NAME = "yolo11n-seg.pt"

CONFIDENCE = 0.5

# Training configuration
EPOCHS = 100
IMAGE_SIZE = 640
BATCH_SIZE = 8


# ============================================================
# 2. LANE MODEL TRAINING
# ============================================================

def train_lane_model():
    """
    Train the YOLO segmentation model using the lane dataset.

    The dataset must contain correctly annotated YOLO
    segmentation labels before training can begin.
    """

    if not DATASET_CONFIG.exists():
        raise FileNotFoundError(
            f"Dataset configuration not found: {DATASET_CONFIG}"
        )

    print("Starting SENTRA ROVER lane model training...")

    model = YOLO(MODEL_NAME)

    model.train(
        data=str(DATASET_CONFIG),
        epochs=EPOCHS,
        imgsz=IMAGE_SIZE,
        batch=BATCH_SIZE,
        project=str(BASE_DIR / "runs" / "lane_segmentation"),
        name="sentra_lane_model",
        patience=20,
        save=True
    )

    print("Lane model training completed.")
    print(f"Expected trained weights location: {MODEL_PATH}")


# ============================================================
# 3. LANE PREDICTION CLASS
# ============================================================

class LanePredictor:
    """
    Load the trained YOLO segmentation model and predict
    lane markings from an existing BGR camera frame.
    """

    def __init__(
        self,
        model_path=MODEL_PATH,
        confidence=CONFIDENCE
    ):
        self.model_path = Path(model_path)
        self.confidence = confidence
        self.model = None

        # Load weights if they already exist.
        # Otherwise, load them when predict() is first called.
        if self.model_path.exists():
            self.load_model()

    def load_model(self):
        """Load the trained YOLO segmentation weights."""

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Trained model not found: {self.model_path}. "
                "Prepare the dataset and train the model first."
            )

        self.model = YOLO(str(self.model_path))

        print("Lane segmentation model loaded successfully.")

    def predict(self, frame):
        """
        Predict lane markings in one camera frame.

        Args:
            frame: BGR image supplied by the existing camera pipeline.

        Returns:
            {
                "mask": predicted lane-marking mask,
                "overlay": frame with lane predictions,
                "detected": whether lane markings were found
            }
        """

        # Validate input frame.
        if frame is None:
            raise ValueError("Input camera frame is empty.")

        if not isinstance(frame, np.ndarray):
            raise TypeError("Input frame must be a NumPy array.")

        if frame.size == 0 or frame.ndim != 3 or frame.shape[2] != 3:
            raise ValueError(
                "Input frame must be a non-empty BGR color image."
            )

        # Load model only when required.
        if self.model is None:
            self.load_model()

        # Run YOLO segmentation prediction.
        results = self.model.predict(
            source=frame,
            conf=self.confidence,
            verbose=False
        )

        if not results:
            raise RuntimeError("YOLO returned no prediction results.")

        result = results[0]

        height, width = frame.shape[:2]

        # Create an empty combined segmentation mask.
        combined_mask = np.zeros(
            (height, width),
            dtype=np.uint8
        )

        # Combine all predicted lane-marking masks.
        if result.masks is not None:
            for predicted_mask in result.masks.data:

                mask = predicted_mask.cpu().numpy()

                mask = cv2.resize(
                    mask,
                    (width, height),
                    interpolation=cv2.INTER_NEAREST
                )

                combined_mask[mask > 0.5] = 255

        # Create visualization overlay.
        overlay = frame.copy()

        lane_pixels = combined_mask > 0

        green_overlay = np.zeros_like(frame)
        green_overlay[:, :] = (0, 255, 0)

        overlay[lane_pixels] = cv2.addWeighted(
            frame[lane_pixels],
            0.5,
            green_overlay[lane_pixels],
            0.5,
            0
        )

        return {
            "mask": combined_mask,
            "overlay": overlay,
            "detected": bool(np.any(combined_mask))
        }


# ============================================================
# 4. INITIALIZE PREDICTION AND DEVIATION OBJECTS
# ============================================================

# These objects are created once and reused.
lane_predictor = LanePredictor()

lane_deviation_detector = LaneDeviationDetector()


# ============================================================
# 5. COMBINED LANE STATUS PREDICTION
# ============================================================

def predict_lane_status(frame):
    """
    Run lane segmentation and lane-deviation analysis.

    Args:
        frame: BGR frame supplied by the existing camera pipeline.

    Returns:
        Lane position, warning, deviation status and overlay.
    """

    # Step 1: Predict lane markings.
    prediction = lane_predictor.predict(frame)

    # Step 2: Handle missing lane detections.
    if not prediction["detected"]:
        return {
            "position": "unknown",
            "warning": "Lane markings not detected",
            "deviation": False,
            "offset": None,
            "overlay": prediction["overlay"]
        }

    # Step 3: Analyze the predicted lane mask.
    status = lane_deviation_detector.detect_deviation(
        prediction["mask"]
    )

    # Step 4: Attach the visual prediction.
    status["overlay"] = prediction["overlay"]

    return status


# ============================================================
# 6. SCRIPT ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print("SENTRA ROVER Lane Prediction Module")

    # Running this file directly starts model training.
    train_lane_model()
