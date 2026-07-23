"""
Thumbnail extraction using ffmpeg.
"""

import subprocess
from pathlib import Path

from config import FFMPEG_PATH


class ThumbnailError(RuntimeError):
    pass


class ThumbnailService:

    @staticmethod
    def generate(video_path, output_path, second: float = 1) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        command = [
            FFMPEG_PATH,
            "-y",
            "-ss", str(second),
            "-i", str(video_path),
            "-frames:v", "1",
            str(output_path),
        ]

        try:
            subprocess.run(command, check=True, capture_output=True, text=True)
        except FileNotFoundError as exc:
            raise ThumbnailError(
                f"ffmpeg binary not found ('{FFMPEG_PATH}'). Install FFmpeg first."
            ) from exc
        except subprocess.CalledProcessError as exc:
            raise ThumbnailError(f"Thumbnail generation failed: {exc.stderr.strip()}") from exc

        return output_path
