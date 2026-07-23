"""
CSV export service — used for both single-video and batch analysis exports.
"""

import csv
from pathlib import Path
from typing import List, Dict


class CSVExportService:

    @staticmethod
    def export(rows: List[Dict], output_path: str, fieldnames: List[str] = None) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if not rows:
            output_path.write_text("", encoding="utf-8")
            return output_path

        fieldnames = fieldnames or list(rows[0].keys())

        with open(output_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        return output_path
