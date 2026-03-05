from backend.scraper import search_youtube_short_videos, download_youtube_clip
from backend.analyzer import analyze_video
from backend.config import get_config
from pathlib import Path
import os

def test():
    config = get_config()
    print(f"API Key: {config.youtube_api_key}")
    keywords = ["indian vlog"]
    max_results = 1
    try:
        results = search_youtube_short_videos(config.youtube_api_key, keywords, max_results)
        print(f"Found {len(results)} videos")
        for r in results:
            print(f"Downloading {r['video_id']}...")
            try:
                path = download_youtube_clip(r['url'], config.videos_dir, r['video_id'])
                print(f"Downloaded to {path}")
                print("Analyzing...")
                analysis = analyze_video(path)
                print("Analysis result:")
                for k, v in analysis.items():
                    if k != "transcript":
                        print(f"  {k}: {v}")
                    else:
                        print(f"  transcript: {v[:50]}...")
            except Exception as e:
                print(f"Error during processing: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test()
