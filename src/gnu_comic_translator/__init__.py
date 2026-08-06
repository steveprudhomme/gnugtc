from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("gnu-comic-translator")
except PackageNotFoundError:  # Exécution depuis les sources sans installation.
    __version__ = "0.1.0"

__all__ = ["__version__"]
