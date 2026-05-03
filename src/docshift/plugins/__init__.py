"""
Plugin system for DocShift converters.
Allows users to register custom converters dynamically.
"""

import importlib
import importlib.util
from pathlib import Path
from typing import Dict, Type, Optional, List

from .converters.base import BaseConverter


class PluginManager:
    """Manages custom converter plugins for DocShift."""

    def __init__(self):
        self._plugins: Dict[str, BaseConverter] = {}
        self._loaded_paths: List[str] = []

    def register(self, extension: str, converter: BaseConverter) -> None:
        """
        Register a custom converter for a file extension.

        Args:
            extension: File extension (e.g. '.custom' or 'custom')
            converter: Instance of BaseConverter
        """
        if not extension.startswith("."):
            extension = "." + extension
        self._plugins[extension.lower()] = converter

    def register_class(self, extension: str, converter_class: Type[BaseConverter], **kwargs) -> None:
        """
        Register a converter class for a file extension.

        Args:
            extension: File extension (e.g. '.custom' or 'custom')
            converter_class: Class that inherits from BaseConverter
            **kwargs: Arguments to pass to the converter constructor
        """
        instance = converter_class(**kwargs)
        self.register(extension, instance)

    def load_plugin_file(self, file_path: str) -> None:
        """
        Load a plugin from a Python file.

        The file should define a `register(converters)` function that
        receives a dict to register converters into.

        Args:
            file_path: Path to the plugin Python file
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Plugin file not found: {file_path}")

        if str(file_path) in self._loaded_paths:
            return

        spec = importlib.util.spec_from_file_location("docshift_plugin", str(file_path))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        if hasattr(module, "register"):
            module.register(self)
            self._loaded_paths.append(str(file_path))

    def load_plugins_from_dir(self, directory: str) -> int:
        """
        Load all plugins from a directory.

        Args:
            directory: Directory containing plugin files (*.py)

        Returns:
            Number of plugins loaded
        """
        dir_path = Path(directory)
        if not dir_path.is_dir():
            return 0

        count = 0
        for file_path in dir_path.glob("*.py"):
            if file_path.name.startswith("_"):
                continue
            try:
                self.load_plugin_file(str(file_path))
                count += 1
            except Exception as e:
                print(f"Warning: Failed to load plugin {file_path}: {e}")

        return count

    def get_converter(self, extension: str) -> Optional[BaseConverter]:
        """Get a registered plugin converter for an extension."""
        if not extension.startswith("."):
            extension = "." + extension
        return self._plugins.get(extension.lower())

    def list_plugins(self) -> Dict[str, str]:
        """List all registered plugin converters."""
        return {
            ext: type(converter).__name__
            for ext, converter in self._plugins.items()
        }

    @property
    def plugin_count(self) -> int:
        """Number of registered plugins."""
        return len(self._plugins)
