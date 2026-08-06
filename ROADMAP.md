# Feuille de route

## Version 0.1.x — stabilisation

- Corriger les incompatibilités découvertes avec différentes versions de Tesseract et PaddleOCR.
- Améliorer les messages d'erreur sous Windows.
- Ajouter davantage de tests avec de petites images synthétiques.
- Documenter les modèles Ollama testés par la communauté.
- Stabiliser le format JSON des pages.

## Version 0.2.0 — manga et détection

- Détection distincte du contenant et du texte.
- Adaptateur MangaOCR.
- Texte vertical et orientation automatique.
- Meilleur ordre de lecture des panneaux et des bulles.
- Outil CLI d'ajout, suppression et déplacement de régions.
- Visualisation de contrôle exportée avec rectangles et numéros.

## Version 0.3.0 — formats de livres

- Importation directe CBZ et CBR lorsque les outils requis sont disponibles.
- Export PDF facultatif.
- Métadonnées de volume et conservation des noms de pages.
- Traitement par lots de plusieurs chapitres.

## Version 0.4.0 — qualité de traduction

- Mémoire de traduction locale.
- Glossaire par personnage et série.
- Contexte configurable sur plusieurs pages.
- Vérifications de longueur, noms propres et ponctuation.
- Comparaison de plusieurs propositions de traduction.

## Version 0.5.0 — image et typographie

- Inpainting local avancé facultatif.
- Détection de police et de style.
- Effets sonores, contours, rotation et texte courbe.
- Profils de composition comics, manga et franco-belge.

## Version 0.9.0 — gel des interfaces

- Stabiliser les interfaces de plugins.
- Ajouter un mécanisme de migration des projets.
- Couverture de tests renforcée sur Windows et Linux.

## Version 1.0.0 — première version stable

- Commandes et format de projet stables.
- Installation documentée et reproductible.
- Traitement robuste de volumes complets avec reprise.
- Politique de compatibilité et de migration publiée.
