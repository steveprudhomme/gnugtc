# Dépannage

## Ollama inaccessible

Vérifiez qu'Ollama est démarré puis lancez :

```bash
gct models
```

L'adresse attendue est `http://127.0.0.1:11434`.

## Aucun modèle trouvé

Installez ou sélectionnez un modèle dans Ollama, puis utilisez son nom exact avec `--model`.

## Tesseract introuvable

Le paquet Python `pytesseract` n'installe pas l'exécutable Tesseract. Installez Tesseract sur le système ou utilisez PaddleOCR/sidecar.

Sous Windows, vous pouvez ajouter dans `project.toml` :

```toml
[ocr]
tesseract_cmd = "C:/Program Files/Tesseract-OCR/tesseract.exe"
```

## Aucune bulle détectée

Essayez d'ajuster dans `project.toml` :

```toml
[detection]
white_threshold = 225
min_area_ratio = 0.001
max_area_ratio = 0.45
```

Vous pouvez aussi modifier directement le JSON de page après une détection ou utiliser un fichier sidecar.

## Texte trop petit

Augmentez `max_font_size`, réduisez `margin` ou raccourcissez la traduction dans `project.toml` et le fichier de page.

## Recommencer une étape

```bash
gct translate mon-projet --force
gct clean mon-projet --force
gct render mon-projet --force
```
