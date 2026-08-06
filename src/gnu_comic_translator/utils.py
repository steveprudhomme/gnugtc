from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Iterable

from .errors import ValidationError

_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def natural_key(value: str) -> list[object]:
    return [int(part) if part.isdigit() else part.casefold() for part in re.split(r"(\d+)", value)]


def discover_images(directory: Path) -> list[Path]:
    if not directory.is_dir():
        raise ValidationError(f"Dossier d'images introuvable: {directory}")
    images = [
        path
        for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() in _IMAGE_EXTENSIONS
    ]
    return sorted(images, key=lambda item: natural_key(item.name))


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def write_json(path: Path, data: Any) -> None:
    atomic_write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValidationError(f"Fichier introuvable: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValidationError(f"JSON invalide dans {path}: {exc}") from exc


def parse_page_selection(spec: str | None, total: int) -> list[int]:
    if total < 0:
        raise ValueError("total doit être positif")
    if spec is None or not spec.strip() or spec.strip().lower() == "all":
        return list(range(1, total + 1))

    result: set[int] = set()
    for token in spec.split(","):
        token = token.strip()
        if not token:
            continue
        if "-" in token:
            start_text, end_text = token.split("-", 1)
            start = int(start_text) if start_text else 1
            end = int(end_text) if end_text else total
            if start > end:
                raise ValidationError(f"Plage de pages inversée: {token}")
            result.update(range(start, end + 1))
        else:
            result.add(int(token))

    invalid = sorted(page for page in result if page < 1 or page > total)
    if invalid:
        raise ValidationError(f"Pages hors limites 1-{total}: {invalid}")
    return sorted(result)


def chunked(items: list[Any], size: int) -> Iterable[list[Any]]:
    if size <= 0:
        raise ValueError("La taille de lot doit être positive.")
    for start in range(0, len(items), size):
        yield items[start : start + size]


def safe_basename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return cleaned or "page"
