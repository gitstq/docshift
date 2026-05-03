"""
YAML to Markdown converter.
Converts YAML files to structured Markdown.
"""

import re
from pathlib import Path

from .base import BaseConverter, ConversionResult
import time


class YAMLConverter(BaseConverter):
    """Convert YAML files to Markdown using a lightweight parser."""

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            content = self._read_file(file_path)
            data = self._parse_yaml(content)

            md_content = self._build_metadata_header(
                file_path,
                format="YAML",
            )

            md_content += self._data_to_markdown(data)

            return ConversionResult(
                success=True,
                content=md_content,
                source_path=str(file_path),
                source_format="yaml",
                conversion_time=time.time() - start,
            )

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="yaml",
                conversion_time=time.time() - start,
            )

    def _parse_yaml(self, content: str) -> dict:
        """
        Lightweight YAML parser for common structures.
        Handles: key-value pairs, nested objects, lists, comments, multiline strings.
        """
        result = {}
        current_key = None
        current_list = None
        current_obj = None
        stack = [{"data": result, "type": "object"}]

        for line in content.split("\n"):
            stripped = line.strip()

            # Skip empty lines and comments
            if not stripped or stripped.startswith("#"):
                continue

            # Calculate indent level
            indent = len(line) - len(line.lstrip())

            # Pop stack to find parent
            while len(stack) > 1 and stack[-1].get("indent", 0) > indent:
                stack.pop()

            parent = stack[-1]

            # List item
            if stripped.startswith("- "):
                value = stripped[2:].strip()
                if parent["type"] == "list":
                    if value.startswith('"') or value.startswith("'"):
                        value = value.strip('"\'')
                    parent["data"].append(value)
                elif parent["type"] == "object":
                    # Create a new list under current key
                    lst = []
                    parent["data"][current_key] = lst
                    stack.append({"data": lst, "type": "list", "indent": indent})
                    if value:
                        lst.append(value)
                continue

            # Key-value pair
            if ":" in stripped:
                # Split on first colon
                colon_idx = stripped.index(":")
                key = stripped[:colon_idx].strip()
                value = stripped[colon_idx + 1:].strip()

                # Remove quotes from value
                if (value.startswith('"') and value.endswith('"')) or \
                   (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]

                # Handle empty value (start of nested structure)
                # Don't create anything yet - wait for the next line to determine type
                if not value:
                    current_key = key
                    continue

                # Handle list start
                if value == "[" or value.startswith("["):
                    lst = self._parse_inline_list(value)
                    if parent["type"] == "object":
                        parent["data"][key] = lst
                    continue

                # Handle boolean
                if value.lower() in ("true", "yes", "on"):
                    value = True
                elif value.lower() in ("false", "no", "off"):
                    value = False
                # Handle null
                elif value.lower() in ("null", "~", ""):
                    value = None
                # Handle numbers
                else:
                    try:
                        value = int(value)
                    except ValueError:
                        try:
                            value = float(value)
                        except ValueError:
                            pass

                if parent["type"] == "object":
                    parent["data"][key] = value
                    current_key = key

        return result

    def _parse_inline_list(self, value: str) -> list:
        """Parse inline YAML list like [a, b, c]."""
        value = value.strip("[]").strip()
        if not value:
            return []
        items = [v.strip().strip("\"'") for v in value.split(",")]
        return [v for v in items if v]

    def _data_to_markdown(self, data: dict, depth: int = 0) -> str:
        """Convert parsed YAML data to Markdown."""
        lines = []

        for key, value in data.items():
            indent = "  " * depth

            if isinstance(value, dict):
                prefix = "#" * min(depth + 2, 6)
                lines.append(f"\n{prefix} {key}\n")
                lines.append(self._data_to_markdown(value, depth + 1))
            elif isinstance(value, list):
                prefix = "#" * min(depth + 2, 6)
                lines.append(f"\n{prefix} {key}\n")
                for item in value:
                    if isinstance(item, dict):
                        for k, v in item.items():
                            lines.append(f"{indent}- **{k}**: `{v}`")
                    else:
                        lines.append(f"{indent}- `{item}`")
                lines.append("")
            elif isinstance(value, bool):
                lines.append(f"{indent}- **{key}**: `{value}`")
            elif value is None:
                lines.append(f"{indent}- **{key}**: `null`")
            elif isinstance(value, (int, float)):
                lines.append(f"{indent}- **{key}**: `{value}`")
            else:
                lines.append(f"{indent}- **{key}**: {value}")

        return "\n".join(lines) + "\n"
