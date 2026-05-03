"""
Core conversion engine - orchestrates format detection and converter dispatch.
"""

import os
import sys
from pathlib import Path
from typing import Optional, Union, List, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed

from .converters.base import BaseConverter, ConversionResult
from .converters.csv_converter import CSVConverter
from .converters.json_converter import JSONConverter
from .converters.html_converter import HTMLConverter
from .converters.xml_converter import XMLConverter
from .converters.txt_converter import TXTConverter
from .converters.md_converter import MDConverter
from .converters.yaml_converter import YAMLConverter
from .converters.ini_converter import INIConverter
from .converters.log_converter import LogConverter
from .converters.py_converter import PyConverter


# Format -> file extension mapping
FORMAT_EXTENSIONS: Dict[str, List[str]] = {
    "csv": [".csv", ".tsv"],
    "json": [".json", ".jsonl"],
    "html": [".html", ".htm", ".xhtml"],
    "xml": [".xml", ".svg", ".rss", ".atom"],
    "txt": [".txt", ".text", ".log", ".md"],
    "markdown": [".md", ".markdown"],
    "yaml": [".yaml", ".yml"],
    "ini": [".ini", ".cfg", ".conf", ".properties"],
    "log": [".log"],
    "python": [".py", ".pyw"],
}

# Extension -> converter class mapping
EXTENSION_CONVERTERS: Dict[str, type] = {}
for fmt, exts in FORMAT_EXTENSIONS.items():
    for ext in exts:
        if ext not in EXTENSION_CONVERTERS:
            EXTENSION_CONVERTERS[ext] = {
                ".csv": CSVConverter,
                ".tsv": CSVConverter,
                ".json": JSONConverter,
                ".jsonl": JSONConverter,
                ".html": HTMLConverter,
                ".htm": HTMLConverter,
                ".xhtml": HTMLConverter,
                ".xml": XMLConverter,
                ".svg": XMLConverter,
                ".txt": TXTConverter,
                ".text": TXTConverter,
                ".md": MDConverter,
                ".markdown": MDConverter,
                ".yaml": YAMLConverter,
                ".yml": YAMLConverter,
                ".ini": INIConverter,
                ".cfg": INIConverter,
                ".conf": INIConverter,
                ".properties": INIConverter,
                ".log": LogConverter,
                ".py": PyConverter,
                ".pyw": PyConverter,
            }.get(ext, TXTConverter)


class DocShift:
    """Main conversion engine for DocShift."""

    def __init__(
        self,
        template: Optional[str] = None,
        include_metadata: bool = True,
        code_block_language: bool = True,
        max_workers: int = 4,
        verbose: bool = False,
    ):
        """
        Initialize DocShift conversion engine.

        Args:
            template: Custom Markdown template path (None for default)
            include_metadata: Whether to include file metadata header
            code_block_language: Whether to add language tags to code blocks
            max_workers: Max concurrent workers for batch conversion
            verbose: Enable verbose output
        """
        self.template = template
        self.include_metadata = include_metadata
        self.code_block_language = code_block_language
        self.max_workers = max_workers
        self.verbose = verbose
        self._converters: Dict[str, BaseConverter] = {}
        self._plugin_converters: Dict[str, BaseConverter] = {}

    def register_converter(self, extension: str, converter: BaseConverter) -> None:
        """Register a custom converter for a file extension."""
        if not extension.startswith("."):
            extension = "." + extension
        self._plugin_converters[extension.lower()] = converter

    def _get_converter(self, file_path: Union[str, Path]) -> BaseConverter:
        """Get the appropriate converter for a file."""
        ext = Path(file_path).suffix.lower()

        # Check plugin converters first
        if ext in self._plugin_converters:
            return self._plugin_converters[ext]

        # Check built-in converters
        converter_cls = EXTENSION_CONVERTERS.get(ext, TXTConverter)

        if ext not in self._converters:
            self._converters[ext] = converter_cls(
                include_metadata=self.include_metadata,
                code_block_language=self.code_block_language,
            )

        return self._converters[ext]

    def convert_file(
        self,
        file_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None,
    ) -> ConversionResult:
        """
        Convert a single file to Markdown.

        Args:
            file_path: Path to the source file
            output_path: Path for the output Markdown file (None for stdout)

        Returns:
            ConversionResult with status, content, and metadata
        """
        file_path = Path(file_path)

        if not file_path.exists():
            return ConversionResult(
                success=False,
                content="",
                error=f"File not found: {file_path}",
                source_path=str(file_path),
            )

        try:
            converter = self._get_converter(file_path)
            result = converter.convert(file_path)

            if result.success and output_path:
                output_path = Path(output_path)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(result.content, encoding="utf-8")
                result.output_path = str(output_path)

            return result

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
            )

    def convert_files(
        self,
        file_paths: List[Union[str, Path]],
        output_dir: Optional[Union[str, Path]] = None,
    ) -> List[ConversionResult]:
        """
        Convert multiple files concurrently.

        Args:
            file_paths: List of source file paths
            output_dir: Directory for output files (None for in-memory only)

        Returns:
            List of ConversionResult objects
        """
        results = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_path = {}
            for fp in file_paths:
                fp = Path(fp)
                if output_dir:
                    out = Path(output_dir) / (fp.stem + ".md")
                else:
                    out = None
                future = executor.submit(self.convert_file, fp, out)
                future_to_path[future] = fp

            for future in as_completed(future_to_path):
                result = future.result()
                results.append(result)

                if self.verbose:
                    status = "✓" if result.success else "✗"
                    print(f"  {status} {result.source_path}")

        return results

    def convert_directory(
        self,
        input_dir: Union[str, Path],
        output_dir: Optional[Union[str, Path]] = None,
        recursive: bool = True,
        extensions: Optional[List[str]] = None,
    ) -> List[ConversionResult]:
        """
        Convert all supported files in a directory.

        Args:
            input_dir: Input directory path
            output_dir: Output directory path (None for in-memory only)
            recursive: Whether to search subdirectories
            extensions: Filter by specific extensions (None for all supported)

        Returns:
            List of ConversionResult objects
        """
        input_dir = Path(input_dir)
        if not input_dir.is_dir():
            return []

        if extensions:
            ext_set = {e.lower() if e.startswith(".") else "." + e.lower() for e in extensions}
        else:
            ext_set = set(EXTENSION_CONVERTERS.keys())

        pattern = "**/*" if recursive else "*"
        files = [
            f for f in input_dir.glob(pattern)
            if f.is_file() and f.suffix.lower() in ext_set
        ]

        return self.convert_files(files, output_dir)

    @staticmethod
    def supported_formats() -> Dict[str, List[str]]:
        """Return all supported formats and their extensions."""
        return FORMAT_EXTENSIONS.copy()

    @staticmethod
    def is_supported(file_path: Union[str, Path]) -> bool:
        """Check if a file format is supported."""
        ext = Path(file_path).suffix.lower()
        return ext in EXTENSION_CONVERTERS
