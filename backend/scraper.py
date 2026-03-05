from __future__ import annotations

import re
import subprocess
from pathlib import Path

import requests


def _parse_iso8601_duration(duration: str) -> int:
  pattern = re.compile(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?")
  match = pattern.match(duration or "")
  if not match:
    return 0
  hours = int(match.group(1) or 0)
  mins = int(match.group(2) or 0)
  secs = int(match.group(3) or 0)
  return hours * 3600 + mins * 60 + secs


def search_youtube_short_videos(api_key: str, keywords: list[str], max_results: int) -> list[dict[str, str]]:
  if not api_key:
    raise RuntimeError("YOUTUBE_API_KEY is missing")

  q = " OR ".join(keywords) if keywords else "indian speaker interview"
  search_url = "https://www.googleapis.com/youtube/v3/search"
  search_params = {
    "part": "snippet",
    "q": q,
    "maxResults": max_results,
    "type": "video",
    "videoDuration": "short",
    "key": api_key
  }
  search_res = requests.get(search_url, params=search_params, timeout=30)
  search_res.raise_for_status()
  items = search_res.json().get("items", [])
  ids = [item["id"]["videoId"] for item in items if item.get("id", {}).get("videoId")]
  if not ids:
    return []

  details_url = "https://www.googleapis.com/youtube/v3/videos"
  details_params = {"part": "contentDetails,snippet", "id": ",".join(ids), "key": api_key}
  details_res = requests.get(details_url, params=details_params, timeout=30)
  details_res.raise_for_status()
  details = details_res.json().get("items", [])

  videos: list[dict[str, str]] = []
  for item in details:
    duration_s = _parse_iso8601_duration(item.get("contentDetails", {}).get("duration", "PT0S"))
    if duration_s == 0 or duration_s > 30:
      continue
    video_id = item["id"]
    videos.append(
      {
        "video_id": video_id,
        "title": item.get("snippet", {}).get("title", ""),
        "url": f"https://www.youtube.com/watch?v={video_id}"
      }
    )
  return videos


def download_youtube_clip(url: str, out_dir: Path, clip_id: str) -> Path:
  out_dir.mkdir(parents=True, exist_ok=True)
  out_file = out_dir / f"{clip_id}.mp4"
  
  ffmpeg_path = ""
  try:
      import imageio_ffmpeg
      ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
  except ImportError:
      pass

  cmd = [
    "yt-dlp",
    "-f",
    "mp4",
    "--download-sections",
    "*0-30",
    "-o",
    str(out_file),
  ]
  if ffmpeg_path:
      cmd.extend(["--ffmpeg-location", ffmpeg_path])
  
  cmd.append(url)
  
  completed = subprocess.run(cmd, capture_output=True, text=True, check=False)
  if completed.returncode != 0:
    raise RuntimeError(f"yt-dlp failed: {completed.stderr.strip() or completed.stdout.strip()}")
  if not out_file.exists():
    # yt-dlp may append extension based on stream.
    found = list(out_dir.glob(f"{clip_id}*"))
    if not found:
      raise RuntimeError("Downloaded file not found")
    out_file = found[0]
  return out_file
