import whisper

print("Loading Whisper model...")

model = whisper.load_model("small")

print("Whisper model loaded!")

def transcribe(audio_path):

    print(f"Transcribing {audio_path}...")

    result = model.transcribe(audio_path)

    print("Done transcribing.")

    return result["text"]