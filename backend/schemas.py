from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, field_validator


AgeGroup = Literal["15-25", "26-35", "36-45", "46-55"]
Gender = Literal["Male", "Female", "Unknown"]
Emotion = Literal["Happy", "Angry", "Sad", "Surprise", "Disgust", "Fear", "Neutral"]
Region = Literal["North India", "South India", "East India", "West India", "Other"]
Language = Literal["Hindi", "English"]
VideoMethod = Literal["Scraped", "Manual"]


class VideoFilters(BaseModel):
  language: Language | None = None
  age_group: AgeGroup | None = None
  gender: Gender | None = None
  emotion: Emotion | None = None
  region: Region | None = None

  @field_validator("language", "age_group", "gender", "emotion", "region", mode="before")
  @classmethod
  def empty_to_none(cls, v: str | None) -> str | None:
    if v == "":
      return None
    return v


class ScrapeRequest(VideoFilters):
  keywords: list[str] = Field(default_factory=list)
  max_results: int = Field(default=8, ge=1, le=20)


class VideoRecord(BaseModel):
  video_id: str
  video_method: VideoMethod
  language: Language
  gender: Gender
  age_group: AgeGroup
  region: Region
  emotion: Emotion
  description: str
  source_url: str = ""
  file_path: str = ""
  created_at: str = ""


class ScrapeResponse(BaseModel):
  added: int
  records: list[VideoRecord]
