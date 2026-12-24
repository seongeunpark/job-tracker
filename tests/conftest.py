from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from job_tracker.database import Base, get_db
from job_tracker.main import app
from job_tracker.models import Job

TEST_DATABASE_URL = (
    "postgresql+psycopg://jobtracker:jobtracker@localhost:5432/jobtracker_test"
)

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    # 1. 테이블을 지우고 새로 만들기 (매 테스트가 깨끗한 상태에서 시작)
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    # 2. 테스트용 공고 3개 넣기
    db = TestingSessionLocal()
    db.add_all(
        [
            Job(company="A사", position="Python 백엔드", deadline=date(2026, 12, 10)),
            Job(company="B사", position="서버 개발자", deadline=date(2026, 12, 15)),
            Job(company="C사", position="AI 백엔드", deadline=date(2026, 12, 20)),
        ]
    )
    db.commit()
    db.close()

    # 3. get_db를 테스트용으로 바꿔 끼우기
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)

    # 4. 테스트가 끝나면 원래대로 되돌리기
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client):
    client.post("/auth/signup", json={"email": "test@test.com", "password": "testpass"})
    response = client.post(
        "/auth/login", json={"email": "test@test.com", "password": "testpass"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def other_auth_headers(client):
    client.post(
        "/auth/signup", json={"email": "other@test.com", "password": "otherpass"}
    )
    response = client.post(
        "/auth/login", json={"email": "other@test.com", "password": "otherpass"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
