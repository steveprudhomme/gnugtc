from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from .errors import ValidationError


@dataclass
class BoundingBox:
    x: int
    y: int
    width: int
    height: int

    @property
    def x2(self) -> int:
        return self.x + self.width

    @property
    def y2(self) -> int:
        return self.y + self.height

    @property
    def area(self) -> int:
        return max(0, self.width) * max(0, self.height)

    def padded(self, pixels: int, max_width: int, max_height: int) -> "BoundingBox":
        x1 = max(0, self.x - pixels)
        y1 = max(0, self.y - pixels)
        x2 = min(max_width, self.x2 + pixels)
        y2 = min(max_height, self.y2 + pixels)
        return BoundingBox(x1, y1, max(0, x2 - x1), max(0, y2 - y1))

    def validate(self, page_width: int, page_height: int) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValidationError("Une région possède une largeur ou hauteur nulle.")
        if self.x < 0 or self.y < 0 or self.x2 > page_width or self.y2 > page_height:
            raise ValidationError(
                f"Région hors page: {self.x},{self.y},{self.width},{self.height} "
                f"pour {page_width}x{page_height}."
            )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BoundingBox":
        return cls(*(int(data[key]) for key in ("x", "y", "width", "height")))

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


@dataclass
class OCRWord:
    text: str
    box: BoundingBox
    confidence: float | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "OCRWord":
        confidence = data.get("confidence")
        return cls(
            text=str(data.get("text", "")),
            box=BoundingBox.from_dict(data["box"]),
            confidence=float(confidence) if confidence is not None else None,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "box": self.box.to_dict(),
            "confidence": self.confidence,
        }


@dataclass
class TextRegion:
    region_id: str
    reading_index: int
    box: BoundingBox
    region_type: str = "speech_balloon"
    source_text: str = ""
    translated_text: str = ""
    confidence: float | None = None
    words: list[OCRWord] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TextRegion":
        confidence = data.get("confidence")
        return cls(
            region_id=str(data["region_id"]),
            reading_index=int(data.get("reading_index", 0)),
            box=BoundingBox.from_dict(data["box"]),
            region_type=str(data.get("region_type", "speech_balloon")),
            source_text=str(data.get("source_text", "")),
            translated_text=str(data.get("translated_text", "")),
            confidence=float(confidence) if confidence is not None else None,
            words=[OCRWord.from_dict(item) for item in data.get("words", [])],
            metadata=dict(data.get("metadata", {})),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "region_id": self.region_id,
            "reading_index": self.reading_index,
            "box": self.box.to_dict(),
            "region_type": self.region_type,
            "source_text": self.source_text,
            "translated_text": self.translated_text,
            "confidence": self.confidence,
            "words": [word.to_dict() for word in self.words],
            "metadata": self.metadata,
        }


@dataclass
class PageData:
    page_id: str
    source_filename: str
    width: int
    height: int
    stages: dict[str, bool] = field(default_factory=dict)
    regions: list[TextRegion] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PageData":
        return cls(
            page_id=str(data["page_id"]),
            source_filename=str(data["source_filename"]),
            width=int(data["width"]),
            height=int(data["height"]),
            stages={str(k): bool(v) for k, v in data.get("stages", {}).items()},
            regions=[TextRegion.from_dict(item) for item in data.get("regions", [])],
            metadata=dict(data.get("metadata", {})),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "page_id": self.page_id,
            "source_filename": self.source_filename,
            "width": self.width,
            "height": self.height,
            "stages": self.stages,
            "regions": [region.to_dict() for region in self.regions],
            "metadata": self.metadata,
        }

    def validate(self) -> None:
        seen: set[str] = set()
        indexes: set[int] = set()
        for region in self.regions:
            if region.region_id in seen:
                raise ValidationError(f"Identifiant de région en double: {region.region_id}")
            seen.add(region.region_id)
            region.box.validate(self.width, self.height)
            if region.reading_index in indexes:
                raise ValidationError(
                    f"Indice de lecture en double dans {self.page_id}: {region.reading_index}"
                )
            indexes.add(region.reading_index)
            for word in region.words:
                word.box.validate(self.width, self.height)
