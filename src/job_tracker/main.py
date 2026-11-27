from fastapi import FastAPI

from job_tracker.routers import jobs

app = FastAPI(title="Job Tracker")
app.include_router(jobs.router)


@app.get("/health")
def health():
    return {"status": "ok"}
