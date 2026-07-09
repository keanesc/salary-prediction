from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


Confidence = Literal["high", "medium", "low"]
PredictionSource = Literal["model", "gemini"]


class SalaryInput(BaseModel):
    job_title: str = Field(..., examples=["Data Scientist"])
    experience_years: int = Field(..., ge=0, examples=[5])
    education_level: str = Field(..., examples=["Master"])
    skills_count: int = Field(..., ge=0, examples=[10])
    industry: str = Field(..., examples=["Technology"])
    company_size: str = Field(..., examples=["Large"])
    location: str = Field(..., examples=["USA"])
    remote_work: str = Field(..., examples=["Hybrid"])
    certifications: int = Field(..., ge=0, examples=[2])


class SalaryPrediction(BaseModel):
    predicted_salary: float
    source: PredictionSource = "model"
    confidence: Confidence = "high"
    warnings: list[str] = Field(default_factory=list)
    unknown_categories: dict[str, str] = Field(default_factory=dict)
    model_prediction: float | None = None


class MetadataResponse(BaseModel):
    categories: dict[str, list[str]]
    metrics: dict[str, float | int | str]
    feature_columns: list[str]
    categorical_columns: list[str]
