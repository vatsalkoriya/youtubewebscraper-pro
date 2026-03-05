from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
  youtube_api_key: str
  openrouter_api_key: str
  openrouter_model: str
  openrouter_base_url: str
  base_dir: Path
  videos_dir: Path
  tmp_dir: Path
  csv_path: Path


def _load_env_file(path: Path) -> None:
  if not path.exists():
    return
  for line in path.read_text(encoding="utf-8").splitlines():
    stripped = line.strip()
    if not stripped or stripped.startswith("#") or "=" not in stripped:
      continue
    key, value = stripped.split("=", 1)
    key = key.strip()
    value = value.strip().strip("'").strip('"')
    if key and key not in os.environ:
      os.environ[key] = value


def get_config() -> AppConfig:
  root = Path(__file__).resolve().parent.parent
  _load_env_file(root / ".env")
  _load_env_file(root / ".env.local")
  base_dir = Path(os.getenv("STORAGE_DIR", root / "storage"))
  videos_dir = base_dir / "videos"
  tmp_dir = base_dir / "tmp"
  csv_path = base_dir / "repository.csv"
  videos_dir.mkdir(parents=True, exist_ok=True)
  tmp_dir.mkdir(parents=True, exist_ok=True)

  return AppConfig(
    youtube_api_key=os.getenv("YOUTUBE_API_KEY", ""),
    openrouter_api_key=os.getenv("OPENROUTER_API_KEY", ""),
    openrouter_model=os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
    openrouter_base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
    base_dir=base_dir,
    videos_dir=videos_dir,
    tmp_dir=tmp_dir,
    csv_path=csv_path
  )
