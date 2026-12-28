from pathlib import Path
from ultralytics import YOLO
from PIL import Image

class Detector:
    def __init__(self, weights, confidence=0.35):
        if not Path(weights).is_file():
            raise FileNotFoundError(f"YOLO weights not found: {weights}")
        self.model = YOLO(str(weights))
        self.confidence = float(confidence)
    @property
    def classes(self):
        return self.model.names
    def predict(self, image):
        result = self.model.predict(image, conf=self.confidence, verbose=False)[0]
        # Ultralytics plot() returns BGR; convert to RGB for PIL.
        annotated = Image.fromarray(result.plot()[:, :, ::-1])
        found = []
        if result.boxes is not None:
            for box in result.boxes:
                cid = int(box.cls.item())
                name = self.model.names.get(cid, str(cid)) if isinstance(self.model.names, dict) else self.model.names[cid]
                found.append({"class_name": str(name), "confidence": float(box.conf.item()),
                              "bbox": [float(v) for v in box.xyxy[0].tolist()]})
        return annotated, found
