# Contribuer à GNU Comic Translator

Merci de contribuer à GNU Comic Translator.

## Préparer l'environnement

```bash
git clone https://github.com/VOTRE-COMPTE/gnu-comic-translator.git
cd gnu-comic-translator
python -m venv .venv
```

Activez l'environnement, puis :

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Les moteurs OCR lourds sont facultatifs :

```bash
python -m pip install -e ".[dev,ocr-tesseract]"
# ou
python -m pip install -e ".[dev,ocr-paddle]"
```

## Qualité

Avant une demande d'intégration :

```bash
pytest
ruff check .
python -m build
```

Une nouvelle fonctionnalité doit inclure des tests. Les tests ne doivent pas dépendre d'un modèle Ollama téléchargé, d'un accès Internet ou d'un corpus protégé par droit d'auteur.

## Architecture

- la CLI orchestre mais ne contient pas les algorithmes;
- les moteurs externes sont derrière des interfaces;
- les images originales ne sont jamais modifiées;
- les sorties intermédiaires sont reproductibles et inspectables;
- les erreurs doivent être explicites et indiquer une action corrective;
- le code reste compatible avec Python 3.10 et plus récent.

## Branches et commits

Utilisez une branche courte à partir de `main`. Les messages suivent autant que possible Conventional Commits :

```text
feat: ajouter un adaptateur OCR
fix: préserver les accents dans le rendu
Docs: documenter Ollama sous Windows
```

Chaque commit doit être signé selon le Developer Certificate of Origin :

```bash
git commit -s -m "feat: ajouter une fonction"
```

La ligne `Signed-off-by` certifie que vous avez le droit de soumettre la contribution sous la licence du projet.

## Contributions non techniques

La documentation, la traduction, les exemples libres, le tri des tickets, les tests d'installation et les rapports de bogues reproductibles sont des contributions importantes.

## Données de test

N'ajoutez pas de pages de comics commerciales. Utilisez des images synthétiques, vos propres dessins ou des œuvres dont la licence permet explicitement la redistribution.
