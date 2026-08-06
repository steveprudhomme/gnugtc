from __future__ import annotations

from importlib.metadata import entry_points
from typing import Any, Callable

from .cleaning.opencv_inpaint import OpenCVInpaintCleaner
from .cleaning.white_fill import WhiteFillCleaner
from .detection.opencv_white_bubbles import OpenCVWhiteBubbleDetector
from .errors import ConfigurationError
from .ocr.paddle_engine import PaddleOCREngine
from .ocr.sidecar_engine import SidecarOCREngine
from .ocr.tesseract_engine import TesseractOCREngine
from .translation.identity import IdentityTranslator
from .translation.ollama import OllamaTranslator
from .typesetting.pillow_typesetter import PillowTypesetter


class Registry:
    def __init__(self) -> None:
        self.detectors: dict[str, Callable[..., Any]] = {
            "opencv-white-bubbles": OpenCVWhiteBubbleDetector,
        }
        self.ocr_engines: dict[str, Callable[..., Any]] = {
            "tesseract": TesseractOCREngine,
            "paddle": PaddleOCREngine,
            "sidecar": SidecarOCREngine,
        }
        self.translators: dict[str, Callable[..., Any]] = {
            "ollama": OllamaTranslator,
            "identity": IdentityTranslator,
        }
        self.cleaners: dict[str, Callable[..., Any]] = {
            "opencv-inpaint": OpenCVInpaintCleaner,
            "white-fill": WhiteFillCleaner,
        }
        self.typesetters: dict[str, Callable[..., Any]] = {
            "pillow": PillowTypesetter,
        }
        self._discover()

    def _discover(self) -> None:
        groups = {
            "gnu_comic_translator.detectors": self.detectors,
            "gnu_comic_translator.ocr_engines": self.ocr_engines,
            "gnu_comic_translator.translators": self.translators,
            "gnu_comic_translator.cleaners": self.cleaners,
            "gnu_comic_translator.typesetters": self.typesetters,
        }
        eps = entry_points()
        for group, target in groups.items():
            selected = eps.select(group=group) if hasattr(eps, "select") else eps.get(group, [])
            for entry_point in selected:
                target[entry_point.name] = entry_point.load()

    @staticmethod
    def require(mapping: dict[str, Callable[..., Any]], name: str, kind: str) -> Callable[..., Any]:
        try:
            return mapping[name]
        except KeyError as exc:
            raise ConfigurationError(
                f"{kind} inconnu: {name}. Disponibles: {', '.join(sorted(mapping))}"
            ) from exc
