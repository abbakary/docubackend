from datetime import datetime, timedelta
from typing import Any

import bcrypt

from jose import jwt

from app.config import settings

ALGORITHM = "HS256"

ROLE_PERMISSIONS: dict[str, list[str]] = {
    "admin": ["*"],
    "asset_manager": [
        "manage_assets", "manage_documents", "manage_relationships",
        "manage_dependencies", "view_ai_suggestions", "approve_ai_suggestions",
        "view_compliance", "manage_compliance", "view_analytics", "manage_tasks",
        "manage_ai_models",
    ],
    "operator": [
        "view_assets", "update_assets", "view_documents", "upload_documents",
        "view_relationships", "view_ai_suggestions", "view_compliance",
        "manage_tasks", "view_analytics",
    ],
    "viewer": [
        "view_assets", "view_documents", "view_relationships",
        "view_compliance", "view_analytics",
    ],
}

ROLE_ROUTES: dict[str, list[str]] = {
    "admin": ["*"],
    "asset_manager": [
        "/dashboard", "/assets", "/relationships", "/documents",
        "/ai-suggestions", "/ai-models", "/compliance", "/gis-map",
        "/dependencies", "/tasks", "/analytics",
    ],
    "operator": [
        "/dashboard", "/assets", "/documents", "/relationships",
        "/ai-suggestions", "/tasks", "/analytics",
    ],
    "viewer": ["/dashboard", "/assets", "/documents", "/analytics"],
}


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def create_access_token(subject: str, extra: dict[str, Any] | None = None) -> str:
    expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": subject, "exp": expire}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])


def has_permission(role: str, permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(role, [])
    return "*" in perms or permission in perms


def can_access_route(role: str, route: str) -> bool:
    routes = ROLE_ROUTES.get(role, [])
    if "*" in routes:
        return True
    return any(route.startswith(r) for r in routes)
