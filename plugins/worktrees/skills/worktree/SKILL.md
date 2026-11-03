---
name: worktree
description: Choisir entre le checkout principal et un worktree, puis utiliser les cibles Make du dépôt pour créer, préparer, démarrer, lister et nettoyer les worktrees. À consulter avant la première modification dans un dépôt équipé de .worktree.conf, après un résumé du hook ou à la demande de l'utilisateur.
---

# Worktree

Utiliser les cibles `make worktree-*` du dépôt et ses instructions, normalement dans `docs/worktrees.md`. Elles fonctionnent sans ce skill et sans le plugin. Leur implémentation appartient au dépôt et peut utiliser Docker, des outils natifs ou Git seul.

## Choisir le contexte

Depuis un workspace, identifier d'abord le dépôt propriétaire de la tâche. Appeler `make -C <dépôt> worktree-advise` une fois avant la première modification :

- `FREE` : travailler dans le checkout principal.
- `BUSY` : un travail y est détecté. Sauf si la tâche concerne ce travail, préserver le checkout et créer un worktree.

Le verdict est un conseil, pas une réservation. Les modifications de la tâche rendent ensuite le checkout occupé ; conserver le premier verdict. Si l'utilisateur désigne une branche ou un worktree, suivre ce choix.

Sans contrat, proposer `worktree-set-up` ou les instructions de préparation du dépôt. Ce skill ne crée pas à lui seul les cibles manquantes.

## Créer et travailler

1. `make -C <principal> worktree-create WT_BRANCH=<branche>`, avec le nom prévu par le workflow du projet. Respecter les refus du contrat : limite, motif ou dossier déjà présent.
2. Retrouver le chemin avec `make -C <principal> worktree-path WT_BRANCH=<branche>`. Utiliser ce dossier dans chaque commande d'édition et de vérification.
3. Pour un worktree externe ou une préparation échouée : `make -C <principal> worktree-bootstrap WT_PATH=<chemin>`. Attendre le succès avant de démarrer son environnement.
4. Si des services sont nécessaires, appeler `make -C <principal> worktree-up WT_BRANCH=<branche>`, puis les commandes de tests habituelles depuis le worktree. Une tâche documentaire peut ne demander aucun service.
5. Committer, pousser et ouvrir la MR depuis le worktree. La branche existe déjà ; les stashes sont communs aux worktrees du dépôt.

Les cibles habituelles de tests doivent sélectionner les fichiers et ressources du worktree. Si cette condition n'est pas démontrée, suivre le guide du dépôt avant toute exécution susceptible d'utiliser le checkout principal.

## Terminer

Après ouverture de la MR, garder le worktree pour les ajustements de revue. Son retrait reste une décision de l'utilisateur : `make worktree-prune DRY_RUN=1` donne un aperçu, `make worktree-rm WT_BRANCH=<branche>` retire un worktree, et `make worktree-prune` nettoie les travaux terminés selon les règles du dépôt. Les appeler seulement sur demande de retrait ou de nettoyage.

Le hook et `make worktree-check` signalent l'état ; ils ne prennent pas cette décision et ne créent pas de worktree.
