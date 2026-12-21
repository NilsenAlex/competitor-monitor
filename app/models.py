from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, HttpUrl


class TextAnalysisRequest(BaseModel):
    text: str = Field(min_length=10, max_length=30_000, description="Текст или описание предложения конкурента")
    competitor_name: str | None = Field(default=None, max_length=120)


class ParseDemoRequest(BaseModel):
    url: HttpUrl
    competitor_name: str | None = Field(default=None, max_length=120)


class CompetitiveAnalysis(BaseModel):
    summary: str = ""
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    unique_offers: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    design_score: int = Field(default=0, ge=0, le=10, description="Оценка визуального стиля от 0 до 10")
    animation_potential: int = Field(default=0, ge=0, le=10, description="Потенциал анимации от 0 до 10")
    evidence: list[str] = Field(default_factory=list)


class ImageAnalysis(BaseModel):
    summary: str = ""
    description: str = ""
    visual_style: str = ""
    marketing_insights: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    design_score: int = Field(default=0, ge=0, le=10)
    animation_potential: int = Field(default=0, ge=0, le=10)
    evidence: list[str] = Field(default_factory=list)


class HistoryItem(BaseModel):
    id: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    kind: Literal["text", "image", "url"]
    competitor_name: str | None = None
    input_preview: str
    result: dict


class ErrorResponse(BaseModel):
    detail: str
