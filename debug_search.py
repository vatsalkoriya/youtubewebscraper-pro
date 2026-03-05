from backend.scraper import search_youtube_short_videos
from backend.config import get_config

def debug_search():
    config = get_config()
    keywords = ["news", "Hindi", "East India"]
    print(f"Searching with: {keywords}")
    try:
        results = search_youtube_short_videos(config.youtube_api_key, keywords, 10)
        print(f"Found {len(results)} videos")
        for i, r in enumerate(results):
            print(f"{i+1}. {r['title']} ({r['url']})")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_search()
