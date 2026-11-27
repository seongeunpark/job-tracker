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
- 느낀 것: (여기에 네 생각)
- 다음 주: PostgreSQL 연결 (Docker로 띄우기), SQLAlchemy, ERD