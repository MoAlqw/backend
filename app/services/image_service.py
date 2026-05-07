from pathlib import Path
from PIL import Image, ImageDraw


class ImageService:
    def __init__(self, media_root: str = "media"):
        self.media_root = Path(media_root)

        self.original_root = self.media_root / "original"
        self.annotated_root = self.media_root / "annotated"

        self.original_root.mkdir(parents=True, exist_ok=True)
        self.annotated_root.mkdir(parents=True, exist_ok=True)

    def save_original_image(
        self,
        inspection_id: str,
        side: str,
        image: Image.Image
    ) -> str:

        folder = self.original_root / inspection_id
        folder.mkdir(parents=True, exist_ok=True)

        path = folder / f"{side}.jpg"
        image.save(path, format="JPEG")

        return str(path)

    def save_annotated_image(
        self,
        inspection_id: str,
        side: str,
        image: Image.Image,
        detections: list[dict]
    ) -> str:

        folder = self.annotated_root / inspection_id
        folder.mkdir(parents=True, exist_ok=True)

        annotated = image.copy()
        draw = ImageDraw.Draw(annotated)

        for detection in detections:
            bbox = detection["bbox"]

            draw.rectangle(
                [(bbox["x1"], bbox["y1"]), (bbox["x2"], bbox["y2"])],
                outline="red",
                width=3
            )

            draw.text(
                (bbox["x1"], max(0, bbox["y1"] - 15)),
                detection["label"],
                fill="red"
            )

        path = folder / f"{side}.jpg"
        annotated.save(path, format="JPEG")

        return str(path)
