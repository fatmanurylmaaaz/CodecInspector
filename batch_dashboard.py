import streamlit as st
import pandas as pd
from pathlib import Path

from services.batch_analyzer import BatchAnalyzerService
from services.csv_export import CSVExportService
from config import VIDEO_DIR, REPORT_DIR

st.set_page_config(
    page_title="CodecInspector — Batch Analyzer",
    page_icon="🎥",
    layout="wide",
)

st.title("🎥 Batch Video Analyzer")
st.caption("Analyze every video in a folder at once, export to CSV, and bulk-convert to H.265.")

folder_input = st.text_input("📁 Folder to scan", value=str(VIDEO_DIR))
folder = Path(folder_input)

videos = BatchAnalyzerService.scan_folder(folder)

if len(videos) == 0:
    st.warning(f"No video files found in `{folder}`.")
    st.stop()

st.success(f"Found {len(videos)} video(s) in `{folder}`.")

# ----------------------------------------------------
# Analyze all videos
# ----------------------------------------------------

table = []
results_by_path = {}

progress = st.progress(0, text="Analyzing videos...")

for i, video in enumerate(videos):
    try:
        result = BatchAnalyzerService.analyze_file(video)
        results_by_path[str(video)] = result
        table.append(BatchAnalyzerService.build_row(video, result))
    except Exception as exc:
        table.append({"Video": video.name, "Codec": "ERROR", "Recommendation": str(exc)})

    progress.progress((i + 1) / len(videos), text=f"Analyzed {i + 1}/{len(videos)}")

progress.empty()

df = pd.DataFrame(table)

st.dataframe(df, use_container_width=True, hide_index=True)

# ----------------------------------------------------
# CSV export of the batch analysis
# ----------------------------------------------------

csv_path = CSVExportService.export(table, REPORT_DIR / "batch_analysis.csv")

with open(csv_path, "rb") as f:
    st.download_button(
        "📊 Download Batch Analysis (CSV)",
        data=f,
        file_name="CodecInspector_batch_analysis.csv",
        mime="text/csv",
    )

st.divider()

# ----------------------------------------------------
# Batch transcode to H.265 + aggregate savings
# ----------------------------------------------------

st.subheader("🔁 Batch Convert to H.265")

crf = st.slider("Quality (CRF)", 18, 32, 28)

if st.button("🚀 Convert All Videos To H265", type="primary"):

    output_dir = REPORT_DIR / "batch_h265"

    with st.spinner(f"Converting {len(videos)} video(s) to H.265..."):
        batch_result = BatchAnalyzerService.transcode_batch(videos, output_dir, crf=crf)

    st.success("✅ Batch conversion complete.")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("Total Original Size", f"{batch_result['total_original_size'] / 1_000_000:.2f} MB")
    with c2:
        st.metric("Total Converted Size", f"{batch_result['total_converted_size'] / 1_000_000:.2f} MB")
    with c3:
        st.metric("Total Space Saved", f"%{batch_result['total_saving_pct']}")

    st.dataframe(pd.DataFrame(batch_result["rows"]), use_container_width=True, hide_index=True)

    batch_csv_path = CSVExportService.export(batch_result["rows"], REPORT_DIR / "batch_conversion.csv")

    with open(batch_csv_path, "rb") as f:
        st.download_button(
            "📊 Download Conversion Summary (CSV)",
            data=f,
            file_name="CodecInspector_batch_conversion.csv",
            mime="text/csv",
        )
