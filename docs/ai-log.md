# AI 활용 기록

## 2026-11-23
- 작업: GET /jobs, GET /jobs/{id}
- AI 활용: Claude에게 구현 방식 설명과 코드 리뷰 요청
- 문제: 없는 id 요청 시 404 대신 500 Internal Server Error
- 원인: HTTPException을 import하지 않아 NameError 발생
- 해결: `from fastapi import FastAPI, HTTPException` 추가
- 개선: jobs를 리스트 → 딕셔너리(id를 키)로 변경, 단건 조회 O(n) → O(1)
- 배운 것: 500은 서버 터미널 로그부터 확인. 422(타입 검사, 자동)와 404(직접 raise)는 막는 시점이 다름

## 2026-11-24
- 작업: POST /jobs (공고 등록), Pydantic 입력 모델(JobCreate) 추가
- AI 활용: Claude에게 구현 방식 설명과 코드 요청, Swagger로 직접 동작 확인
- 문제 1: `Failed to spawn: fastapi` 에러로 서버 실행 실패
  - 원인: 터미널이 algorithm 폴더에 있어서 uv가 job-tracker 프로젝트를 찾지 못함
  - 해결: `cd ~/projects/job-tracker` 후 실행
- 문제 2: Execute를 여러 번 눌러 같은 공고가 id 4~10으로 7개 중복 등록됨
  - 배운 것: GET은 여러 번 호출해도 결과가 같지만, POST는 호출할 때마다 새로 생성됨
- 확인: company를 빼고 요청하면 422 (loc: body.company, type: missing)
  - Pydantic 모델이 필수 필드를 자동으로 검사함 (어제 422는 path, 오늘은 body)
- 확인: 서버 재시작 후 등록한 공고가 모두 사라짐
  - 원인: jobs가 메모리의 파이썬 변수라서 프로세스가 끝나면 데이터도 사라짐
  - 다음: 3주차에 PostgreSQL로 저장소 교체 예정

## 2026-11-25
- 작업: PATCH /jobs/{id} (공고 일부 수정), JobUpdate 모델 추가
- 핵심: model_dump(exclude_unset=True)로 사용자가 보낸 필드만 수정
  - 옵션이 없으면 안 보낸 필드가 None으로 나와서 기존 값을 덮어씀
- 문제: {"company": null}을 보내면 회사명이 null로 바뀌어 데이터가 망가짐
  - 원인: null을 직접 보내면 "보낸 필드"로 취급되고, JobUpdate가 None을 허용함
  - 해결: None 값이 있으면 400 반환 (무시하기 대신 거부하기 선택: 사용자가 실패를 알 수 있게)
  - 실수: `None in update_data`는 키만 검사함 → `update_data.values()`로 수정
- 확인: 999 → 404 / {} → 아무것도 안 바뀌고 200
- 배운 것: null(값 없음)과 ""(빈 문자열)은 다름. 예외 처리가 없는 경우는 코드를 한 줄씩 따라가면 결과를 알 수 있음

## 2026-11-26
- 작업: DELETE /jobs/{id} 추가 → 공고 CRUD 완성
- 상태 코드: 삭제 성공 시 204 (No Content)
  - 204는 본문이 없어야 해서 return을 쓰지 않음
- 확인: 삭제 → 204 / 삭제 후 조회 → 404 / 같은 id 재삭제 → 404
- 배운 것: 삭제한 id는 재사용하지 않음 (next_id는 계속 증가)
  - 재사용하면 예전 /jobs/2 링크가 다른 공고를 가리키게 됨. DB의 자동 증가 id도 같은 원리
- 효율: 딕셔너리라서 삭제도 O(1) (리스트였다면 O(n))
- 리팩터링: 공고 API를 routers/jobs.py로 분리 (APIRouter, prefix="/jobs")
  - main.py는 앱 생성 + 라우터 연결만 담당
  - 기능은 그대로, 구조만 변경 → Swagger에서 5개 API 동작 재확인
- 배운 것: 커밋은 파일 개수가 아니라 작업 단위로 나눔

## 2026-11-27
- 작업: ruff 도입, 첫 테스트 코드(pytest) 작성
- ruff: `ruff check`(문제 찾기) + `ruff format`(스타일 정리)
  - VS Code Ruff 확장 + formatOnSave 설정 → 저장할 때 자동 정리
  - 첫 format으로 main.py, jobs.py 정리됨 (긴 줄 분리, 띄어쓰기)
