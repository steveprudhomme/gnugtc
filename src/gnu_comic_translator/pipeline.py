from __future__ import annotations

import json
import logging
import shutil
import zipfile
from pathlib import Path

from PIL import Image

from .errors import ValidationError
from .project import ComicProject
from .registry import Registry
from .translation.ollama import OllamaClient
from .utils import parse_page_selection, read_json

LOGGER = logging.getLogger(__name__)


class Pipeline:
    def __init__(self, project: ComicProject, registry: Registry | None = None):
        self.project = project
        self.registry = registry or Registry()

    def selected_pages(self, selection: str | None) -> list[int]:
        return parse_page_selection(selection, self.project.page_count())

    def detect(self, selection: str | None = None, force: bool = False) -> int:
        detector_cls = Registry.require(
            self.registry.detectors, self.project.config.detection.engine, "Détecteur"
        )
        detector = detector_cls(self.project.config.detection)
        processed = 0
        for number in self.selected_pages(selection):
            page = self.project.load_page(number)
            if page.stages.get("detect") and not force:
                continue
            with Image.open(self.project.source_image(page)) as image:
                page.regions = detector.detect(
                    image.convert("RGB"), page.page_id, self.project.config.project.reading_order
                )
            page.stages.update(
                {"detect": True, "ocr": False, "translate": False, "clean": False, "render": False}
            )
            self.project.save_page(number, page)
            LOGGER.info("Page %s: %d région(s) détectée(s)", number, len(page.regions))
            processed += 1
        return processed

    def ocr(
        self,
        selection: str | None = None,
        force: bool = False,
        engine_name: str | None = None,
    ) -> int:
        name = engine_name or self.project.config.ocr.engine
        engine_cls = Registry.require(self.registry.ocr_engines, name, "Moteur OCR")
        if name == "sidecar":
            engine = engine_cls(self.project.paths.corrections_ocr)
        else:
            engine = engine_cls(self.project.config.ocr)
        processed = 0
        for number in self.selected_pages(selection):
            page = self.project.load_page(number)
            if not page.stages.get("detect"):
                raise ValidationError(f"Page {number}: exécutez d'abord la détection.")
            if page.stages.get("ocr") and not force:
                continue
            with Image.open(self.project.source_image(page)) as image:
                rgb = image.convert("RGB")
                for region in page.regions:
                    result = engine.recognize(rgb, region, page)
                    region.source_text = result.text
                    region.confidence = result.confidence
                    region.words = result.words
                    region.metadata["ocr_engine"] = name
            page.stages.update({"ocr": True, "translate": False, "clean": False, "render": False})
            self.project.save_page(number, page)
            processed += 1
        return processed

    def translate(
        self,
        selection: str | None = None,
        force: bool = False,
        translator_name: str | None = None,
        model: str | None = None,
    ) -> int:
        name = translator_name or self.project.config.translation.engine
        translator_cls = Registry.require(self.registry.translators, name, "Traducteur")
        config = self.project.config.translation
        original_model = config.model
        if model:
            config.model = model
        try:
            translator = translator_cls(config) if name == "ollama" else translator_cls()
        finally:
            config.model = original_model
        glossary = read_json(self.project.paths.glossary)
        if not isinstance(glossary, dict):
            raise ValidationError("glossary.json doit contenir un objet JSON.")
        processed = 0
        for number in self.selected_pages(selection):
            page = self.project.load_page(number)
            if not page.stages.get("ocr"):
                raise ValidationError(f"Page {number}: exécutez d'abord l'OCR.")
            if page.stages.get("translate") and not force:
                continue
            translations = translator.translate(
                page.regions,
                source_language=self.project.config.project.source_language,
                target_language=self.project.config.project.target_language,
                glossary={str(k): str(v) for k, v in glossary.items()},
            )
            for region in page.regions:
                region.translated_text = translations.get(region.region_id, "")
                region.metadata["translator"] = name
                if name == "ollama":
                    region.metadata["translation_model"] = translator.model
            page.stages.update({"translate": True, "clean": False, "render": False})
            self.project.save_page(number, page)
            processed += 1
        return processed

    def clean(self, selection: str | None = None, force: bool = False) -> int:
        name = self.project.config.cleaning.engine
        cleaner_cls = Registry.require(self.registry.cleaners, name, "Nettoyeur")
        cleaner = cleaner_cls(self.project.config.cleaning)
        processed = 0
        for number in self.selected_pages(selection):
            page = self.project.load_page(number)
            if not page.stages.get("ocr"):
                raise ValidationError(f"Page {number}: exécutez d'abord l'OCR.")
            output = self.project.paths.cleaned / self.project.output_name(page)
            mask = self.project.paths.masks / self.project.output_name(page)
            if page.stages.get("clean") and output.exists() and not force:
                continue
            cleaner.clean(self.project.source_image(page), output, mask, page)
            page.stages.update({"clean": True, "render": False})
            self.project.save_page(number, page)
            processed += 1
        return processed

    def render(self, selection: str | None = None, force: bool = False) -> int:
        name = self.project.config.typesetting.engine
        typesetter_cls = Registry.require(self.registry.typesetters, name, "Compositeur")
        typesetter = typesetter_cls(self.project.config.typesetting)
        processed = 0
        for number in self.selected_pages(selection):
            page = self.project.load_page(number)
            if not page.stages.get("translate"):
                raise ValidationError(f"Page {number}: exécutez d'abord la traduction.")
            cleaned = self.project.paths.cleaned / self.project.output_name(page)
            source = cleaned if cleaned.exists() else self.project.source_image(page)
            output = self.project.paths.rendered / self.project.output_name(page)
            if page.stages.get("render") and output.exists() and not force:
                continue
            typesetter.render(source, output, page)
            page.stages["render"] = True
            self.project.save_page(number, page)
            processed += 1
        return processed

    def run(
        self,
        selection: str | None = None,
        force: bool = False,
        ocr_engine: str | None = None,
        translator: str | None = None,
        model: str | None = None,
    ) -> dict[str, int]:
        return {
            "detect": self.detect(selection, force),
            "ocr": self.ocr(selection, force, ocr_engine),
            "translate": self.translate(selection, force, translator, model),
            "clean": self.clean(selection, force),
            "render": self.render(selection, force),
        }

    def validate(self, selection: str | None = None) -> list[str]:
        messages: list[str] = []
        for number in self.selected_pages(selection):
            page = self.project.load_page(number)
            page.validate()
            source = self.project.source_image(page)
            if not source.is_file():
                raise ValidationError(f"Image originale absente: {source}")
            messages.append(f"Page {number}: valide ({len(page.regions)} région(s))")
        return messages

    def status(self, selection: str | None = None) -> list[dict[str, object]]:
        rows: list[dict[str, object]] = []
        for number in self.selected_pages(selection):
            page = self.project.load_page(number)
            rows.append(
                {
                    "page": number,
                    "file": page.source_filename,
                    "regions": len(page.regions),
                    **{
                        stage: bool(page.stages.get(stage))
                        for stage in ("detect", "ocr", "translate", "clean", "render")
                    },
                }
            )
        return rows

    def export(self, format_name: str) -> Path:
        rendered: list[Path] = []
        for number in range(1, self.project.page_count() + 1):
            page_data = self.project.load_page(number)
            candidate = self.project.paths.rendered / self.project.output_name(page_data)
            if candidate.is_file():
                rendered.append(candidate)
        if not rendered:
            raise ValidationError("Aucune page rendue à exporter.")
        self.project.paths.exports.mkdir(parents=True, exist_ok=True)
        if format_name == "directory":
            destination = self.project.paths.exports / "pages"
            if destination.exists():
                shutil.rmtree(destination)
            destination.mkdir()
            for index, page in enumerate(rendered, start=1):
                shutil.copy2(page, destination / f"{index:04d}.png")
            return destination
        if format_name == "cbz":
            destination = self.project.paths.exports / f"{self.project.config.project.name}.cbz"
            with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for index, page in enumerate(rendered, start=1):
                    archive.write(page, arcname=f"{index:04d}.png")
            return destination
        raise ValidationError("Format d'export inconnu. Utilisez directory ou cbz.")


def list_ollama_models(base_url: str) -> list[str]:
    return OllamaClient(base_url).list_models()
