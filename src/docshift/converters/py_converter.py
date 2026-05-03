"""
Python source code to Markdown converter.
Converts Python files to Markdown with syntax highlighting and docstring extraction.
"""

import ast
import re
from pathlib import Path
from typing import List, Optional, Dict, Any

from .base import BaseConverter, ConversionResult
import time


class PyConverter(BaseConverter):
    """Convert Python source files to Markdown."""

    def convert(self, file_path: Path) -> ConversionResult:
        start = time.time()
        try:
            content = self._read_file(file_path)

            md = self._build_metadata_header(
                file_path,
                format="Python",
                lines=content.count("\n") + 1,
            )

            # Try to parse AST for structured output
            try:
                tree = ast.parse(content)
                md += self._convert_ast(tree, content, file_path)
            except SyntaxError:
                # Fallback to raw code block
                md += self._wrap_code_block(content, "python")

            return ConversionResult(
                success=True,
                content=md,
                source_path=str(file_path),
                source_format="python",
                conversion_time=time.time() - start,
            )

        except Exception as e:
            return ConversionResult(
                success=False,
                content="",
                error=str(e),
                source_path=str(file_path),
                source_format="python",
                conversion_time=time.time() - start,
            )

    def _convert_ast(self, tree: ast.Module, source: str, file_path: Path) -> str:
        """Convert parsed AST to structured Markdown."""
        md = ""
        source_lines = source.split("\n")

        # Module docstring
        docstring = ast.get_docstring(tree)
        if docstring:
            md += f"\n> {docstring}\n\n"

        # Imports
        imports = []
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                imports.append(self._get_import_string(node))

        if imports:
            md += "## 📦 Imports\n\n"
            md += self._wrap_code_block("\n".join(imports), "python") + "\n"

        # Classes
        classes = [n for n in ast.iter_child_nodes(tree) if isinstance(n, ast.ClassDef)]
        if classes:
            md += "\n## 🏗️ Classes\n\n"
            for cls in classes:
                md += self._convert_class(cls, source_lines)

        # Top-level functions
        functions = [n for n in ast.iter_child_nodes(tree) if isinstance(n, ast.FunctionDef)]
        if functions:
            md += "\n## ⚙️ Functions\n\n"
            for func in functions:
                md += self._convert_function(func, source_lines)

        # If no structured content found, return full source
        if not classes and not functions and not imports:
            md += "\n## 📄 Source Code\n\n"
            md += self._wrap_code_block(source, "python") + "\n"

        return md

    def _convert_class(self, cls: ast.ClassDef, source_lines: List[str]) -> str:
        """Convert a class definition to Markdown."""
        md = f"### class `{cls.name}`\n\n"

        # Docstring
        docstring = ast.get_docstring(cls)
        if docstring:
            md += f"> {docstring}\n\n"

        # Bases
        bases = [self._get_name(b) for b in cls.bases]
        if bases:
            md += f"**Inherits from**: {', '.join(f'`{b}`' for b in bases)}\n\n"

        # Decorators
        for dec in cls.decorator_list:
            md += f"*`@{self._get_name(dec)}`*\n"
        if cls.decorator_list:
            md += "\n"

        # Methods
        methods = [n for n in cls.body if isinstance(n, ast.FunctionDef)]
        if methods:
            md += "**Methods**:\n\n"
            for method in methods:
                md += self._convert_function(method, source_lines, indent=1)

        return md

    def _convert_function(self, func: ast.FunctionDef, source_lines: List[str], indent: int = 0) -> str:
        """Convert a function definition to Markdown."""
        prefix = "  " * indent
        md = f"{prefix}#### `{func.name}`\n\n"

        # Docstring
        docstring = ast.get_docstring(func)
        if docstring:
            md += f"{prefix}> {docstring}\n\n"

        # Signature
        args = self._get_function_signature(func)
        md += f"{prefix}```python\n{prefix}{func.name}({args})\n{prefix}```\n\n"

        # Decorators
        for dec in func.decorator_list:
            md += f"{prefix}*`@{self._get_name(dec)}`*\n"
        if func.decorator_list:
            md += "\n"

        return md

    def _get_function_signature(self, func: ast.FunctionDef) -> str:
        """Get function signature as string."""
        args = []
        for arg in func.args.args:
            name = arg.arg
            if arg.annotation:
                annotation = self._get_name(arg.annotation)
                name += f": {annotation}"
            args.append(name)

        if func.args.vararg:
            args.append(f"*{func.args.vararg.arg}")
        if func.args.kwarg:
            args.append(f"**{func.args.kwarg.arg}")

        sig = ", ".join(args)

        if func.returns:
            ret = self._get_name(func.returns)
            sig += f" -> {ret}"

        return sig

    def _get_import_string(self, node) -> str:
        """Get import statement as string."""
        if isinstance(node, ast.Import):
            names = ", ".join(alias.name for alias in node.names)
            return f"import {names}"
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            names = ", ".join(alias.name for alias in node.names)
            level = "." * node.level
            return f"from {level}{module} import {names}"
        return ""

    def _get_name(self, node) -> str:
        """Get AST node name as string."""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        elif isinstance(node, ast.Subscript):
            return f"{self._get_name(node.value)}[{self._get_name(node.slice)}]"
        elif isinstance(node, ast.Constant):
            return repr(node.value)
        elif isinstance(node, ast.Call):
            return self._get_name(node.func)
        elif isinstance(node, ast.Index):
            return self._get_name(node.value)
        return str(node)
