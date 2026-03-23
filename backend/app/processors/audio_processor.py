import logging

from app.integrations.openai_client import get_llm_client

logger = logging.getLogger("app.processors.audio")

SUPPORTED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".webm", ".ogg"}


def is_audio(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower()
    return f".{ext}" in SUPPORTED_EXTENSIONS


async def process_audio(file_bytes: bytes, filename: str) -> str:
    """Transcribe audio via Whisper, return text for embedding."""
    llm = get_llm_client()
    transcript = await llm.transcribe_audio(file_bytes, filename)
    if not transcript:
        raise ValueError(f"Failed to transcribe audio: {filename}")
    logger.info(f"Audio '{filename}' transcribed: {len(transcript)} chars")
    return transcript
