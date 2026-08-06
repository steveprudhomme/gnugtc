# Politique de versionnage

GNU Comic Translator suit le versionnage sémantique sous la forme `MAJEURE.MINEURE.CORRECTIF`.

## Développement initial

Les versions `0.x.y` sont des versions de développement. Les interfaces et le format de projet peuvent encore évoluer, mais tout changement incompatible doit être annoncé dans `CHANGELOG.md`.

## Correctif

Le troisième nombre augmente pour une correction compatible :

```text
0.1.0 → 0.1.1
```

## Version mineure

Le deuxième nombre augmente pour un ensemble significatif de nouvelles fonctionnalités :

```text
0.1.3 → 0.2.0
```

Pendant la période `0.x`, une version mineure peut inclure un changement incompatible clairement documenté.

## Version majeure

La version `1.0.0` marquera la stabilité des commandes principales, du format de projet et des interfaces de plugins. Après `1.0.0`, tout changement incompatible augmente le premier nombre.

## Préversions

Les préversions peuvent utiliser :

```text
0.2.0-alpha.1
0.2.0-beta.1
0.2.0-rc.1
```

## Étiquettes Git

Chaque publication officielle reçoit une étiquette annotée :

```bash
git tag -a v0.1.0 -m "GNU Comic Translator 0.1.0"
git push origin v0.1.0
```

## Source du numéro

`pyproject.toml` est la source principale du numéro. Le programme le lit à partir des métadonnées du paquet et l'affiche avec :

```bash
gct --version
```
