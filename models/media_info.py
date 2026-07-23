from dataclasses import dataclass, field
from typing import Optional


@dataclass
class MediaInfo:
    """Structured, normalized representation of a video file's metadata."""

    # --- Core video properties ---
    codec: str
    codec_long_name: str
    profile: str
    level: str
    width: int
    height: int
    aspect_ratio: str
    fps: float
    avg_fps: float
    duration: float
    frames: int

    # --- Advanced video properties ---
    pix_fmt: str
    bit_depth: int
    chroma_subsampling: str
    color_space: str
    color_primaries: str
    color_transfer: str
    has_b_frames: int
    encoder: str

    # --- Container / file properties ---
    container: str
    container_long: str
    size: int
    bitrate: int

    # --- Audio properties (optional, "-" / 0 when no audio track) ---
    audio_codec: str = "-"
    audio_channels: int = 0
    audio_sample_rate: int = 0
    audio_bitrate: int = 0
