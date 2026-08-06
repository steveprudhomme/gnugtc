from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .errors import ConfigurationError
from .utils import atomic_write_text


@dataclass
class ProjectSection:
    name: str = "comic-project"
    version: int = 1
    source_language: str = "en"
    target_language: str = "fr-CA"
    reading_order: str = "ltr"


@dataclass
class DetectionSection:
    engine: str = "opencv-white-bubbles"
    white_threshold: int = 235
    min_area_ratio: float = 0.002
    max_area_ratio: float = 0.35
    min_width: int = 40
    min_height: int = 30
    padding: int = 4


@dataclass
class OCRSection:
    engine: str = "tesseract"
    language: str = "eng"
    minimum_confidence: float = 25.0
    tesseract_cmd: str = ""


@dataclass
class TranslationSection:
    engine: str = "ollama"
    base_url: str = "http://127.0.0.1:11434"
    model: str = "auto"
    temperature: float = 0.2
    batch_size: int = 20
    timeout_seconds: int = 300


@dataclass
class CleaningSection:
    engine: str = "opencv-inpaint"
    padding: int = 3
    inpaint_radius: float = 3.0


@dataclass
class TypesettingSection:
    engine: str = "pillow"
    font_path: str = ""
    min_font_size: int = 10
    max_font_size: int = 52
    margin: int = 12
    line_spacing: float = 1.05
    uppercase: bool = False
    text_align: str = "center"


@dataclass
class AppConfig:
    project: ProjectSection = field(default_factory=ProjectSection)
    detection: DetectionSection = field(default_factory=DetectionSection)
    ocr: OCRSection = field(default_factory=OCRSection)
    translation: TranslationSection = field(default_factory=TranslationSection)
    cleaning: CleaningSection = field(default_factory=CleaningSection)
    typesetting: TypesettingSection = field(default_factory=TypesettingSection)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AppConfig":
        try:
            return cls(
                project=ProjectSection(**data.get("project", {})),
                detection=DetectionSection(**data.get("detection", {})),
                ocr=OCRSection(**data.get("ocr", {})),
                translation=TranslationSection(**data.get("translation", {})),
                cleaning=CleaningSection(**data.get("cleaning", {})),
                typesetting=TypesettingSection(**data.get("typesetting", {})),
            )
        except TypeError as exc:
            raise ConfigurationError(f"Champ de configuration inconnu ou invalide: {exc}") from exc

    def validate(self) -> None:
        if self.project.reading_order not in {"ltr", "rtl"}:
            raise ConfigurationError("reading_order doit être 'ltr' ou 'rtl'.")
        if not 0 <= self.detection.white_threshold <= 255:
            raise ConfigurationError("white_threshold doit être entre 0 et 255.")
        if not 0 < self.detection.min_area_ratio < self.detection.max_area_ratio <= 1:
            raise ConfigurationError("Ratios de surface de détection invalides.")
        if self.translation.batch_size <= 0:
            raise ConfigurationError("batch_size doit être positif.")
        if self.typesetting.min_font_size > self.typesetting.max_font_size:
            raise ConfigurationError("min_font_size dépasse max_font_size.")


def load_config(path: Path) -> AppConfig:
    try:
        with path.open("rb") as handle:
            config = AppConfig.from_dict(tomllib.load(handle))
    except FileNotFoundError as exc:
        raise ConfigurationError(f"Configuration introuvable: {path}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigurationError(f"TOML invalide dans {path}: {exc}") from exc
    config.validate()
    return config


def _quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_config(path: Path, config: AppConfig) -> None:
    lines = [
        "[project]",
        f"name = {_quote(config.project.name)}",
        f"version = {config.project.version}",
        f"source_language = {_quote(config.project.source_language)}",
        f"target_language = {_quote(config.project.target_language)}",
        f"reading_order = {_quote(config.project.reading_order)}",
        "",
        "[detection]",
        f"engine = {_quote(config.detection.engine)}",
        f"white_threshold = {config.detection.white_threshold}",
        f"min_area_ratio = {config.detection.min_area_ratio}",
        f"max_area_ratio = {config.detection.max_area_ratio}",
        f"min_width = {config.detection.min_width}",
        f"min_height = {config.detection.min_height}",
        f"padding = {config.detection.padding}",
        "",
        "[ocr]",
        f"engine = {_quote(config.ocr.engine)}",
        f"language = {_quote(config.ocr.language)}",
        f"minimum_confidence = {config.ocr.minimum_confidence}",
        f"tesseract_cmd = {_quote(config.ocr.tesseract_cmd)}",
        "",
        "[translation]",
        f"engine = {_quote(config.translation.engine)}",
        f"base_url = {_quote(config.translation.base_url)}",
        f"model = {_quote(config.translation.model)}",
        f"temperature = {config.translation.temperature}",
        f"batch_size = {config.translation.batch_size}",
        f"timeout_seconds = {config.translation.timeout_seconds}",
        "",
        "[cleaning]",
        f"engine = {_quote(config.cleaning.engine)}",
        f"padding = {config.cleaning.padding}",
        f"inpaint_radius = {config.cleaning.inpaint_radius}",
        "",
        "[typesetting]",
        f"engine = {_quote(config.typesetting.engine)}",
        f"font_path = {_quote(config.typesetting.font_path)}",
        f"min_font_size = {config.typesetting.min_font_size}",
        f"max_font_size = {config.typesetting.max_font_size}",
        f"margin = {config.typesetting.margin}",
        f"line_spacing = {config.typesetting.line_spacing}",
        f"uppercase = {str(config.typesetting.uppercase).lower()}",
        f"text_align = {_quote(config.typesetting.text_align)}",
        "",
    ]
    atomic_write_text(path, "\n".join(lines))
