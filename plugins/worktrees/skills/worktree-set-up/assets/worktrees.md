# Utiliser les worktrees du dépôt

Le dépôt fournit les cibles `make worktree-*` et leurs aides locales. Le plugin, ses skills et son hook sont facultatifs. Les commandes ci-dessous fonctionnent avec GNU Make, Bash 4+, Git 2.31+, Python 3.9+ et les outils déclarés par le projet. Docker n'est nécessaire que si son environnement l'utilise.

## Commencer une tâche

Depuis le dépôt, appeler `make worktree-advise` avant la première modification. `FREE` conseille le checkout principal ; `BUSY` indique un travail détecté. Sauf si la tâche concerne ce travail, préserver le principal et créer un worktree :

```bash
make worktree-create WT_BRANCH=feat/exemple
make worktree-path WT_BRANCH=feat/exemple
make worktree-up WT_BRANCH=feat/exemple
```

Éditer et lancer les tests depuis le chemin affiché, avec les commandes habituelles du projet. Le démarrage et les tests sont distincts. Sans service nécessaire, le démarrage peut ne rien faire. Le verdict est un conseil, pas une réservation entre sessions.

La création réutilise la branche locale, suit `origin/<branche>` si elle existe, sinon part de `WT_BASE`. Le principal conserve son checkout ; les références Git sont communes. La préparation peut copier les dépendances et fichiers ignorés selon les recettes du projet. Utiliser `make worktree-bootstrap WT_BRANCH=...` pour réparer, ou `WT_PATH=<chemin>` pour adopter un worktree externe. Un échec de préparation interdit `worktree-up` jusqu'à une nouvelle réussite.

## Commandes disponibles

| Commande                                | Effet                                                        |
| --------------------------------------- | ------------------------------------------------------------ |
| `make worktree-check`                   | Résumé en lecture seule, appelé aussi par le hook facultatif |
| `make worktree-advise`                  | Conseil sur le principal, sans réservation                   |
| `make worktree-create WT_BRANCH=...`    | Créer et préparer sans démarrer les services                 |
| `make worktree-bootstrap WT_BRANCH=...` | Préparer ou réparer un worktree lié                          |
| `make worktree-up WT_BRANCH=...`        | Démarrer son environnement après préparation valide          |
| `make worktree-down WT_BRANCH=...`      | Arrêter les services en conservant les données               |
| `make worktree-rm WT_BRANCH=...`        | Retirer l'environnement et le worktree, garder la branche    |
| `make worktree-list`                    | Inventaire, MR et motifs de conservation                     |
| `make worktree-prune DRY_RUN=1`         | Aperçu en lecture seule du nettoyage                         |
| `make worktree-path WT_BRANCH=...`      | Chemin existant ou prévu, sans création                      |

Les opérations sur un worktree existant acceptent aussi `WT_PATH=<chemin>`. `FORCE=1` autorise explicitement le retrait de ses changements non commités avec `worktree-rm`. Les worktrees verrouillés restent protégés.

## Finir une tâche

Committer, pousser et ouvrir la MR depuis le worktree. Le garder pour la revue. Le retrait et le nettoyage sont des décisions de l'utilisateur : `make worktree-prune` retire les travaux terminés, avec leurs branches locales. L'aperçu `DRY_RUN=1` utilise les références locales existantes ; le nettoyage réel les rafraîchit et s'arrête si cette récupération échoue.

Le nettoyage conserve les worktrees sales, externes au dossier géré, en HEAD détaché ou contenant des commits absents de la MR terminée. Sans données MR utilisables, il exige une branche distante supprimée et un HEAD déjà intégré à la base. Un squash peut donc demander un retrait manuel. Les stashes sont partagés entre les worktrees du dépôt.

## Emplacement et sessions

`WT_HOME`, variable personnelle, vaut `~/worktrees` par défaut. Chaque dossier se trouve sous `<dépôt>/<branche-normalisée>-<empreinte>`. La configuration versionnée `.worktree.conf` fixe la base, la limite et les motifs du projet. Le Makefile et ses aides sont livrés avec le dépôt ; ils ne référencent aucun cache de plugin.

Depuis un workspace sans dépôt Git, choisir le dépôt propriétaire et utiliser `make -C <dépôt> ...`. Un changement sur deux dépôts demande deux branches et deux worktrees. Depuis un worktree, les cibles retrouvent le principal pour ses recettes et sa configuration. Rendre les dossiers accessibles à l'IDE et à l'agent, et reprendre les consignes communes si les worktrees sont hors du workspace.

Avec le plugin, le hook résume les dépôts équipés au début de session et le skill guide les appels. Sans lui, suivre ce guide ; les commandes et leurs garanties restent les mêmes.
