from fastapi import APIRouter, Depends, HTTPException
from pwdlib import PasswordHash
from pydantic import BaseModel, ConfigDict, EmailStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from job_tracker.database import get_db
from job_tracker.models import User
from job_tracker.security import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])
password_hasher = PasswordHash.recommended()


class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


class UserLogin(BaseModel):
    email: EmailStr
    password: str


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


@router.post("/login")
def login(user_in: UserLogin, db: Session = Depends(get_db)):
    # 1. 이메일로 사용자 찾기
    user = db.scalar(select(User).where(User.email == user_in.email))
    # 2. 없으면 401 ("Invalid email or password")
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    # 3. 비밀번호가 맞는지 확인
    is_valid = password_hasher.verify(user_in.password, user.password_hash)
    # 4. 틀리면 401 ("Invalid email or password")
    if not is_valid:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    # 5. 맞으면 토큰 만들어서 돌려주기
    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}
