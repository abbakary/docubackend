from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: str
    email: str
    name: str
    role: str
    department: str | None = None
    avatar: str | None = None
    isActive: bool = Field(alias="is_active")
    createdAt: str = Field(alias="created_at")
    lastLogin: str | None = Field(default=None, alias="last_login")

    model_config = {"from_attributes": True, "populate_by_name": True}

    @classmethod
    def from_orm_user(cls, u) -> "UserOut":
        return cls(
            id=u.id,
            email=u.email,
            name=u.name,
            role=u.role,
            department=u.department,
            avatar=u.avatar,
            is_active=u.is_active,
            created_at=u.created_at.isoformat() if u.created_at else "",
            last_login=u.last_login.isoformat() if u.last_login else None,
        )


class AssetOut(BaseModel):
    id: str
    name: str
    serialNumber: str
    category: str
    department: str
    status: str
    value: float
    purchaseDate: str | None = None
    location: str | None = None
    lat: float | None = None
    lng: float | None = None
    description: str | None = None
    createdAt: str | None = None
    updatedAt: str | None = None

    @classmethod
    def from_orm(cls, a) -> "AssetOut":
        return cls(
            id=a.id,
            name=a.name,
            serialNumber=a.serial_number,
            category=a.category,
            department=a.department,
            status=a.status,
            value=a.value,
            purchaseDate=a.purchase_date.isoformat() if a.purchase_date else None,
            location=a.location,
            lat=a.lat,
            lng=a.lng,
            description=a.description,
            createdAt=a.created_at.isoformat() if a.created_at else None,
            updatedAt=a.updated_at.isoformat() if a.updated_at else None,
        )


class AssetCreate(BaseModel):
    name: str
    serialNumber: str
    category: str
    department: str
    status: str = "active"
    value: float = 0
    purchaseDate: str | None = None
    location: str | None = None
    lat: float | None = None
    lng: float | None = None
    description: str | None = None


class DocumentOut(BaseModel):
    id: str
    assetId: str | None = None
    name: str
    type: str
    filePath: str
    fileSize: int
    mimeType: str | None = None
    uploadedBy: str
    uploadedAt: str
    expiryDate: str | None = None
    status: str
    aiClassified: bool
    aiConfidence: float | None = None
    ocrText: str | None = None
    previewUrl: str | None = None

    @classmethod
    def from_orm(cls, d, preview_url: str | None = None) -> "DocumentOut":
        return cls(
            id=d.id,
            assetId=d.asset_id,
            name=d.name,
            type=d.type,
            filePath=d.file_path,
            fileSize=d.file_size,
            mimeType=d.mime_type,
            uploadedBy=d.uploaded_by,
            uploadedAt=d.uploaded_at.isoformat(),
            expiryDate=d.expiry_date.isoformat() if d.expiry_date else None,
            status=d.status,
            aiClassified=d.ai_classified,
            aiConfidence=d.ai_confidence,
            ocrText=d.ocr_text,
            previewUrl=preview_url or f"/api/v1/documents/{d.id}/preview",
        )


class AISuggestionOut(BaseModel):
    id: str
    type: str
    assetId: str | None = None
    assetName: str | None = None
    relatedAssetId: str | None = None
    relatedAssetName: str | None = None
    suggestion: str
    reason: str
    confidence: float
    status: str
    priority: str
    createdAt: str
    reviewedAt: str | None = None

    @classmethod
    def from_orm(cls, s) -> "AISuggestionOut":
        return cls(
            id=s.id,
            type=s.type,
            assetId=s.asset_id,
            assetName=s.asset_name,
            relatedAssetId=s.related_asset_id,
            relatedAssetName=s.related_asset_name,
            suggestion=s.suggestion,
            reason=s.reason,
            confidence=s.confidence,
            status=s.status,
            priority=s.priority,
            createdAt=s.created_at.isoformat(),
            reviewedAt=s.reviewed_at.isoformat() if s.reviewed_at else None,
        )


class ComplianceAlertOut(BaseModel):
    id: str
    alertType: str
    message: str
    assetId: str
    severity: str
    status: str

    @classmethod
    def from_orm(cls, a) -> "ComplianceAlertOut":
        return cls(
            id=a.id,
            alertType=a.alert_type,
            message=a.message,
            assetId=a.asset_id,
            severity=a.severity,
            status=a.status,
        )


class DashboardStatsOut(BaseModel):
    totalAssets: int
    activeRelationships: int
    pendingSuggestions: int
    complianceScore: float
    documentsCount: int
    criticalAlerts: int
    tasksInProgress: int
    aiModelsActive: int


class PaginatedMeta(BaseModel):
    total: int


class ApiResponse(BaseModel):
    data: Any
    meta: PaginatedMeta | None = None
