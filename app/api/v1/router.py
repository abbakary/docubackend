from fastapi import APIRouter

from app.api.v1 import ai, assets, auth, compliance, dashboard, documents, misc

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(assets.router)
api_router.include_router(documents.router)
api_router.include_router(ai.router)
api_router.include_router(compliance.router)
api_router.include_router(dashboard.router)
api_router.include_router(misc.router)
