from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from backend.schemas import VideoFilters, VideoRecord

CSV_COLUMNS = [
  "Video_ID",
  "Video_Method",
  "Language",
  "Gender",
  "Age_Group",
  "Region",
  "Emotion",
  "Description",
  "Source_URL",
  "File_Path",
  "Created_At"
]


def ensure_csv(path: Path) -> None:
  if path.exists():
    return
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
    writer.writeheader()


def to_row(record: VideoRecord) -> dict[str, str]:
  return {
    "Video_ID": record.video_id,
    "Video_Method": record.video_method,
    "Language": record.language,
    "Gender": record.gender,
    "Age_Group": record.age_group,
    "Region": record.region,
    "Emotion": record.emotion,
    "Description": record.description,
    "Source_URL": record.source_url,
    "File_Path": record.file_path,
    "Created_At": record.created_at or datetime.now(timezone.utc).isoformat()
  }


def from_row(row: dict[str, str]) -> VideoRecord:
  return VideoRecord(
    video_id=row.get("Video_ID", ""),
    video_method=row.get("Video_Method", "Scraped"),  # type: ignore[arg-type]
    language=row.get("Language", "English"),  # type: ignore[arg-type]
    gender=row.get("Gender", "Unknown"),  # type: ignore[arg-type]
    age_group=row.get("Age_Group", "26-35"),  # type: ignore[arg-type]
    region=row.get("Region", "Other"),  # type: ignore[arg-type]
    emotion=row.get("Emotion", "Neutral"),  # type: ignore[arg-type]
    description=row.get("Description", ""),
    source_url=row.get("Source_URL", ""),
    file_path=row.get("File_Path", ""),
    created_at=row.get("Created_At", "")
  )


def list_records(csv_path: Path, filters: VideoFilters | None = None) -> list[VideoRecord]:
  ensure_csv(csv_path)
  with csv_path.open("r", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = [from_row(row) for row in reader]

  if not filters:
    return rows

  def ok(rec: VideoRecord) -> bool:
    return (
      (not filters.language or rec.language == filters.language)
      and (not filters.age_group or rec.age_group == filters.age_group)
      and (not filters.gender or rec.gender == filters.gender)
      and (not filters.emotion or rec.emotion == filters.emotion)
      and (not filters.region or rec.region == filters.region)
    )

  return [r for r in rows if ok(r)]


def upsert_records(csv_path: Path, new_records: list[VideoRecord]) -> list[VideoRecord]:
  ensure_csv(csv_path)
  existing = {r.video_id: r for r in list_records(csv_path)}
  for r in new_records:
    existing[r.video_id] = r

  ordered = sorted(existing.values(), key=lambda v: v.created_at or "", reverse=True)
  with csv_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
    writer.writeheader()
    for rec in ordered:
      writer.writerow(to_row(rec))
  return ordered
