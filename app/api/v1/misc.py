from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.ai import AISuggestion
from app.models.asset import Asset
from app.models.audit import AuditLog
from app.models.document import Document
from app.models.notification import Notification
from app.models.relationship import AssetRelationship, Dependency
from app.models.task import Task
from app.models.user import User
from app.schemas import ApiResponse, PaginatedMeta, UserOut

router = APIRouter(tags=["misc"])


@router.get("/relationships")
def list_relationships(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(AssetRelationship).all()
    return ApiResponse(
        data=[
            {
                "id": r.id,
                "parentAssetId": r.parent_asset_id,
                "childAssetId": r.child_asset_id,
                "parentAssetName": r.parent_asset_name,
                "childAssetName": r.child_asset_name,
                "relationshipType": r.relationship_type,
                "confidence": r.confidence,
                "createdBy": r.created_by,
                "createdAt": r.created_at.isoformat(),
                "aiSuggested": r.ai_suggested,
                "status": r.status,
            }
            for r in items
        ],
        meta=PaginatedMeta(total=len(items)),
    )


@router.get("/dependencies")
def list_dependencies(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(Dependency).all()
    return ApiResponse(
        data=[
            {
                "id": d.id,
                "sourceAssetId": d.source_asset_id,
                "targetAssetId": d.target_asset_id,
                "sourceAssetName": d.source_asset_name,
                "targetAssetName": d.target_asset_name,
                "dependencyType": d.dependency_type,
                "direction": d.direction,
                "criticality": d.criticality,
                "description": d.description,
                "status": d.status,
                "createdAt": d.created_at.isoformat(),
            }
            for d in items
        ],
        meta=PaginatedMeta(total=len(items)),
    )


@router.post("/dependencies")
def create_dependency(
    body: dict,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    source_asset_id = body.get("sourceAssetId")
    target_asset_id = body.get("targetAssetId")
    dependency_type = body.get("dependencyType", "medium")
    direction = body.get("direction", "downstream")
    criticality = body.get("criticality", "medium")
    description = body.get("description", "")
    status = body.get("status", "active")
    
    source_asset = db.query(Asset).filter(Asset.id == source_asset_id).first()
    target_asset = db.query(Asset).filter(Asset.id == target_asset_id).first()
    
    if not source_asset or not target_asset:
        raise HTTPException(status_code=400, detail="Invalid source or target asset ID")
         
    dep = Dependency(
        source_asset_id=source_asset_id,
        target_asset_id=target_asset_id,
        source_asset_name=source_asset.name,
        target_asset_name=target_asset.name,
        dependency_type=dependency_type,
        direction=direction,
        criticality=criticality,
        description=description,
        status=status
    )
    db.add(dep)
    db.commit()
    db.refresh(dep)
    return {
        "data": {
            "id": dep.id,
            "sourceAssetId": dep.source_asset_id,
            "targetAssetId": dep.target_asset_id,
            "sourceAssetName": dep.source_asset_name,
            "targetAssetName": dep.target_asset_name,
            "dependencyType": dep.dependency_type,
            "direction": dep.direction,
            "criticality": dep.criticality,
            "description": dep.description,
            "status": dep.status,
            "createdAt": dep.created_at.isoformat(),
        }
    }


@router.patch("/dependencies/{dep_id}")
def update_dependency(
    dep_id: str,
    body: dict,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    dep = db.query(Dependency).filter(Dependency.id == dep_id).first()
    if not dep:
        raise HTTPException(status_code=404, detail="Dependency not found")
        
    if "sourceAssetId" in body:
        source_asset_id = body["sourceAssetId"]
        source_asset = db.query(Asset).filter(Asset.id == source_asset_id).first()
        if source_asset:
            dep.source_asset_id = source_asset_id
            dep.source_asset_name = source_asset.name
            
    if "targetAssetId" in body:
        target_asset_id = body["targetAssetId"]
        target_asset = db.query(Asset).filter(Asset.id == target_asset_id).first()
        if target_asset:
            dep.target_asset_id = target_asset_id
            dep.target_asset_name = target_asset.name
            
    if "dependencyType" in body:
        dep.dependency_type = body["dependencyType"]
    if "direction" in body:
        dep.direction = body["direction"]
    if "criticality" in body:
        dep.criticality = body["criticality"]
    if "description" in body:
        dep.description = body["description"]
    if "status" in body:
        dep.status = body["status"]
        
    db.commit()
    db.refresh(dep)
    return {
        "data": {
            "id": dep.id,
            "sourceAssetId": dep.source_asset_id,
            "targetAssetId": dep.target_asset_id,
            "sourceAssetName": dep.source_asset_name,
            "targetAssetName": dep.target_asset_name,
            "dependencyType": dep.dependency_type,
            "direction": dep.direction,
            "criticality": dep.criticality,
            "description": dep.description,
            "status": dep.status,
            "createdAt": dep.created_at.isoformat(),
        }
    }


@router.delete("/dependencies/{dep_id}")
def delete_dependency(
    dep_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    dep = db.query(Dependency).filter(Dependency.id == dep_id).first()
    if not dep:
        raise HTTPException(status_code=404, detail="Dependency not found")
    db.delete(dep)
    db.commit()
    return {"ok": True}


@router.post("/relationships")
def create_relationship(
    body: dict,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    parent_asset_id = body.get("parentAssetId")
    child_asset_id = body.get("childAssetId")
    relationship_type = body.get("relationshipType", "parent-child")
    confidence = body.get("confidence", 100)
    ai_suggested = body.get("aiSuggested", False)
    status = body.get("status", "active")
    
    parent = db.query(Asset).filter(Asset.id == parent_asset_id).first()
    child = db.query(Asset).filter(Asset.id == child_asset_id).first()
    
    if not parent or not child:
        raise HTTPException(status_code=400, detail="Invalid parent or child asset ID")
        
    rel = AssetRelationship(
        parent_asset_id=parent_asset_id,
        child_asset_id=child_asset_id,
        parent_asset_name=parent.name,
        child_asset_name=child.name,
        relationship_type=relationship_type,
        confidence=confidence,
        created_by=user.id,
        ai_suggested=ai_suggested,
        status=status,
    )
    db.add(rel)
    db.commit()
    db.refresh(rel)
    return {
        "data": {
            "id": rel.id,
            "parentAssetId": rel.parent_asset_id,
            "childAssetId": rel.child_asset_id,
            "parentAssetName": rel.parent_asset_name,
            "childAssetName": rel.child_asset_name,
            "relationshipType": rel.relationship_type,
            "confidence": rel.confidence,
            "createdBy": rel.created_by,
            "createdAt": rel.created_at.isoformat(),
            "aiSuggested": rel.ai_suggested,
            "status": rel.status,
        }
    }


@router.patch("/relationships/{rel_id}")
def update_relationship(
    rel_id: str,
    body: dict,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rel = db.query(AssetRelationship).filter(AssetRelationship.id == rel_id).first()
    if not rel:
        raise HTTPException(status_code=404, detail="Relationship not found")
        
    if "parentAssetId" in body:
        parent_asset_id = body["parentAssetId"]
        parent = db.query(Asset).filter(Asset.id == parent_asset_id).first()
        if parent:
            rel.parent_asset_id = parent_asset_id
            rel.parent_asset_name = parent.name
            
    if "childAssetId" in body:
        child_asset_id = body["childAssetId"]
        child = db.query(Asset).filter(Asset.id == child_asset_id).first()
        if child:
            rel.child_asset_id = child_asset_id
            rel.child_asset_name = child.name
            
    if "relationshipType" in body:
        rel.relationship_type = body["relationshipType"]
    if "confidence" in body:
        rel.confidence = body["confidence"]
    if "aiSuggested" in body:
        rel.ai_suggested = body["aiSuggested"]
    if "status" in body:
        rel.status = body["status"]
        
    db.commit()
    db.refresh(rel)
    return {
        "data": {
            "id": rel.id,
            "parentAssetId": rel.parent_asset_id,
            "childAssetId": rel.child_asset_id,
            "parentAssetName": rel.parent_asset_name,
            "childAssetName": rel.child_asset_name,
            "relationshipType": rel.relationship_type,
            "confidence": rel.confidence,
            "createdBy": rel.created_by,
            "createdAt": rel.created_at.isoformat(),
            "aiSuggested": rel.ai_suggested,
            "status": rel.status,
        }
    }


@router.delete("/relationships/{rel_id}")
def delete_relationship(
    rel_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rel = db.query(AssetRelationship).filter(AssetRelationship.id == rel_id).first()
    if not rel:
        raise HTTPException(status_code=404, detail="Relationship not found")
    db.delete(rel)
    db.commit()
    return {"ok": True}


@router.get("/tasks")
def list_tasks(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(Task).all()
    return ApiResponse(
        data=[
            {
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "status": t.status,
                "priority": t.priority,
                "assigneeId": t.assignee_id,
                "assigneeName": t.assignee_name,
                "dueDate": t.due_date.isoformat() if t.due_date else None,
                "progress": t.progress,
                "category": t.category,
                "createdAt": t.created_at.isoformat(),
                "updatedAt": t.updated_at.isoformat(),
            }
            for t in items
        ],
        meta=PaginatedMeta(total=len(items)),
    )


@router.get("/notifications")
def list_notifications(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(Notification).filter(Notification.user_id == user.id).order_by(
        Notification.created_at.desc()
    ).all()
    return ApiResponse(
        data=[
            {
                "id": n.id,
                "userId": n.user_id,
                "type": n.type,
                "title": n.title,
                "message": n.message,
                "isRead": n.is_read,
                "priority": n.priority,
                "createdAt": n.created_at.isoformat(),
                "link": n.link,
            }
            for n in items
        ],
        meta=PaginatedMeta(total=len(items)),
    )


@router.patch("/notifications/{nid}/read")
def mark_read(nid: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    n = db.query(Notification).filter(Notification.id == nid, Notification.user_id == user.id).first()
    if n:
        n.is_read = True
        db.commit()
    return {"ok": True}


@router.post("/notifications/read-all")
def mark_all_read(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    db.query(Notification).filter(Notification.user_id == user.id).update({"is_read": True})
    db.commit()
    return {"ok": True}


@router.get("/users")
def list_users(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Admin only")
    items = db.query(User).all()
    return ApiResponse(data=[UserOut.from_orm_user(u) for u in items], meta=PaginatedMeta(total=len(items)))


@router.get("/audit-logs")
def audit_logs(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Admin only")
    items = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(100).all()
    return ApiResponse(
        data=[
            {
                "id": l.id,
                "userId": l.user_id,
                "userName": l.user_name,
                "userRole": l.user_role,
                "action": l.action,
                "entityType": l.entity_type,
                "entityId": l.entity_id,
                "entityName": l.entity_name,
                "details": l.details,
                "timestamp": l.timestamp.isoformat(),
                "status": l.status,
            }
            for l in items
        ],
        meta=PaginatedMeta(total=len(items)),
    )


@router.get("/search")
def global_search(q: str = "", db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not q:
        return {"data": {"assets": [], "documents": [], "relationships": []}}
    assets = db.query(Asset).filter(Asset.name.ilike(f"%{q}%")).limit(5).all()
    docs = db.query(Document).filter(Document.name.ilike(f"%{q}%")).limit(5).all()
    return {
        "data": {
            "assets": [{"id": a.id, "name": a.name} for a in assets],
            "documents": [{"id": d.id, "name": d.name} for d in docs],
            "relationships": [],
        }
    }
