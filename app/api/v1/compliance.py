from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.asset import Asset
from app.models.compliance import ComplianceAlert, ComplianceRule
from app.models.document import Document
from app.models.user import User
from app.schemas import ApiResponse, ComplianceAlertOut, PaginatedMeta
from app.services.ai_service import run_compliance_checks

router = APIRouter(prefix="/compliance", tags=["compliance"])


@router.get("/score")
def compliance_score(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    assets = db.query(Asset).count()
    alerts = db.query(ComplianceAlert).filter(ComplianceAlert.status == "open").count()
    score = max(0, min(100, 100 - (alerts * 5))) if assets else 100
    return {
        "data": {
            "complianceScore": score,
            "totalAssets": assets,
            "openAlerts": alerts,
            "compliantAssets": max(0, assets - alerts),
        }
    }


@router.get("/rules")
def list_rules(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(ComplianceRule).all()
    return ApiResponse(
        data=[
            {
                "id": r.id,
                "name": r.name,
                "description": r.description,
                "requiredDocuments": r.required_documents.split(","),
                "assetCategories": r.asset_categories.split(","),
                "frequency": r.frequency,
                "severity": r.severity,
                "isActive": r.is_active,
                "createdAt": r.created_at.isoformat(),
            }
            for r in items
        ],
        meta=PaginatedMeta(total=len(items)),
    )


@router.get("/alerts")
def list_alerts(
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(ComplianceAlert)
    if status:
        q = q.filter(ComplianceAlert.status == status)
    items = q.all()
    return ApiResponse(data=[ComplianceAlertOut.from_orm(a) for a in items], meta=PaginatedMeta(total=len(items)))


@router.post("/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    a = db.query(ComplianceAlert).filter(ComplianceAlert.id == alert_id).first()
    if not a:
        raise HTTPException(404, "Alert not found")
    a.status = "resolved"
    db.commit()
    return {"data": ComplianceAlertOut.from_orm(a)}


@router.post("/checks/run")
def run_checks(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    alerts = run_compliance_checks(db)
    return {"data": [ComplianceAlertOut.from_orm(a) for a in alerts], "meta": {"created": len(alerts)}}
