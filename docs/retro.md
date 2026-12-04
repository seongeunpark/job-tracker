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