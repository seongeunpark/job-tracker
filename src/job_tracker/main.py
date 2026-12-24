from fastapi import FastAPI

from job_tracker.database import Base, engine
from job_tracker.routers import applications, auth, jobs


from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Job Tracker")
app.include_router(jobs.router)
app.include_router(auth.router)
app.include_router(applications.router)

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}
