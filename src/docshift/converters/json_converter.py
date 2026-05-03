"""
JSON to Markdown converter.
Converts JSON files into structured Markdown with proper formatting.
"""

import json
from pathlib import Path
from typing import Any

from .base import BaseConverter, ConversionResult
import time


class JSONConverter(BaseConverter):
    """Convert JSON files to Markdown."""

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            content = self._read_file(file_path)
            data = json.loads(content)

            md_content = self._build_metadata_header(
                file_path,
                type=self._get_type_name(data),
            )

            md_content += self._convert_value(data, depth=0)

            return ConversionResult(
                success=True,
                content=md_content,
                source_path=str(file_path),
                source_format="json",
                metadata={"type": self._get_type_name(data)},
                conversion_time=time.time() - start,
            )

        except json.JSONDecodeError as e:
            return ConversionResult(
                success=False,
                content="",
                error=f"Invalid JSON: {e}",
                source_path=str(file_path),
                source_format="json",
                conversion_time=time.time() - start,
            )
        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="json",
                conversion_time=time.time() - start,
            )

    def _get_type_name(self, data: Any) -> str:
        """Get human-readable type name."""
        if isinstance(data, dict):
            return "object"
        if isinstance(data, list):
            return "array"
        return type(data).__name__

    def _convert_value(self, data: Any, depth: int = 0, key: str = "") -> str:
        """Convert a JSON value to Markdown."""
        indent = "  " * depth

        if isinstance(data, dict):
            return self._convert_object(data, depth)
        elif isinstance(data, list):
            return self._convert_array(data, depth)
        elif isinstance(data, bool):
            return f"{indent}- **{key}**: `{data}`\n" if key else f"{indent}- `{data}`\n"
        elif isinstance(data, (int, float)):
            return f"{indent}- **{key}**: `{data}`\n" if key else f"{indent}- `{data}`\n"
        elif data is None:
            return f"{indent}- **{key}**: `null`\n" if key else f"{indent}- `null`\n"
        else:
            val = str(data)
            if "\n" in val:
                return f"{indent}- **{key}**:\n\n{indent}  {val}\n" if key else f"{indent}{val}\n"
            return f"{indent}- **{key}**: {val}\n" if key else f"{indent}- {val}\n"

    def _convert_object(self, data: dict, depth: int) -> str:
        """Convert a JSON object to Markdown."""
        lines = []
        indent = "  " * depth

        for key, value in data.items():
            if isinstance(value, dict) and value:
                lines.append(f"{indent}### {key}\n")
                lines.append(self._convert_object(value, depth + 1))
            elif isinstance(value, list) and value:
                lines.append(f"{indent}### {key}\n")
                lines.append(self._convert_array(value, depth + 1))
            else:
                lines.append(self._convert_value(value, depth, key))

        return "\n".join(lines)

    def _convert_array(self, data: list, depth: int) -> str:
        """Convert a JSON array to Markdown."""
        if not data:
            return f"{'  ' * depth}*Empty array*\n"

        # Check if array of objects (table candidate)
        if all(isinstance(item, dict) for item in data):
            return self._array_of_objects_to_table(data, depth)

        # Check if array of primitives
        if all(isinstance(item, (str, int, float, bool)) or item is None for item in data):
            return self._array_of_primitives(data, depth)

        # Mixed or nested - use list format
        lines = []
        for i, item in enumerate(data):
            if isinstance(item, dict):
                lines.append(f"{'  ' * depth}#### Item {i + 1}\n")
                lines.append(self._convert_object(item, depth + 1))
            elif isinstance(item, list):
                lines.append(f"{'  ' * depth}#### Item {i + 1}\n")
                lines.append(self._convert_array(item, depth + 1))
            else:
                lines.append(self._convert_value(item, depth))

        return "\n".join(lines)

    def _array_of_objects_to_table(self, data: list, depth: int) -> str:
        """Convert array of objects to Markdown table."""
        # Collect all keys
        all_keys = []
        for item in data:
            for key in item.keys():
                if key not in all_keys:
                    all_keys.append(key)

        # Limit columns for readability
        max_cols = 8
        if len(all_keys) > max_cols:
            all_keys = all_keys[:max_cols]

        indent = "  " * depth
        lines = []

        # Header
        header = "| " + " | ".join(all_keys) + " |"
        lines.append(header)
        lines.append("| " + " | ".join(["---"] * len(all_keys)) + " |")

        # Rows (limit to 100 for readability)
        max_rows = 100
        for item in data[:max_rows]:
            cells = []
            for key in all_keys:
                val = item.get(key, "")
                val_str = self._format_cell(val)
                cells.append(val_str)
            lines.append("| " + " | ".join(cells) + " |")

        if len(data) > max_rows:
            lines.append(
                f"\n{indent}> ⚠️ Table truncated: showing first {max_rows} of {len(data)} items.\n"
            )

        return "\n".join(lines) + "\n"

    def _array_of_primitives(self, data: list, depth: int) -> str:
        """Convert array of primitives to Markdown list."""
        indent = "  " * depth
        lines = []
        for item in data:
            if isinstance(item, str) and len(item) > 100:
                lines.append(f"{indent}- `{item[:100]}...`")
            else:
                lines.append(f"{indent}- `{item}`")
        return "\n".join(lines) + "\n"

    def _format_cell(self, value: Any) -> str:
        """Format a table cell value."""
        if value is None:
            return "`null`"
        if isinstance(value, bool):
            return "`" + str(value).lower() + "`"
        if isinstance(value, (dict, list)):
            return "`" + json.dumps(value, ensure_ascii=False)[:50] + "`"
        s = str(value)
        s = s.replace("|", "\\|").replace("\n", " ")
        if len(s) > 80:
            s = s[:80] + "..."
        return s
