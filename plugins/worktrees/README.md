# Worktrees

**Version: 0.1.0** | [Marketplace ai-tooling](../..)

Équiper chaque dépôt d'un contrat Make autonome pour gérer ses worktrees Git, avec ou sans Docker.

## Composants

| Nom                                                                         | Type    | Description                                              |
| --------------------------------------------------------------------------- | ------- | -------------------------------------------------------- |
| [worktree-set-up](skills/worktree-set-up/SKILL.md)                          | Skill   | Installer et vérifier le contrat dans un dépôt           |
| [worktree](skills/worktree/SKILL.md)                                        | Skill   | Guider l'agent avec les cibles Make du dépôt             |
| [worktree.mk](skills/worktree-set-up/assets/worktree.mk)                    | Exemple | Fournir les dix cibles publiques                         |
| [worktree.sh](skills/worktree-set-up/assets/worktree.sh)                    | Exemple | Aide locale à copier avec le Makefile                    |
| [Adaptateur Symfony](skills/worktree-set-up/assets/symfony/worktree-env.mk) | Exemple | Isoler Compose et les commandes habituelles de tests     |
| [Instructions autonomes](skills/worktree-set-up/assets/worktrees.md)        | Modèle  | Utiliser les cibles sans installer les skills            |
| [Hook Codex](com.openai/hooks.json)                                         | Hook    | Déclarer le résumé de session pour un client compatible  |
| [Hook Copilot](com.github.copilot/hooks/hooks.json)                         | Hook    | Lire l'état des dépôts au début de session               |
| [Hook Claude](hooks/hooks.json)                                             | Hook    | Lire l'état des dépôts au début de session               |
| [worktree-status](hooks/bash/worktree-status.sh)                            | Hook    | Découvrir les dépôts puis appeler leur cible Make d'état |

## Responsabilités

Le plugin définit le [contrat Make](skills/worktree-set-up/references/make-contract.md), fournit des exemples et guide leur installation. Le dépôt possède ses cibles, leurs aides, sa configuration et ses instructions. Une personne, un autre agent ou un script utilise ces mêmes cibles sans installer le plugin. Les fichiers copiés ne dépendent d'aucun chemin dans son cache.

Le hook appelle uniquement `make worktree-check` dans les dépôts ayant un `.worktree.conf`. Depuis un workspace sans dépôt Git, il inspecte ses dépôts enfants directs ; depuis un sous-dossier ou un worktree lié, il retrouve le checkout principal. Il transmet un résumé sans créer, préparer, démarrer ni supprimer de worktree. Un contrat incomplet ou trop lent donne une indication, sans repli vers un script du plugin.

Les skills ajoutent le guidage et le hook ajoute le rappel automatique. Sans eux, les [instructions copiées](skills/worktree-set-up/assets/worktrees.md) expliquent les commandes à lancer.

## Prérequis

L'exemple autonome utilise GNU Make, Bash 4+, Git 2.31+, Python 3.9+ et les utilitaires usuels de Linux ou WSL. `glab` est facultatif pour lire l'état des MR ; son absence utilise les références Git. Le hook nécessite aussi GNU `timeout` pour borner son exécution.

L'[exemple Symfony/Compose](skills/worktree-set-up/references/compose-isolation.md) nécessite Docker Compose 2.24.4+ et des images déjà préparées depuis le checkout principal. Docker est une dépendance de cet exemple, pas du contrat Make.

## Historique

### v0.1.0

- Ajouter le contrat Make autonome, les exemples à copier, les deux skills et le hook d'état pour les trois clients.
