from __future__ import annotations

import shutil
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.analyzer import analyze_video
from backend.config import get_config
from backend.llm import generate_description
from backend.repository import list_records, upsert_records
from backend.schemas import ScrapeRequest, ScrapeResponse, VideoFilters, VideoRecord
from backend.scraper import download_youtube_clip, search_youtube_short_videos


def create_app() -> FastAPI:
  config = get_config()

  app = FastAPI(title="Indian Video Behaviour Analyzer API", version="1.0.0")
  app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
  )
  app.mount("/videos/raw", StaticFiles(directory=config.videos_dir), name="raw-videos")

  @app.get("/health")
  def health() -> dict[str, str]:
    return {"status": "ok"}

  @app.get("/videos", response_model=list[VideoRecord])
  def get_videos(
    language: str | None = Query(default=None),
    age_group: str | None = Query(default=None),
    gender: str | None = Query(default=None),
    emotion: str | None = Query(default=None),
    region: str | None = Query(default=None)
  ) -> list[VideoRecord]:
    filters = VideoFilters(
      language=language or None,
      age_group=age_group or None,
      gender=gender or None,
      emotion=emotion or None,
      region=region or None
    )
    return list_records(config.csv_path, filters)

  @app.get("/videos/export")
  def export_csv() -> FileResponse:
    if not config.csv_path.exists():
      list_records(config.csv_path)
    return FileResponse(config.csv_path, filename="video_repository.csv", media_type="text/csv")

  @app.get("/videos/file/{file_name:path}")
  def stream_video(file_name: str) -> FileResponse:
    safe = Path(file_name).name
    path = config.videos_dir / safe
    if not path.exists():
      raise HTTPException(status_code=404, detail="Video not found")
    return FileResponse(path, media_type="video/mp4", filename=safe)

  @app.post("/upload-manual", response_model=VideoRecord)
  async def upload_manual(file: UploadFile = File(...)) -> VideoRecord:
    suffix = Path(file.filename or "").suffix or ".mp4"
    video_id = f"manual_{int(datetime.now(tz=timezone.utc).timestamp())}"
    dest = config.videos_dir / f"{video_id}{suffix}"
    with dest.open("wb") as out:
      shutil.copyfileobj(file.file, out)

    analysis = analyze_video(dest)
    record = VideoRecord(
      video_id=video_id,
      video_method="Manual",
      language=analysis["language"],  # type: ignore[arg-type]
      gender=analysis["gender"],  # type: ignore[arg-type]
      age_group=analysis["age_group"],  # type: ignore[arg-type]
      region=analysis["region"],  # type: ignore[arg-type]
      emotion=analysis["emotion"],  # type: ignore[arg-type]
      description="",
      source_url="",
      file_path=dest.name,
      created_at=datetime.now(tz=timezone.utc).isoformat()
    )
    record.description = generate_description(
      record,
      analysis["transcript"],
      {"clothing": analysis["clothing"], "accessory": analysis["accessory"], "behaviour": analysis["behaviour"]},
      config.openrouter_api_key,
      config.openrouter_model,
      config.openrouter_base_url
    )
    upsert_records(config.csv_path, [record])
    return record

  @app.post("/scrape-and-analyze", response_model=ScrapeResponse)
  def scrape_and_analyze(payload: ScrapeRequest) -> ScrapeResponse:
    search_keywords = list(payload.keywords)
    if payload.language:
        search_keywords.append(payload.language)
    if payload.region:
        search_keywords.append(payload.region)
    
    try:
      candidates = search_youtube_short_videos(config.youtube_api_key, search_keywords, payload.max_results)
    except Exception as exc:
      raise HTTPException(status_code=400, detail=str(exc))

    added: list[VideoRecord] = []
    for item in candidates:
      try:
        downloaded = download_youtube_clip(item["url"], config.videos_dir, item["video_id"])
        analysis = analyze_video(downloaded, language_hint=payload.language, region_hint=payload.region)
        record = VideoRecord(
          video_id=item["video_id"],
          video_method="Scraped",
          language=analysis["language"],  # type: ignore[arg-type]
          gender=analysis["gender"],  # type: ignore[arg-type]
          age_group=analysis["age_group"],  # type: ignore[arg-type]
          region=analysis["region"],  # type: ignore[arg-type]
          emotion=analysis["emotion"],  # type: ignore[arg-type]
          description="",
          source_url=item["url"],
          file_path=downloaded.name,
          created_at=datetime.now(tz=timezone.utc).isoformat()
        )
        record.description = generate_description(
          record,
          analysis["transcript"],
          {"clothing": analysis["clothing"], "accessory": analysis["accessory"], "behaviour": analysis["behaviour"]},
          config.openrouter_api_key,
          config.openrouter_model,
          config.openrouter_base_url
        )
        added.append(record)
      except Exception as e:
        print(f"Error processing {item.get('video_id')}: {e}")
        continue

    upsert_records(config.csv_path, added)
    
    # Filter the results returned in the response to match the user's current view
    filtered = [
        r for r in added 
        if (not payload.language or r.language == payload.language) and
           (not payload.age_group or r.age_group == payload.age_group) and
           (not payload.gender or r.gender == payload.gender) and
           (not payload.emotion or r.emotion == payload.emotion) and
           (not payload.region or r.region == payload.region)
    ]
    return ScrapeResponse(added=len(added), records=filtered)

  return app


app = create_app()
