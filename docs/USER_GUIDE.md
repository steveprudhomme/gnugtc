# Guide d'utilisation

## 1. Préparer les images

Placez les pages dans un dossier. Les formats acceptés sont PNG, JPEG, WEBP, BMP et TIFF. Utilisez des noms qui conservent l'ordre, par exemple `001.png`, `002.png`.

## 2. Créer le projet

```bash
gct init traduction-volume-1 --input ./scans --source-language en --target-language fr-CA
```

Pour un manga :

```bash
gct init traduction-manga --input ./scans --source-language ja --target-language fr-CA --reading-order rtl
```

## 3. Vérifier l'environnement

```bash
gct doctor traduction-volume-1
```

Corrigez les éléments marqués `[ERREUR]` avant de lancer le pipeline.

## 4. Exécuter une première page

```bash
gct run traduction-volume-1 --pages 1
```

Inspectez `work/rendered/`. Si le résultat est raisonnable, lancez le reste :

```bash
gct run traduction-volume-1 --pages 2-
```

La syntaxe `2-` signifie de la page 2 à la dernière page.

## 5. Corriger l'OCR ou la traduction

Ouvrez `work/pages/page-0001.json`, corrigez les champs, puis :

```bash
gct validate traduction-volume-1
gct clean traduction-volume-1 --pages 1 --force
gct render traduction-volume-1 --pages 1 --force
```

## 6. Modifier une région

Une boîte utilise les coordonnées :

```json
{"x": 120, "y": 80, "width": 340, "height": 180}
```

L'origine `(0, 0)` se trouve en haut à gauche.

## 7. Exporter

```bash
gct export traduction-volume-1 --format directory
gct export traduction-volume-1 --format cbz
```

## Commandes utiles

```bash
gct status traduction-volume-1
gct validate traduction-volume-1
gct models
gct --version
```
