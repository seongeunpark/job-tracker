from job_tracker.routers import jobs


def test_analyze_job(client, auth_headers, monkeypatch):
    # AI 대신 정해진 결과를 돌려주는 가짜 함수
    def fake_analyze(text):
        return {
            "company": "테크스타트",
            "position": "백엔드 신입",
            "deadline": "2027-01-20",
            "skills": ["Python", "FastAPI"],
        }

    monkeypatch.setattr(jobs, "analyze_job_text", fake_analyze)

    response = client.post(
        "/jobs/analyze",
        json={"text": "테크스타트 백엔드 신입 채용 공고입니다"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["company"] == "테크스타트"
    assert response.json()["deadline"] == "2027-01-20"


def test_analyze_job_invalid_ai_response(client, auth_headers, monkeypatch):
    # AI가 이상한 답을 줄 때
    def fake_analyze(text):
        return {
            "company": "테크스타트",
            "position": "백엔드 신입",
            "deadline": "1월 말",  # 날짜가 아닌 값
            "skills": [],
        }

    monkeypatch.setattr(jobs, "analyze_job_text", fake_analyze)

    response = client.post(
        "/jobs/analyze",
        json={"text": "테크스타트 백엔드 신입 채용 공고입니다"},
        headers=auth_headers,
    )
    assert response.status_code == 502


def test_analyze_job_without_deadline(client, auth_headers, monkeypatch):
    # 마감일이 없는 공고 (채용 시 마감 등)
    def fake_analyze(text):
        return {
            "company": "테크스타트",
            "position": "백엔드 신입",
            "deadline": None,
            "skills": [],
        }

    monkeypatch.setattr(jobs, "analyze_job_text", fake_analyze)

    response = client.post(
        "/jobs/analyze",
        json={"text": "테크스타트 백엔드 신입 채용, 채용 시 마감"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["deadline"] is None


def test_analyze_job_without_token(client):
    response = client.post(
        "/jobs/analyze", json={"text": "테크스타트 백엔드 신입 채용 공고입니다"}
    )
    assert response.status_code == 401


def test_analyze_job_text_too_short(client, auth_headers):
    response = client.post(
        "/jobs/analyze", json={"text": "짧은 글"}, headers=auth_headers
    )
    assert response.status_code == 422
