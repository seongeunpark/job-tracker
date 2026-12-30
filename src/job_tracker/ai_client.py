import json
import logging
from datetime import date

from anthropic import Anthropic

from job_tracker.config import settings

MODEL = "claude-haiku-5-5"

client = Anthropic(api_key=settings.anthropic_api_key)
logger = logging.getLogger(__name__)

PROMPT = """다음 채용공고에서 정보를 추출해 JSON으로만 답하세요.
설명이나 코드 블록 없이 JSON 객체 하나만 출력하세요.

형식:
{{"company": "회사명", "position": "포지션", "deadline": "YYYY-MM-DD 또는 null", "skills": ["기술1", "기술2"]}}

규칙:
- 오늘 날짜는 {today}입니다. 마감일에 연도가 없으면 오늘 이후 가장 가까운 날짜로 판단하세요.
- 마감일이 없거나 '채용 시 마감'이면 null로 두세요.
- skills에는 공고에 나온 기술 스택만 넣으세요.

채용공고:
{text}"""


def analyze_job_text(text: str) -> dict:
    """채용공고 본문을 AI로 분석해 회사명, 포지션, 마감일, 기술 스택을 dict로 반환한다."""
    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        thinking={"type": "disabled"},
        messages=[
            {"role": "user", "content": PROMPT.format(today=date.today(), text=text)}
        ],
    )
    # 응답 블록 중 글자(text) 블록만 모음 (생각 과정 블록은 제외)
    raw = "".join(
        block.text for block in message.content if block.type == "text"
    ).strip()
    # 응답이 코드 블록으로 감싸져 있으면 제거
    raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # 실패한 AI 응답을 기록해 원인 분석에 사용
        logger.warning(
            "AI 응답 JSON 해석 실패 (stop_reason=%s): %r",
            message.stop_reason,
            raw[:300],
        )
        raise
