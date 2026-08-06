from __future__ import annotations

from statistics import mean

import numpy as np
from PIL import Image

from ..config import OCRSection
from ..errors import DependencyError, GCTError
from ..interfaces import OCRResult
from ..models import BoundingBox, OCRWord, PageData, TextRegion


class PaddleOCREngine:
    name = "paddle"

    def __init__(self, config: OCRSection):
        self.config = config
        try:
            from paddleocr import PaddleOCR
        except ImportError as exc:
            raise DependencyError(
                "PaddleOCR exige l'option 'ocr-paddle': "
                "python -m pip install -e '.[ocr-paddle]'"
            ) from exc
        language = self._language(config.language)
        try:
            self.engine = PaddleOCR(use_angle_cls=True, lang=language, show_log=False)
        except TypeError:
            self.engine = PaddleOCR(use_angle_cls=True, lang=language)

    @staticmethod
    def _language(value: str) -> str:
        mapping = {"eng": "en", "fra": "fr", "jpn": "japan", "ja": "japan"}
        return mapping.get(value.casefold(), value)

    def recognize(self, image: Image.Image, region: TextRegion, page: PageData) -> OCRResult:
        crop = image.crop((region.box.x, region.box.y, region.box.x2, region.box.y2)).convert("RGB")
        try:
            raw = self.engine.ocr(np.asarray(crop), cls=True)
        except Exception as exc:  # L'API Paddle varie entre versions.
            raise GCTError(f"Erreur PaddleOCR: {exc}") from exc

        lines = raw[0] if raw and isinstance(raw, list) and len(raw) == 1 else raw
        words: list[OCRWord] = []
        confidences: list[float] = []
        for item in lines or []:
            if not item or len(item) < 2:
                continue
            points, text_info = item[0], item[1]
            text = str(text_info[0]).strip()
            confidence = float(text_info[1])
            if not text or confidence * 100 < self.config.minimum_confidence:
                continue
            xs = [float(point[0]) for point in points]
            ys = [float(point[1]) for point in points]
            x1, y1 = int(min(xs)), int(min(ys))
            x2, y2 = int(max(xs)), int(max(ys))
            box = BoundingBox(
                region.box.x + x1,
                region.box.y + y1,
                max(1, x2 - x1),
                max(1, y2 - y1),
            )
            words.append(OCRWord(text=text, box=box, confidence=confidence))
            confidences.append(confidence)
        return OCRResult(
            " ".join(word.text for word in words).strip(),
            mean(confidences) if confidences else None,
            words,
        )
