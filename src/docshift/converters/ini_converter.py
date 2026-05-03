"""
INI/Config file to Markdown converter.
Converts INI, CFG, CONF, and Properties files to Markdown.
"""

from pathlib import Path

from .base import BaseConverter, ConversionResult
import time


class INIConverter(BaseConverter):
    """Convert INI/config/properties files to Markdown."""

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            content = self._read_file(file_path)
            ext = file_path.suffix.lower()

            if ext == ".properties":
                md_content = self._convert_properties(content, file_path)
            else:
                md_content = self._convert_ini(content, file_path)

            return ConversionResult(
                success=True,
                content=md_content,
                source_path=str(file_path),
                source_format="ini",
                conversion_time=time.time() - start,
            )

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="ini",
                conversion_time=time.time() - start,
            )

    def _convert_ini(self, content: str, file_path: Path) -> str:
        """Convert INI format to Markdown."""
        md = self._build_metadata_header(file_path, format="INI")

        current_section = None
        sections = {}

        for line in content.split("\n"):
            stripped = line.strip()

            # Skip empty lines and comments
            if not stripped or stripped.startswith(";") or stripped.startswith("#"):
                continue

            # Section header
            if stripped.startswith("[") and stripped.endswith("]"):
                current_section = stripped[1:-1].strip()
                if current_section not in sections:
                    sections[current_section] = []
                continue

            # Key-value pair
            if "=" in stripped or ":" in stripped:
                sep = "=" if "=" in stripped else ":"
                idx = stripped.index(sep)
                key = stripped[:idx].strip()
                value = stripped[idx + 1:].strip()

                if current_section is None:
                    current_section = "global"
                if current_section not in sections:
                    sections[current_section] = []
                sections[current_section].append((key, value))

        # Render sections
        for section, items in sections.items():
            md += f"\n## {section}\n\n"
            md += "| Key | Value |\n"
            md += "| --- | --- |\n"
            for key, value in items:
                value = value.replace("|", "\\|")
                md += f"| `{key}` | {value} |\n"

        return md

    def _convert_properties(self, content: str, file_path: Path) -> str:
        """Convert Java Properties format to Markdown."""
        md = self._build_metadata_header(file_path, format="Properties")

        md += "| Key | Value |\n"
        md += "| --- | --- |\n"

        for line in content.split("\n"):
            stripped = line.strip()

            # Skip empty lines and comments
            if not stripped or stripped.startswith("#") or stripped.startswith("!"):
                continue

            if "=" in stripped or ":" in stripped:
                sep = "=" if "=" in stripped else ":"
                idx = stripped.index(sep)
                key = stripped[:idx].strip()
                value = stripped[idx + 1:].strip()
                value = value.replace("|", "\\|")
                md += f"| `{key}` | {value} |\n"

        return md
