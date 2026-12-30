import json
from datetime import date

from anthropic import APIError
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from job_tracker.ai_client import analyze_job_text
from job_tracker.database import get_db
from job_tracker.models import Job, User
from job_tracker.security import get_current_user

router = APIRouter(prefix="/jobs", tags=["jobs"])


class JobCreate(BaseModel):
    company: str = Field(max_length=100)
    position: str = Field(max_length=100)
    deadline: date


class JobUpdate(BaseModel):
    company: str | None = None
    position: str | None = None
    deadline: date | None = None


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    position: str
    deadline: date


class JobAnalyzeRequest(BaseModel):
    text: str = Field(min_length=10, max_length=20000)


class JobAnalysis(BaseModel):
    company: str | None = None
    position: str | None = None
    deadline: date | None = None
    skills: list[str] = []


@router.post("/analyze", response_model=JobAnalysis)
def analyze_job(
    job_in: JobAnalyzeRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        data = analyze_job_text(job_in.text)
        return JobAnalysis.model_validate(data)
    except (APIError, json.JSONDecodeError, ValidationError) as e:
        raise HTTPException(
            status_code=502, detail="Could not analyze job posting"
        ) from e


@router.get("", response_model=list[JobResponse])
def list_jobs(
    company: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    stmt = select(Job).order_by(Job.deadline, Job.id)
    if company is not None:
        stmt = stmt.where(Job.company.ilike(f"%{company}%"))
    # 여기에 skip, limit 이어 붙이기
    stmt = stmt.offset(skip)
    stmt = stmt.limit(limit)
    return db.scalars(stmt).all()


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
    # 1. job_id로 공고 하나 꺼내기
    # 2. 없으면 404
    # 3. 있으면 돌려주기


@router.post("", response_model=JobResponse, status_code=201)
def create_job(
    job_in: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = job_in.model_dump()
    job = Job(**data)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job
    # 1. job_in(Pydantic)으로 Job(DB 모델) 객체 만들기
    # 2. DB에 추가하고 확정하기
    # 3. DB가 붙여준 id를 다시 읽어오기
    # 4. 돌려주기


@router.patch("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    job_in: JobUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    data = job_in.model_dump(exclude_unset=True)
    if None in data.values():
        raise HTTPException(status_code=400, detail="Fields cannot be set to null")
    for key, value in data.items():
        setattr(job, key, value)
    db.commit()
    db.refresh(job)
    return job
    # 1. job_id로 공고 꺼내기, 없으면 404
    # 2. 사용자가 보낸 필드만 딕셔너리로 꺼내기
    # 3. 그 안에 None이 있으면 400
    # 4. 보낸 필드들을 공고에 하나씩 반영하기 (반복문)
    # 5. 확정하고, 다시 읽어오고, 돌려주기


@router.delete("/{job_id}", status_code=204)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    db.delete(job)
    db.commit()
    # 1. job_id로 공고 꺼내기, 없으면 404
    # 2. 삭제하고 확정하기
