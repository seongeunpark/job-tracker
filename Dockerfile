FROM python:3.12-slim

# uv 설치
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# 패키지 먼저 설치 (코드만 바뀌면 이 단계는 다시 안 해서 빌드가 빨라짐)
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project

# 앱 코드 복사 후 설치
COPY src ./src
RUN uv sync --frozen --no-dev

EXPOSE 8000
CMD ["uv", "run", "--no-sync", "fastapi", "run", "src/job_tracker/main.py", "--host", "0.0.0.0", "--port", "8000"]