- 테스트: tests/test_jobs.py에 6개 (health, 조회, 404, 등록, 422, null 거부 400)
  - TestClient로 서버 없이 테스트 가능
  - Swagger에서 손으로 확인하던 것을 코드로 옮김
- 실험: null 검사 코드를 지우자 test_update_job_null_rejected 실패 (assert 200 == 400)
  - 테스트가 실수로 지운 검증 로직을 잡아냄
- 배운 것: 422(Pydantic 형식 검사)와 400(직접 만든 규칙)은 막는 단계가 다름
  - JobUpdate의 `str | None = None`은 "안 보내도 됨"을 표현하려다 null까지 허용하게 된 것

## 2026-12-01
- 작업: psql로 PostgreSQL 접속, jobs 테이블 생성, SQL로 CRUD 실습
- 대응: INSERT/SELECT/UPDATE/DELETE = POST/GET/PATCH/DELETE
- 확인: DATE 타입은 '아무거나' 거부, NOT NULL은 company 누락 거부
- 배운 것: 실패한 INSERT도 SERIAL 번호를 소모함 → id가 1, 3, 5처럼 비는 건 정상
  - 타입 오류는 줄을 만들기 전에 실패(번호 안 씀), NOT NULL 위반은 줄을 만든 뒤 실패(번호 씀)
- 확인: docker compose stop → up 후에도 데이터 유지 (볼륨)
- 문제: OrbStack이 꺼져 있으면 docker 명령 실패 → OrbStack 실행 후 해결

## 2026-12-02
- 작업: SQLAlchemy로 FastAPI와 PostgreSQL 연결, 공고 API가 DB를 사용하도록 변경
- 구조: database.py(연결/세션), models.py(Job 모델), routers/jobs.py(세션으로 CRUD)
- 대응: jobs[id] → db.get / jobs[...] = → db.add + commit / del → db.delete + commit / next_id → DB의 SERIAL
- 개선: deadline을 date 타입으로 변경 → 날짜가 아니면 422
- 문제: sessionmmaker 오타로 ImportError → 에러 메시지의 이름 철자부터 확인
- 문제: VS Code가 .venv가 아닌 다른 Python을 봐서 빨간 밑줄 → Python: Select Interpreter로 .venv 선택
- 확인: psql로 넣은 데이터(1, 3, 5)를 API에서 그대로 조회, 서버 재시작 후에도 데이터 유지
- 발견: pytest가 실제 DB에 D사를 등록함 (id 7) → 테스트가 개발 DB를 오염시킴
- 다음: 테스트 전용 DB 분리 예정

## 2026-12-03
- 작업: routers/jobs.py를 빈 뼈대에서 직접 다시 작성 (5개 API)
- 방식: 함수 이름과 단계 주석만 두고 안쪽을 채움, 막히면 힌트 → 틀린 위치 → 답 순서로 질문
- 결과: pytest 6개 통과
- 막힌 곳 (모두 Python 문법)
  - 조회 결과를 return하지 않음 → 함수가 None을 돌려줌
  - db.get() 결과를 변수에 담지 않음
  - Job(data) → Job(**data): 딕셔너리를 펼쳐서 넘겨야 함
  - db.add()에 딕셔너리를 넣음 → Job 객체를 넣어야 하고, add는 반환값이 없음
- 잘된 곳: 꺼내기 → 없으면 404 → 처리 → commit 흐름은 매번 맞게 잡음
  - update_job의 .values() null 검사, .items() 반복문은 스스로 작성
- 배운 것: db.get은 없으면 None → `is None`으로 확인
  - .items()는 (키, 값) 쌍을 하나씩 꺼냄 (C++의 for (auto& [k, v] : m))
- 다음: Python 문법 보강 (Lv.0 문제를 Python으로 다시 풀기)

## 2026-12-07
- 작업: feature/auth 브랜치 생성, pwdlib(argon2) 설치, User 모델 추가
- 실험: 같은 비밀번호를 해싱해도 결과가 매번 다름 (솔트) / verify는 True, False로 확인
  - 솔트가 없으면 같은 비밀번호를 쓴 사용자가 드러나고, 레인보우 테이블 공격에 약함
