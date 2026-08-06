from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from . import __version__
from .doctor import run_doctor
from .errors import GCTError
from .pipeline import Pipeline, list_ollama_models
from .project import ComicProject


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gct",
        description="GNU Comic Translator — traduction locale de comics et mangas",
    )
    parser.add_argument(
        "--version", action="version", version=f"GNU Comic Translator {__version__}"
    )
    parser.add_argument("--verbose", action="store_true", help="Afficher les journaux détaillés")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="Créer un projet")
    init.add_argument("project")
    init.add_argument("--input", required=True, dest="input_dir")
    init.add_argument("--source-language", default="en")
    init.add_argument("--target-language", default="fr-CA")
    init.add_argument("--reading-order", choices=("ltr", "rtl"), default="ltr")
    init.add_argument(
        "--ocr-engine",
        choices=("tesseract", "paddle", "sidecar"),
        default="tesseract",
    )
    init.add_argument("--model", default="auto")
    init.add_argument("--overwrite", action="store_true")

    doctor = sub.add_parser("doctor", help="Vérifier l'installation")
    doctor.add_argument("project", nargs="?")
    doctor.add_argument("--ollama-url", default=None)

    models = sub.add_parser("models", help="Afficher les modèles Ollama")
    models.add_argument("--ollama-url", default="http://127.0.0.1:11434")

    for name, help_text in (
        ("detect", "Détecter les régions de texte"),
        ("ocr", "Reconnaître le texte"),
        ("translate", "Traduire les régions"),
        ("clean", "Effacer le texte original"),
        ("render", "Composer les traductions"),
        ("run", "Exécuter le pipeline complet"),
        ("status", "Afficher l'état du projet"),
        ("validate", "Valider les données du projet"),
    ):
        command = sub.add_parser(name, help=help_text)
        command.add_argument("project")
        command.add_argument("--pages", default=None, help="Ex.: 1,3-7 ou 2-")
        if name in {"detect", "ocr", "translate", "clean", "render", "run"}:
            command.add_argument("--force", action="store_true")
        if name in {"ocr", "run"}:
            command.add_argument("--ocr-engine", choices=("tesseract", "paddle", "sidecar"))
        if name in {"translate", "run"}:
            command.add_argument("--translator", choices=("ollama", "identity"))
            command.add_argument("--model")
        if name == "status":
            command.add_argument("--json", action="store_true", dest="as_json")

    export = sub.add_parser("export", help="Exporter les pages rendues")
    export.add_argument("project")
    export.add_argument("--format", choices=("directory", "cbz"), default="cbz")
    return parser


def _project(path: str) -> ComicProject:
    return ComicProject.open(Path(path))


def _print_status(rows: list[dict[str, object]]) -> None:
    headers = ["page", "file", "regions", "detect", "ocr", "translate", "clean", "render"]
    widths = {header: len(header) for header in headers}
    for row in rows:
        for header in headers:
            widths[header] = max(widths[header], len(str(row[header])))
    print("  ".join(header.ljust(widths[header]) for header in headers))
    print("  ".join("-" * widths[header] for header in headers))
    for row in rows:
        print("  ".join(str(row[header]).ljust(widths[header]) for header in headers))


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
    )
    try:
        if args.command == "init":
            project = ComicProject.create(
                args.project,
                args.input_dir,
                source_language=args.source_language,
                target_language=args.target_language,
                reading_order=args.reading_order,
                ocr_engine=args.ocr_engine,
                model=args.model,
                overwrite=args.overwrite,
            )
            print(f"Projet créé: {project.paths.root}")
            print(f"Pages importées: {project.page_count()}")
            return 0
        if args.command == "doctor":
            project = _project(args.project) if args.project else None
            checks = run_doctor(project, args.ollama_url)
            for check in checks:
                print(f"[{check.level}] {check.message}")
            return 1 if any(check.level == "ERREUR" for check in checks) else 0
        if args.command == "models":
            models = list_ollama_models(args.ollama_url)
            for model in models:
                print(model)
            return 0

        project = _project(args.project)
        pipeline = Pipeline(project)
        if args.command == "detect":
            print(f"Pages traitées: {pipeline.detect(args.pages, args.force)}")
        elif args.command == "ocr":
            print(f"Pages traitées: {pipeline.ocr(args.pages, args.force, args.ocr_engine)}")
        elif args.command == "translate":
            count = pipeline.translate(
                args.pages, args.force, args.translator, args.model
            )
            print(f"Pages traitées: {count}")
        elif args.command == "clean":
            print(f"Pages traitées: {pipeline.clean(args.pages, args.force)}")
        elif args.command == "render":
            print(f"Pages traitées: {pipeline.render(args.pages, args.force)}")
        elif args.command == "run":
            result = pipeline.run(
                args.pages,
                args.force,
                args.ocr_engine,
                args.translator,
                args.model,
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "status":
            rows = pipeline.status(args.pages)
            if args.as_json:
                print(json.dumps(rows, ensure_ascii=False, indent=2))
            else:
                _print_status(rows)
        elif args.command == "validate":
            for message in pipeline.validate(args.pages):
                print(message)
        elif args.command == "export":
            print(pipeline.export(args.format))
        return 0
    except GCTError as exc:
        print(f"ERREUR: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Interrompu.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
