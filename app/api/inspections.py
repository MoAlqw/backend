from uuid import UUID

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.inspection import (
    InspectionResponse,
    InspectionListItemResponse,
)
from app.services.inspection_service import InspectionService

router = APIRouter()
inspection_service = InspectionService()


@router.post(
    "/inspections/analyze",
    response_model=InspectionResponse
)
async def analyze_inspection(
    vehicle_id: UUID = Form(...),
    front_photo: UploadFile = File(...),
    rear_photo: UploadFile = File(...),
    left_photo: UploadFile = File(...),
    right_photo: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        return await inspection_service.create_inspection_from_photos(
            db=db,
            vehicle_id=vehicle_id,
            front_photo=front_photo,
            rear_photo=rear_photo,
            left_photo=left_photo,
            right_photo=right_photo
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to analyze inspection: {str(e)}"
        )


@router.get(
    "/inspections/{inspection_id}",
    response_model=InspectionResponse
)
def get_inspection(
    inspection_id: UUID,
    db: Session = Depends(get_db)
):
    try:
        return inspection_service.get_inspection_by_id(db, inspection_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get(
    "/vehicles/{vehicle_id}/inspections",
    response_model=list[InspectionListItemResponse]
)
def get_vehicle_inspections(
    vehicle_id: UUID,
    db: Session = Depends(get_db)
):
    return inspection_service.get_vehicle_inspections(db, vehicle_id)


@router.get(
    "/vehicles/{vehicle_id}/inspections/full",
    response_model=list[InspectionResponse]
)
def get_vehicle_inspections_full(
    vehicle_id: UUID,
    db: Session = Depends(get_db)
):
    return inspection_service.get_vehicle_inspections_full(db, vehicle_id)
