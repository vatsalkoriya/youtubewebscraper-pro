from __future__ import annotations

import json
import os

from backend.schemas import VideoRecord


def generate_description(
  record: VideoRecord,
  transcript: str,
  objects: dict[str, str],
  openrouter_api_key: str,
  openrouter_model: str,
  openrouter_base_url: str
) -> str:
  if openrouter_api_key:
    try:
      from openai import OpenAI

      client = OpenAI(
        api_key=openrouter_api_key,
        base_url=openrouter_base_url
      )
      prompt = {
        "language": record.language,
        "gender": record.gender,
        "age_group": record.age_group,
        "emotion": record.emotion,
        "region": record.region,
        "transcript_excerpt": transcript[:300],
        "detected_visual_tags": objects
      }
      prompt_text = (
          f"Analyze this video data and write a natural, realistic observational sentence about the person's behavior. "
          f"Language: {record.language}, Gender: {record.gender}, Age: {record.age_group}, "
          f"Emotion: {record.emotion}, Region: {record.region}. "
          f"Visuals: {objects.get('clothing')}, {objects.get('accessory')}, {objects.get('behaviour')}. "
          f"Transcript: {transcript[:500]} "
          f"\nAvoid robotic prefixes like 'The video shows'. Just describe the person's behavior and vibe."
      )
      completion = client.chat.completions.create(
        model=openrouter_model,
        temperature=0.7,
        messages=[
          {"role": "system", "content": "You are a professional behavior analyst. You write natural, vivid, and concise observations of people in public videos for a research repository. You never mention names or identifying info. Your output is always exactly one natural sentence."},
          {"role": "user", "content": prompt_text}
        ],
        extra_headers={
          "HTTP-Referer": os.getenv("OPENROUTER_SITE_URL", "http://localhost:3000"),
          "X-Title": os.getenv("OPENROUTER_APP_NAME", "Indian Video Behaviour Analyzer")
        }
      )
      text = completion.choices[0].message.content or ""
      if text.strip():
        # Clean up any quotes or prefixes the LLM might add
        clean_text = text.strip().strip('"').strip("'")
        return clean_text
    except Exception:
      pass

  clothing = objects.get("clothing", "casual clothing")
  accessory = objects.get("accessory", "no clear accessories")
  behaviour = objects.get("behaviour", "speaking")
  return (
    f"The video likely shows a {record.age_group} {record.gender.lower()} speaker in {record.language} "
    f"with a {record.emotion.lower()} expression from {record.region}. "
    f"They appear in {clothing} with {accessory}, and are {behaviour}."
  )
