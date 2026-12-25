def test_create_application(client, auth_headers):
    response = client.post(
        "/applications",
        json={"job_id": 1},
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["status"] == "interested"
    # 요청 보내기
    #   - 주소: "/applications" (직접 씀)
    #   - 본문: {"job_id": 1} (직접 씀, conftest에서 넣은 A사 공고가 1번)
    #   - 헤더: auth_headers (fixture → 첫 번째 사용자의 토큰)
    # response = client.post(주소, json=본문, headers=헤더)

    # 결과 확인 (응답에서 꺼냄)
    #   - response.status_code → 201이어야 함
    #   - response.json()["status"] → "interested"여야 함


def test_create_application_duplicate(client, auth_headers):
    # 같은 요청을 두 번 보내기 (위 테스트의 요청과 똑같이)
    #   - 첫 번째 요청: 결과는 안 써도 됨 (그냥 client.post(...)만)
    client.post(
        "/applications",
        json={"job_id": 1},
        headers=auth_headers,
    )
    #   - 두 번째 요청: response = client.post(...)
    response = client.post(
        "/applications",
        json={"job_id": 1},
        headers=auth_headers,
    )
    # 결과 확인 (두 번째 응답에서 꺼냄)
    #   - response.status_code → 409여야 함
    assert response.status_code == 409


def test_update_other_users_application(client, auth_headers, other_auth_headers):
    # 1. 첫 번째 사용자로 등록하고, 결과를 created에 담기
    created = client.post(
        "/applications",
        json={"job_id": 1},
        headers=auth_headers,  # 첫 번째 사용자의 토큰
    )
    application_id = created.json()["id"]  # 응답에서 id 꺼내기

    # 2. 두 번째 사용자로 그 기록 수정 시도
    response = client.patch(
        f"/applications/{application_id}",  # 위에서 꺼낸 id를 끼워 넣기
        json={"status": "rejected"},
        headers=other_auth_headers,  # 두 번째 사용자의 토큰
    )

    # 3. 403인지 확인
    assert response.status_code == 403


def test_delete_application(client, auth_headers):
    created = client.post("/applications", json={"job_id": 1}, headers=auth_headers)
    application_id = created.json()["id"]

    response = client.delete(f"/applications/{application_id}", headers=auth_headers)
    assert response.status_code == 204

    remaining = client.get("/applications", headers=auth_headers)
    assert remaining.json() == []


def test_delete_other_users_application(client, auth_headers, other_auth_headers):
    created = client.post("/applications", json={"job_id": 1}, headers=auth_headers)
    application_id = created.json()["id"]

    response = client.delete(
        f"/applications/{application_id}", headers=other_auth_headers
    )
    assert response.status_code == 403
