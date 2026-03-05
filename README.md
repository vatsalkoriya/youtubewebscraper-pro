# Indian Video Behaviour Analyzer

Production-style full-stack app that scrapes and analyzes public YouTube videos of Indian speakers (Hindi/English), then stores structured metadata in CSV.

## Stack
- Frontend: Next.js App Router + TypeScript + TailwindCSS
- API: FastAPI (Python)
- AI: Whisper (language/speech), DeepFace + InsightFace (emotion, age, gender)
- Storage: local `storage/videos` + `storage/repository.csv`

## Features
- Scrape public YouTube clips (max 30s) via YouTube Data API + `yt-dlp`
- AI tagging: language, emotion, age group, gender, region heuristic
- Description generation with OpenRouter API (or local fallback template)
- Manual video upload + auto-analysis
- Dashboard filters: language, age, gender, emotion, region
- Video table, preview modal, and CSV export
- Ethical limitations displayed in UI

## Project Structure
- `app/*`, `components/*`, `lib/*`: Next.js dashboard
- `backend/*`: FastAPI app, scraping/analysis/repository logic
- `api/index.py`: Vercel Python entrypoint
- `storage/*`: local video and CSV repository

## Local Setup
1. Install Node and Python 3.10+.
2. Copy env:
   - `cp .env.example .env.local` (or create `.env`)
3. Install frontend deps:
   - `npm install`
4. Install backend deps:
   - `pip install -r backend/requirements.txt`
5. Ensure external tools:
   - `ffmpeg` on PATH
   - `yt-dlp` on PATH (or installed via requirements)
6. Start backend:
   - `uvicorn backend.main:app --reload --port 8000`
7. Start frontend:
   - `npm run dev`
8. Open `http://localhost:3000`.

## Required Environment Variables
- `YOUTUBE_API_KEY`: YouTube Data API v3 key
- `OPENROUTER_API_KEY`: used for description generation
- `OPENROUTER_MODEL`: default `openai/gpt-4o-mini`
- `OPENROUTER_BASE_URL`: default `https://openrouter.ai/api/v1`
- `OPENROUTER_SITE_URL`: optional referer header
- `OPENROUTER_APP_NAME`: optional app name header
- `NEXT_PUBLIC_API_BASE_URL`: backend URL (local: `http://127.0.0.1:8000`)
- `STORAGE_DIR`: optional local storage path

## API Endpoints
- `GET /health`
- `GET /videos`
- `GET /videos/export`
- `GET /videos/file/{file_name}`
- `POST /upload-manual` (multipart video file)
- `POST /scrape-and-analyze`

Example scrape payload:
```json
{
  "keywords": ["indian vlog", "street interview"],
  "max_results": 8,
  "language": "Hindi",
  "age_group": "26-35",
  "gender": "Male",
  "emotion": "Angry",
  "region": "North India"
}
```

## Vercel Deployment
This repo includes `vercel.json` and `api/index.py` so Next.js and Python routes can deploy together.

Important production note:
- Vercel serverless file storage is ephemeral. For durable production storage, move videos/CSV to persistent storage (S3, Blob, DB). The current local CSV/folder approach is best for local/self-hosted use.

## Ethical Constraints Implemented
- Only public YouTube videos are processed.
- No personal identification fields are captured.
- Restricted to Hindi/English language outputs.
- UI explicitly states model and heuristic limitations.
