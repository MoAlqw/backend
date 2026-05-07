from datetime import datetime, timezone
from io import BytesIO
from uuid import UUID, uuid4

from PIL import Image
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.models import (
    InspectionDbModel,
    InspectionSideDbModel,
    DetectionDbModel,
)
from app.schemas.inspection import (
    InspectionResponse,
    InspectionSideResponse,
    DetectionResponse,
    BoundingBoxResponse,
    InspectionListItemResponse,
)
from app.services.image_service import ImageService
from app.services.ml_service import MlService


DAMAGE_LABELS = {"corrosion", "dent", "scratch"}


class InspectionService:
    def __init__(self):
        self.ml_service = MlService(
            damage_model_path="models/damage.pt"
        )
        self.image_service = ImageService()

    async def create_inspection_from_photos(
        self,
        db: Session,
        vehicle_id: UUID,
        front_photo,
        rear_photo,
        left_photo,
        right_photo
    ) -> InspectionResponse:

        files = {
            "front": front_photo,
            "rear": rear_photo,
            "left": left_photo,
            "right": right_photo,
        }

        if not all(files.values()):
            raise ValueError("All 4 photos are required: front, rear, left, right")

        inspection_id = uuid4()
        inspection_folder = str(inspection_id)

        side_results = []
        total_damage_count = 0

        for side, upload_file in files.items():
            image_bytes = await upload_file.read()
            image = Image.open(BytesIO(image_bytes)).convert("RGB")

            analysis_result = self.ml_service.analyze_image(image)
            raw_detections = analysis_result.get("damage_detections", [])

            damage_detections = [
                d for d in raw_detections
                if d.get("label") in DAMAGE_LABELS
            ]

            original_path = self.image_service.save_original_image(
                inspection_id=inspection_folder,
                side=side,
                image=image
            )

            annotated_path = self.image_service.save_annotated_image(
                inspection_id=inspection_folder,
                side=side,
                image=image,
                detections=damage_detections
            )

            damage_count = len(damage_detections)
            total_damage_count += damage_count

            side_results.append({
                "side": side,
                "original_path": original_path,
                "annotated_path": annotated_path,
                "has_damage": damage_count > 0,
                "damage_count": damage_count,
                "damage_detections": damage_detections,
            })

        inspection = InspectionDbModel(
            id=inspection_id,
            vehicle_id=vehicle_id,
            created_at=datetime.now(timezone.utc),
            total_damage_count=total_damage_count,
            has_any_damage=total_damage_count > 0
        )
        db.add(inspection)
        db.flush()

        for side_result in side_results:

            side_id = uuid4()

            inspection_side = InspectionSideDbModel(
                id=side_id,
                inspection_id=inspection_id,
                side=side_result["side"],
                original_photo_path=side_result["original_path"],
                annotated_photo_path=side_result["annotated_path"],
                has_damage=side_result["has_damage"],
                damage_count=side_result["damage_count"]
            )
            db.add(inspection_side)
            db.flush()

            for detection in side_result["damage_detections"]:
                bbox = detection["bbox"]

                db.add(
                    DetectionDbModel(
                        id=uuid4(),
                        inspection_side_id=side_id,
                        detection_type="damage",
                        label=detection["label"],
                        confidence=detection["confidence"],
                        x1=bbox["x1"],
                        y1=bbox["y1"],
                        x2=bbox["x2"],
                        y2=bbox["y2"]
                    )
                )

        db.commit()

        return self.get_inspection_by_id(db, inspection_id)

    def get_inspection_by_id(
        self,
        db: Session,
        inspection_id: UUID
    ) -> InspectionResponse:

        inspection = db.scalar(
            select(InspectionDbModel)
            .options(
                selectinload(InspectionDbModel.sides)
                .selectinload(InspectionSideDbModel.detections)
            )
            .where(InspectionDbModel.id == inspection_id)
        )

        if inspection is None:
            raise ValueError("Inspection not found")

        return self._map_inspection_to_response(inspection)

    def get_vehicle_inspections(
        self,
        db: Session,
        vehicle_id: UUID
    ) -> list[InspectionListItemResponse]:

        inspections = db.scalars(
            select(InspectionDbModel)
            .where(InspectionDbModel.vehicle_id == vehicle_id)
            .order_by(InspectionDbModel.created_at.desc())
        ).all()

        return [
            InspectionListItemResponse(
                inspection_id=i.id,
                vehicle_id=i.vehicle_id,
                created_at=i.created_at.isoformat(),
                total_damage_count=i.total_damage_count,
                has_any_damage=i.has_any_damage,
            )
            for i in inspections
        ]

    def get_vehicle_inspections_full(
        self,
        db: Session,
        vehicle_id: UUID
    ) -> list[InspectionResponse]:

        inspections = db.scalars(
            select(InspectionDbModel)
            .options(
                selectinload(InspectionDbModel.sides)
                .selectinload(InspectionSideDbModel.detections)
            )
            .where(InspectionDbModel.vehicle_id == vehicle_id)
            .order_by(InspectionDbModel.created_at.desc())
        ).unique().all()

        return [
            self._map_inspection_to_response(i)
            for i in inspections
        ]

    def _map_inspection_to_response(
        self,
        inspection: InspectionDbModel
    ) -> InspectionResponse:

        side_responses = []

        for side in inspection.sides:
            detections = [
                DetectionResponse(
                    id=d.id,
                    label=d.label,
                    confidence=d.confidence,
                    bbox=BoundingBoxResponse(
                        x1=d.x1,
                        y1=d.y1,
                        x2=d.x2,
                        y2=d.y2,
                    )
                )
                for d in side.detections
            ]

            side_responses.append(
                InspectionSideResponse(
                    id=side.id,
                    side=side.side,
                    original_photo_url=side.original_photo_path,
                    annotated_photo_url=side.annotated_photo_path,
                    has_damage=side.has_damage,
                    damage_count=side.damage_count,
                    damage_detections=detections
                )
            )

        return InspectionResponse(
            inspection_id=inspection.id,
            vehicle_id=inspection.vehicle_id,
            created_at=inspection.created_at.isoformat(),
            total_damage_count=inspection.total_damage_count,
            has_any_damage=inspection.has_any_damage,
            sides=side_responses,
        )
