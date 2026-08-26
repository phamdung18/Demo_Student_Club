from fastapi import APIRouter, Depends
from dependencies.auth import require_admin
router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

@router.get("/test")
def admin_test(
    current_user=Depends(require_admin)                 #kiểm tra user có phải ADMIN không
):
    return {"message": "Welcome Admin"}