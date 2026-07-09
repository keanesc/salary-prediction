from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

import joblib
import pandas as pd

from research.config import FEATURE_COLUMNS, METADATA_PATH, MODEL_PATH

from .schemas import SalaryInput


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model artifact not found: {MODEL_PATH}")
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def load_metadata() -> dict[str, Any]:
    if not METADATA_PATH.exists():
        return {}

    with METADATA_PATH.open(encoding="utf-8") as file:
        return json.load(file)


def get_categories() -> dict[str, list[str]]:
    categories = load_metadata().get("input_categories", {})
    return {field: list(values) for field, values in categories.items()}


def predict_with_model(payload: SalaryInput) -> float:
    model = load_model()
    row = pd.DataFrame([payload.model_dump()])[FEATURE_COLUMNS]
    prediction = float(model.predict(row)[0])
    return round(prediction, 2)
