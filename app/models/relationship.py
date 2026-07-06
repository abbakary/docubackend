import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AssetRelationship(Base):
    __tablename__ = "asset_relationships"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    parent_asset_id: Mapped[str] = mapped_column(String(36), index=True)
    child_asset_id: Mapped[str] = mapped_column(String(36), index=True)
    parent_asset_name: Mapped[str] = mapped_column(String(255))
    child_asset_name: Mapped[str] = mapped_column(String(255))
    relationship_type: Mapped[str] = mapped_column(String(50))
    confidence: Mapped[float] = mapped_column(Float, default=100)
    created_by: Mapped[str] = mapped_column(String(36))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ai_suggested: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(50), default="active")


class Dependency(Base):
    __tablename__ = "dependencies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    source_asset_id: Mapped[str] = mapped_column(String(36), index=True)
    target_asset_id: Mapped[str] = mapped_column(String(36), index=True)
    source_asset_name: Mapped[str] = mapped_column(String(255))
    target_asset_name: Mapped[str] = mapped_column(String(255))
    dependency_type: Mapped[str] = mapped_column(String(50))
    direction: Mapped[str] = mapped_column(String(50), default="unidirectional")
    criticality: Mapped[str] = mapped_column(String(50), default="medium")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
