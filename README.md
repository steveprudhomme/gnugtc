# GNU Comic Translator

[![License: GPL v3+](https://img.shields.io/badge/License-GPLv3%2B-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Version](https://img.shields.io/badge/version-0.1.0-orange.svg)](CHANGELOG.md)
[![Console](https://img.shields.io/badge/interface-CLI-lightgrey.svg)](docs/USER_GUIDE.md)

**GNU Comic Translator est un logiciel libre et gratuit.** Il traduit localement le texte de pages de comics ou de mangas à partir d'images, sans interface graphique. Son pipeline modulaire détecte les bulles, exécute un OCR, traduit le texte avec un modèle installé dans **Ollama**, efface le texte original et compose le texte traduit dans la page.

> Version 0.1.0 : prototype alpha fonctionnel. Conservez toujours vos images originales et vérifiez les résultats avant diffusion.

## Fonctionnalités de la version 0.1.0

- projet non destructif avec images originales conservées;
- détection heuristique de bulles blanches avec OpenCV;
- ordre de lecture gauche-droite ou droite-gauche;
- OCR Tesseract, PaddleOCR ou fichiers secondaires manuels;
- traduction locale par l'API native d'Ollama;
- sorties JSON structurées et conservation des identifiants de régions;
- nettoyage par inpainting OpenCV ou remplissage de couleur;
- composition typographique avec Pillow;
- traitement page par page, sélection de pages et reprise;
- export en dossier ou en fichier CBZ;
- diagnostic de l'environnement et liste des modèles Ollama;
- architecture à adaptateurs et plugins Python.

## Installation rapide

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[ocr-tesseract]"
```

Tesseract doit aussi être installé sur Windows si ce moteur OCR est choisi. Pour PaddleOCR :

```powershell
python -m pip install -e ".[ocr-paddle]"
```

### Linux ou macOS

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[ocr-tesseract]"
```

## Ollama

Ollama doit être démarré localement. GNU Comic Translator utilise par défaut :

```text
http://127.0.0.1:11434/api/chat
```

Vérifiez les modèles déjà installés :

```bash
gct models
```

Le réglage `model = "auto"` choisit d'abord un modèle dont le nom contient `llama`, puis le premier modèle disponible. Vous pouvez fixer explicitement votre modèle :

```bash
gct init mon-comic --input ./pages --model llama3.2
```

Consultez [docs/OLLAMA.md](docs/OLLAMA.md) pour les détails.

## Premier projet

```bash
gct init mon-comic \
  --input ./pages-originales \
  --source-language en \
  --target-language fr-CA \
  --ocr-engine tesseract \
  --model auto
```

Diagnostic :

```bash
gct doctor mon-comic
```

Exécution complète :

```bash
gct run mon-comic
```

Le résultat se trouve dans :

```text
mon-comic/work/rendered/
```

Export CBZ :

```bash
gct export mon-comic --format cbz
```

## Exécution par étapes

```bash
gct detect mon-comic
gct ocr mon-comic
gct translate mon-comic
gct clean mon-comic
gct render mon-comic
gct status mon-comic
gct validate mon-comic
```

Pour retraiter certaines pages :

```bash
gct run mon-comic --pages 1,3-7 --force
```

Pour tester le pipeline sans modèle :

```bash
gct translate mon-comic --translator identity --force
gct clean mon-comic --force
gct render mon-comic --force
```

## Corrections manuelles

Chaque page possède un fichier JSON dans `work/pages/`. Vous pouvez y corriger :

- `box` : rectangle de la région;
- `source_text` : texte OCR;
- `translated_text` : traduction;
- `reading_index` : ordre de lecture.

Après une correction :

```bash
gct validate mon-comic
gct clean mon-comic --force
gct render mon-comic --force
```

Pour un OCR entièrement manuel, placez un fichier JSON dans `corrections/ocr/` et utilisez `ocr_engine = "sidecar"`. Le format est documenté dans [docs/PROJECT_FORMAT.md](docs/PROJECT_FORMAT.md).

## Arborescence d'un projet de traduction

```text
mon-comic/
├── project.toml
├── glossary.json
├── original/
├── corrections/
│   └── ocr/
├── work/
│   ├── pages/
│   ├── masks/
│   ├── cleaned/
│   └── rendered/
├── exports/
└── logs/
```

## Principales commandes

```text
gct init       Créer un projet
gct doctor     Vérifier Python, OCR et Ollama
gct models     Afficher les modèles Ollama
gct detect     Détecter les bulles
gct ocr        Reconnaître le texte
gct translate  Traduire avec Ollama
gct clean      Effacer le texte reconnu
gct render     Composer le texte traduit
gct run        Exécuter le pipeline complet
gct export     Exporter en dossier ou CBZ
gct status     Afficher l'état des pages
gct validate   Valider les fichiers du projet
```

Toutes les commandes acceptent `--help`.

## Sur quoi repose l'architecture?

Le projet reprend l'organisation simple de GNU Astrolist : paquet Python dans `src/`, tests séparés, scripts auxiliaires, configuration `pyproject.toml`, documentation à la racine et journal des changements. La logique métier est toutefois découpée en interfaces et adaptateurs parce que les moteurs OCR et les modèles locaux ont des dépendances et des comportements très différents.

Le pipeline stocke chaque résultat intermédiaire. Une erreur de traduction ne force donc pas à refaire la détection ou l'OCR. Les images originales ne sont jamais modifiées.

Voir [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Limites connues

La détection OpenCV de la version 0.1.0 vise surtout les bulles claires fermées. Elle peut manquer :

- les bulles sans contour;
- le texte dessiné directement dans l'image;
- les effets sonores stylisés;
- les bulles noires ou fortement texturées;
- les mises en page verticales complexes;
- les pages où le dessin touche le texte.

La traduction doit être relue. Le nettoyage et la composition peuvent nécessiter une correction manuelle des rectangles. Voir [docs/LIMITATIONS.md](docs/LIMITATIONS.md).

## Tests et qualité

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
python -m build
```

## Licence

GNU Comic Translator est distribué sous **GNU GPL version 3 ou ultérieure**. Consultez [LICENSE](LICENSE).

Les modèles Ollama, les polices, les moteurs OCR et les images traitées peuvent avoir leurs propres licences. L'utilisateur doit vérifier qu'il possède les droits nécessaires sur les pages et les modèles utilisés.

## Contribuer

Les contributions techniques et documentaires sont bienvenues. Consultez [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md), [VERSIONING.md](VERSIONING.md) et [ROADMAP.md](ROADMAP.md).
