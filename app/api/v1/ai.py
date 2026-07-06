from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.ai import AIModel, AISuggestion
from app.models.relationship import AssetRelationship, Dependency
from app.models.user import User
from app.schemas import AISuggestionOut, ApiResponse, PaginatedMeta
from app.services.ai_service import generate_suggestions

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/suggestions")
def list_suggestions(
    type: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(AISuggestion).order_by(AISuggestion.created_at.desc())
    if type:
        q = q.filter(AISuggestion.type == type)
    if status:
        q = q.filter(AISuggestion.status == status)
    items = q.all()
    return ApiResponse(data=[AISuggestionOut.from_orm(s) for s in items], meta=PaginatedMeta(total=len(items)))


@router.get("/suggestions/stats")
def suggestion_stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(AISuggestion).all()
    return {
        "data": {
            "total": len(items),
            "pending": sum(1 for s in items if s.status == "pending"),
            "accepted": sum(1 for s in items if s.status == "accepted"),
            "rejected": sum(1 for s in items if s.status == "rejected"),
        }
    }


@router.post("/suggestions/{suggestion_id}/accept")
def accept_suggestion(
    suggestion_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    s = db.query(AISuggestion).filter(AISuggestion.id == suggestion_id).first()
    if not s:
        raise HTTPException(404, "Suggestion not found")
    if s.status != "pending":
        raise HTTPException(400, "Suggestion already reviewed")

    if s.type == "relationship" and s.asset_id and s.related_asset_id:
        db.add(AssetRelationship(
            parent_asset_id=s.asset_id,
            child_asset_id=s.related_asset_id,
            parent_asset_name=s.asset_name or "",
            child_asset_name=s.related_asset_name or "",
            relationship_type="parent-child",
            confidence=s.confidence,
            created_by=user.id,
            ai_suggested=True,
        ))
    elif s.type == "dependency" and s.asset_id and s.related_asset_id:
        db.add(Dependency(
            source_asset_id=s.asset_id,
            target_asset_id=s.related_asset_id,
            source_asset_name=s.asset_name or "",
            target_asset_name=s.related_asset_name or "",
            dependency_type="power",
            criticality="high" if s.priority == "critical" else "medium",
            description=s.reason,
        ))

    s.status = "accepted"
    s.reviewed_by = user.id
    s.reviewed_at = datetime.utcnow()
    db.commit()
    return {"data": AISuggestionOut.from_orm(s)}


@router.post("/suggestions/{suggestion_id}/reject")
def reject_suggestion(
    suggestion_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    s = db.query(AISuggestion).filter(AISuggestion.id == suggestion_id).first()
    if not s:
        raise HTTPException(404, "Suggestion not found")
    s.status = "rejected"
    s.reviewed_by = user.id
    s.reviewed_at = datetime.utcnow()
    db.commit()
    return {"data": AISuggestionOut.from_orm(s)}


@router.post("/analyze")
def run_analysis(
    asset_id: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    created = generate_suggestions(db, asset_id)
    return {"data": [AISuggestionOut.from_orm(s) for s in created], "meta": {"generated": len(created)}}


@router.get("/models")
def list_models(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(AIModel).all()
    return ApiResponse(
        data=[
            {
                "id": m.id,
                "name": m.name,
                "type": m.type,
                "status": m.status,
                "accuracy": m.accuracy,
                "version": m.version,
                "lastTrained": m.last_trained.isoformat() if m.last_trained else None,
                "trainingDataCount": m.training_data_count,
                "description": m.description,
            }
            for m in items
        ],
        meta=PaginatedMeta(total=len(items)),
    )
