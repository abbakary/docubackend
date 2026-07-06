import shutil
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.core.deps import get_current_user
from app.database import get_db
from app.models.document import Document
from app.models.user import User
from app.schemas import ApiResponse, DocumentOut, PaginatedMeta
from app.services.ai_service import process_document_ai

router = APIRouter(prefix="/documents", tags=["documents"])

UPLOAD_ROOT = Path(settings.upload_dir)
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)


@router.get("")
def list_documents(
    type: str | None = None,
    asset_id: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(Document)
    if type:
        q = q.filter(Document.type == type)
    if asset_id:
        q = q.filter(Document.asset_id == asset_id)
    if search:
        q = q.filter(Document.name.ilike(f"%{search}%"))
    items = q.order_by(Document.uploaded_at.desc()).all()
    return ApiResponse(
        data=[DocumentOut.from_orm(d) for d in items],
        meta=PaginatedMeta(total=len(items)),
    )


@router.get("/stats")
def document_stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(Document).all()
    return {
        "data": {
            "total": len(items),
            "aiClassified": sum(1 for d in items if d.ai_classified),
            "active": sum(1 for d in items if d.status == "active"),
            "expired": sum(1 for d in items if d.status == "expired"),
        }
    }


@router.get("/{doc_id}")
def get_document(doc_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    d = db.query(Document).filter(Document.id == doc_id).first()
    if not d:
        raise HTTPException(404, "Document not found")
    return {"data": DocumentOut.from_orm(d)}


@router.post("")
async def upload_document(
    file: UploadFile = File(...),
    name: str = Form(...),
    type: str = Form("other"),
    asset_id: str = Form(...),
    expiry_date: str | None = Form(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    ext = Path(file.filename or "file").suffix
    stored_name = f"{uuid.uuid4()}{ext}"
    dest = UPLOAD_ROOT / stored_name
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    ai_result = process_document_ai(name, dest, file.content_type, type)
    expiry = datetime.fromisoformat(expiry_date) if expiry_date else None
    status = "expired" if expiry and expiry < datetime.utcnow() else "active"

    doc = Document(
        asset_id=asset_id,
        name=name,
        type=ai_result["type"],
        file_path=str(dest),
        file_size=dest.stat().st_size,
        mime_type=file.content_type,
        uploaded_by=user.id,
        expiry_date=expiry,
        status=status,
        ai_classified=ai_result["ai_classified"],
        ai_confidence=ai_result["ai_confidence"],
        ocr_text=ai_result.get("ocr_text"),
        tags=ai_result.get("tags"),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return {"data": DocumentOut.from_orm(doc, preview_url=f"/api/v1/documents/{doc.id}/preview")}


@router.get("/{doc_id}/preview")
def preview_document(doc_id: str, db: Session = Depends(get_db)):
    d = db.query(Document).filter(Document.id == doc_id).first()
    if not d:
        raise HTTPException(404, "Document not found")
    path = Path(d.file_path)
    if path.exists() and path.is_file():
        return FileResponse(path, media_type=d.mime_type or "application/octet-stream")
    public = Path(__file__).resolve().parent.parent.parent.parent.parent / "public" / d.file_path.lstrip("/")
    if public.exists():
        return FileResponse(public, media_type=d.mime_type or "text/html")
    return HTMLResponse("<p>Preview not available</p>", status_code=404)


@router.get("/{doc_id}/download")
def download_document(doc_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    d = db.query(Document).filter(Document.id == doc_id).first()
    if not d:
        raise HTTPException(404, "Document not found")
    path = Path(d.file_path)
    if not path.exists():
        raise HTTPException(404, "File not found")
    return FileResponse(path, filename=d.name, media_type=d.mime_type or "application/octet-stream")


@router.delete("/{doc_id}")
def delete_document(doc_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    d = db.query(Document).filter(Document.id == doc_id).first()
    if not d:
        raise HTTPException(404, "Document not found")
    path = Path(d.file_path)
    if path.exists():
        path.unlink(missing_ok=True)
    db.delete(d)
    db.commit()
    return {"ok": True}
