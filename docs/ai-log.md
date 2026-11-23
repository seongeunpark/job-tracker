# AI 활용 기록

## 2026-11-23
- 작업: GET /jobs, GET /jobs/{id}
- AI 활용: Claude에게 구현 방식 설명과 코드 리뷰 요청
- 문제: 없는 id 요청 시 404 대신 500 Internal Server Error
- 원인: HTTPException을 import하지 않아 NameError 발생
- 해결: `from fastapi import FastAPI, HTTPException` 추가
- 개선: jobs를 리스트 → 딕셔너리(id를 키)로 변경, 단건 조회 O(n) → O(1)
- 배운 것: 500은 서버 터미널 로그부터 확인. 422(타입 검사, 자동)와 404(직접 raise)는 막는 시점이 다름