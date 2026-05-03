"""Tests for DocShift conversion engine."""

import json
import csv
import io
import os
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from docshift.engine import DocShift
from docshift.converters.csv_converter import CSVConverter
from docshift.converters.json_converter import JSONConverter
from docshift.converters.html_converter import HTMLConverter
from docshift.converters.xml_converter import XMLConverter
from docshift.converters.txt_converter import TXTConverter
from docshift.converters.yaml_converter import YAMLConverter
from docshift.converters.ini_converter import INIConverter
from docshift.converters.log_converter import LogConverter
from docshift.converters.py_converter import PyConverter


class TestCSVConverter:
    def test_basic_csv(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            f.write("name,age,city\nAlice,30,Beijing\nBob,25,Shanghai\n")
            f.flush()
            converter = CSVConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "| name | age | city |" in result.content
        assert "| Alice | 30 | Beijing |" in result.content
        assert "| Bob | 25 | Shanghai |" in result.content

    def test_tsv(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tsv", delete=False) as f:
            f.write("key\tvalue\nfoo\tbar\n")
            f.flush()
            converter = CSVConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "| key | value |" in result.content

    def test_empty_csv(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            f.write("")
            f.flush()
            converter = CSVConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True


class TestJSONConverter:
    def test_simple_object(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({"name": "test", "value": 42}, f)
            f.flush()
            converter = JSONConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "test" in result.content
        assert "42" in result.content

    def test_array_of_objects(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump([{"id": 1, "name": "a"}, {"id": 2, "name": "b"}], f)
            f.flush()
            converter = JSONConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "| id | name |" in result.content

    def test_nested_object(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({"outer": {"inner": "value"}}, f)
            f.flush()
            converter = JSONConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "outer" in result.content
        assert "inner" in result.content

    def test_invalid_json(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("{invalid json}")
            f.flush()
            converter = JSONConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is False


class TestHTMLConverter:
    def test_basic_html(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write("<html><body><h1>Title</h1><p>Hello World</p></body></html>")
            f.flush()
            converter = HTMLConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "# Title" in result.content
        assert "Hello World" in result.content

    def test_html_table(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write("<table><tr><th>Name</th></tr><tr><td>Test</td></tr></table>")
            f.flush()
            converter = HTMLConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "| Name |" in result.content

    def test_html_links(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write('<a href="https://example.com">Link</a>')
            f.flush()
            converter = HTMLConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "[Link](https://example.com)" in result.content


class TestXMLConverter:
    def test_basic_xml(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".xml", delete=False) as f:
            f.write('<?xml version="1.0"?>\n<root><item name="test">value</item></root>')
            f.flush()
            converter = XMLConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "root" in result.content
        assert "item" in result.content


class TestYAMLConverter:
    def test_basic_yaml(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write("name: test\nversion: 1.0\nfeatures:\n  - fast\n  - simple\n")
            f.flush()
            converter = YAMLConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "test" in result.content
        assert "fast" in result.content


class TestINIconverter:
    def test_ini_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".ini", delete=False) as f:
            f.write("[database]\nhost=localhost\nport=3306\n")
            f.flush()
            converter = INIConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "database" in result.content
        assert "localhost" in result.content


class TestLogConverter:
    def test_log_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".log", delete=False) as f:
            f.write("2024-01-01 10:00:00 INFO Server started\n")
            f.write("2024-01-01 10:00:01 ERROR Connection failed\n")
            f.flush()
            converter = LogConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "INFO" in result.content
        assert "ERROR" in result.content


class TestPyConverter:
    def test_python_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write('"""Module docstring."""\n\ndef hello(name: str) -> str:\n    """Say hello."""\n    return f"Hello, {name}"\n')
            f.flush()
            converter = PyConverter(include_metadata=False)
            result = converter.convert(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "hello" in result.content


class TestDocShiftEngine:
    def test_supported_formats(self):
        formats = DocShift.supported_formats()
        assert "csv" in formats
        assert "json" in formats
        assert "html" in formats

    def test_is_supported(self):
        assert DocShift.is_supported("test.csv") is True
        assert DocShift.is_supported("test.json") is True
        assert DocShift.is_supported("test.xyz") is False

    def test_convert_single_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            f.write("a,b\n1,2\n")
            f.flush()
            engine = DocShift(include_metadata=False)
            result = engine.convert_file(Path(f.name))
            os.unlink(f.name)

        assert result.success is True
        assert "| a | b |" in result.content

    def test_convert_nonexistent_file(self):
        engine = DocShift()
        result = engine.convert_file("/nonexistent/file.csv")
        assert result.success is False

    def test_convert_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            (Path(tmpdir) / "test.csv").write_text("x,y\n1,2\n")
            (Path(tmpdir) / "test.json").write_text('{"key": "value"}')

            engine = DocShift(include_metadata=False)
            results = engine.convert_directory(tmpdir)

            assert len(results) == 2
            assert all(r.success for r in results)


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
