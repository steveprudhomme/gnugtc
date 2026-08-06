# Politique de sécurité

## Versions prises en charge

Pendant la phase `0.x`, seule la version la plus récente reçoit des correctifs de sécurité.

## Signaler une vulnérabilité

Ne publiez pas une vulnérabilité exploitable dans un ticket public. Communiquez-la de manière privée au mainteneur du dépôt en indiquant :

- la version concernée;
- le système d'exploitation;
- les étapes minimales de reproduction;
- les conséquences possibles;
- toute mesure temporaire connue.

Une adresse de sécurité dédiée devra être ajoutée avant la publication officielle du dépôt. En attendant, utilisez la fonction privée de signalement de sécurité de la forge choisie.

## Périmètre particulier

Le programme traite des fichiers d'image et communique avec un service Ollama local. Les rapports portant sur la traversée de chemins, l'écrasement de fichiers, la lecture de fichiers inattendus, l'injection de paramètres ou l'exposition réseau involontaire sont prioritaires.
