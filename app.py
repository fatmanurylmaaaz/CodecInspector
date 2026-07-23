"""
CodecInspector — terminal demo.

Runs the full analysis pipeline against a sample video: metadata
extraction, quality scoring, recommendation, thumbnail generation,
H.265 transcoding and before/after comparison. Useful as a quick
smoke test or a CLI-only walkthrough of what the dashboard does.
"""

from services.analyzer import VideoAnalyzerService
from services.thumbnail import ThumbnailService
from services.transcoder import TranscoderService
from services.compare import CompareService
from utils.formatter import format_size, format_bitrate, format_duration

VIDEO_PATH = "sample_videos/sample_h264.mp4"


def main():
    # This single call runs FFprobe, parses every metadata field, and
    # scores the video — this is most of what the project actually does.
    result = VideoAnalyzerService.analyze(VIDEO_PATH)
    info = result["info"]
    score = result["score"]

    print("\n========== VIDEO ==========\n")
    print(f"Codec       : {info.codec} ({info.profile}, Level {info.level})")
    print(f"Resolution  : {info.width} x {info.height} ({info.aspect_ratio})")
    print(f"FPS         : {info.fps}")
    print(f"Frames      : {info.frames}")
    print(f"Duration    : {format_duration(info.duration)}")

    print("\n========== ADVANCED ==========\n")
    print(f"Pixel Format: {info.pix_fmt}")
    print(f"Chroma      : {info.chroma_subsampling}")
    print(f"Bit Depth   : {info.bit_depth}-bit")
    print(f"Color Space : {info.color_space}")
    print(f"Encoder     : {info.encoder}")
    print(f"B-Frames    : {info.has_b_frames}")

    print("\n========== FILE ==========\n")
    print(f"Container   : {info.container}")
    print(f"Size        : {format_size(info.size)}")
    print(f"Bitrate     : {format_bitrate(info.bitrate)}")

    print("\n========== SCORE ==========\n")
    print(f"Overall Score: {score['overall']}/100")
    for level, label in score["badges"]:
        icon = {"good": "✔", "warn": "⚠", "bad": "✘"}[level]
        print(f"  {icon} {label}")

    print(f"\nRecommendation: {result['recommendation']}")

    thumbnail = ThumbnailService.generate(VIDEO_PATH, "thumbnails/sample.jpg")
    print(f"\nThumbnail generated: {thumbnail}")

    converted = TranscoderService.convert_to_h265(VIDEO_PATH, "reports/sample_h265.mp4")
    print(f"H265 generated: {converted}")

    comparison = CompareService.compare(VIDEO_PATH, converted)

    print("\n========== COMPARISON ==========\n")
    for key, value in comparison.items():
        print(f"{key:<12}: {value['old']}   --->   {value['new']}")


if __name__ == "__main__":
    main()