- User 모델 실수: Base 대신 Job 상속, primary_key 오타, mapped_column 괄호 분리, Mapped 누락
  - Base는 테이블이 아니라 모든 모델의 공통 부모 (create_all이 보는 명단)
- 문제: models.py를 저장하지 않아 users 테이블이 안 생김 → 저장 후 서버 재시작으로 생성
- 확인: \d users에서 email에 UNIQUE 제약 + 인덱스 자동 생성

## 2026-12-08
- 작업: POST /auth/signup (회원가입), routers/auth.py 분리
- 흐름: 이메일 중복 확인(409) → 비밀번호 해싱 → User 저장 → id, email만 응답
- 확인: 201 / 같은 이메일 409 / 이메일 형식 아님 422 (EmailStr) / DB에는 $argon2id$ 해시만 저장
- 실수: password_hash에 user_in.password(평문)를 넣음 → 에러 없이 평문이 저장되는 보안 버그
  - 해싱 결과 변수(hashed_password)를 넣도록 수정, psql로 직접 확인
- 실수: UserCreate.email(클래스) → user_in.email(요청으로 들어온 실제 값)
- 실수: include_router(auth) → auth.router (모듈 안의 router 객체)
- 배운 것: FastAPI 매개변수의 타입 표기는 필수 (요청 본문/경로 중 어디서 가져올지 결정)
  - 매개변수 이름(user_in)은 자유, 필드 이름(password)은 요청 JSON 키라서 API 약속
- 배운 것: 동시에 같은 이메일로 가입하면 코드 검사를 통과할 수 있음 → DB UNIQUE 제약이 최종 방어

## 2026-12-09
- 작업: POST /auth/login (이메일로 찾기 → verify → 401 / 성공 메시지)
- 실수: User.password(클래스) → user_in.password, user.password_hash (요청 값 vs DB 값 구분)
  - hashed_password(회원가입 함수의 변수 이름)와 password_hash(모델 칸 이름) 혼동
- 배운 것: Python의 not = C++의 !
- 배운 것: 이메일 없음/비밀번호 틀림을 같은 메시지로 → 사용자 열거 공격 방지

## 2026-12-10
- 작업: JWT 발급(security.py), 로그인 시 토큰 반환, 공고 등록/수정/삭제에 인증 적용
- JWT: 헤더.내용.서명 / 내용은 누구나 읽을 수 있고(인코딩), 서명으로 위조만 막음 → 비밀번호 등은 넣지 않음
- 확인: 토큰 없음 → 401 Not authenticated / 토큰 끝 글자 변조 → 401 Invalid token / 조회(GET)는 토큰 없이 가능
- 실수: 토큰에 넣을 id를 다시 조회하려 함 → 1번에서 찾은 user.id 사용 (user_in에는 id 없음)
- 실수: current_user: User.id → User = Depends(get_current_user) (Depends가 없으면 검사 자체를 안 함)
- 발견: 토큰 없이 필드 누락 요청 → 422가 아니라 401 (Depends로 붙인 인증이 본문 검사보다 먼저 실행)
- 테스트: auth_headers fixture(가입 → 로그인 → 토큰) 추가, 토큰 없는 등록 401 테스트 추가 → 7개 통과

## 2026-12-15
- 작업: GET /jobs 페이지네이션 (skip, limit 쿼리 파라미터)
- 조회문에 where → offset → limit 순서로 이어 붙임 (먼저 거르고 나서 잘라야 함)
- Query(ge=1, le=100)으로 범위 제한 → 벗어나면 422 (Swagger 화면에서도 미리 막음)
- 배운 것: skip은 id 기준이 아니라 "앞에서 몇 개"를 건너뜀 → id에 구멍이 있어도 페이지는 정상
- 배운 것: 검색 결과가 0개면 404가 아니라 200 + [] (목록이 비어 있는 것도 정상 결과)

## 2026-12-17
- 작업: Application 모델 (ERD 그대로), POST /applications, GET /applications
- 모델: ForeignKey("users.id"), ForeignKey("jobs.id"), UniqueConstraint(user_id, job_id), applied_date는 date | None
  - default="interested"는 Python 쪽 기본값이라 DB의 Default 칸은 비어 있음
