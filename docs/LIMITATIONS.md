# Limites de la version 0.1.0

## Détection

Le détecteur recherche des composantes très claires qui ne touchent pas le bord de la page. Ce choix réduit les faux positifs sur les marges, mais il ne constitue pas un modèle entraîné de détection de bulles.

## OCR

La qualité dépend du moteur installé, de la résolution, de la langue, de la police et de l'orientation. Tesseract et PaddleOCR n'ont pas le même format de langue ni les mêmes performances.

## Traduction

Un modèle local peut omettre du texte, halluciner ou modifier des noms. Le schéma JSON protège la structure, pas la fidélité linguistique.

## Nettoyage

L'inpainting OpenCV convient surtout aux petites zones. Il ne reconstruit pas fidèlement un dessin complexe caché par de grandes lettres.

## Composition

La version 0.1.0 compose du texte horizontal centré. Elle ne reproduit pas automatiquement une police commerciale, un lettrage manuel, un texte courbe ou des effets sonores.

## Droit d'auteur

Le logiciel n'accorde aucun droit sur les images traitées. L'utilisateur est responsable de l'autorisation de copier, modifier, traduire et distribuer les œuvres.
