import logging

from app.integrations.openai_client import get_llm_client

logger = logging.getLogger("app.processors.image")

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


def is_image(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower()
    return f".{ext}" in SUPPORTED_EXTENSIONS


async def process_image(file_bytes: bytes, filename: str) -> str:
    """Convert image to text description via GPT-4o-mini vision, then return text for embedding."""
    llm = get_llm_client()
    description = await llm.describe_image(file_bytes, filename)
    if not description:
        raise ValueError(f"Failed to generate description for image: {filename}")
    logger.info(f"Image '{filename}' described: {len(description)} chars")
    return description
