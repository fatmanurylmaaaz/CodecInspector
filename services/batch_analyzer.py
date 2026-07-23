"""
Shared logic for the Batch Analyzer page: scans a folder of videos,
analyzes each one, and can bulk-transcode the whole batch to H.265.
"""

from pathlib import Path
from typing import List

from config import VIDEO_EXTENSIONS
from services.analyzer import VideoAnalyzerService
from services.transcoder import TranscoderService
from services.compare import CompareService
from utils.formatter import format_size, format_bitrate, format_duration


class BatchAnalyzerService:

    @staticmethod
    def scan_folder(folder) -> List[Path]:
        folder = Path(folder)

        if not folder.exists():
            return []

        return sorted(
            p for p in folder.glob("*")
            if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS
        )

    @staticmethod
    def analyze_file(video_path) -> dict:
        return VideoAnalyzerService.analyze(str(video_path))

    @staticmethod
    def build_row(video_path, result: dict) -> dict:
        info = result["info"]
        score = result["score"]

        return {
            "Video": Path(video_path).name,
            "Codec": info.codec,
            "Profile": info.profile,
            "Resolution": f"{info.width}x{info.height}",
            "FPS": info.fps,
            "Duration": format_duration(info.duration),
            "Bitrate": format_bitrate(info.bitrate),
            "Size": format_size(info.size),
            "Score": score["overall"],
            "Recommendation": result["recommendation"],
        }

    @staticmethod
    def transcode_batch(video_paths: List[Path], output_dir, crf: int = 28):
        """
        Converts every video in the batch to H.265 and returns a per-file
        comparison plus aggregate size/bitrate savings across the whole batch.
        """

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        rows = []
        total_original_size = 0
        total_converted_size = 0

        for video_path in video_paths:
            video_path = Path(video_path)
            output_path = output_dir / f"{video_path.stem}_h265.mp4"

            TranscoderService.convert_to_h265(video_path, output_path, crf=crf)

            comparison = CompareService.compare(video_path, output_path)

            original_size_bytes = Path(video_path).stat().st_size
            converted_size_bytes = Path(output_path).stat().st_size

            total_original_size += original_size_bytes
            total_converted_size += converted_size_bytes

            rows.append({
                "Video": video_path.name,
                "Original Codec": comparison["Codec"]["old"],
                "New Codec": comparison["Codec"]["new"],
                "Original Size": comparison["Size"]["old"],
                "New Size": comparison["Size"]["new"],
                "Size Saving %": comparison["Size"]["saving"],
                "Bitrate Saving %": comparison["Bitrate"]["saving"],
                "Output": str(output_path),
            })

        total_saving_pct = (
            round(((total_original_size - total_converted_size) / total_original_size) * 100, 2)
            if total_original_size else 0.0
        )

        return {
            "rows": rows,
            "total_original_size": total_original_size,
            "total_converted_size": total_converted_size,
            "total_saving_pct": total_saving_pct,
        }
