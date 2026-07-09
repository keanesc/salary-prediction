from __future__ import annotations

import json
import os

from .schemas import SalaryInput


MIN_REASONABLE_SALARY = 10_000
MAX_REASONABLE_SALARY = 1_000_000


class GeminiUnavailable(RuntimeError):
    pass


def predict_with_gemini(payload: SalaryInput) -> float:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise GeminiUnavailable("GEMINI_API_KEY is not configured.")

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=json.dumps(payload.model_dump()),
            config=types.GenerateContentConfig(
                system_instruction=build_system_prompt(),
                response_mime_type="application/json",
            ),
        )
        prediction_data = json.loads(response.text or "{}")
        prediction = float(prediction_data["predicted_salary"])
    except GeminiUnavailable:
        raise
    except Exception as exc:
        raise GeminiUnavailable("Gemini prediction failed.") from exc

    if not MIN_REASONABLE_SALARY <= prediction <= MAX_REASONABLE_SALARY:
        raise GeminiUnavailable("Gemini prediction was outside the accepted salary range.")

    return round(prediction, 2)


def build_system_prompt() -> str:
    return """You are an expert compensation analyst and salary predictor.
Estimate current market salary in USD from the provided professional profile.

Rules:
1. Output ONLY a valid JSON object in this exact format: {"predicted_salary": 150000.00}
2. Do not include markdown formatting or any extra text.
3. Use standard compensation data for the profile's role, location, industry, and experience level.
"""
