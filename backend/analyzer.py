from __future__ import annotations

from pathlib import Path

import cv2


def _map_emotion(v: str) -> str:
  source = (v or "").lower()
  mapping = {
    "happy": "Happy",
    "angry": "Angry",
    "sad": "Sad",
    "surprise": "Surprise",
    "disgust": "Disgust",
    "fear": "Fear",
    "neutral": "Neutral"
  }
  return mapping.get(source, "Neutral")


def _age_group(age: int) -> str:
  if age <= 25:
    return "15-25"
  if age <= 35:
    return "26-35"
  if age <= 45:
    return "36-45"
  return "46-55"


def _infer_region(language: str, transcript: str) -> str:
  text = transcript.lower()
  # North India keywords
  if any(k in text for k in ["bhai", "yaar", "nahi", "kya", "delhi", "lucknow", "jaipur", "punjab", "haryana", "chandigarh", "jammu", "noida", "gurgaon"]):
    return "North India"
  # West India keywords
  if any(k in text for k in ["mumbai", "pune", "gujarat", "ahmedabad", "surat", "maharashtra", "goa", "rajkot"]):
    return "West India"
  # South India keywords
  if any(k in text for k in ["chennai", "bengaluru", "hyderabad", "kerala", "tamil", "karnataka", "andhra", "telangana", "kochi", "vizag"]):
    return "South India"
  # East India keywords
  if any(k in text for k in ["kolkata", "bengal", "guwahati", "odisha", "bihar", "patna", "jharkhand", "assam", "shillong"]):
    return "East India"
    
  return "Other"


def _extract_frames(video_path: Path, max_frames: int = 6) -> list:
  cap = cv2.VideoCapture(str(video_path))
  if not cap.isOpened():
    return []
  frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
  if frame_count == 0:
    cap.release()
    return []
  points = [int(frame_count * i / max_frames) for i in range(max_frames)]
  frames = []
  for p in points:
    cap.set(cv2.CAP_PROP_POS_FRAMES, p)
    ok, frame = cap.read()
    if ok:
      frames.append(frame)
  cap.release()
  return frames


def _detect_with_deepface(frame) -> tuple[str, str, int]:
  try:
    from deepface import DeepFace

    data = DeepFace.analyze(frame, actions=["emotion", "gender", "age"], enforce_detection=False)
    row = data[0] if isinstance(data, list) else data
    emotion = _map_emotion(row.get("dominant_emotion", "neutral"))
    gender_raw = (row.get("dominant_gender", "") or "").lower()
    gender = "Male" if "man" in gender_raw else "Female" if "woman" in gender_raw else "Unknown"
    age = int(row.get("age", 30))
    return emotion, gender, age
  except Exception:
    return "Neutral", "Unknown", 30


_insight_model = None


def _detect_with_insightface(frame) -> tuple[int, str]:
  global _insight_model
  try:
    from insightface.app import FaceAnalysis

    if _insight_model is None:
      _insight_model = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
      _insight_model.prepare(ctx_id=-1, det_size=(320, 320))
    faces = _insight_model.get(frame)
    if not faces:
      return 30, "Unknown"
    face = faces[0]
    age = int(getattr(face, "age", 30) or 30)
    sex = (getattr(face, "sex", "") or "").upper()
    gender = "Male" if sex == "M" else "Female" if sex == "F" else "Unknown"
    return age, gender
  except Exception:
    # If insightface is not available, we return a default but mention it handled elsewhere
    return -1, "Unknown"


