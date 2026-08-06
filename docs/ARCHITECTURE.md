# Architecture

## Objectif

GNU Comic Translator sépare les étapes afin que chaque moteur puisse être remplacé sans réécrire le programme.

```text
Images → Détection → OCR → Traduction → Nettoyage → Composition → Export
```

## Couches

### `cli.py`

Analyse les arguments, affiche les messages et appelle le pipeline. Elle ne contient pas d'algorithme OCR ou image.

### `models.py`

Définit les objets sérialisables : rectangle, mot OCR, région de texte et page.

### `project.py` et `config.py`

Créent et chargent les projets, gèrent les chemins et le fichier `project.toml`.

### `detection/`

Contient l'interface de détection et le détecteur OpenCV de bulles claires.

### `ocr/`

Contient les adaptateurs Tesseract, PaddleOCR et sidecar JSON. Les dépendances lourdes ne sont importées que lorsque l'adaptateur est utilisé.

### `translation/`

Contient l'adaptateur Ollama et le traducteur `identity`. L'adaptateur Ollama utilise un schéma JSON et vérifie que chaque identifiant demandé est retourné.

### `cleaning/`

Produit une page nettoyée et un masque. Le nettoyage se base d'abord sur les rectangles de mots OCR.

### `typesetting/`

Ajuste la taille de police par recherche binaire, retourne les lignes et centre le texte dans la région.

### `pipeline.py`

Orchestre les étapes et écrit les résultats intermédiaires de façon atomique.

## Plugins

Le registre charge les composants intégrés et peut découvrir des points d'entrée Python :

```text
gnu_comic_translator.detectors
gnu_comic_translator.ocr_engines
gnu_comic_translator.translators
gnu_comic_translator.cleaners
gnu_comic_translator.typesetters
```

Un plugin doit retourner un objet respectant le protocole correspondant.

## Reprise et idempotence

Chaque page possède un fichier JSON. Une étape déjà terminée est ignorée sauf avec `--force`. Une écriture temporaire suivie d'un remplacement atomique évite de laisser un JSON partiel après une interruption.

## Sécurité des fichiers

Les entrées sont copiées dans `original/`. Les chemins produits sont construits à partir de noms normalisés et restent dans le répertoire du projet. L'export CBZ ne contient que les pages rendues.
