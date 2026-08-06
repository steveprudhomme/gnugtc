from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from .config import AppConfig, load_config, write_config
from .errors import ValidationError
from .models import PageData
from .utils import discover_images, read_json, safe_basename, write_json


@dataclass(frozen=True)
class ProjectPaths:
    root: Path

    @property
    def config(self) -> Path:
        return self.root / "project.toml"

    @property
    def glossary(self) -> Path:
        return self.root / "glossary.json"

    @property
    def original(self) -> Path:
        return self.root / "original"

    @property
    def pages(self) -> Path:
        return self.root / "work" / "pages"

    @property
    def masks(self) -> Path:
        return self.root / "work" / "masks"

    @property
    def cleaned(self) -> Path:
        return self.root / "work" / "cleaned"

    @property
    def rendered(self) -> Path:
        return self.root / "work" / "rendered"

    @property
    def corrections_ocr(self) -> Path:
        return self.root / "corrections" / "ocr"

    @property
    def exports(self) -> Path:
        return self.root / "exports"

    @property
    def logs(self) -> Path:
        return self.root / "logs"

    def page_json(self, page_number: int) -> Path:
        return self.pages / f"page-{page_number:04d}.json"


@dataclass
class ComicProject:
    paths: ProjectPaths
    config: AppConfig

    @classmethod
    def open(cls, root: Path | str) -> "ComicProject":
        paths = ProjectPaths(Path(root).expanduser().resolve())
        config = load_config(paths.config)
        project = cls(paths=paths, config=config)
        project.ensure_structure()
        return project

    @classmethod
    def create(
        cls,
        root: Path | str,
        input_dir: Path | str,
        *,
        source_language: str,
        target_language: str,
        reading_order: str,
        ocr_engine: str,
        model: str,
        overwrite: bool = False,
    ) -> "ComicProject":
        root_path = Path(root).expanduser().resolve()
        input_path = Path(input_dir).expanduser().resolve()
        images = discover_images(input_path)
        if not images:
            raise ValidationError(f"Aucune image compatible dans {input_path}")
        if root_path.exists() and any(root_path.iterdir()):
            if not overwrite:
                raise ValidationError(
                    f"Le dossier {root_path} existe et n'est pas vide. Utilisez --overwrite."
                )
            shutil.rmtree(root_path)
        root_path.mkdir(parents=True, exist_ok=True)
        paths = ProjectPaths(root_path)
        for directory in (
            paths.original,
            paths.pages,
            paths.masks,
            paths.cleaned,
            paths.rendered,
            paths.corrections_ocr,
            paths.exports,
            paths.logs,
        ):
            directory.mkdir(parents=True, exist_ok=True)

        config = AppConfig()
        config.project.name = root_path.name
        config.project.source_language = source_language
        config.project.target_language = target_language
        config.project.reading_order = reading_order
        config.ocr.engine = ocr_engine
        config.translation.model = model
        write_config(paths.config, config)
        write_json(paths.glossary, {})

        used: set[str] = set()
        for index, source in enumerate(images, start=1):
            base = safe_basename(source.name)
            if base in used:
                base = f"{index:04d}_{base}"
            used.add(base)
            destination = paths.original / base
            shutil.copy2(source, destination)
            with Image.open(destination) as image:
                width, height = image.size
            page = PageData(
                page_id=f"page-{index:04d}",
                source_filename=base,
                width=width,
                height=height,
                stages={
                    "detect": False,
                    "ocr": False,
                    "translate": False,
                    "clean": False,
                    "render": False,
                },
            )
            write_json(paths.page_json(index), page.to_dict())
        return cls(paths=paths, config=config)

    def ensure_structure(self) -> None:
        for directory in (
            self.paths.original,
            self.paths.pages,
            self.paths.masks,
            self.paths.cleaned,
            self.paths.rendered,
            self.paths.corrections_ocr,
            self.paths.exports,
            self.paths.logs,
        ):
            directory.mkdir(parents=True, exist_ok=True)

    def page_files(self) -> list[Path]:
        return sorted(self.paths.pages.glob("page-*.json"))

    def page_count(self) -> int:
        return len(self.page_files())

    def load_page(self, page_number: int) -> PageData:
        return PageData.from_dict(read_json(self.paths.page_json(page_number)))

    def save_page(self, page_number: int, page: PageData) -> None:
        page.validate()
        write_json(self.paths.page_json(page_number), page.to_dict())

    def source_image(self, page: PageData) -> Path:
        return self.paths.original / page.source_filename

    def output_name(self, page: PageData) -> str:
        stem = safe_basename(Path(page.source_filename).stem)
        return f"{page.page_id}_{stem}.png"