def _transcribe(video_path: Path, language_hint: str | None = None) -> tuple[str, str]:
  try:
    import whisper
    import os
    import shutil
    import tempfile
    from pathlib import Path
    
    # Try to ensure ffmpeg is in PATH and named 'ffmpeg'
    try:
        if not shutil.which("ffmpeg"):
            import imageio_ffmpeg
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            
            tmp_ffmpeg_dir = Path(tempfile.gettempdir()) / "videintel_ffmpeg"
            tmp_ffmpeg_dir.mkdir(exist_ok=True)
            ffmpeg_alias = tmp_ffmpeg_dir / "ffmpeg.exe"
            
            if not ffmpeg_alias.exists():
                shutil.copy2(ffmpeg_exe, ffmpeg_alias)
            
            os.environ["PATH"] = str(tmp_ffmpeg_dir) + os.pathsep + os.environ.get("PATH", "")
    except Exception as e:
        print(f"FFmpeg setup error: {e}")

    model = whisper.load_model("base")
    # Hint the language if the user explicitly requested it
    whisper_lang = "hi" if language_hint == "Hindi" else "en" if language_hint == "English" else None
    
    result = model.transcribe(str(video_path), language=whisper_lang)
    text = (result.get("text") or "").strip()
    lang_code = (result.get("language") or "").lower()
    
    # Improved language detection merging with hint
    language = "Hindi" if lang_code in {"hi", "hindi"} else "English"
    if language_hint and not text.strip():
        # If whisper found nothing but user hinted, maybe trust hint if it's a short clip
        language = language_hint 

    return language, text
  except Exception as e:
    print(f"Transcription error: {e}")
    return language_hint or "English", ""


def _visual_tags(transcript: str) -> dict[str, str]:
  t = transcript.lower()
  clothing = (
    "formal shirt" if any(x in t for x in ["office", "work", "meeting", "news", "report"]) else
    "traditional kurta" if any(x in t for x in ["kurta", "wedding", "festival"]) else
    "casual jacket" if any(x in t for x in ["cold", "winter", "jacket"]) else
    "casual wear"
  )
  accessory = (
    "optical glasses" if any(x in t for x in ["glasses", "spectacles", "read"]) else
    "safety helmet" if any(x in t for x in ["bike", "helmet", "ride"]) else
    "fashion accessory" if any(x in t for x in ["watch", "chain", "ring"]) else
    "minimal accessories"
  )
  behaviour = (
    "animatedly speaking" if any(x in t for x in ["shout", "excited", "happy", "chilla", "loud"]) else
    "thoughtfully explaining" if any(x in t for x in ["think", "understand", "point", "news"]) else
    "casual conversation" if any(x in t for x in ["talk", "chat", "speak"]) else
    "passive observation"
  )
  return {"clothing": clothing, "accessory": accessory, "behaviour": behaviour}


def analyze_video(video_path: Path, language_hint: str | None = None, region_hint: str | None = None) -> dict[str, str]:
  language, transcript = _transcribe(video_path, language_hint)
  frames = _extract_frames(video_path)

  emotion_votes: list[str] = []
  gender_votes: list[str] = []
  age_candidates: list[int] = []
  for frame in frames[:4]:
    emotion, gender, df_age = _detect_with_deepface(frame)
    if_age, insight_gender = _detect_with_insightface(frame)
    
    emotion_votes.append(emotion)
    gender_votes.append(gender if gender != "Unknown" else insight_gender)
    
    if if_age > 0:
        age_candidates.append(if_age)
    else:
        age_candidates.append(df_age)

  emotion = max(set(emotion_votes), key=emotion_votes.count) if emotion_votes else "Neutral"
  gender = max(set(gender_votes), key=gender_votes.count) if gender_votes else "Unknown"
  age = int(sum(age_candidates) / len(age_candidates)) if age_candidates else 30
  
  region = _infer_region(language, transcript)
  # If region inference failed but we have a hint from the search context, use it
  if region == "Other" and region_hint:
      region = region_hint
      
  tags = _visual_tags(transcript)

  return {
    "language": language,
    "gender": gender,
    "age_group": _age_group(age),
    "region": region,
    "emotion": emotion,
    "transcript": transcript,
    "clothing": tags["clothing"],
    "accessory": tags["accessory"],
    "behaviour": tags["behaviour"]
  }
