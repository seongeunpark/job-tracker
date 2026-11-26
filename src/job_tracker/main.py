from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Job Tracker")

jobs = {
    1: {"id": 1, "company": "A사", "position": "Python 백엔드", "deadline": "2026-12-10"},
    2: {"id": 2, "company": "B사", "position": "서버 개발자", "deadline": "2026-12-15"},
    3: {"id": 3, "company": "C사", "position": "AI 백엔드", "deadline": "2026-12-20"},
}
next_id = 4


class JobCreate(BaseModel):
    company: str
    position: str
    deadline: str

class JobUpdate(BaseModel):
    company: str | None = None
    position: str | None = None
    deadline: str | None = None

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def list_jobs():
    return list(jobs.values())


@app.get("/jobs/{job_id}")
def get_job(job_id: int):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]


@app.post("/jobs", status_code=201)
def create_job(job: JobCreate):
    global next_id
    new_job = {"id": next_id, **job.model_dump()}
    jobs[next_id] = new_job
    next_id += 1
    return new_job


@app.patch("/jobs/{job_id}")
def update_job(job_id: int, job: JobUpdate):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detial="Job not found")
    update_data = job.model_dump(exclude_unset=True)
    if None in update_data.values():
        raise HTTPException(status_code=400, detail="Fields cannot be set to null") 
    jobs[job_id].update(update_data)
    return jobs[job_id]


@app.delete("/jobs/{job_id}", status_code=204)
def delete_job(job_id: int):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    del jobs[job_id]