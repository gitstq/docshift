# Contributing to DocShift

Thank you for your interest in contributing to DocShift! 🎉

## How to Contribute

### Reporting Bugs
1. Check if the bug has already been reported in [Issues](https://github.com/gitstq/docshift/issues)
2. If not, create a new issue with:
   - A clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, Python version)

### Submitting Changes
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes with clear commit messages
4. Add tests for new functionality
5. Run tests: `python -m pytest tests/`
6. Push to your fork: `git push origin feature/your-feature`
7. Create a Pull Request

### Commit Message Convention
We follow the Angular commit convention:
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Build/tooling changes

### Adding Custom Converters
You can extend DocShift by creating custom converter plugins:

```python
from docshift.converters.base import BaseConverter, ConversionResult
from pathlib import Path

class MyConverter(BaseConverter):
    def convert(self, file_path: Path) -> ConversionResult:
        # Your conversion logic here
        return ConversionResult(success=True, content="# Hello", source_path=str(file_path))
```

## Code Style
- Follow PEP 8
- Add docstrings to all public functions/classes
- Keep functions focused and small
- Add type hints where possible

## License
By contributing, you agree that your contributions will be licensed under the MIT License.
