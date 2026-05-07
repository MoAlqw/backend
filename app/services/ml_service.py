from ultralytics import YOLO
from PIL import Image
import numpy as np


class MlService:
    def __init__(self, damage_model_path: str):
        self.damage_model = YOLO(damage_model_path)

    def analyze_image(self, image: Image.Image) -> dict:
        image_array = np.array(image)

        damage_result = self.damage_model(image_array)[0]

        return {
            "damage_detections": self._extract_detections(damage_result)
        }

    def _extract_detections(self, result) -> list[dict]:
        detections = []

        if result.boxes is None:
            return detections

        names = result.names

        for box in result.boxes:
            class_id = int(box.cls.item())
            confidence = float(box.conf.item())
            x1, y1, x2, y2 = box.xyxy[0].tolist()

            detections.append({
                "label": names[class_id],
                "confidence": confidence,
                "bbox": {
                    "x1": x1,
                    "y1": y1,
                    "x2": x2,
                    "y2": y2
                }
            })

        return detections
