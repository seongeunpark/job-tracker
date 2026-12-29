"""채용공고 샘플로 AI 분석 정확도를 측정한다. 실제 AI를 호출하므로 비용이 발생한다."""

import json
from pathlib import Path

from anthropic import APIError
from pydantic import ValidationError

from job_tracker.ai_client import analyze_job_text
from job_tracker.routers.jobs import JobAnalysis

EVAL_DIR = Path(__file__).parent
SAMPLES_DIR = EVAL_DIR / "samples"


def normalize(value: str | None) -> str | None:
    """비교를 위해 (주), ㈜, 공백을 제거한다."""
    if value is None:
        return None
    return value.replace("(주)", "").replace("㈜", "").replace(" ", "").lower()


def company_matches(expected: str | list[str] | None, actual: str | None) -> bool:
    """정답이 여러 개면 그중 하나와 같을 때 정답으로 본다."""
    if isinstance(expected, list):
        return any(normalize(actual) == normalize(e) for e in expected)
    return normalize(actual) == normalize(expected)


def position_matches(expected: str, actual: str) -> bool:
    """포지션은 표현이 다양하므로 한쪽이 다른 쪽에 포함되면 정답으로 본다."""
    if expected is None or actual is None:
        return expected == actual
    e, a = normalize(expected), normalize(actual)
    return e in a or a in e


def main():
    expected_all = json.loads((EVAL_DIR / "expected.json").read_text(encoding="utf-8"))
    total = len(expected_all)
    scores = {"company": 0, "position": 0, "deadline": 0}
    failed = 0

    for name, expected in expected_all.items():
        text = (SAMPLES_DIR / name).read_text(encoding="utf-8")
        try:
            result = JobAnalysis.model_validate(analyze_job_text(text))
        except (APIError, json.JSONDecodeError, ValidationError) as e:
            failed += 1
            print(f"[{name}] 분석 실패: {type(e).__name__}: {str(e)[:300]}")
            continue

        actual_deadline = result.deadline.isoformat() if result.deadline else None
        checks = {
            "company": company_matches(expected["company"], result.company),
            "position": position_matches(expected["position"], result.position),
            "deadline": actual_deadline == expected["deadline"],
        }
        for field, ok in checks.items():
            scores[field] += ok

        marks = " ".join(
            f"{field}:{'O' if ok else 'X'}" for field, ok in checks.items()
        )
        print(f"[{name}] {marks}")
        print(f"    결과: {result.company} / {result.position} / {actual_deadline}")
        print(
            f"    정답: {expected['company']} / {expected['position']} / {expected['deadline']}"
        )

    print("\n===== 결과 =====")
    for field, score in scores.items():
        print(f"{field}: {score}/{total}")
    print(f"분석 실패: {failed}/{total}")


if __name__ == "__main__":
    main()
