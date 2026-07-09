from __future__ import annotations

import os
import warnings

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .confidence import find_unknown_categories, score_confidence
from .gemini_service import GeminiUnavailable, predict_with_gemini
from .model_service import get_categories, load_metadata, predict_with_model
from .schemas import MetadataResponse, SalaryInput, SalaryPrediction

warnings.filterwarnings("ignore", message="X does not have valid feature names")


app = FastAPI(title="Salary Prediction API", version="0.1.0")


def get_cors_origins() -> list[str]:
    origins = os.environ.get("CORS_ALLOW_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    return [origin.strip() for origin in origins.split(",") if origin.strip()]


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/metadata", response_model=MetadataResponse)
def metadata() -> MetadataResponse:
    data = load_metadata()
    return MetadataResponse(
        categories=get_categories(),
        metrics=data.get("metrics", {}),
        feature_columns=data.get("feature_columns", []),
        categorical_columns=data.get("categorical_columns", []),
    )


@app.post("/predict", response_model=SalaryPrediction)
def predict_salary(payload: SalaryInput) -> SalaryPrediction:
    try:
        model_prediction = predict_with_model(payload)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503, detail="Train the model first with `pixi run train`."
        ) from exc

    categories = get_categories()
    unknown_categories = find_unknown_categories(payload, categories)
    confidence = score_confidence(unknown_categories)
    warnings: list[str] = []

    if confidence == "low":
        try:
            gemini_prediction = predict_with_gemini(payload)
            return SalaryPrediction(
                predicted_salary=gemini_prediction,
                source="gemini",
                confidence=confidence,
                warnings=["Used Gemini because the input is outside the model training categories."],
                unknown_categories=unknown_categories,
                model_prediction=model_prediction,
            )
        except GeminiUnavailable:
            warnings.append(
                "Input is outside the model training categories; returned model prediction because Gemini was unavailable."
            )

    if confidence == "medium":
        warnings.append("Some input values were outside the model training categories.")

    return SalaryPrediction(
        predicted_salary=model_prediction,
        source="model",
        confidence=confidence,
        warnings=warnings,
        unknown_categories=unknown_categories,
    )
