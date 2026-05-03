"""
HTML to Markdown converter.
Converts HTML content to clean Markdown using only Python standard library.
"""

import re
from pathlib import Path
from html.parser import HTMLParser
from typing import Optional, List

from .base import BaseConverter, ConversionResult
import time


class _HTMLToMarkdownParser(HTMLParser):
    """Custom HTML parser that converts to Markdown."""

    def __init__(self, code_block_language: bool = True):
        super().__init__()
        self.code_block_language = code_block_language
        self.output: List[str] = []
        self._list_depth = 0
        self._list_type_stack: List[str] = []
        self._in_pre = False
        self._in_code = False
        self._in_head = False
        self._in_table = False
        self._table_rows: List[List[str]] = []
        self._current_row: List[str] = []
        self._in_cell = False
        self._in_link = False
        self._link_href = ""
        self._link_text = ""
        self._in_img = False
        self._img_alt = ""
        self._img_src = ""
        self._in_heading = False
        self._heading_level = 0
        self._heading_text = ""
        self._in_bold = False
        self._in_italic = False
        self._in_strike = False
        self._in_blockquote = False
        self._code_content = ""
        self._skip_tags = {"script", "style", "noscript"}

    def handle_starttag(self, tag: str, attrs: List[tuple]) -> None:
        tag = tag.lower()

        if tag in self._skip_tags:
            return

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._in_heading = True
            self._heading_level = int(tag[1])
            self._heading_text = ""
        elif tag == "p":
            self.output.append("")
        elif tag in ("ul", "ol"):
            self._list_type_stack.append(tag)
            self._list_depth += 1
        elif tag == "li":
            indent = "  " * (self._list_depth - 1)
            marker = "-" if (self._list_type_stack and self._list_type_stack[-1] == "ul") else "1."
            self.output.append(f"{indent}{marker} ")
        elif tag == "pre":
            self._in_pre = True
            self._code_content = ""
        elif tag == "code" and not self._in_pre:
            self._in_code = True
            self.output.append("`")
        elif tag == "br":
            self.output.append("  \n")
        elif tag == "hr":
            self.output.append("\n---\n")
        elif tag == "strong" or tag == "b":
            self._in_bold = True
            self.output.append("**")
        elif tag == "em" or tag == "i":
            self._in_italic = True
            self.output.append("*")
        elif tag == "del" or tag == "s" or tag == "strike":
            self._in_strike = True
            self.output.append("~~")
        elif tag == "blockquote":
            self._in_blockquote = True
            self.output.append("\n> ")
        elif tag == "a":
            self._in_link = True
            self._link_href = ""
            self._link_text = ""
            for name, value in attrs:
                if name.lower() == "href":
                    self._link_href = value
        elif tag == "img":
            self._img_alt = ""
            self._img_src = ""
            for name, value in attrs:
                if name.lower() == "alt":
                    self._img_alt = value
                elif name.lower() == "src":
                    self._img_src = value
            self.output.append(f"![{self._img_alt}]({self._img_src})")
        elif tag == "table":
            self._in_table = True
            self._table_rows = []
        elif tag in ("tr",):
            self._current_row = []
        elif tag in ("td", "th"):
            self._in_cell = True

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()

        if tag in self._skip_tags:
            return

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._in_heading = False
            prefix = "#" * self._heading_level
            self.output.append(f"\n{prefix} {self._heading_text.strip()}\n")
        elif tag in ("ul", "ol"):
            self._list_type_stack.pop()
            self._list_depth -= 1
            self.output.append("")
        elif tag == "li":
            self.output.append("")
        elif tag == "pre":
            self._in_pre = False
            lang = "" if not self.code_block_language else ""
            self.output.append(f"\n```{lang}\n{self._code_content}\n```\n")
        elif tag == "code" and not self._in_pre:
            self._in_code = False
            self.output.append("`")
        elif tag == "strong" or tag == "b":
            self._in_bold = False
            self.output.append("**")
        elif tag == "em" or tag == "i":
            self._in_italic = False
            self.output.append("*")
        elif tag == "del" or tag == "s" or tag == "strike":
            self._in_strike = False
            self.output.append("~~")
        elif tag == "blockquote":
            self._in_blockquote = False
            self.output.append("\n")
        elif tag == "a":
            self._in_link = False
            text = self._link_text.strip()
            href = self._link_href
            if text and href:
                self.output.append(f"[{text}]({href})")
            elif href:
                self.output.append(f"<{href}>")
        elif tag == "table":
            self._in_table = False
            if self._table_rows:
                md_table = self._render_table(self._table_rows)
                self.output.append(md_table)
        elif tag in ("td", "th"):
            self._in_cell = False
            if self._table_rows:
                self._table_rows[-1].append("".join(self._current_row))
            else:
                self._table_rows.append(["".join(self._current_row)])
            self._current_row = []
        elif tag == "tr":
            if self._current_row:
                self._table_rows.append(self._current_row[:])
                self._current_row = []

    def handle_data(self, data: str) -> None:
        if self._in_pre:
            self._code_content += data
        elif self._in_heading:
            self._heading_text += data
        elif self._in_link:
            self._link_text += data
        elif self._in_cell:
            self._current_row.append(data.replace("|", "\\|"))
        elif not self._in_head:
            self.output.append(data)

    def handle_entityref(self, name: str) -> None:
        entities = {
            "amp": "&", "lt": "<", "gt": ">", "quot": '"',
            "apos": "'", "nbsp": " ", "copy": "©", "reg": "®",
            "trade": "™", "mdash": "—", "ndash": "–",
            "laquo": "«", "raquo": "»",
            "hellip": "…", "bull": "•",
        }
        char = entities.get(name, f"&{name};")
        if self._in_pre:
            self._code_content += char
        else:
            self.output.append(char)

    def handle_charref(self, name: str) -> None:
        try:
            if name.startswith("x"):
                char = chr(int(name[1:], 16))
            else:
                char = chr(int(name))
            if self._in_pre:
                self._code_content += char
            else:
                self.output.append(char)
        except (ValueError, OverflowError):
            pass

    def get_markdown(self) -> str:
        """Get the converted Markdown content."""
        text = "".join(self.output)
        # Clean up excessive blank lines
        text = re.sub(r"\n{4,}", "\n\n\n", text)
        # Clean up spaces at line start
        text = re.sub(r"^ +$", "", text, flags=re.MULTILINE)
        return text.strip() + "\n"

    def _render_table(self, rows: List[List[str]]) -> str:
        """Render table rows as Markdown table."""
        if not rows:
            return ""

        # Normalize column count
        max_cols = max(len(r) for r in rows) if rows else 0
        normalized = []
        for row in rows:
            normalized.append(row + [""] * (max_cols - len(row)))

        lines = []
        # Header
        header = "| " + " | ".join(normalized[0]) + " |"
        lines.append(f"\n{header}")
        lines.append("| " + " | ".join(["---"] * max_cols) + " |")

        # Data rows
        for row in normalized[1:]:
            line = "| " + " | ".join(row) + " |"
            lines.append(line)

        lines.append("")
        return "\n".join(lines)


class HTMLConverter(BaseConverter):
    """Convert HTML files to Markdown."""

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            content = self._read_file(file_path)

            # Remove DOCTYPE and xml declaration
            content = re.sub(r"<!DOCTYPE[^>]*>", "", content, flags=re.IGNORECASE)
            content = re.sub(r"<\?xml[^>]*\?>", "", content)

            parser = _HTMLToMarkdownParser(
                code_block_language=self.code_block_language
            )
            parser.feed(content)
            md_content = parser.get_markdown()

            full_content = self._build_metadata_header(file_path) + md_content

            return ConversionResult(
                success=True,
                content=full_content,
                source_path=str(file_path),
                source_format="html",
                conversion_time=time.time() - start,
            )

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="html",
                conversion_time=time.time() - start,
            )
