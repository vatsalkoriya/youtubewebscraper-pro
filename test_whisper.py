import whisper
try:
    model = whisper.load_model("base")
    print("Whisper model loaded")
except Exception as e:
    print(f"Whisper error: {e}")
