from fastapi import  Depends, Query
from sqlalchemy.orm import Session

import models
from schemas.user_schema import UserRespone
from sqlalchemy.orm import Session

def get_user_by_admin(
    db: Session ,
    current_user,
    name: str | None = Query(None),
    email: str | None = Query(None),
    status: str | None = Query(None),
    ): 
    
    # Chỉ Admin được xem danh sách user
        if current_user.role != "ADMIN":
            from fastapi import HTTPException
    
            raise HTTPException(
                status_code=403,
                detail="Admin only"
            )
    
        query = db.query(models.UserModel)
    
        # Search theo tên
        if name:
            query = query.filter(
                models.UserModel.full_name.ilike(f"%{name}%")
            )
    
        # Search theo email
        if email:
            query = query.filter(
                models.UserModel.email.ilike(f"%{email}%")
            )
    
        # Lọc theo trạng thái
        if status:
            query = query.filter(
                models.UserModel.status == status
            )
    
        return query.all()