from pydantic import BaseModel
from typing import List
from uuid import UUID


class BoundingBoxResponse(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class DetectionResponse(BaseModel):
    id: UUID
    label: str
    confidence: float
    bbox: BoundingBoxResponse


class InspectionSideResponse(BaseModel):
    id: UUID
    side: str
    original_photo_url: str
    annotated_photo_url: str
    has_damage: bool
    damage_count: int
    damage_detections: List[DetectionResponse]


class InspectionResponse(BaseModel):
    inspection_id: UUID
    vehicle_id: UUID
    created_at: str
    total_damage_count: int
    has_any_damage: bool
    sides: List[InspectionSideResponse]


class InspectionListItemResponse(BaseModel):
    inspection_id: UUID
    vehicle_id: UUID
    created_at: str
    total_damage_count: int
    has_any_damage: bool
