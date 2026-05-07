from datetime import datetime
import uuid

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    String,
    Text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass

class InspectionDbModel(Base):
    __tablename__ = "inspections"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    vehicle_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    total_damage_count: Mapped[int] = mapped_column(
        nullable=False,
        default=0
    )

    has_any_damage: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    sides: Mapped[list["InspectionSideDbModel"]] = relationship(
        back_populates="inspection",
        cascade="all, delete-orphan"
    )

class InspectionSideDbModel(Base):
    __tablename__ = "inspection_sides"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    inspection_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("inspections.id"),
        nullable=False,
        index=True
    )

    side: Mapped[str] = mapped_column(String(20), nullable=False)
    original_photo_path: Mapped[str] = mapped_column(Text, nullable=False)
    annotated_photo_path: Mapped[str] = mapped_column(Text, nullable=False)

    has_damage: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    damage_count: Mapped[int] = mapped_column(default=0, nullable=False)

    inspection: Mapped["InspectionDbModel"] = relationship(back_populates="sides")

    detections: Mapped[list["DetectionDbModel"]] = relationship(
        back_populates="inspection_side",
        cascade="all, delete-orphan"
    )

class DetectionDbModel(Base):
    __tablename__ = "detections"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    inspection_side_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("inspection_sides.id"),
        nullable=False,
        index=True
    )

    detection_type: Mapped[str] = mapped_column(String(20), nullable=False)
    label: Mapped[str] = mapped_column(String(100), nullable=False)
    confidence: Mapped[float] = mapped_column(nullable=False)

    x1: Mapped[float] = mapped_column(nullable=False)
    y1: Mapped[float] = mapped_column(nullable=False)
    x2: Mapped[float] = mapped_column(nullable=False)
    y2: Mapped[float] = mapped_column(nullable=False)

    inspection_side: Mapped["InspectionSideDbModel"] = relationship(back_populates="detections")
