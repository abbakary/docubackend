from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.ai import AIModel, AISuggestion
from app.models.asset import Asset
from app.models.compliance import ComplianceAlert
from app.models.document import Document
from app.models.relationship import AssetRelationship
from app.models.task import Task
from app.models.user import User
from app.schemas import DashboardStatsOut

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    alerts = db.query(ComplianceAlert).filter(ComplianceAlert.status == "open").count()
    score = max(0, min(100, 100 - alerts * 5))
    return {
        "data": DashboardStatsOut(
            totalAssets=db.query(Asset).count(),
            activeRelationships=db.query(AssetRelationship).filter(AssetRelationship.status == "active").count(),
            pendingSuggestions=db.query(AISuggestion).filter(AISuggestion.status == "pending").count(),
            complianceScore=float(score),
            documentsCount=db.query(Document).count(),
            criticalAlerts=db.query(ComplianceAlert).filter(
                ComplianceAlert.status == "open", ComplianceAlert.severity == "critical"
            ).count(),
            tasksInProgress=db.query(Task).filter(Task.status == "in_progress").count(),
            aiModelsActive=db.query(AIModel).filter(AIModel.status == "active").count(),
        )
    }


@router.get("/charts/asset-categories")
def asset_categories(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    assets = db.query(Asset).all()
    counts: dict[str, dict] = {}
    for a in assets:
        if a.category not in counts:
            counts[a.category] = {"category": a.category, "count": 0, "value": 0}
        counts[a.category]["count"] += 1
        counts[a.category]["value"] += a.value
    return {"data": list(counts.values())}


@router.get("/charts/monthly-activity")
def monthly_activity(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {
        "data": [
            {"month": "Jan", "assets": 12, "documents": 8},
            {"month": "Feb", "assets": 19, "documents": 14},
            {"month": "Mar", "assets": 24, "documents": 18},
            {"month": "Apr", "assets": 28, "documents": 22},
        ]
    }


@router.get("/recent-activity")
def recent_activity(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {
        "data": [
            {"id": "1", "action": "Document uploaded", "user": "Sarah Intelligence", "time": "2 hours ago"},
            {"id": "2", "action": "AI suggestion accepted", "user": "John Administrator", "time": "4 hours ago"},
            {"id": "3", "action": "Compliance check completed", "user": "System", "time": "1 day ago"},
        ]
    }
