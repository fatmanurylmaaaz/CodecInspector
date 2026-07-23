"""
H.264 -> H.265 (HEVC) transcoding using ffmpeg.
"""

import subprocess
from pathlib import Path

from config import FFMPEG_PATH


class TranscoderError(RuntimeError):
    pass


class TranscoderService:

    @staticmethod
    def convert_to_h265(input_video, output_video, crf: int = 28, preset: str = "medium") -> Path:
        output_video = Path(output_video)
        output_video.parent.mkdir(parents=True, exist_ok=True)

        command = [
            FFMPEG_PATH,
            "-y",
            "-i", str(input_video),
            "-c:v", "libx265",
            "-preset", preset,
            "-crf", str(crf),
            "-c:a", "copy",
            str(output_video),
        ]

        try:
            subprocess.run(command, check=True, capture_output=True, text=True)
        except FileNotFoundError as exc:
            raise TranscoderError(
                f"ffmpeg binary not found ('{FFMPEG_PATH}'). Install FFmpeg first."
            ) from exc
        except subprocess.CalledProcessError as exc:
            raise TranscoderError(f"Transcoding failed: {exc.stderr.strip()}") from exc

        return output_video
