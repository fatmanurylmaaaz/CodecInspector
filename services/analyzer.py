"""
Facade service: runs ffprobe, parses metadata, computes the Overall Score
and Recommendation in a single call. Used by app.py, dashboard.py and
batch_dashboard.py so the same analysis logic isn't duplicated.
"""

from utils.ffprobe_utils import analyze_video
from utils.metadata import extract_video_info
from services.score import ScoreService
from services.recommendation import RecommendationService


class VideoAnalyzerService:

    @staticmethod
    def analyze(video_path: str) -> dict:
        raw_metadata = analyze_video(str(video_path))
        info = extract_video_info(raw_metadata)
        score = ScoreService.evaluate(info)
        recommendation = RecommendationService.recommend(info, score)

        return {
            "info": info,
            "score": score,
            "recommendation": recommendation,
            "raw": raw_metadata,
        }
