from fastapi import FastAPI

from job_tracker.database import Base, engine
from job_tracker.routers import auth, jobs, applications

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Job Tracker")
app.include_router(jobs.router)
app.include_router(auth.router)
app.include_router(applications.router)


@app.get("/health")
def health():
    return {"status": "ok"}
