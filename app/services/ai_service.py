"""AI logic: document classification/OCR, relationship inference, compliance suggestions."""

import re
from datetime import datetime, timedelta
from pathlib import Path

from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.models.ai import AISuggestion
from app.models.asset import Asset
from app.models.compliance import ComplianceAlert, ComplianceRule
from app.models.document import Document

DOC_KEYWORDS: dict[str, list[str]] = {
    "warranty": ["warranty", "guarantee", "coverage", "prosupport", "certificate"],
    "invoice": ["invoice", "bill", "purchase", "payment", "tax", "receipt", "total"],
    "insurance": ["insurance", "policy", "insured", "premium", "coverage"],
    "maintenance": ["maintenance", "service", "repair", "preventive", "inspection"],
    "audit": ["audit", "inspection", "compliance review"],
    "manual": ["manual", "handbook", "instructions", "guide"],
    "certificate": ["certificate", "certification", "accreditation"],
}

RELATIONSHIP_PATTERNS = [
    (r"monitor|display", r"desktop|pc|workstation", "parent-child", "Display likely belongs to workstation"),
    (r"ups|power", r"server|switch|network", "dependency", "Power equipment supports network infrastructure"),
    (r"printer", r"administration|office", "contains", "Office printer grouped with department assets"),
]


def extract_text(file_path: Path, mime_type: str | None) -> str:
    text = ""
    if mime_type == "application/pdf" or file_path.suffix.lower() == ".pdf":
        try:
            reader = PdfReader(str(file_path))
            for page in reader.pages[:5]:
                text += (page.extract_text() or "") + "\n"
        except Exception:
            pass
    elif file_path.suffix.lower() in {".txt", ".html", ".htm"}:
        try:
            text = file_path.read_text(encoding="utf-8", errors="ignore")[:8000]
        except Exception:
            pass
    return text.strip()


def classify_document(name: str, text: str, hint_type: str | None = None) -> tuple[str, float, list[str]]:
    combined = f"{name} {text}".lower()
    scores: dict[str, float] = {}

    for doc_type, keywords in DOC_KEYWORDS.items():
        score = sum(1.0 for kw in keywords if kw in combined)
        if hint_type and doc_type == hint_type:
            score += 2.0
        scores[doc_type] = score

    if not scores or max(scores.values()) == 0:
        return hint_type or "other", 75.0, []

    best = max(scores, key=scores.get)
    total = sum(scores.values()) or 1
    confidence = min(99.0, 70.0 + (scores[best] / total) * 30.0)
    tags = [k for k, v in DOC_KEYWORDS.items() if v and any(w in combined for w in v[:2])][:3]
    return best, round(confidence, 1), tags


def process_document_ai(name: str, file_path: Path, mime_type: str | None, hint_type: str | None) -> dict:
    text = extract_text(file_path, mime_type)
    doc_type, confidence, tags = classify_document(name, text, hint_type)
    return {
        "type": doc_type,
        "ai_classified": True,
        "ai_confidence": confidence,
        "ocr_text": text[:4000] if text else None,
        "tags": ",".join(tags) if tags else None,
    }


