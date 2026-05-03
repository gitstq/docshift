"""
CSV/TSV to Markdown converter.
Converts comma-separated and tab-separated values into Markdown tables.
"""

import csv
import io
from pathlib import Path
from typing import List, Optional

from .base import BaseConverter, ConversionResult
import time


class CSVConverter(BaseConverter):
    """Convert CSV and TSV files to Markdown tables."""

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            content = self._read_file(file_path)
            delimiter = "\t" if file_path.suffix.lower() == ".tsv" else ","

            # Detect delimiter automatically for CSV files
            if delimiter == ",":
                delimiter = self._detect_delimiter(content)

            reader = csv.reader(io.StringIO(content), delimiter=delimiter)
            rows: List[List[str]] = list(reader)

            if not rows:
                result = ConversionResult(
                    success=True,
                    content=self._build_metadata_header(file_path, rows=0)
                    + "*Empty CSV file*\n",
                    source_path=str(file_path),
                    source_format="csv",
                    conversion_time=time.time() - start,
                )
                return result

            # Filter out completely empty rows
            rows = [r for r in rows if any(cell.strip() for cell in r)]

            if not rows:
                result = ConversionResult(
                    success=True,
                    content=self._build_metadata_header(file_path, rows=0)
                    + "*No data rows found*\n",
                    source_path=str(file_path),
                    source_format="csv",
                    conversion_time=time.time() - start,
                )
                return result

            md_table = self._rows_to_markdown(rows)

            # Truncate very large tables for readability
            max_rows = 500
            note = ""
            if len(rows) > max_rows:
                md_table = self._rows_to_markdown(rows[:max_rows])
                note = f"\n\n> ⚠️ Table truncated: showing first {max_rows} of {len(rows)} rows.\n"

            full_content = self._build_metadata_header(
                file_path,
                rows=len(rows),
                columns=len(rows[0]) if rows else 0,
                delimiter=delimiter,
            ) + md_table + note

            return ConversionResult(
                success=True,
                content=full_content,
                source_path=str(file_path),
                source_format="csv",
                metadata={"rows": len(rows), "columns": len(rows[0]) if rows else 0},
                conversion_time=time.time() - start,
            )

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="csv",
                conversion_time=time.time() - start,
            )

    def _detect_delimiter(self, content: str) -> str:
        """Auto-detect CSV delimiter."""
        first_line = content.split("\n")[0] if content else ""
        delimiters = [",", ";", "|", "\t"]
        counts = {d: first_line.count(d) for d in delimiters}
        return max(counts, key=counts.get) if any(counts.values()) else ","

    def _rows_to_markdown(self, rows: List[List[str]]) -> str:
        """Convert rows to a Markdown table."""
        if not rows:
            return ""

        # Normalize column count
        max_cols = max(len(r) for r in rows)
        normalized = []
        for row in rows:
            normalized.append(row + [""] * (max_cols - len(row)))

        # Escape pipe characters in cells
        normalized = [
            [cell.replace("|", "\\|").strip() for cell in row]
            for row in normalized
        ]

        lines = []
        # Header row
        header = "| " + " | ".join(normalized[0]) + " |"
        lines.append(header)

        # Separator row
        separator = "| " + " | ".join(["---"] * max_cols) + " |"
        lines.append(separator)

        # Data rows
        for row in normalized[1:]:
            line = "| " + " | ".join(row) + " |"
            lines.append(line)

        return "\n".join(lines) + "\n"
