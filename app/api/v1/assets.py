from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.asset import Asset, Department
from app.models.user import User
from app.schemas import ApiResponse, AssetCreate, AssetOut, PaginatedMeta

router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("")
def list_assets(
    search: str | None = None,
    category: str | None = None,
    department: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(Asset)
    if search:
        q = q.filter(Asset.name.ilike(f"%{search}%") | Asset.serial_number.ilike(f"%{search}%"))
    if category:
        q = q.filter(Asset.category == category)
    if department:
        q = q.filter(Asset.department == department)
    if status:
        q = q.filter(Asset.status == status)
    items = q.all()
    return ApiResponse(data=[AssetOut.from_orm(a) for a in items], meta=PaginatedMeta(total=len(items)))


@router.get("/{asset_id}")
def get_asset(asset_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    a = db.query(Asset).filter(Asset.id == asset_id).first()
    if not a:
        raise HTTPException(404, "Asset not found")
    return {"data": AssetOut.from_orm(a)}


@router.post("")
def create_asset(body: AssetCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    purchase = datetime.fromisoformat(body.purchaseDate.replace("Z", "")) if body.purchaseDate else None
    a = Asset(
        name=body.name,
        serial_number=body.serialNumber,
        category=body.category,
        department=body.department,
        status=body.status,
        value=body.value,
        purchase_date=purchase,
        location=body.location,
        lat=body.lat,
        lng=body.lng,
        description=body.description,
    )
    db.add(a)
    db.commit()
    db.refresh(a)
    return {"data": AssetOut.from_orm(a)}


@router.patch("/{asset_id}")
def update_asset(asset_id: str, body: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    a = db.query(Asset).filter(Asset.id == asset_id).first()
    if not a:
        raise HTTPException(404, "Asset not found")
    mapping = {
        "name": "name", "serialNumber": "serial_number", "category": "category",
        "department": "department", "status": "status", "value": "value",
        "location": "location", "lat": "lat", "lng": "lng", "description": "description",
    }
    for k, v in body.items():
        if k in mapping:
            setattr(a, mapping[k], v)
        if k == "purchaseDate" and v:
            a.purchase_date = datetime.fromisoformat(str(v).replace("Z", ""))
    a.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(a)
    return {"data": AssetOut.from_orm(a)}


@router.delete("/{asset_id}")
def delete_asset(asset_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    a = db.query(Asset).filter(Asset.id == asset_id).first()
    if not a:
        raise HTTPException(404, "Asset not found")
    db.delete(a)
    db.commit()
    return {"ok": True}


@router.get("/gis/list")
def gis_assets(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(Asset).filter(Asset.lat.isnot(None), Asset.lng.isnot(None)).all()
    return ApiResponse(data=[AssetOut.from_orm(a) for a in items], meta=PaginatedMeta(total=len(items)))


@router.get("/departments/list")
def list_departments(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(Department).all()
    return ApiResponse(
        data=[{"id": d.id, "name": d.name, "code": d.code, "assetCount": d.asset_count} for d in items],
        meta=PaginatedMeta(total=len(items)),
    )
