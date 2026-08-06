from __future__ import annotations

from statistics import mean

from PIL import Image

from ..config import OCRSection
from ..errors import DependencyError, GCTError
from ..interfaces import OCRResult
from ..models import BoundingBox, OCRWord, PageData, TextRegion


class TesseractOCREngine:
    name = "tesseract"

    def __init__(self, config: OCRSection):
        self.config = config
        try:
            import pytesseract
        except ImportError as exc:
            raise DependencyError(
                "Le moteur Tesseract exige l'option Python 'ocr-tesseract': "
                "python -m pip install -e '.[ocr-tesseract]'"
            ) from exc
        self.pytesseract = pytesseract
        if config.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = config.tesseract_cmd

    def recognize(self, image: Image.Image, region: TextRegion, page: PageData) -> OCRResult:
        crop = image.crop((region.box.x, region.box.y, region.box.x2, region.box.y2))
        try:
            data = self.pytesseract.image_to_data(
                crop,
                lang=self.config.language,
                config="--psm 6",
                output_type=self.pytesseract.Output.DICT,
            )
        except self.pytesseract.TesseractNotFoundError as exc:
            raise DependencyError(
                "Exécutable Tesseract introuvable. Installez-le ou configurez ocr.tesseract_cmd."
            ) from exc
        except self.pytesseract.TesseractError as exc:
            raise GCTError(f"Erreur Tesseract: {exc}") from exc

        words: list[OCRWord] = []
        confidences: list[float] = []
        for index, raw_text in enumerate(data.get("text", [])):
            text = str(raw_text).strip()
            if not text:
                continue
            try:
                confidence = float(data["conf"][index])
            except (ValueError, TypeError):
                confidence = -1.0
            if confidence < self.config.minimum_confidence:
                continue
            box = BoundingBox(
                region.box.x + int(data["left"][index]),
                region.box.y + int(data["top"][index]),
                int(data["width"][index]),
                int(data["height"][index]),
            )
            if box.width <= 0 or box.height <= 0:
                continue
            words.append(OCRWord(text=text, box=box, confidence=confidence / 100.0))
            confidences.append(confidence / 100.0)
        joined = " ".join(word.text for word in words).strip()
        return OCRResult(joined, mean(confidences) if confidences else None, words)
