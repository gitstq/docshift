"""
Plain text to Markdown converter.
Preserves text content with minimal formatting enhancements.
"""

from pathlib import Path

from .base import BaseConverter, ConversionResult
import time


class TXTConverter(BaseConverter):
    """Convert plain text files to Markdown."""

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            content = self._read_file(file_path)

            # Basic text enhancements
            md_content = self._build_metadata_header(
                file_path,
                lines=content.count("\n") + 1,
                characters=len(content),
            )

            # Wrap in a code block if it looks like raw data/log
            if self._is_raw_data(content):
                md_content += self._wrap_code_block(content, "text")
            else:
                md_content += content

            return ConversionResult(
                success=True,
                content=md_content,
                source_path=str(file_path),
                source_format="txt",
                metadata={"lines": content.count("\n") + 1, "chars": len(content)},
                conversion_time=time.time() - start,
            )

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="txt",
                conversion_time=time.time() - start,
            )

    def _is_raw_data(self, content: str) -> bool:
        """Detect if content is raw data rather than prose."""
        lines = content.strip().split("\n")
        if len(lines) < 3:
            return False

        # Check for patterns suggesting raw data
        tab_count = sum(1 for line in lines if "\t" in line)
        if tab_count / len(lines) > 0.5:
            return True

        # Check for consistent delimiter patterns
        non_empty = [l for l in lines if l.strip()]
        if non_empty:
            avg_len = sum(len(l) for l in non_empty) / len(non_empty)
            if avg_len > 200:
                return True

        return False
