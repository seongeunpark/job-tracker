def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_job(client):
    response = client.get("/jobs/1")
    assert response.status_code == 200
    assert response.json()["company"] == "A사"


def test_get_job_not_found(client):
    response = client.get("/jobs/999")
    assert response.status_code == 404


def test_create_job(client, auth_headers):
    response = client.post(
        "/jobs",
        json={"company": "D사", "position": "백엔드 신입", "deadline": "2026-12-31"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["company"] == "D사"


def test_create_job_missing_field(client, auth_headers):
    response = client.post(
        "/jobs", json={"position": "백엔드 신입"}, headers=auth_headers
    )
    assert response.status_code == 422


def test_update_job_null_rejected(client, auth_headers):
    response = client.patch("/jobs/3", json={"company": None}, headers=auth_headers)
    assert response.status_code == 400


def test_create_job_without_token(
    client,
):
    # 1. 토큰 없이 POST /jobs (내용은 정상적인 공고로)
    # 2. 상태 코드가 401인지 확인
    response = client.post(
        "/jobs",
        json={"company": "D사", "position": "백엔드 신입", "deadline": "2026-12-31"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"
