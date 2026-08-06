# Intégration avec Ollama

## Fonctionnement

GNU Comic Translator communique avec l'API HTTP locale d'Ollama. L'adresse par défaut est `http://127.0.0.1:11434` et la traduction utilise `POST /api/chat` avec `stream` désactivé.

## Modèles installés

```bash
gct models
```

ou avec Ollama directement :

```bash
ollama list
```

## Choix automatique

Avec :

```toml
model = "auto"
```

le programme choisit :

1. le premier modèle installé dont le nom contient `llama`;
2. sinon, le premier modèle retourné par Ollama.

Si aucun modèle n'est installé, la traduction s'arrête avec un message explicite.

## Choix explicite

```bash
gct translate mon-projet --model NOM_EXACT_DU_MODELE
```

Le nom doit correspondre à celui affiché par `gct models`.

## Adresse personnalisée

```bash
gct models --ollama-url http://127.0.0.1:11434
```

Dans `project.toml` :

```toml
[translation]
base_url = "http://127.0.0.1:11434"
```

Évitez d'exposer Ollama directement sur un réseau non fiable. Le projet suppose un service local.

## Sortie structurée

Le programme demande une réponse JSON contenant une liste de couples `region_id` et `translated_text`. Il rejette les identifiants inconnus et signale les régions absentes.

Certains modèles plus petits peuvent produire du JSON imparfait. Le programme tente de retirer les blocs Markdown, mais ne devine pas une traduction manquante.
