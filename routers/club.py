from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies.auth import get_current_user
from models.club_model import ClubModel
from models.club_member_model import ClubMemberModel
from schemas.club_schema import ClubCreateRequest, ClubResponse, ClubUpdateRequest
import models




router = APIRouter(prefix="/clubs", tags=["Clubs"])

#kiểm tra dữ liệu request -> kiểm tra đăng nhập
@router.post(
    "",
    response_model=ClubResponse,
    status_code=status.HTTP_201_CREATED
)
def create_club(
    request: ClubCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Tạo câu lạc bộ
    new_club = ClubModel(
        name=request.name,
        description=request.description,
        owner_id=current_user.id
    )

    db.add(new_club)
    db.commit()
    db.refresh(new_club)

    # Người tạo câu lạc bộ tự động trở thành OWNER
    new_member = ClubMemberModel(
        club_id=new_club.id,
        user_id=current_user.id,
        role="OWNER"
    )

    db.add(new_member)
    db.commit()

    return new_club






#get/club
@router.get("", response_model=list[ClubResponse])
def get_clubs(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)        #người dùng đăng nhập
):
    clubs = (
        db.query(ClubModel)
        .join(
            ClubMemberModel,
            ClubModel.id == ClubMemberModel.club_id
        )
        .filter(
            ClubMemberModel.user_id == current_user        #chỉ lấy clb của user hiện tại
        )
        .all()
    )

    return clubs






#GET /clubs/{id}
@router.get("/{club_id}", response_model=ClubResponse)
def get_club(
    club_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Tìm CLB
    club = db.query(ClubModel).filter(
        ClubModel.id == club_id
    ).first()

    # Không tìm thấy CLB
    if not club:
        raise HTTPException(
            status_code=404,            #nếu clb ko tồn 
            detail="Club not found"
        )

    # Kiểm tra user có phải member của CLB không
    member = db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == club_id,
        ClubMemberModel.user_id == current_user.id
    ).first()

    # Không phải member
    if not member:
        raise HTTPException(
            status_code=403,                     #Nếu CLB tồn tại nhưng user không tham gia
            detail="You are not a member of this club"
        )

    return club





#PATCH /clubs/{id}
@router.patch("/{club_id}", response_model=ClubResponse)
def update_club(
    club_id: int,
    request: ClubUpdateRequest,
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

    # Kiểm tra người sửa có phải OWNER không
    if club.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Only owner can update this club"
        )

    # Cập nhật tên nếu có gửi
    if request.name is not None:
        club.name = request.name

    # Cập nhật mô tả nếu có gửi
    if request.description is not None:
        club.description = request.description

    db.commit()
    db.refresh(club)

    return club


#DELETE /clubs/{id}
@router.delete("/{club_id}")
def delete_club(
    club_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Tìm CLB
    club = db.query(ClubModel).filter(
        ClubModel.id == club_id
    ).first()

    # Không tìm thấy CLB
    if not club:
        raise HTTPException(
            status_code=404,
            detail="Club not found"
        )

    # Chỉ OWNER mới được xóa
    if club.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Only owner can delete this club"
        )

    # Xóa các member của CLB trước
    db.query(ClubMemberModel).filter(
        ClubMemberModel.club_id == club_id
    ).delete()

    # Xóa CLB
    db.delete(club)
    db.commit()

    return {
        "message": "Club deleted successfully"
    }
    
    
    

    



#-----------------------------------------------------------------------------------------------------------------------------------

