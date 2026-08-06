# Format de projet

## `project.toml`

Le fichier contient les paramètres du projet, de la détection, de l'OCR, de la traduction, du nettoyage et de la composition.

## Fichier de page

Exemple réduit :

```json
{
  "page_id": "page-0001",
  "source_filename": "001.png",
  "width": 1600,
  "height": 2400,
  "stages": {"detect": true, "ocr": true, "translate": false},
  "regions": [
    {
      "region_id": "page-0001-region-001",
      "reading_index": 1,
      "box": {"x": 100, "y": 100, "width": 500, "height": 260},
      "source_text": "Hello!",
      "translated_text": "",
      "confidence": 0.93,
      "words": []
    }
  ]
}
```

## OCR sidecar

Pour `ocr_engine = "sidecar"`, créez :

```text
corrections/ocr/001.json
```

Exemple :

```json
{
  "regions": {
    "page-0001-region-001": {
      "text": "Hello!",
      "confidence": 1.0
    }
  }
}
```

Les mots et boîtes sont facultatifs. Sans boîtes de mots, le nettoyage automatique peut être moins précis.

## Glossaire

`glossary.json` est un objet JSON simple :

```json
{
  "Daily Planet": "Daily Planet",
  "Metropolis": "Metropolis"
}
```
