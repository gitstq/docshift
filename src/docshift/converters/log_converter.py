"""
Log file to Markdown converter.
Converts log files to structured Markdown with level highlighting.
"""

import re
from pathlib import Path
from collections import Counter
from typing import List, Tuple

from .base import BaseConverter, ConversionResult
import time


class LogConverter(BaseConverter):
    """Convert log files to structured Markdown."""

    # Common log level patterns
    LEVEL_PATTERN = re.compile(
        r"\b(ERROR|WARN(?:ING)?|INFO|DEBUG|TRACE|FATAL|CRITICAL|SUCCESS)\b",
        re.IGNORECASE,
    )

    # Common timestamp patterns
    TIMESTAMP_PATTERNS = [
        re.compile(r"\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}"),
        re.compile(r"\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2}"),
        re.compile(r"\d{2}:\d{2}:\d{2}(?:\.\d+)?"),
        re.compile(r"\[[\d\-/:\s]+\]"),
    ]

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            content = self._read_file(file_path)
            lines = content.split("\n")

            md = self._build_metadata_header(
                file_path,
                format="Log",
                total_lines=len(lines),
            )

            # Analyze log statistics
            level_counts = self._analyze_levels(lines)
            if level_counts:
                md += "## 📊 Log Level Summary\n\n"
                md += "| Level | Count |\n"
                md += "| --- | --- |\n"
                for level, count in sorted(level_counts.items(), key=lambda x: -x[1]):
                    emoji = self._level_emoji(level)
                    md += f"| {emoji} {level} | {count} |\n"
                md += "\n"

            # Convert log entries
            md += "## 📝 Log Entries\n\n"
            max_lines = 500
            for i, line in enumerate(lines[:max_lines]):
                if not line.strip():
                    continue
                formatted = self._format_log_line(line)
                md += formatted + "\n"

            if len(lines) > max_lines:
                md += f"\n> ⚠️ Log truncated: showing first {max_lines} of {len(lines)} lines.\n"

            return ConversionResult(
                success=True,
                content=md,
                source_path=str(file_path),
                source_format="log",
                metadata={"total_lines": len(lines), "levels": dict(level_counts)},
                conversion_time=time.time() - start,
            )

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="log",
                conversion_time=time.time() - start,
            )

    def _analyze_levels(self, lines: List[str]) -> Counter:
        """Count log levels in the file."""
        counts = Counter()
        for line in lines:
            match = self.LEVEL_PATTERN.search(line)
            if match:
                level = match.group(1).upper()
                # Normalize
                if level == "WARNING":
                    level = "WARN"
                if level == "CRITICAL":
                    level = "FATAL"
                counts[level] += 1
        return counts

    def _format_log_line(self, line: str) -> str:
        """Format a single log line with level highlighting."""
        # Highlight log levels
        def replace_level(m):
            level = m.group(1).upper()
            if level == "WARNING":
                level = "WARN"
            emoji = self._level_emoji(level)
            return f"**{emoji} {level}**"

        formatted = self.LEVEL_PATTERN.sub(replace_level, line)
        return f"`{formatted}`"

    @staticmethod
    def _level_emoji(level: str) -> str:
        """Get emoji for log level."""
        emojis = {
            "ERROR": "🔴",
            "FATAL": "💀",
            "WARN": "🟡",
            "INFO": "🟢",
            "DEBUG": "🔵",
            "TRACE": "⚪",
            "SUCCESS": "✅",
        }
        return emojis.get(level.upper(), "📝")
