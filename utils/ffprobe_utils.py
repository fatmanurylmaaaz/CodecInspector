"""
Thin wrapper around the `ffprobe` CLI tool.
"""

import json
import subprocess

from config import FFPROBE_PATH


class FFprobeError(RuntimeError):
    """Raised when ffprobe cannot analyze a given file."""


def analyze_video(video_path: str) -> dict:
    """
    Run ffprobe on a video file and return the parsed JSON metadata
    (both `format` and `streams` sections).
    """

    command = [
        FFPROBE_PATH,
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
        )
    except FileNotFoundError as exc:
        raise FFprobeError(
            f"ffprobe binary not found ('{FFPROBE_PATH}'). "
            "Install FFmpeg or set the CODECINSPECTOR_FFPROBE environment variable."
        ) from exc
    except subprocess.CalledProcessError as exc:
        raise FFprobeError(
            f"ffprobe failed to analyze '{video_path}': {exc.stderr.strip()}"
        ) from exc

    return json.loads(result.stdout)
