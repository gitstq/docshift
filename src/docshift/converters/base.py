"""
Base converter interface and conversion result dataclass.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Any, Dict
from abc import ABC, abstractmethod
import time


@dataclass
class ConversionResult:
    """Result of a file conversion operation."""

    success: bool
    content: str
    source_path: str = ""
    output_path: str = ""
    error: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    conversion_time: float = 0.0
    source_format: str = ""
    target_format: str = "markdown"

    def __str__(self) -> str:
        if self.success:
            return f"[OK] {self.source_path} -> {self.output_path or 'stdout'} ({self.conversion_time:.3f}s)"
        return f"[FAIL] {self.source_path}: {self.error}"


class BaseConverter(ABC):
    """Abstract base class for all format converters."""

    def __init__(
        self,
        include_metadata: bool = True,
        code_block_language: bool = True,
    ):
        self.include_metadata = include_metadata
        self.code_block_language = code_block_language

    @abstractmethod
    def convert(self, file_path: Path) -> ConversionResult:
        """Convert a file to Markdown format."""
        ...

    def _build_metadata_header(self, file_path: Path, **extra: Any) -> str:
        """Build a metadata header for the output Markdown."""
        if not self.include_metadata:
            return ""

        stat = file_path.stat()
        lines = [
            f"<!--",
            f"  Source: {file_path.name}",
            f"  Format: {file_path.suffix.lstrip('.').upper()}",
            f"  Size: {self._format_size(stat.st_size)}",
            f"  Modified: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stat.st_mtime))}",
        ]
        for key, value in extra.items():
            lines.append(f"  {key}: {value}")
        lines.append("-->")
        lines.append("")
        return "\n".join(lines)

    def _wrap_code_block(self, code: str, language: str = "") -> str:
        """Wrap content in a Markdown code block."""
        lang = language if self.code_block_language else ""
        return f"```{lang}\n{code}\n```"

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ["B", "KB", "MB", "GB"]:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"

    def _read_file(self, file_path: Path, encoding: str = "utf-8") -> str:
        """Read file content with encoding fallback."""
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            # Try common encodings
            for enc in ["utf-8-sig", "gbk", "gb2312", "latin-1"]:
                try:
                    return file_path.read_text(encoding=enc)
                except (UnicodeDecodeError, LookupError):
                    continue
            raise ValueError(f"Cannot decode file: {file_path}")
