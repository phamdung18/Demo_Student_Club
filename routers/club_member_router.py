from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies.auth import get_current_user
from models.club_model import ClubModel
from models.club_member_model import ClubMemberModel
from schemas.club_schema import AddMemberRequest
import models



router = APIRouter(prefix="/clubs", tags=["Members"])


#POST /clubs/{id}/members
@router.post("/{club_id}/members")
def add_member(
    club_id: int,
    request: AddMemberRequest,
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

    #1 Chỉ OWNER mới được thêm member
    if club.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Only owner can add members"
        )

    # Kiểm tra user cần thêm có tồn tại không
    user = db.query(models.UserModel).filter(
        models.UserModel.id == request.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Kiểm tra user đã là member chưa
    member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == club_id,
        ClubMemberModel.user_id == request.user_id
    ).first()

    if member:
        raise HTTPException(
            status_code=400,
            detail="User is already a member"
        )

    # Thêm member
    new_member = ClubMemberModel(
        club_id=club_id,
        user_id=request.user_id,
        role="MEMBER"
    )

    db.add(new_member)
    db.commit()

    return {
        "message": "Member added successfully"
    }
    
    
    


# DELETE /clubs/{id}/members/{user_id}
@router.delete("/{club_id}/members/{user_id}")
def remove_member(
    club_id: int,
    user_id: int,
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

    # Chỉ OWNER mới được xóa member
    if club.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Only owner can remove members"
        )

    # Tìm member cần xóa
    member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == club_id,
        ClubMemberModel.user_id == user_id
    ).first()

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    # Không cho OWNER tự xóa mình
    if user_id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Owner cannot remove himself"
        )

    # Xóa member
    db.delete(member)
    db.commit()

    return {
        "message": "Member removed successfully"
    }
    
    
    
    
# GET /clubs/{id}/members
@router.get("/{club_id}/members")
def get_members(
    club_id: int,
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

    # Kiểm tra user có phải member của CLB không
    current_member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == club_id,
        ClubMemberModel.user_id == current_user.id
    ).first()

    if not current_member:
        raise HTTPException(
            status_code=403,
            detail="You are not a member of this club"
        )

    # Lấy tất cả member
    members = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == club_id
    ).all()

    return members