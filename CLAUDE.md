# 프로젝트 규칙

## 개요
채용공고 관리 + AI 분석 서비스 (FastAPI 백엔드)

## 기술
- Python 3.12, FastAPI
- 패키지 관리: uv
- 실행: uv run fastapi dev src/job_tracker/main.py
- 테스트: uv run pytest
- 포맷: uv run ruff format .

## 폴더 구조
- src/job_tracker/main.py: 앱 진입점
- src/job_tracker/routers/: API 엔드포인트
- src/job_tracker/schemas/: 요청/응답 형식
- tests/: 테스트

## 규칙
- 함수는 짧게, 이름은 의미 있게
- 새 API를 만들면 테스트도 같이 작성
- 코드 설명은 한국어로