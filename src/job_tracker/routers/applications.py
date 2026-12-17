from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from job_tracker.database import get_db
from job_tracker.models import Application, Job, User
from job_tracker.security import get_current_user

router = APIRouter(prefix="/applications", tags=["applications"])


class ApplicationCreate(BaseModel):
    job_id: int


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    status: str
    applied_date: date | None


@router.post("", response_model=ApplicationResponse, status_code=201)
def create_application(
    app_in: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. 공고가 있는지 확인
    job = db.get(Job, app_in.job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    # 2~3. 이미 등록했는지 확인
    existing = db.scalar(
        select(Application).where(
            Application.user_id == current_user.id,
            Application.job_id == app_in.job_id,
        )
    )
    if existing is not None:
        raise HTTPException(status_code=409, detail="Already added")

    # 4. 지원 기록 만들기
    application = Application(user_id=current_user.id, job_id=app_in.job_id)

    # 5. 저장하고 돌려주기
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("", response_model=list[ApplicationResponse])
def list_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = (
        select(Application)
        .where(Application.user_id == current_user.id)
        .order_by(Application.id)
    )
    return db.scalars(stmt).all()
