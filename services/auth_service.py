from sqlalchemy.orm import Session 
from fastapi import HTTPException , status 
import models 
from core.security import hash_password , verify_password , create_access_token
from core.exceptions import bad_request , anauthorize , forbidden
from schemas.user_schema import UserCreateRequest  , LoginRequest

# đăng ký tài khoản người dùng
def register_user(request : UserCreateRequest , db : Session ): 
    user_db = db.query(models.UserModel).filter(models.UserModel.email == request.email).first()
    if user_db:
        bad_request("Email already exists")     #ktra email trùng lặp
    hashed_password = hash_password(request.password)     #lấy mk đã băm
    new_user = models.UserModel(
        email = request.email, 
        password_hash = hashed_password, 
        full_name = request.full_name,
        role = "USER", 
        is_active=True 
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# đăng nhập tài khoản 
def login_user(request :LoginRequest , db: Session):  
    user = db.query(models.UserModel).filter(models.UserModel.email == request.email).first()         # tìm user theo email
    if not user : 
        raise HTTPException(
            status_code=  status.HTTP_401_UNAUTHORIZED, 
            detail= "Email or password is incorrect"
        )
    if not verify_password(request.password,user.password_hash):            # kiểm tra mật khẩu 
        anauthorize("Email or password is incorrect")
        
    if not user.is_active:                            # kiểm tra xem tài khoản còn hoạt động không 
        forbidden("Account is inactive")
        
    access_token = create_access_token({"sub":str(user.id)})                                  # Tạo JWT 
    return {
        "access_token" : access_token, 
        "token_type" : "bearer"
    }