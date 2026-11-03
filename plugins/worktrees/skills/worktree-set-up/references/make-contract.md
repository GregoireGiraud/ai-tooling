# Contrat Make

Les dix cibles publiques appartiennent au dépôt. Les [instructions à copier](../assets/worktrees.md) en donnent l'usage autonome. Un projet peut remplacer l'exemple tant qu'il conserve les comportements ci-dessous.

## Interface publique

| Cible                              | Comportement attendu                                                                                    |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `worktree-check`                   | Résumer l'état, les travaux supprimables et les préparations absentes, sans mutation                    |
| `worktree-advise`                  | Conseiller `FREE` ou `BUSY`, sans réserver ni modifier le checkout                                      |
| `worktree-create WT_BRANCH=...`    | Créer puis préparer le worktree, sans démarrer ses services                                             |
| `worktree-bootstrap WT_BRANCH=...` | Préparer ou réparer ; `WT_PATH=...` permet l'adoption d'un worktree externe                             |
| `worktree-up WT_BRANCH=...`        | Exiger une préparation valide puis démarrer l'environnement                                             |
| `worktree-down WT_BRANCH=...`      | Arrêter cet environnement en conservant ses données                                                     |
| `worktree-rm WT_BRANCH=...`        | Retirer environnement et worktree, conserver la branche ; refuser les changements locaux sauf `FORCE=1` |
| `worktree-list`                    | Lister les worktrees, leurs MR, leur préparation et le motif de conservation                            |
| `worktree-prune DRY_RUN=1`         | Prévisualiser le nettoyage sans modifier les références, inscriptions, dossiers ou ressources           |
| `worktree-path WT_BRANCH=...`      | Afficher le chemin existant ou prévu, sans créer de dossier                                             |

Sans `DRY_RUN=1`, `worktree-prune` récupère les références puis retire les worktrees propres et gérés dont le travail est terminé, avec leur branche locale. Un échec de récupération interrompt le nettoyage. Une MR fusionnée ou fermée n'autorise le retrait que si son dernier SHA égale le HEAD local. Sans données MR utilisables, la branche distante doit être supprimée et le HEAD intégré à la base. Un squash peut donc nécessiter une décision manuelle. `rm` et `prune` restent des actions demandées par l'utilisateur.

## Exemple autonome

Copier `assets/worktree.mk` et `assets/worktree.sh` dans `.make/`, puis inclure le premier depuis le Makefile racine. Le Makefile expose le contrat ; son aide locale porte les opérations Git communes. Elle n'est jamais appelée depuis le cache du plugin. Les dix cibles fonctionnent après copie, même sans skills ni hook.

Les recettes facultatives `worktree-env-bootstrap`, `worktree-env-up`, `worktree-env-down` et `worktree-env-rm` adaptent l'environnement. Vides, elles conviennent à Git seul. `worktree-env-busy` peut écrire un motif d'activité, par exemple des tests natifs en cours ; son absence d'output indique qu'elle ne détecte rien. Cette cible doit rester en lecture seule.

Les recettes d'environnement s'exécutent depuis le checkout principal et reçoivent :

| Paramètre   | Sens                                                                   |
| ----------- | ---------------------------------------------------------------------- |
| `WT_DEST`   | Chemin absolu du worktree visé                                         |
| `WT_ID`     | Identité stable de l'environnement, distincte pour deux worktrees liés |
| `WT_BRANCH` | Branche actuelle du worktree                                           |

Elles doivent refuser une destination vide, le checkout principal et un worktree d'un autre dépôt. Elles doivent pouvoir être relancées. La préparation invalide d'abord son marqueur et ne le réécrit qu'après succès. Les identités de l'exemple utilisent les métadonnées Git propres au worktree ; renommer sa branche ne change pas ses ressources. Les noms de dossiers incluent aussi une empreinte pour distinguer `feat/a`, `feat-a`, `a.b` et `a-b`.

## Configuration

`.worktree.conf` contient des lignes `KEY=value`, analysées comme des données. L'exemple ne source jamais ce fichier. L'environnement du processus prime sur la configuration, puis viennent les valeurs par défaut.

| Clé                 | Défaut                    | Sens                                                                |
| ------------------- | ------------------------- | ------------------------------------------------------------------- |
| `WT_BASE`           | `origin/HEAD`             | Base des nouvelles branches                                         |
| `WT_MAX`            | `3`                       | Nombre maximal de worktrees liés hors principal, y compris externes |
| `WT_BRANCH_PATTERN` | `^[a-z0-9][a-z0-9._/-]*$` | Motif admis pour créer une branche                                  |
| `WT_ACTIVE_MINUTES` | `30`                      | Activité récente de HEAD hors branche de base                       |
| `WT_GLAB_TIMEOUT`   | `3`                       | Délai de lecture d'une MR, en secondes                              |

`WT_HOME`, personnel, se définit dans l'environnement. Par défaut, les dossiers sont sous `~/worktrees/<dépôt>/<branche-normalisée>-<empreinte>`. Choisir un emplacement accessible à l'IDE et aux outils autorisés. Une `.worktree.conf` est un marqueur d'adoption ; sa présence ne remplace pas la vérification du contrat.
