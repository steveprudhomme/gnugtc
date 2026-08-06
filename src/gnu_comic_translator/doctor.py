from __future__ import annotations

import importlib.util
import platform
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import ImageFont

from .project import ComicProject
from .translation.ollama import OllamaClient


@dataclass
class Check:
    level: str
    message: str


def run_doctor(project: ComicProject | None, ollama_url: str | None = None) -> list[Check]:
    checks: list[Check] = []
    checks.append(Check("OK", f"Python {platform.python_version()} ({sys.executable})"))
    for module in ("PIL", "numpy", "cv2", "requests"):
        checks.append(
            Check("OK" if importlib.util.find_spec(module) else "ERREUR", f"Module Python {module}")
        )

    ocr_engine = project.config.ocr.engine if project else None
    if ocr_engine == "tesseract":
        if importlib.util.find_spec("pytesseract"):
            checks.append(Check("OK", "Module pytesseract"))
        else:
            checks.append(Check("ERREUR", "Module pytesseract absent"))
        configured = project.config.ocr.tesseract_cmd if project else ""
        if configured:
            configured_path = Path(configured)
            binary = str(configured_path) if configured_path.is_file() else shutil.which(configured)
        else:
            binary = shutil.which("tesseract")
        checks.append(
            Check(
                "OK" if binary else "ERREUR",
                f"Exécutable Tesseract: {binary or 'introuvable'}",
            )
        )
    elif ocr_engine == "paddle":
        checks.append(
            Check("OK" if importlib.util.find_spec("paddleocr") else "ERREUR", "Module paddleocr")
        )
    elif ocr_engine == "sidecar":
        checks.append(Check("OK", "OCR sidecar sélectionné"))

    base_url = ollama_url or (
        project.config.translation.base_url if project else "http://127.0.0.1:11434"
    )
    try:
        client = OllamaClient(base_url)
        models = client.list_models()
        if models:
            checks.append(Check("OK", f"Ollama accessible; modèles: {', '.join(models)}"))
            if project and project.config.translation.model != "auto":
                configured_model = project.config.translation.model
                checks.append(
                    Check(
                        "OK" if configured_model in models else "ERREUR",
                        f"Modèle configuré: {configured_model}",
                    )
                )
        else:
            checks.append(Check("ERREUR", "Ollama accessible, mais aucun modèle installé"))
    except Exception as exc:
        checks.append(Check("ERREUR", str(exc)))

    font = project.config.typesetting.font_path if project else "DejaVuSans.ttf"
    try:
        ImageFont.truetype(font or "DejaVuSans.ttf", 12)
        checks.append(Check("OK", f"Police disponible: {font or 'DejaVuSans.ttf'}"))
    except OSError:
        checks.append(
            Check("AVERTISSEMENT", "Police configurée introuvable; un repli sera essayé")
        )
    return checks
