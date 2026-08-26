from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import jwt
from db.database import get_db
import models
from core.config import SECRET_KEY, ALGORITHM

security = HTTPBearer()

# Dependency lấy user hiện tại từ JWT
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),            # Lấy thông tin token từ header Authorization
    db: Session = Depends(get_db)
):
    # Lấy token thật sự ra khỏi credentials
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )               # Giải mã và kiểm tra JWT

        user_id = payload.get("sub")                       # Lấy user_id từ trường "sub" trong JWT

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )                                 # Nếu token không có user_id

    # Nếu token sai, hết hạn hoặc không hợp lệ
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

    # Tìm user trong database theo id
    user = db.query(models.UserModel).filter(
        models.UserModel.id == int(user_id)).first()

    # Không tìm thấy user
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Kiểm tra tài khoản có đang hoạt động không
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is not active"
        )
    return user


# Dependency chỉ cho phép ADMIN
def require_admin(
    current_user=Depends(get_current_user)             #Lấy user hiện tại từ dependency phía trên
):
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,                 # Nếu không phải ADMIN thì trả lỗi 403
            detail="Admin permission required"
        )
    return current_user