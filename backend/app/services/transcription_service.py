from pathlib import Path
from openai import OpenAI

from app.core.config import get_settings


def transcribe_audio_file(file_path: str) -> tuple[str, str]:
    """
    Transcribe audio using OpenAI Whisper API when configured.
    Falls back to a clearly labeled mock/demo transcript when API key is unavailable.
    Returns: (transcript_text, source)
    """
    settings = get_settings()
    if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY.strip():
        try:
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            with open(file_path, "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                )
            return transcript.text, "whisper_audio"
        except Exception as exc:
            return f"[WHISPER FALLBACK] Audio uploaded ({Path(file_path).name}), transcription error: {exc}", "manual"

    return (
        f"[MOCK/DEMO TRANSCRIPT for {Path(file_path).name}] "
        "Speaker 1: Let's finalize the Q3 deliverables and send the updated proposal by Friday. "
        "Speaker 2: Agreed. I will prepare the client summary and schedule a follow-up.",
        "mock_whisper",
    )
