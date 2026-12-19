#주간 회고

## 1주차(2026-11-19~11-20)
-한 것: 개발 환경 세팅(uv,Docker), GitHub 레포 생성, FastAPI health API
-막힌 것: gh auth login이 브라우저 승인 후에도 로그인 저장이 안됨 -> VS Code GitHub 로그인으로 우회 후 clone
-배운 것: uv init이 src/ 패키지 구조를 만듦, import는 대소문자 구분 (FastAPI)
-다음 주: 공고 CRUD API (조회 → 등록 → 수정 → 삭제)

## 2주차 (2026-11-23 ~ 11-27)
- 한 것:
  - 공고 CRUD 완성 (GET 목록/단건, POST, PATCH, DELETE)
  - 저장소를 리스트 → 딕셔너리로 변경 (조회·수정·삭제 O(1))
  - 공고 API를 routers/jobs.py로 분리
  - ruff 도입 + 저장 시 자동 정리
  - 첫 테스트 6개 작성
  - 코테용 algorithm 레포 생성, 로컬에서 C++ 실행 환경 구축
- 막힌 것:
  - HTTPException import 누락으로 500 에러 → 터미널 로그 보고 해결
  - 터미널 위치가 달라서 uv가 fastapi를 못 찾음
  - 파일 확장자(.cpp) 빠뜨려서 컴파일 안 됨
- 배운 것:
  - 상태 코드 구분: 200 / 201 / 204 / 400 / 404 / 422 / 500
  - POST는 누를 때마다 새로 생성됨, id는 재사용하지 않음
  - 커밋은 파일 개수가 아니라 작업 단위로 나눔
- 다음엔: 코드를 받으면 바로 붙이지 말고 먼저 직접 짜보기
- 다음 주: PostgreSQL 연결 (Docker로 띄우기), SQLAlchemy, ERD

## 3주차 (2026-11-30 ~ 12-04)
- 한 것:
  - Docker Compose로 PostgreSQL 실행 (볼륨으로 데이터 유지)
  - psql로 테이블 생성, SQL로 CRUD 실습
  - SQLAlchemy로 FastAPI와 DB 연결 (서버 재시작 후에도 데이터 유지)
  - routers/jobs.py를 빈 뼈대에서 직접 다시 작성
  - 테스트 전용 DB 분리 (conftest.py, dependency_overrides)
  - ERD 설계 (jobs, users, applications)
- 막힌 것:
  - compose.yaml 오타 (/var → /val은 에러 없이 데이터가 안 남는 버그)
  - OrbStack 꺼져 있으면 docker 명령 실패
  - sessionmmaker 오타, VS Code가 .venv를 못 잡음
  - Python 문법 (return 누락, ** 펼치기, .items())
- 배운 것:
  - SERIAL id는 삭제/실패한 INSERT 때문에 비는 게 정상
  - 타입 오류는 줄을 만들기 전, NOT NULL 위반은 만든 후에 실패
  - PK = NOT NULL + UNIQUE, 바뀌지 않는 대리키를 씀
  - 테스트가 개발 DB를 쓰면 데이터가 오염됨 → 테스트 DB 분리
- 다음엔: Python 문법을 따로 채우기 (Lv.0을 Python으로 다시 풀기)
- 다음 주: 회원가입/로그인 (비밀번호 해싱, JWT), 브랜치 + Pull Request로 작업

## 4주차 (2026-12-07 ~ 12-11)
- 한 것:
  - feature/auth 브랜치에서 작업 → PR로 main에 merge (첫 PR)
  - User 모델 추가 (email UNIQUE, password_hash)
  - 회원가입 API: 이메일 중복 409, argon2 해싱
  - 로그인 API: 같은 에러 메시지로 사용자 열거 방지, JWT 발급
  - 공고 등록/수정/삭제에 인증 적용
  - 인증 테스트 추가 (7개 통과)
- 막힌 것:
  - 클래스와 값 혼동 (User.password, UserCreate.email → user_in.password, user.password_hash)
  - 변수 이름(hashed_password)과 모델 칸 이름(password_hash) 혼동
  - Depends 매개변수 문법 (current_user: User = Depends(get_current_user))
  - 들여쓰기 칸 수, 파일 저장 안 해서 테이블이 안 생김
- 배운 것:
  - 해싱 + 솔트: 같은 비밀번호도 결과가 매번 다름, verify로 확인
  - JWT: 내용은 누구나 읽을 수 있고, 서명으로 위조만 막음
  - 토큰을 쓰는 이유: 비밀번호 노출 감소, 속도, 만료로 피해 제한
  - 인증 검사(401)가 본문 형식 검사(422)보다 먼저 실행됨
  - 브랜치 커밋은 main에 합쳐져야 잔디에 반영됨
- 다음엔: 
  - JWT 기술 공부 (세션 vs 토큰, 401 vs 403 노션 정리)
  - 코드 쓸 때 "이건 클래스(틀)인가, 실제 값인가" 한 번 확인하기
- 다음 주: 검색·필터·페이지네이션, 지원 상태 관리(applications), 간단한 웹 화면

## 5주차 (2026-12-14 ~ 12-19)
- 한 것:
  - 공고 검색 (쿼리 파라미터), 페이지네이션 (offset, limit)
  - Application 모델 (FK, 복합 UNIQUE), 관심 공고 등록/목록 API
  - .env 분리, 비밀 키 길이 경고 해결
- 막힌 것:
  - 조회문을 실행하지 않고 그대로 return, 결과를 변수에 안 담음
  - "누가"(current_user)와 "무엇을"(app_in)의 출처 구분
  - 문자열 안 오타 ("user_ id"), import 누락
- 배운 것:
  - 목록 조회에서 결과 0개는 404가 아니라 200 + []
  - skip은 id가 아니라 순서 기준
  - 사용자 식별은 요청 값이 아니라 토큰에서
  - 비밀 값은 .env로, 커밋은 .env.example만
- 다음엔:
  - 함수를 호출하면 "결과를 어디에 담는지 / return 하는지" 먼저 확인하기
    (조회문만 return, db.scalars 결과 버림, stmt.all() 같은 실수 반복)
  - 값을 쓸 때 "이건 요청(app_in)에서 오나, 토큰(current_user)에서 오나, DB에서 오나" 출처부터 생각하기
  - 문자열 안의 이름("user_id", "users.id")은 빨간 줄이 안 뜨니까 한 번 더 눈으로 확인하기
  - 막히면 바로 정답 요청하기 전에 비슷한 기존 코드(get_job, signup 등)를 먼저 열어서 비교해보기
  - 바쁜 날은 30분짜리 독립 작업만 하기 (이번 주처럼 .env, 검색처럼 끝맺을 수 있는 것)
- 다음 주: 상태 변경 PATCH(403), 웹 화면 → MVP 완성, AI 공고 분석 v1