from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from db.database import Base, engine, get_db
import models
from sqlalchemy.orm import Session
from sqlalchemy import text

from routers import auth
from routers import club
from routers.admin import router as admin_router
from routers.users import router as users_router
from routers.club_member_router import router as member_router
from routers.club_activities_router import router as activities_router



# Tạo ứng dụng FastAPI
app = FastAPI(title="Student Club Management API")


# Tạo bảng trong database
Base.metadata.create_all(bind=engine)


# Xử lý lỗi HTTP
@app.exception_handler(HTTPException)
async def http_exception_handle(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "status_code": exc.status_code,
            "message": exc.detail
        }
    )


# Health check
@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "status": "ahaha",
        "message": "API chạy ngon"
    }


# Đăng ký router auth
app.include_router(auth.router)

# Đăng ký router club
app.include_router(club.router)

# Đăng ký router admin
app.include_router(admin_router)

# Đăng ký router users
app.include_router(users_router)

app.include_router(member_router)

app.include_router(activities_router)