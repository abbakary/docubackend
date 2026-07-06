from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.security import ROLE_PERMISSIONS, ROLE_ROUTES, create_access_token, verify_password
from app.database import get_db
from app.models.user import User
from app.schemas import LoginRequest, TokenResponse, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower()).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    user.last_login = datetime.utcnow()
    db.commit()
    token = create_access_token(user.id, {"role": user.role})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": UserOut.from_orm_user(user).model_dump(by_alias=True),
    }


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    from app.core.security import ROLE_PERMISSIONS, ROLE_ROUTES
    return {
        "user": UserOut.from_orm_user(user).model_dump(by_alias=True),
        "permissions": ROLE_PERMISSIONS.get(user.role, []),
        "allowedRoutes": ROLE_ROUTES.get(user.role, []),
    }


@router.post("/logout")
def logout():
    return {"ok": True}
