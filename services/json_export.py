"""
Raw FFprobe JSON export service ("metadata.json" download button).
"""

import json
from pathlib import Path
from typing import Union


class JSONExportService:

    @staticmethod
    def export(data: Union[dict, list], output_path: str) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        output_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        return output_path
