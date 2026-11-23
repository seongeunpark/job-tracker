from fastapi import FastAPI,HTTPException

app =FastAPI(title="Job Tracker")


jobs = {
    1: {"id": 1, "company": "A사", "position": "Python 백엔드", "deadline": "2026-12-10"},
    2: {"id": 2, "company": "B사", "position": "서버 개발자", "deadline": "2026-12-15"},
    3: {"id": 3, "company": "C사", "position": "AI 백엔드", "deadline": "2026-12-20"},
}

@app.get("/health")
def health():
    return{"status":"ok"}

@app.get("/jobs")
def list_jobs():
    return list(jobs.values())

@app.get("/jobs/{job_id}")
def get_job(job_id: int):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]