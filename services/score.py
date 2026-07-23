"""
Overall Score engine.

Produces a single 0-100 quality/efficiency score for a video, plus a
breakdown and a set of good/warning/bad badges, based on:

  - Codec modernity        (45% weight)
  - Bitrate efficiency      (35% weight)  -> bits-per-pixel
  - File size efficiency    (20% weight)  -> MB per minute
"""

from models.media_info import MediaInfo


class ScoreService:

    CODEC_SCORES = {
        "av1": 100,
        "hevc": 98,
        "h265": 98,
        "vp9": 92,
        "h264": 82,
        "avc": 82,
        "vp8": 60,
        "mpeg4": 50,
        "mpeg2video": 28,
        "mpeg2": 28,
        "mjpeg": 18,
        "wmv3": 25,
    }

    MODERN_CODECS = {"hevc", "h265", "av1", "vp9"}
    STREAMING_FRIENDLY_CODECS = {"h264", "avc", "hevc", "h265", "vp9", "av1"}
    STREAMING_FRIENDLY_CONTAINERS = ("mp4", "mov", "m4v", "webm")

    @staticmethod
    def _codec_score(codec: str) -> int:
        return ScoreService.CODEC_SCORES.get(codec.lower(), 40)

    @staticmethod
    def _bits_per_pixel(info: MediaInfo) -> float:
        pixels = info.width * info.height
        fps = info.fps or info.avg_fps

        if pixels <= 0 or fps <= 0:
            return 0.0

        return info.bitrate / (pixels * fps)

    @staticmethod
    def _bitrate_score(info: MediaInfo) -> int:
        bpp = ScoreService._bits_per_pixel(info)

        if bpp <= 0:
            return 50
        if bpp <= 0.05:
            return 100
        if bpp <= 0.10:
            return 90
        if bpp <= 0.15:
            return 75
        if bpp <= 0.25:
            return 55
        if bpp <= 0.40:
            return 40

        return 25

    @staticmethod
    def _size_score(info: MediaInfo) -> int:
        minutes = info.duration / 60 if info.duration else 0

        if minutes <= 0:
            return 50

        mb_per_minute = (info.size / 1_000_000) / minutes

        if mb_per_minute <= 15:
            return 100
        if mb_per_minute <= 30:
            return 85
        if mb_per_minute <= 60:
            return 65
        if mb_per_minute <= 100:
            return 45

        return 25

    @staticmethod
    def _is_streaming_ready(info: MediaInfo) -> bool:
        codec_ok = info.codec.lower() in ScoreService.STREAMING_FRIENDLY_CODECS
        container_ok = any(
            fmt in (info.container or "").lower()
            for fmt in ScoreService.STREAMING_FRIENDLY_CONTAINERS
        )

        return codec_ok and container_ok

    @staticmethod
    def evaluate(info: MediaInfo) -> dict:
        codec_score = ScoreService._codec_score(info.codec)
        bitrate_score = ScoreService._bitrate_score(info)
        size_score = ScoreService._size_score(info)

        overall = round(
            codec_score * 0.45 + bitrate_score * 0.35 + size_score * 0.20
        )

        badges = []

        if codec_score >= 85:
            badges.append(("good", f"Good Codec ({info.codec})"))
        elif codec_score <= 40:
            badges.append(("bad", f"Outdated Codec ({info.codec})"))
        else:
            badges.append(("warn", f"Average Codec ({info.codec})"))

        if bitrate_score >= 85:
            badges.append(("good", "Efficient Bitrate"))
        elif bitrate_score <= 45:
            badges.append(("bad", "High Bitrate"))
        else:
            badges.append(("warn", "Moderate Bitrate"))

        if size_score >= 85:
            badges.append(("good", "Small File Size"))
        elif size_score <= 45:
            badges.append(("bad", "Very Large File"))
        else:
            badges.append(("warn", "Average File Size"))

        streaming_ready = ScoreService._is_streaming_ready(info)
        badges.append(
            ("good", "Streaming Ready")
            if streaming_ready
            else ("warn", "Not Ideal For Streaming")
        )

        return {
            "overall": overall,
            "codec_score": codec_score,
            "bitrate_score": bitrate_score,
            "size_score": size_score,
            "streaming_ready": streaming_ready,
            "badges": badges,
        }
