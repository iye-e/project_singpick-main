from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from utils import aes_encrypt
import models

# DB 연결
from database import get_db
from models import User

# 이 파일은 '키오스크' 관련 기능만 모아두는 곳입니다.
router = APIRouter(prefix="/kiosk", tags=["External Kiosk (외부 키오스크)"])

# 현재 입장한 사용자/비회원 상태 저장
current_user_phone = None
current_guest_songs = 0


# 요청 데이터 양식 (곡 수 선택)
class SongSelect(BaseModel):
    phone: str | None = None  # 비회원이면 None(비어있음)
    song_count: int  # 1 ~ 3곡


# 1. 잔여 곡 수 / 회원 상태 확인 API
@router.get("/user/{phone}")
def check_user_credits(phone: str, db: Session = Depends(get_db)):
    crypto_phone = aes_encrypt(phone)

    user = db.query(models.User).filter(models.User.phone == crypto_phone).first()

    if user:
        return {
            "phone": phone,
            "is_member": True,
            "remaining_songs": user.remaining_songs
        }

    return {
        "phone": phone,
        "is_member": False,
        "remaining_songs": 0
    }


# 2. 곡 수 결제 및 입장 처리 API
@router.post("/entry")
def enter_booth(selection: SongSelect, db: Session = Depends(get_db)):
    global current_user_phone, current_guest_songs

    # 회원인 경우
    if selection.phone:
        crypto_phone = aes_encrypt(selection.phone)

        user = db.query(models.User).filter(
            models.User.phone == crypto_phone
        ).first()

        if user:
            user.remaining_songs = selection.song_count
            db.commit()

            current_user_phone = crypto_phone
            current_guest_songs = 0

            return {
                "status": "member",
                "message": "회원 입장 처리 완료",
                "remaining_songs": selection.song_count
            }

    # 비회원인 경우
    current_user_phone = None
    current_guest_songs = selection.song_count

    return {
        "status": "guest",
        "message": "비회원 입장 처리 완료",
        "remaining_songs": selection.song_count
    }


# 3. 현재 내부 화면에 표시할 사용자 정보 API
@router.get("/current_user")
def get_current_user(db: Session = Depends(get_db)):
    global current_user_phone, current_guest_songs

    # 비회원 상태
    if not current_user_phone:
        return {
            "status": "guest",
            "remaining_songs": current_guest_songs
        }

    user = db.query(models.User).filter(
        models.User.phone == current_user_phone
    ).first()

    if not user:
        return {
            "status": "none"
        }

    return {
        "status": "member",
        "user_id": user.user_id,
        "remaining_songs": user.remaining_songs
    }