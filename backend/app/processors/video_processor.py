import json
import logging
import subprocess
import tempfile
from pathlib import Path

from app.integrations.openai_client import get_llm_client

logger = logging.getLogger("app.processors.video")

SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
NUM_FRAMES = 3


def is_video(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower()
    return f".{ext}" in SUPPORTED_EXTENSIONS


def _get_duration(video_path: str) -> float:
    """Get video duration in seconds using ffprobe."""
    result = subprocess.run(
        [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_format", video_path,
        ],
        capture_output=True, text=True,
    )
    info = json.loads(result.stdout)
    return float(info.get("format", {}).get("duration", 10.0))


def _extract_frames(video_path: str, num_frames: int = NUM_FRAMES) -> list[bytes]:
    """Extract evenly-spaced frames from a video using ffmpeg."""
    duration = _get_duration(video_path)
    timestamps = [duration * (i + 1) / (num_frames + 1) for i in range(num_frames)]

    frames: list[bytes] = []
    for ts in timestamps:
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=True) as tmp:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-ss", str(ts), "-i", video_path,
                    "-frames:v", "1", "-q:v", "2", tmp.name,
                ],
                capture_output=True,
            )
            frame_path = Path(tmp.name)
            if frame_path.exists() and frame_path.stat().st_size > 0:
                frames.append(frame_path.read_bytes())

    return frames


async def process_video(file_bytes: bytes, filename: str) -> str:
    """Extract frames from video, describe each with vision, return combined text."""
    ext = filename.rsplit(".", 1)[-1].lower()
    suffix = f".{ext}" if ext in ("mp4", "mov", "avi", "mkv", "webm") else ".mp4"

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as tmp:
        tmp.write(file_bytes)
        tmp.flush()
        frames = _extract_frames(tmp.name, NUM_FRAMES)

    if not frames:
        raise ValueError(f"Failed to extract frames from video: {filename}")

    llm = get_llm_client()
    descriptions: list[str] = []
    for i, frame_bytes in enumerate(frames):
        frame_name = f"{filename}_frame_{i + 1}.jpg"
        desc = await llm.describe_image(frame_bytes, frame_name)
        if desc:
            descriptions.append(f"Frame {i + 1}: {desc}")

    if not descriptions:
        raise ValueError(f"Failed to describe any frames from video: {filename}")

    combined = f"[Video: {filename}] Video contains {len(descriptions)} analyzed frames.\n\n" + "\n\n".join(descriptions)
    logger.info(f"Video '{filename}' processed: {len(descriptions)} frames, {len(combined)} chars")
    return combined
