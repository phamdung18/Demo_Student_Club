from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from dependencies.auth import get_current_user
from db.database import get_db
import models
from schemas.user_schema import UserRespone
from services.user_service import get_user_by_admin
# Tạo router cho user
router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# API lấy thông tin người dùng hiện tại
@router.get("/me", response_model=UserRespone)
def get_my_profile(
    current_user: models.UserModel = Depends(get_current_user)             # Lấy user hiện tại từ JWT
):
    return current_user


@router.get("", response_model=list[UserRespone])
def get_users(
    name: str | None = Query(None),
    email: str | None = Query(None),
    status: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: models.UserModel = Depends(get_current_user)
):
    return get_user_by_admin(db=db ,current_user=current_user ,email=email,status=status)
