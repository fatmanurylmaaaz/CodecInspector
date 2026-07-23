"""
Compares two video files (typically: original vs. transcoded) across
codec, resolution, fps, duration, bitrate and size, and computes savings.
"""

from utils.ffprobe_utils import analyze_video
from utils.metadata import extract_video_info
from utils.formatter import format_size, format_bitrate, format_duration


class CompareService:

    @staticmethod
    def percentage(old_value, new_value) -> float:
        if not old_value:
            return 0.0

        return round(((old_value - new_value) / old_value) * 100, 2)

    @staticmethod
    def compare(video1, video2) -> dict:
        first = extract_video_info(analyze_video(str(video1)))
        second = extract_video_info(analyze_video(str(video2)))

        return {
            "Codec": {"old": first.codec, "new": second.codec},
            "Profile": {"old": first.profile, "new": second.profile},
            "Resolution": {
                "old": f"{first.width} x {first.height}",
                "new": f"{second.width} x {second.height}",
            },
            "FPS": {"old": first.fps, "new": second.fps},
            "Duration": {
                "old": format_duration(first.duration),
                "new": format_duration(second.duration),
            },
            "Bitrate": {
                "old": format_bitrate(first.bitrate),
                "new": format_bitrate(second.bitrate),
                "saving": CompareService.percentage(first.bitrate, second.bitrate),
            },
            "Size": {
                "old": format_size(first.size),
                "new": format_size(second.size),
                "saving": CompareService.percentage(first.size, second.size),
            },
        }

    @staticmethod
    def compare_info(first, second) -> dict:
        """Same as compare(), but takes already-extracted MediaInfo objects."""

        return {
            "Codec": {"old": first.codec, "new": second.codec},
            "Profile": {"old": first.profile, "new": second.profile},
            "Resolution": {
                "old": f"{first.width} x {first.height}",
                "new": f"{second.width} x {second.height}",
            },
            "FPS": {"old": first.fps, "new": second.fps},
            "Duration": {
                "old": format_duration(first.duration),
                "new": format_duration(second.duration),
            },
            "Bitrate": {
                "old": format_bitrate(first.bitrate),
                "new": format_bitrate(second.bitrate),
                "saving": CompareService.percentage(first.bitrate, second.bitrate),
            },
            "Size": {
                "old": format_size(first.size),
                "new": format_size(second.size),
                "saving": CompareService.percentage(first.size, second.size),
            },
        }
