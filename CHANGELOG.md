# Journal des changements

Ce projet suit [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le [versionnage sémantique](https://semver.org/lang/fr/).

## [Non publié]

## [0.1.0] - 2026-08-05

### Ajouté

- Première version alpha de GNU Comic Translator.
- Interface exclusivement en ligne de commande.
- Création de projets non destructifs à partir d'un dossier d'images.
- Détection heuristique de bulles blanches avec OpenCV.
- Adaptateurs OCR pour Tesseract, PaddleOCR et fichiers secondaires JSON.
- Traducteur Ollama utilisant l'API locale `/api/chat`.
- Sélection automatique ou explicite d'un modèle Ollama installé.
- Sortie structurée avec conservation des identifiants de régions.
- Traducteur `identity` pour les tests hors modèle.
- Nettoyage par inpainting OpenCV ou remplissage de couleur.
- Composition typographique automatique avec Pillow.
- Traitement par étapes, sélection de pages, reprise et option `--force`.
- Validation des projets, état des pages et diagnostic de l'installation.
- Export vers un dossier ou une archive CBZ.
- Documentation, tests, modèles de contribution et intégration continue.
