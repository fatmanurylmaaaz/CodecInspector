"""
Recommendation engine.

Combines codec type and the Overall Score to produce a short,
human-readable recommendation (used by both the single-file dashboard
and the batch analyzer).
"""

from models.media_info import MediaInfo
from services.score import ScoreService

LEGACY_CODECS = {"mpeg2video", "mpeg2", "mpeg4", "mjpeg", "wmv3"}
MODERN_CODECS = {"hevc", "h265", "av1"}


class RecommendationService:

    @staticmethod
    def recommend(info: MediaInfo, score: dict = None) -> str:
        codec = info.codec.lower()

        if score is None:
            score = ScoreService.evaluate(info)

        if codec in MODERN_CODECS:
            if score["overall"] >= 80:
                return "✅ Already optimized"
            return "ℹ️ Modern codec — bitrate could still be tuned"

        if codec in ("h264", "avc"):
            if score["bitrate_score"] < 60:
                return "🔁 Convert to HEVC (H.265) to cut bitrate further"
            return "✅ Good — HEVC conversion optional for extra savings"

        if codec in ("vp8", "vp9"):
            return "ℹ️ Consider AV1 for best long-term efficiency"

        if codec in LEGACY_CODECS:
            return "🔁 Convert to HEVC (H.265) — legacy codec detected"

        return "ℹ️ Unrecognized codec — manual review recommended"

    @staticmethod
    def recommend_by_codec(codec: str) -> str:
        """Lightweight fallback when only a codec name is available (no full MediaInfo)."""

        codec = codec.lower()

        if codec in MODERN_CODECS:
            return "⭐ Excellent"
        if codec in ("h264", "avc"):
            return "✅ Good"
        if codec in ("mpeg2video", "mpeg2"):
            return "⚠️ Convert to H265"
        if codec == "mjpeg":
            return "❌ Legacy Codec"

        return "ℹ️ Unknown"
