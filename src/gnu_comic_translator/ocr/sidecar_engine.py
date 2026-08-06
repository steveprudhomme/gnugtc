from __future__ import annotations

from pathlib import Path

from PIL import Image

from ..interfaces import OCRResult
from ..models import OCRWord, PageData, TextRegion
from ..utils import read_json


class SidecarOCREngine:
    name = "sidecar"

    def __init__(self, corrections_directory: Path):
        self.corrections_directory = corrections_directory
        self._cache: dict[str, dict] = {}

    def recognize(self, image: Image.Image, region: TextRegion, page: PageData) -> OCRResult:
        stem = Path(page.source_filename).stem
        if stem not in self._cache:
            path = self.corrections_directory / f"{stem}.json"
            self._cache[stem] = read_json(path)
        entry = self._cache[stem].get("regions", {}).get(region.region_id, {})
        words = [OCRWord.from_dict(item) for item in entry.get("words", [])]
        confidence = entry.get("confidence")
        return OCRResult(
            text=str(entry.get("text", "")),
            confidence=float(confidence) if confidence is not None else None,
            words=words,
        )
