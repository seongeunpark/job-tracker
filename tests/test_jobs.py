from fastapi.testclient import TestClient

from job_tracker.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_job():
    response = client.get("/jobs/1")
    assert response.status_code == 200
    assert response.json()["company"] == "A사"


def test_get_job_not_found():
    response = client.get("/jobs/999")
    assert response.status_code == 404


def test_create_job():
    response = client.post(
        "/jobs",
        json={"company": "D사", "position": "백엔드 신입", "deadline": "2026-12-31"},
    )
    assert response.status_code == 201
    assert response.json()["company"] == "D사"


def test_create_job_missing_field():
    response = client.post("/jobs", json={"position": "백엔드 신입"})
    assert response.status_code == 422


def test_update_job_null_rejected():
    response = client.patch("/jobs/3", json={"company": None})
    assert response.status_code == 400
