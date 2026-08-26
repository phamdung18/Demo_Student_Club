from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session

from db.database import get_db
from models.club_model import ClubModel
from models.club_member_model import ClubMemberModel
from dependencies.auth import get_current_user
import models
from models.club_activity_model import ClubActivityModel
from schemas.club_activity_schema import ActivityCreateRequest, ActivityUpdateRequest, ActivityResponse
from typing import Literal


router = APIRouter(prefix="/clubs", tags=["Activities"])


# POST /clubs/{id}/activities
@router.post("/{club_id}/activities")
def create_activity(
    club_id: int,
    request: ActivityCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Tìm CLB
    club = db.query(ClubModel).filter(
        ClubModel.id == club_id
    ).first()

    if not club:
        raise HTTPException(
            status_code=404,
            detail="Club not found"
        )

    # Kiểm tra user có phải member không
    member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == club_id,
        ClubMemberModel.user_id == current_user.id
    ).first()

    if not member:
        raise HTTPException(
            status_code=403,
            detail="You are not a member of this club"
        )

    # Tạo activity
    new_activity = ClubActivityModel(
        club_id=club_id,
        title=request.title,
        description=request.description,
        due_date=request.due_date,
        priority=request.priority
    )

    db.add(new_activity)
    db.commit()
    db.refresh(new_activity)

    return new_activity




# GET /clubs/{id}/activities
@router.get("/{club_id}/activities", response_model=list[ActivityResponse])
def get_activities(
    club_id: int,
    status: Literal["TODO", "IN_PROGRESS", "DONE"] | None = None,
    priority: Literal["LOW", "MEDIUM", "HIGH"] | None = None,
    assignee_id: int | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Tìm CLB
    club = db.query(ClubModel).filter(
        ClubModel.id == club_id
    ).first()

    if not club:
        raise HTTPException(
            status_code=404,
            detail="Club not found"
        )

    # Kiểm tra user có phải member không
    member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == club_id,
        ClubMemberModel.user_id == current_user.id
    ).first()

    if not member:
        raise HTTPException(
            status_code=403,
            detail="You are not a member of this club"
        )

    # Lấy activity của CLB
    query = db.query(ClubActivityModel).filter(
        ClubActivityModel.club_id == club_id
    )

    # Filter theo status
    if status is not None:
        query = query.filter(
            ClubActivityModel.status == status
        )

    # Filter theo priority
    if priority is not None:
        query = query.filter(
            ClubActivityModel.priority == priority
        )

    # Filter theo assignee
    if assignee_id is not None:
        query = query.filter(
            ClubActivityModel.assignee_id == assignee_id
        )

    # Search theo title
    if search is not None:
        query = query.filter(
            ClubActivityModel.title.ilike(f"%{search}%")
        )

    activities = query.all()
    return activities





# GET /activities/{id}
@router.get("/activities/{activity_id}", response_model=ActivityResponse)
def get_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Tìm activity
    activity = db.query(ClubActivityModel).filter(
        ClubActivityModel.id == activity_id
    ).first()

    if not activity:
        raise HTTPException(
            status_code=404,
            detail="Activity not found"
        )

    # Kiểm tra user có phải member của club không
    member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == activity.club_id,
        ClubMemberModel.user_id == current_user.id
    ).first()

    if not member:
        raise HTTPException(
            status_code=403,
            detail="You are not a member of this club"
        )

    return activity




# PATCH /activities/{id}
@router.patch("/activities/{activity_id}", response_model=ActivityResponse)
def update_activity(
    activity_id: int,
    request: ActivityUpdateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Tìm activity
    activity = db.query(ClubActivityModel).filter(
        ClubActivityModel.id == activity_id
    ).first()

    if not activity:
        raise HTTPException(
            status_code=404,
            detail="Activity not found"
        )

    # Kiểm tra user có phải member của club không
    member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == activity.club_id,
        ClubMemberModel.user_id == current_user.id
    ).first()

    if not member:
        raise HTTPException(
            status_code=403,
            detail="You are not a member of this club"
        )

    # Cập nhật title
    if request.title is not None:
        activity.title = request.title

    # Cập nhật description
    if request.description is not None:
        activity.description = request.description

    #assignee
    if request.assignee_id is not None:
        # Kiểm tra user được giao có tồn tại không
        user = db.query(models.UserModel).filter(
            models.UserModel.id == request.assignee_id
        ).first()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

    # Kiểm tra user được giao có thuộc CLB không
    assignee_member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == activity.club_id,
        ClubMemberModel.user_id == request.assignee_id
    ).first()

    if not assignee_member:
        raise HTTPException(
            status_code=400,
            detail="Assignee is not a member of this club"
        )

    activity.assignee_id = request.assignee_id

    # Cập nhật status
    if request.status is not None:
        activity.status = request.status

    # Cập nhật priority
    if request.priority is not None:
        activity.priority = request.priority

    # Cập nhật due_date
    if request.due_date is not None:
        activity.due_date = request.due_date

    db.commit()
    db.refresh(activity)

    return activity






# DELETE /activities/{id}
@router.delete("/activities/{activity_id}")
def delete_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Tìm activity
    activity = db.query(ClubActivityModel).filter(
        ClubActivityModel.id == activity_id
    ).first()

    if not activity:
        raise HTTPException(
            status_code=404,
            detail="Activity not found"
        )

    # Kiểm tra user có phải member của club không
    member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == activity.club_id,
        ClubMemberModel.user_id == current_user.id
    ).first()

    if not member:
        raise HTTPException(
            status_code=403,
            detail="You are not a member of this club"
        )

    # Chỉ OWNER mới được xóa activity
    if member.role != "OWNER":
        raise HTTPException(
            status_code=403,
            detail="Only owner can delete activity"
        )

    # Xóa activity
    db.delete(activity)
    db.commit()

    return {
        "message": "Activity deleted successfully"
    }