import streamlit as st
from pathlib import Path
import pandas as pd

from services.analyzer import VideoAnalyzerService
from services.thumbnail import ThumbnailService, ThumbnailError
from services.transcoder import TranscoderService, TranscoderError
from services.compare import CompareService
from services.report import ReportService
from services.pdf_report import PDFReportService
from services.csv_export import CSVExportService
from services.json_export import JSONExportService
from utils.formatter import format_size, format_bitrate, format_duration

from config import TEMP_DIR, REPORT_DIR


# ----------------------------------------------------
# Page setup
# ----------------------------------------------------

st.set_page_config(
    page_title="CodecInspector",
    page_icon="🎬",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 2rem; }
    div[data-testid="stFileUploaderDropzone"] {
        border: 2px dashed #38bdf8;
        border-radius: 14px;
        background: rgba(56, 189, 248, 0.06);
    }
    .score-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 600;
        margin: 2px 4px 2px 0;
    }
    .badge-good { background: rgba(34,197,94,0.15); color: #16a34a; }
    .badge-warn { background: rgba(245,158,11,0.15); color: #b45309; }
    .badge-bad  { background: rgba(239,68,68,0.15); color: #dc2626; }
    .score-big {
        font-size: 46px;
        font-weight: 800;
        line-height: 1;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🎬 CodecInspector")
st.caption("Video Codec Analyzer, Quality Scorer & HEVC Transcoder")


def render_score_card(score: dict, recommendation: str):
    color = "#16a34a" if score["overall"] >= 80 else "#d97706" if score["overall"] >= 55 else "#dc2626"

    st.markdown(
        f"""
        <div class="score-big" style="color:{color}">{score['overall']}<span style="font-size:18px;color:#94a3b8;">/100</span></div>
        """,
        unsafe_allow_html=True,
    )

    badge_class = {"good": "badge-good", "warn": "badge-warn", "bad": "badge-bad"}
    badge_icon = {"good": "✔", "warn": "⚠", "bad": "✘"}

    badges_html = "".join(
        f'<span class="score-badge {badge_class[level]}">{badge_icon[level]} {label}</span>'
        for level, label in score["badges"]
    )

    st.markdown(badges_html, unsafe_allow_html=True)
    st.info(f"💡 **Recommendation:** {recommendation}")


BADGE_ICON = {"good": "✔", "warn": "⚠", "bad": "✘"}


# ----------------------------------------------------
# Upload
# ----------------------------------------------------

uploaded_file = st.file_uploader(
    "📂 Drag & drop a video here, or click to browse",
    type=["mp4", "mov", "avi", "mkv", "webm", "flv", "m4v"],
)

if uploaded_file is None:
    st.info("👆 Select a video to analyze — metadata, quality score and HEVC conversion will appear here.")
    st.stop()


# ----------------------------------------------------
# Save upload to temp
# ----------------------------------------------------

video_path = TEMP_DIR / uploaded_file.name

with open(video_path, "wb") as f:
    f.write(uploaded_file.read())


# ----------------------------------------------------
# Analyze
# ----------------------------------------------------

with st.spinner("Analyzing video with FFprobe..."):
    result = VideoAnalyzerService.analyze(str(video_path))

info = result["info"]
score = result["score"]
recommendation = result["recommendation"]
raw_metadata = result["raw"]


# ----------------------------------------------------
# Thumbnail
# ----------------------------------------------------

try:
    thumbnail_path = ThumbnailService.generate(video_path, TEMP_DIR / "thumbnail.jpg")
except ThumbnailError as exc:
    thumbnail_path = None
    st.warning(str(exc))


# ----------------------------------------------------
# Layout
# ----------------------------------------------------

left, right = st.columns([1, 2])


# ====================================================
# LEFT
# ====================================================

with left:

    if thumbnail_path:
        st.image(str(thumbnail_path), use_container_width=True)

    st.divider()
    st.subheader("🏆 Overall Score")
    render_score_card(score, recommendation)

    st.divider()
    st.subheader("⬇️ Export")

    export_c1, export_c2 = st.columns(2)

    with export_c1:
        json_path = JSONExportService.export(raw_metadata, TEMP_DIR / "metadata.json")
        with open(json_path, "rb") as f:
            st.download_button(
                "🧾 JSON",
                data=f,
                file_name="metadata.json",
                mime="application/json",
                use_container_width=True,
            )

    with export_c2:
        csv_row = {
            "video": uploaded_file.name,
            "codec": info.codec,
            "profile": info.profile,
            "resolution": f"{info.width}x{info.height}",
            "fps": info.fps,
            "duration_sec": info.duration,
            "bitrate_bps": info.bitrate,
            "size_bytes": info.size,
            "score": score["overall"],
            "recommendation": recommendation,
        }
        csv_path = CSVExportService.export([csv_row], TEMP_DIR / "analysis.csv")
        with open(csv_path, "rb") as f:
            st.download_button(
                "📊 CSV",
                data=f,
                file_name="CodecInspector_analysis.csv",
                mime="text/csv",
                use_container_width=True,
            )

    st.divider()
    st.subheader("🎞 Video Transcoding")

    crf = st.slider("Quality (CRF — lower = better quality, larger file)", 18, 32, 28)

    if st.button("🔄 Convert To H265", use_container_width=True, type="primary"):

        output_video = REPORT_DIR / "output_h265.mp4"

        try:
            with st.spinner("Transcoding to H.265... this can take a moment."):
                TranscoderService.convert_to_h265(video_path, output_video, crf=crf)
        except TranscoderError as exc:
            st.error(str(exc))
            st.stop()

        st.success("✅ Conversion complete.")

        comparison = CompareService.compare(video_path, output_video)
        converted_result = VideoAnalyzerService.analyze(str(output_video))
        converted_score = converted_result["score"]

        bitrate_saving = comparison["Bitrate"]["saving"]
        size_saving = comparison["Size"]["saving"]

        st.subheader("📈 Compression Summary")

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric("Bitrate Saving", f"%{bitrate_saving}")
        with c2:
            st.metric("Size Saving", f"%{size_saving}")
        with c3:
            st.metric(
                "New Score",
                converted_score["overall"],
                delta=converted_score["overall"] - score["overall"],
            )

        st.divider()
        st.subheader("📊 Comparison")

        table = []
        for key, value in comparison.items():
            saving = f"%{value['saving']}" if "saving" in value else "-"
            table.append({
                "Property": key,
                "Original": value["old"],
                "H265": value["new"],
                "Saving": saving,
            })

        st.dataframe(pd.DataFrame(table), use_container_width=True, hide_index=True)

        # ----------------------------------------------------
        # Reports (HTML + PDF + CSV) for the conversion result
        # ----------------------------------------------------

        report_original = {k: v["old"] for k, v in comparison.items()}
        report_converted = {k: v["new"] for k, v in comparison.items()}

        html_report_path = ReportService.generate(
            report_original, report_converted, REPORT_DIR / "report.html",
            score_data=converted_score, recommendation=converted_result["recommendation"],
        )

        pdf_report_path = PDFReportService.generate(
            report_original, report_converted, REPORT_DIR / "report.pdf",
            score_data=converted_score,
            recommendation=converted_result["recommendation"],
            thumbnail_path=str(thumbnail_path) if thumbnail_path else None,
        )

        comparison_csv_path = CSVExportService.export(
            table, REPORT_DIR / "comparison.csv"
        )

        st.success("📄 HTML, PDF and CSV reports generated.")

        dl1, dl2, dl3, dl4 = st.columns(4)

        with dl1:
            with open(output_video, "rb") as video:
                st.download_button(
                    "⬇️ H265 Video", data=video, file_name="output_h265.mp4",
                    mime="video/mp4", use_container_width=True,
                )

        with dl2:
            with open(html_report_path, "rb") as file:
                st.download_button(
                    "📄 HTML Report", data=file, file_name="CodecInspector_Report.html",
                    mime="text/html", use_container_width=True,
                )

        with dl3:
            with open(pdf_report_path, "rb") as file:
                st.download_button(
                    "📕 PDF Report", data=file, file_name="CodecInspector_Report.pdf",
                    mime="application/pdf", use_container_width=True,
                )

        with dl4:
            with open(comparison_csv_path, "rb") as file:
                st.download_button(
                    "📊 Comparison CSV", data=file, file_name="CodecInspector_comparison.csv",
                    mime="text/csv", use_container_width=True,
                )


# ====================================================
# RIGHT
# ====================================================

with right:

    st.subheader("📋 Video Information")

    c1, c2 = st.columns(2)

    with c1:
        st.metric("Codec", info.codec)
        st.metric("Resolution", f"{info.width} x {info.height}")
        st.metric("FPS", info.fps)
        st.metric("Duration", format_duration(info.duration))

    with c2:
        st.metric("Frames", info.frames)
        st.metric("Bitrate", format_bitrate(info.bitrate))
        st.metric("Size", format_size(info.size))
        st.metric("Container", info.container)

    st.divider()
    st.subheader("🔬 Advanced Metadata")

    adv_c1, adv_c2, adv_c3 = st.columns(3)

    with adv_c1:
        st.markdown(f"**Profile**  \n{info.profile}")
        st.markdown(f"**Level**  \n{info.level}")
        st.markdown(f"**Pixel Format**  \n{info.pix_fmt}")

    with adv_c2:
        st.markdown(f"**Chroma Subsampling**  \n{info.chroma_subsampling}")
        st.markdown(f"**Bit Depth**  \n{info.bit_depth}-bit")
        st.markdown(f"**Aspect Ratio**  \n{info.aspect_ratio}")

    with adv_c3:
        st.markdown(f"**Color Space**  \n{info.color_space}")
        st.markdown(f"**Encoder**  \n{info.encoder}")
        st.markdown(f"**B-Frames**  \n{info.has_b_frames}")

    if info.audio_codec != "-":
        st.divider()
        st.subheader("🔊 Audio Stream")

        au_c1, au_c2, au_c3 = st.columns(3)
        with au_c1:
            st.markdown(f"**Codec**  \n{info.audio_codec}")
        with au_c2:
            st.markdown(f"**Channels**  \n{info.audio_channels}")
        with au_c3:
            st.markdown(f"**Sample Rate**  \n{info.audio_sample_rate} Hz")
