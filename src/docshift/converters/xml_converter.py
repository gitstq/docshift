"""
XML to Markdown converter.
Converts XML files to structured Markdown.
"""

import re
from pathlib import Path
from typing import List, Optional
from xml.etree.ElementTree import Element, parse

from .base import BaseConverter, ConversionResult
import time


class XMLConverter(BaseConverter):
    """Convert XML files to Markdown."""

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            tree = parse(str(file_path))
            root = tree.getroot()

            md_content = self._build_metadata_header(
                file_path,
                root_tag=root.tag,
            )

            md_content += self._convert_element(root, depth=0)

            full_content = md_content

            return ConversionResult(
                success=True,
                content=full_content,
                source_path=str(file_path),
                source_format="xml",
                metadata={"root_tag": root.tag},
                conversion_time=time.time() - start,
            )

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="xml",
                conversion_time=time.time() - start,
            )

    def _convert_element(self, element: Element, depth: int = 0) -> str:
        """Convert an XML element to Markdown."""
        lines = []
        indent = "  " * depth

        # Element tag as heading
        tag = element.tag
        if depth == 0:
            lines.append(f"# {tag}\n")
        elif depth == 1:
            lines.append(f"## {tag}\n")
        elif depth == 2:
            lines.append(f"### {tag}\n")
        else:
            lines.append(f"#### {tag}\n")

        # Attributes
        attrs = dict(element.attrib)
        if attrs:
            for key, value in attrs.items():
                lines.append(f"{indent}- **@{key}**: `{value}`")
            lines.append("")

        # Text content
        text = (element.text or "").strip()
        if text:
            lines.append(f"{indent}{text}\n")

        # Child elements
        children = list(element)
        if children:
            # Check if children are similar (list-like)
            child_tags = [c.tag for c in children]
            unique_tags = set(child_tags)

            if len(unique_tags) == 1 and len(children) > 1:
                # Uniform children - render as table or list
                lines.append(self._convert_uniform_children(children, depth + 1))
            else:
                # Mixed children
                for child in children:
                    lines.append(self._convert_element(child, depth + 1))

        # Tail text
        tail = (element.tail or "").strip()
        if tail:
            lines.append(f"{indent}{tail}")

        return "\n".join(lines)

    def _convert_uniform_children(self, children: List[Element], depth: int) -> str:
        """Convert uniform child elements to a table or list."""
        if not children:
            return ""

        # Collect all attribute keys and check for text content
        all_keys = []
        has_text = False
        for child in children:
            for key in child.attrib.keys():
                if key not in all_keys:
                    all_keys.append(key)
            if (child.text or "").strip():
                has_text = True

        # If simple elements with just text, use a list
        if not all_keys and has_text and len(children) <= 50:
            indent = "  " * depth
            lines = []
            for child in children:
                text = (child.text or "").strip()
                lines.append(f"{indent}- {text}")
            return "\n".join(lines) + "\n"

        # Otherwise use a table
        max_cols = 6
        if has_text:
            all_keys = ["#text"] + all_keys[:max_cols - 1]
        else:
            all_keys = all_keys[:max_cols]

        lines = []
        header = "| " + " | ".join(all_keys) + " |"
        lines.append(header)
        lines.append("| " + " | ".join(["---"] * len(all_keys)) + " |")

        max_rows = 100
        for child in children[:max_rows]:
            cells = []
            if has_text:
                cells.append(((child.text or "").strip() or "")[:80].replace("|", "\\|"))
            for key in all_keys:
                if key == "#text":
                    continue
                val = child.attrib.get(key, "")
                val = str(val).replace("|", "\\|")[:80]
                cells.append(val)
            # Pad cells
            while len(cells) < len(all_keys):
                cells.append("")
            lines.append("| " + " | ".join(cells) + " |")

        if len(children) > max_rows:
            lines.append(f"\n> ⚠️ Showing first {max_rows} of {len(children)} items.\n")

        return "\n".join(lines) + "\n"