- 확인: 201 / 같은 공고 409 / 없는 공고 404 / GET은 내 기록만
- 실수: UniqueConstraint("user_ id") 띄어쓰기 → 문자열 안 오타는 빨간 줄이 안 뜸
- 실수: user_id를 app_in에서 꺼내려 함 → current_user.id (누가 = 토큰, 무엇을 = 요청 본문)
  - user_id를 요청으로 받으면 남의 이름으로 등록할 수 있음
- 실수: main.py에 include_router만 하고 import 누락 → 라우터 연결은 import + include_router 세트
- 문제: 401 → 토큰 만료(30분) / Swagger 새로고침 시 Authorize 초기화 → 다시 로그인
- 정정: SQLAlchemy는 where/limit 호출 순서와 상관없이 SQL이 WHERE → LIMIT 순으로 만들어짐 (읽기 쉽게 순서대로 쓰기)

## 2026-12-18
- 작업: SECRET_KEY, DATABASE_URL을 .env로 분리 (pydantic-settings)
- .env는 .gitignore로 제외, 대신 .env.example을 커밋해서 필요한 값 안내
- 해결: pytest의 warning 6개 = SECRET_KEY가 너무 짧다는 경고 → secrets.token_hex(32)로 교체 후 사라짐
- ruff: I001(import 순서)는 Organize imports로 정리, B008(Depends 기본값)은 FastAPI 방식이라 설정으로 예외 처리

## 2026-12-21 ~ 12-22
- 작업: PATCH /applications/{id} (상태 변경), Literal로 상태값 7개만 허용 (그 외 422)
- 본인 기록이 아니면 403: application.user_id(DB) != current_user.id(토큰)
- 확인: 두 번째 계정(park)으로 kim의 기록 수정 → 403 Forbidden
- 배운 것: 화면에서 안 보여도 API는 id를 바꿔 직접 호출 가능 → 서버가 매번 소유자 확인 (IDOR / BOLA)
- 배운 것: 값의 출처 4곳 (주소, 쿼리, 토큰, 본문) + 함수 안에서 DB 조회
  - app_in.status(보낸 새 값) vs application.status(DB의 원래 값)
- 테스트: other_auth_headers fixture 추가, 등록 201 / 중복 409 / 타인 기록 403 → 10개 통과
- 실수: created.json()[auth_headers] → ["id"] (응답 본문의 키로 꺼내기)

## 2026-12-23
- 작업: 웹 화면 추가 (static/index.html, app.js, FastAPI가 / 에서 제공)
  - 로그인/회원가입, 공고 목록·검색·등록, 관심 등록, 관심 공고/지원 현황 분리, 상태 변경
- AI 활용: 백엔드(API, DB, 인증, 테스트)는 직접 구현. 확인용 웹 화면(HTML/JS)은 AI가 작성한 코드를 기반으로,
  각 함수가 어떤 API를 어떤 값으로 호출하는지 이해하고 수정하며 적용
- 토큰은 localStorage에 저장, 요청마다 Authorization 헤더로 전송 / 401이면 자동 로그아웃
- 배운 것: 서버는 로그인 상태를 기억하지 않음 → "로그인 = 유효한 토큰을 가진 상태", 로그아웃 = 토큰 삭제
- 배운 것: localStorage 토큰은 XSS에 읽힐 수 있음 → 화면에 값을 넣을 때 textContent 사용
- 직접 써보며 개선: 관심 공고와 지원 현황을 분리해서 표시

## 2026-12-24

### 회사명 검색 대소문자 문제
- 문제: 'a사'로 검색하면 'A사'가 검색되지 않음
- AI 활용: 원인과 해결 방법 질문
- 해결: `like` 대신 `ilike`를 사용해 대소문자 구분 없이 부분 일치 검색
- 확인: 'a사', 'A사' 둘 다 A사 공고가 검색됨

### 공고 목록 마감일순 정렬
- 처음 작성: `order_by(Job.deadline)`
- AI 리뷰: 마감일이 같은 공고끼리는 순서가 보장되지 않아, 페이지네이션 시 같은 공고가 중복되거나 누락될 수 있다는 지적
- 수정: `order_by(Job.deadline, Job.id)`로 두 번째 기준 추가
- 배운 점: 페이지네이션을 할 때 정렬 기준은 항상 겹치지 않는 값으로 끝나야 함