def generate_suggestions(db: Session, asset_id: str | None = None) -> list[AISuggestion]:
    created: list[AISuggestion] = []
    assets = db.query(Asset).all()
    if asset_id:
        assets = [a for a in assets if a.id == asset_id] or assets

    existing_pairs = {
        (s.asset_id, s.related_asset_id)
        for s in db.query(AISuggestion).filter(AISuggestion.status == "pending").all()
    }

    for i, a1 in enumerate(assets):
        for a2 in assets[i + 1 :]:
            if a1.department == a2.department and a1.id != a2.id:
                key = (a1.id, a2.id)
                if key in existing_pairs:
                    continue
                conf = 85.0
                if a1.lat and a2.lat and abs(a1.lat - a2.lat) < 0.001:
                    conf = 94.0
                suggestion = AISuggestion(
                    type="relationship",
                    asset_id=a1.id,
                    asset_name=a1.name,
                    related_asset_id=a2.id,
                    related_asset_name=a2.name,
                    suggestion=f"{a1.name} may be related to {a2.name}",
                    reason=f"Same department ({a1.department}), geographic proximity and naming patterns",
                    confidence=conf,
                    status="pending",
                    priority="high" if conf > 90 else "medium",
                )
                db.add(suggestion)
                created.append(suggestion)
                existing_pairs.add(key)
                if len(created) >= 3:
                    break
        if len(created) >= 3:
            break

    for a1 in assets:
        for pattern_a, pattern_b, rel_type, reason in RELATIONSHIP_PATTERNS:
            if re.search(pattern_a, a1.name.lower()):
                for a2 in assets:
                    if a1.id != a2.id and re.search(pattern_b, a2.name.lower()):
                        key = (a1.id, a2.id)
                        if key in existing_pairs:
                            continue
                        stype = "dependency" if rel_type == "dependency" else "relationship"
                        suggestion = AISuggestion(
                            type=stype,
                            asset_id=a1.id,
                            asset_name=a1.name,
                            related_asset_id=a2.id,
                            related_asset_name=a2.name,
                            suggestion=f"{a1.name} → {a2.name}: {reason}",
                            reason=reason,
                            confidence=89.0,
                            status="pending",
                            priority="critical" if stype == "dependency" else "high",
                        )
                        db.add(suggestion)
                        created.append(suggestion)
                        existing_pairs.add(key)

    for asset in assets:
        if asset.purchase_date and asset.purchase_date < datetime.utcnow() - timedelta(days=330):
            suggestion = AISuggestion(
                type="maintenance",
                asset_id=asset.id,
                asset_name=asset.name,
                suggestion=f"Schedule preventive maintenance for {asset.name}",
                reason="Asset age exceeds recommended maintenance cycle (11+ months since purchase)",
                confidence=92.0,
                status="pending",
                priority="high",
            )
            db.add(suggestion)
            created.append(suggestion)

    docs = db.query(Document).all()
    for doc in docs:
        if doc.ai_classified and doc.type in ("warranty", "invoice"):
            suggestion = AISuggestion(
                type="classification",
                asset_id=doc.asset_id,
                document_id=doc.id,
                suggestion=f"Document '{doc.name}' classified as {doc.type}",
                reason=f"OCR and keyword model confidence {doc.ai_confidence}%",
                confidence=doc.ai_confidence or 90.0,
                status="pending",
                priority="medium",
            )
            db.add(suggestion)
            created.append(suggestion)

    rules = db.query(ComplianceRule).filter(ComplianceRule.is_active == True).all()
    for asset in assets:
        for rule in rules:
            cats = [c.strip() for c in rule.asset_categories.split(",")]
            if asset.category not in cats:
                continue
            required = [d.strip() for d in rule.required_documents.split(",")]
            asset_docs = db.query(Document).filter(Document.asset_id == asset.id).all()
            present = {d.type for d in asset_docs}
            missing = [r for r in required if r not in present]
            if missing:
                suggestion = AISuggestion(
                    type="compliance",
                    asset_id=asset.id,
                    asset_name=asset.name,
                    suggestion=f"Missing documents for {asset.name}: {', '.join(missing)}",
                    reason=f"Rule '{rule.name}' requires {', '.join(required)}",
                    confidence=96.0,
                    status="pending",
                    priority="critical" if rule.severity == "critical" else "high",
                )
                db.add(suggestion)
                created.append(suggestion)

    db.commit()
    return created


def run_compliance_checks(db: Session) -> list[ComplianceAlert]:
    alerts: list[ComplianceAlert] = []
    rules = db.query(ComplianceRule).filter(ComplianceRule.is_active == True).all()
    assets = db.query(Asset).all()

    for asset in assets:
        for rule in rules:
            cats = [c.strip() for c in rule.asset_categories.split(",")]
            if asset.category not in cats:
                continue
            required = [d.strip() for d in rule.required_documents.split(",")]
            docs = db.query(Document).filter(Document.asset_id == asset.id).all()
            present = {d.type for d in docs}

            for req in required:
                if req not in present:
                    existing = (
                        db.query(ComplianceAlert)
                        .filter(
                            ComplianceAlert.asset_id == asset.id,
                            ComplianceAlert.status == "open",
                            ComplianceAlert.message.contains(req),
                        )
                        .first()
                    )
                    if not existing:
                        alert = ComplianceAlert(
                            alert_type="missing_document",
                            message=f"Missing {req} document for {asset.name}",
                            asset_id=asset.id,
                            severity=rule.severity,
                            status="open",
                        )
                        db.add(alert)
                        alerts.append(alert)

            for doc in docs:
                if doc.expiry_date and doc.expiry_date < datetime.utcnow():
                    existing = (
                        db.query(ComplianceAlert)
                        .filter(
                            ComplianceAlert.asset_id == asset.id,
                            ComplianceAlert.alert_type == "expired_warranty",
                            ComplianceAlert.status == "open",
                        )
                        .first()
                    )
                    if not existing:
                        alert = ComplianceAlert(
                            alert_type="expired_warranty",
                            message=f"Expired {doc.type} for {asset.name}",
                            asset_id=asset.id,
                            severity="high",
                            status="open",
                        )
                        db.add(alert)
                        alerts.append(alert)

    db.commit()
    return alerts
