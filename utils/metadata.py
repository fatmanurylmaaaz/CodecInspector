"""
Turns raw ffprobe JSON output into a clean, normalized MediaInfo object.
"""

import math

from models.media_info import MediaInfo


def calculate_fps(fps_string: str) -> float:
    """
    FFprobe returns frame rates as a fraction string, e.g. '30/1' or '30000/1001'.
    This converts that into a rounded float.
    """

    try:
        numerator, denominator = fps_string.split("/")
        denominator = float(denominator)

        if denominator == 0:
            return 0.0

        return round(float(numerator) / denominator, 2)
    except (ValueError, AttributeError):
        return 0.0


def _bit_depth_from_pix_fmt(pix_fmt: str) -> int:
    """Best-effort bit depth detection from the pixel format name."""

    pix_fmt = (pix_fmt or "").lower()

    for depth in (16, 12, 10, 9):
        if str(depth) in pix_fmt:
            return depth

    return 8


def _chroma_subsampling_from_pix_fmt(pix_fmt: str) -> str:
    """Maps common pixel formats to their chroma subsampling notation."""

    pix_fmt = (pix_fmt or "").lower()

    mapping = {
        "444": "4:4:4",
        "422": "4:2:2",
        "440": "4:4:0",
        "420": "4:2:0",
        "411": "4:1:1",
        "410": "4:1:0",
    }

    for key, value in mapping.items():
        if key in pix_fmt:
            return value

    if "gray" in pix_fmt or "monochrome" in pix_fmt:
        return "Monochrome"

    return "Unknown"


def _format_level(level) -> str:
    """FFprobe reports codec level as an int, e.g. 40 -> '4.0', 51 -> '5.1'."""

    try:
        level = int(level)
    except (TypeError, ValueError):
        return "-"

    if level <= 0:
        return "-"

    return f"{level / 10:.1f}"


def _aspect_ratio(video_stream: dict) -> str:
    """Prefers the display_aspect_ratio reported by ffprobe, falls back to GCD."""

    dar = video_stream.get("display_aspect_ratio")

    if dar and dar not in ("0:1", "N/A"):
        return dar

    width = video_stream.get("width", 0)
    height = video_stream.get("height", 0)

    if not width or not height:
        return "-"

    divisor = math.gcd(width, height)

    return f"{width // divisor}:{height // divisor}"


def _estimate_frames(video_stream: dict, duration: float, fps: float) -> int:
    """Some containers (e.g. certain .mkv/.webm files) omit nb_frames."""

    nb_frames = video_stream.get("nb_frames")

    if nb_frames not in (None, "N/A"):
        try:
            return int(nb_frames)
        except ValueError:
            pass

    return int(round(duration * fps)) if duration and fps else 0


def _stream_bitrate(video_stream: dict, format_info: dict) -> int:
    """Falls back to the container-level bitrate if the stream doesn't report one."""

    bit_rate = video_stream.get("bit_rate")

    if bit_rate not in (None, "N/A"):
        try:
            return int(bit_rate)
        except ValueError:
            pass

    try:
        return int(format_info.get("bit_rate", 0))
    except ValueError:
        return 0


def _find_encoder(video_stream: dict, format_info: dict) -> str:
    encoder = video_stream.get("tags", {}).get("encoder")

    if not encoder:
        encoder = format_info.get("tags", {}).get("encoder")

    return encoder or "Unknown"


def extract_video_info(metadata: dict) -> MediaInfo:
    video_stream = None
    audio_stream = None

    for stream in metadata.get("streams", []):
        if stream.get("codec_type") == "video" and video_stream is None:
            video_stream = stream
        elif stream.get("codec_type") == "audio" and audio_stream is None:
            audio_stream = stream

    if video_stream is None:
        raise ValueError("No video stream found in this file.")

    format_info = metadata.get("format", {})

    duration = float(format_info.get("duration", 0) or 0)
    fps = calculate_fps(video_stream.get("r_frame_rate", "0/1"))
    avg_fps = calculate_fps(video_stream.get("avg_frame_rate", "0/1"))
    pix_fmt = video_stream.get("pix_fmt", "-")

    audio_codec = "-"
    audio_channels = 0
    audio_sample_rate = 0
    audio_bitrate = 0

    if audio_stream is not None:
        audio_codec = audio_stream.get("codec_name", "-").upper()
        audio_channels = int(audio_stream.get("channels", 0) or 0)
        try:
            audio_sample_rate = int(audio_stream.get("sample_rate", 0) or 0)
        except ValueError:
            audio_sample_rate = 0
        try:
            audio_bitrate = int(audio_stream.get("bit_rate", 0) or 0)
        except (ValueError, TypeError):
            audio_bitrate = 0

    return MediaInfo(
        codec=video_stream.get("codec_name", "unknown").upper(),
        codec_long_name=video_stream.get("codec_long_name", "-"),
        profile=video_stream.get("profile", "-"),
        level=_format_level(video_stream.get("level")),
        width=int(video_stream.get("width", 0)),
        height=int(video_stream.get("height", 0)),
        aspect_ratio=_aspect_ratio(video_stream),
        fps=fps,
        avg_fps=avg_fps,
        duration=duration,
        frames=_estimate_frames(video_stream, duration, fps),
        pix_fmt=pix_fmt,
        bit_depth=_bit_depth_from_pix_fmt(pix_fmt),
        chroma_subsampling=_chroma_subsampling_from_pix_fmt(pix_fmt),
        color_space=video_stream.get("color_space", "Unknown") or "Unknown",
        color_primaries=video_stream.get("color_primaries", "Unknown") or "Unknown",
        color_transfer=video_stream.get("color_transfer", "Unknown") or "Unknown",
        has_b_frames=int(video_stream.get("has_b_frames", 0) or 0),
        encoder=_find_encoder(video_stream, format_info),
        container=format_info.get("format_name", "-"),
        container_long=format_info.get("format_long_name", "-"),
        size=int(format_info.get("size", 0) or 0),
        bitrate=_stream_bitrate(video_stream, format_info),
        audio_codec=audio_codec,
        audio_channels=audio_channels,
        audio_sample_rate=audio_sample_rate,
        audio_bitrate=audio_bitrate,
    )