### 웹 화면 개선
- AI로 완성 화면 목업을 먼저 그리고, 그에 맞춰 CSS와 D-day 배지, 관심 등록 상태 표시 구현
- 직접 판단한 부분: 정렬은 서버에서, D-day는 사용자 기준 날짜라 화면에서 계산

## 2026-12-28

### AI 채용공고 분석 기능 설계
- 목표: 공고 본문을 붙여넣으면 회사명, 포지션, 마감일, 기술 스택을 자동 추출
- AI와 논의해 정한 설계
  - 분석만 하고 저장은 하지 않음 → AI 결과를 사용자가 확인한 뒤 기존 공고 등록 API로 저장
  - AI 응답을 `JobAnalysis`(Pydantic)로 검증 → 날짜 형식이 틀린 값 등이 DB에 들어가는 것을 방지
  - 로그인한 사용자만 호출 가능 → AI 호출 비용 보호
  - AI 호출 코드를 `ai_client.py`로 분리 → AI 제공사를 바꿀 때 이 파일만 수정
  - AI 응답 해석 실패 시 502 반환 (서버 내부 오류 500과 구분)

### API 키 관리
- Anthropic API 키를 `.env`에만 저장, `.env.example`에는 가짜 값
- 키 테스트 시 curl에 키를 직접 넣으면 터미널 기록에 남으므로, 설정 파일에서 키를 읽는 Python 코드로 테스트
- 키 만료일을 3개월로 설정 (노출 시 피해 기간 제한)

### 프롬프트 작성
- 공고에는 "1월 20일 마감"처럼 연도가 없는 경우가 많음 → 프롬프트에 오늘 날짜를 함께 전달
- 결과: 2026-12-28 기준 "1월 20일"을 2027-01-20으로 정확히 추출

### 트러블슈팅: AI 응답 읽기 500 에러
- 문제: 간단한 테스트("안녕")는 성공했지만 공고 분석에서 500 에러
- 원인: `AttributeError: 'ThinkingBlock' object has no attribute 'text'`
  AI 응답이 [생각 과정 블록, 답변 블록] 여러 개로 오는데, 첫 번째 블록만 글자로 읽고 있었음
- 해결: `type == "text"`인 블록만 골라서 읽도록 수정, 생각 과정에도 토큰이 쓰이므로 `max_tokens`를 500 → 1024로 늘림
- 배운 점: 외부 API 응답은 구조를 확인하고 다뤄야 함. 간단한 입력에서 한 번 성공했다고 모든 입력에서 같은 구조로 온다고 가정하면 안 됨

## 2026-12-29

### AI 분석 화면 연결
- 공고 본문을 붙여넣으면 공고 등록 칸(회사명, 포지션, 마감일)을 자동으로 채우고, 사용자가 확인 후 등록
- 분석 중 버튼을 잠가 중복 요청(비용) 방지, `finally`로 에러가 나도 버튼 복구

### AI 응답 mock 테스트
- pytest에서 실제 AI를 부르면 비용이 들고 결과가 매번 달라짐 → `monkeypatch`로 가짜 응답을 넣어 테스트
- 바꿔치기는 함수를 정의한 곳이 아니라 **사용하는 곳**(`routers.jobs`)에서 해야 함
- 성공, 잘못된 응답(502), 마감일 없음, 미로그인(401), 짧은 글(422) 테스트 추가 → 17 passed

### 정확도 측정
- 실제 채용공고 10건과 정답(expected.json)을 만들어 회사명, 포지션, 마감일 정확도를 측정하는 스크립트 작성
- 공고 본문은 저작권을 고려해 레포에 올리지 않음 (`.gitignore`)

| 단계 | 분석 실패 | 회사명 | 포지션 | 마감일 | 시간(10건) |
|---|---|---|---|---|---|
| 최초 | 3/10 | 6/10 | 6/10 | 6/10 | - |
| 생각 켬, max_tokens 4096 | 0/10 | 10/10 | 7/10 | 9/10 | 23초 |
| 생각 끔, max_tokens 1024 | 0/10 | 10/10 | 8/10 | 10/10 | 11초 |
| 샘플 데이터 수정 (07번 제목 누락) | 0/10 | 9/10 | 9/10 | 10/10 | - |

