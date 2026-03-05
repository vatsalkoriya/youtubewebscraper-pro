from backend.analyzer import analyze_video
from pathlib import Path

def test_analyze():
    video_path = Path("storage/videos/9gIXWgSxgw8.mp4")
    if not video_path.exists():
        print(f"File {video_path} not found")
        return
    
    print(f"Analyzing {video_path}...")
    result = analyze_video(video_path)
    print("Result:")
    for k, v in result.items():
        if k == "transcript":
            print(f"  {k}: {v[:200]}...")
        else:
            print(f"  {k}: {v}")

if __name__ == "__main__":
    test_analyze()
