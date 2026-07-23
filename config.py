"""
Central configuration for CodecInspector.

FFmpeg / FFprobe paths are resolved automatically so the project works
out of the box on Windows, macOS and Linux:

1. Environment variables (CODECINSPECTOR_FFMPEG / CODECINSPECTOR_FFPROBE)
2. Binaries available on the system PATH (shutil.which)
3. Common Windows install location (C:\\ffmpeg\\bin)

If none of the above is found, the raw binary name is returned so that
subprocess raises a clear "file not found" error instead of failing silently.
"""

import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _resolve_binary(env_var: str, default_name: str) -> str:
    env_value = os.environ.get(env_var)
    if env_value:
        return env_value

    found = shutil.which(default_name)
    if found:
        return found

    windows_default = Path(f"C:/ffmpeg/bin/{default_name}.exe")
    if windows_default.exists():
        return str(windows_default)

    return default_name


FFMPEG_PATH = _resolve_binary("CODECINSPECTOR_FFMPEG", "ffmpeg")
FFPROBE_PATH = _resolve_binary("CODECINSPECTOR_FFPROBE", "ffprobe")

THUMBNAIL_DIR = BASE_DIR / "thumbnails"
REPORT_DIR = BASE_DIR / "reports"
VIDEO_DIR = BASE_DIR / "sample_videos"
TEMP_DIR = BASE_DIR / "temp"

# Supported video extensions for batch analysis / uploads
VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".flv", ".m4v", ".ts"}

for _dir in (THUMBNAIL_DIR, REPORT_DIR, VIDEO_DIR, TEMP_DIR):
    _dir.mkdir(parents=True, exist_ok=True)