- 07번 포지션 오류는 AI가 아니라 샘플에 공고 제목이 빠져 있던 것이 원인. 프롬프트를 고치기 전에 입력 데이터부터 확인함
- 남은 오답 2건은 의미는 맞지만 표기가 달라 문자열 비교 채점에서 오답 처리됨. 점수를 맞추려고 채점 기준을 바꾸지 않음

### 측정으로 발견하고 고친 것
- **응답 잘림**: 실패 로그에 `stop_reason=max_tokens` → AI의 생각 과정이 토큰 한도를 다 써서 JSON이 중간에 끊김. 정보 추출에는 깊은 생각이 필요 없다고 판단해 생각을 끄고 비교 → 정확도 유지, 속도 2배
- **회사명 누락**: 공고를 복사하다 회사명이 빠지면 분석 전체가 실패 → 회사명/포지션을 선택값으로 바꿔, 못 찾은 칸만 비우고 나머지는 반환
- **입력 길이**: 대기업 공고가 5000자를 넘음 → 토큰 비용을 계산해 20000자로 상향 (1회 몇 원 수준)
- **정답 기준**: 모회사/계열사가 함께 나오는 공고는 정답을 여러 개 인정. 텍스트로 복사하면 글씨 크기 같은 시각 정보가 사라지는 한계 확인
- **AI 결과의 비결정성**: 같은 설정에서도 실행마다 결과가 조금씩 달라짐 (규칙이 충돌하는 공고에서 특히)

### 향후 개선
- 포지션을 제목 대신 업무 요약으로 적는 문제 → 프롬프트 개선
- 경력, 근무지, 기술 스택 저장 및 필터링
- 이미지 공고 분석

## 2026-12-30

### Docker로 앱 실행
- 앱과 DB를 `docker compose up` 한 번으로 함께 실행하도록 Dockerfile, compose.yaml 작성
- AI와 논의해 정한 것
  - 컨테이너 안에서 `localhost`는 컨테이너 자신이므로, DB는 서비스 이름(`db`)으로 접속
  - DB가 준비되기 전에 앱이 먼저 켜져 접속에 실패하지 않도록 `healthcheck` + `condition: service_healthy`
  - API 키가 이미지에 포함되지 않도록 `.dockerignore`에 `.env`를 넣고, 실행 시 `env_file`로 주입
- 기존 DB 볼륨을 그대로 사용해 데이터 유지 확인

### 입력 길이 검증
- DB의 회사명/포지션은 최대 100자인데 API에는 제한이 없어, AI가 긴 포지션을 채우면 500 에러가 날 수 있음을 발견
- `Field(max_length=100)`로 DB 제한과 API 검증을 일치시켜 422로 반환

## 2026-12-31

### 지원 현황 요약 카드
- 상태 7개를 겹치지 않게 4묶음(관심/지원/진행 중/결과)으로 집계해 합계가 전체 지원 기록 수와 같도록 설계
- 코드 리뷰 중 기존 버그 발견: 지원 기록이 없는 사용자는 정의되지 않은 변수(`list`)를 참조해 목록이 그려지지 않음 → 해당 코드 제거
- '지원 예정'이 요약에서는 관심, 목록에서는 지원 현황에 표시되던 불일치 수정

### AWS 배포 (EC2)
- 레포를 public으로 바꾸기 전, 커밋 기록 전체에 `.env`나 API 키가 포함된 적이 없는지 확인 (`git log --all -- .env`, `git log -S`)
- 무료 플랜은 리전이 시드니로 고정됨 → 실서비스라면 사용자와 가까운 서울 리전을 사용
- 보안 그룹: SSH(22)는 내 IP만, 웹(8000)만 전체 공개, DB(5432)는 열지 않음
- t3.micro(메모리 1GB)에서 빌드 중 메모리 부족을 막기 위해 스왑 2GB 추가
- 서버 `.env`는 직접 생성하고 SECRET_KEY는 서버용으로 새로 발급
- 배포 후 회원가입, 공고 등록, AI 분석 동작 확인

### 트러블슈팅: 맥북에서 배포 명령이 실행됨
- 문제: 서버에서 `docker compose up`을 했는데 10초 만에 끝나고, DB가 "24시간 전"부터