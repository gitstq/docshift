"""
Markdown to Markdown converter (passthrough with metadata enhancement).
"""

from pathlib import Path

from .base import BaseConverter, ConversionResult
import time


class MDConverter(BaseConverter):
    """Pass-through converter for Markdown files (adds metadata header)."""

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            content = self._read_file(file_path)

            md_content = self._build_metadata_header(
                file_path,
                format="markdown",
                lines=content.count("\n") + 1,
            )

            md_content += content

            return ConversionResult(
                success=True,
                content=md_content,
                source_path=str(file_path),
                source_format="markdown",
                metadata={"lines": content.count("\n") + 1},
                conversion_time=time.time() - start,
            )

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="markdown",
                conversion_time=time.time() - start,
            )
