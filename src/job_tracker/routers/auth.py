from fastapi import APIRouter, Depends, HTTPException
from pwdlib import PasswordHash
from pydantic import BaseModel, ConfigDict, EmailStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from job_tracker.database import get_db
from job_tracker.models import User

router = APIRouter(prefix="/auth", tags=["auth"])
password_hasher = PasswordHash.recommended()


class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


@router.post("/signup", response_model=UserResponse, status_code=201)
def signup(user_in: UserCreate, db: Session = Depends(get_db)):
    # 1. 같은 이메일로 가입된 사용자가 있는지 찾기
    existing_user = db.scalar(select(User).where(User.email == user_in.email))
    # 2. 있으면 409 ("Email already registered")
    if existing_user is not None:
        raise HTTPException(status_code=409, detail="Email already registered")
    # 3. 비밀번호를 해싱하기
    hashed_password = password_hasher.hash(user_in.password)
    # 4. User 객체 만들기 (email, password_hash)
    user = User(email=user_in.email, password_hash=hashed_password)
    # 5. 추가하고, 확정하고, 다시 읽어오고, 돌려주기
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
