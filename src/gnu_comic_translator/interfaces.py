from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from PIL import Image

from .models import OCRWord, PageData, TextRegion


@dataclass
class OCRResult:
    text: str
    confidence: float | None
    words: list[OCRWord]


class Detector(Protocol):
    name: str

    def detect(self, image: Image.Image, page_id: str, reading_order: str) -> list[TextRegion]: ...


class OCREngine(Protocol):
    name: str

    def recognize(self, image: Image.Image, region: TextRegion, page: PageData) -> OCRResult: ...


class Translator(Protocol):
    name: str

    def translate(
        self,
        regions: list[TextRegion],
        *,
        source_language: str,
        target_language: str,
        glossary: dict[str, str],
    ) -> dict[str, str]: ...


class Cleaner(Protocol):
    name: str

    def clean(
        self, image_path: Path, output_path: Path, mask_path: Path, page: PageData
    ) -> None: ...


class Typesetter(Protocol):
    name: str

    def render(self, image_path: Path, output_path: Path, page: PageData) -> None: ...
