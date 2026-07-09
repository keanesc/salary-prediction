from __future__ import annotations

from .schemas import Confidence, SalaryInput


IMPORTANT_CATEGORICAL_FIELDS = {"job_title", "industry", "location"}


def find_unknown_categories(
    payload: SalaryInput, categories: dict[str, list[str]]
) -> dict[str, str]:
    values = payload.model_dump()
    unknown: dict[str, str] = {}

    for field, allowed_values in categories.items():
        value = values.get(field)
        if isinstance(value, str) and value not in allowed_values:
            unknown[field] = value

    return unknown


def score_confidence(unknown_categories: dict[str, str]) -> Confidence:
    if not unknown_categories:
        return "high"

    has_important_unknown = bool(IMPORTANT_CATEGORICAL_FIELDS & unknown_categories.keys())
    if len(unknown_categories) >= 2 or has_important_unknown:
        return "low"

    return "medium"
