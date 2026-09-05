## Git hook existant

T'en penses quoi de rajouter des infos sur la PR ouverte (ou pas si y'en as pas d'ouverte), mais justement avec glab ? Trop long ?
Mais en gros ça permettrait de tout de suite voir, si y'a une PR ouverte avec son numéro !XXX, + montrer son status de CI, + si y'a des commentaires unresolved ?

### Choix retenu (2026-09-05)

- Le hook enrichit le contexte de session avec le MR de la branche courante via `glab mr list --source-branch`, avec un timeout best-effort de 1 seconde.
- Il n'injecte pas le titre du MR, généralement redondant avec le dernier commit.
- En mono-repo, il affiche le numéro du MR, le nombre de threads de review humains non résolus et l'état de la CI, sans injecter le titre.
- En multi-repo, il reste léger et affiche uniquement `MR opened: !<iid>` ou `No MR opened` pour chaque dépôt.
- Le contexte commence par le nombre de dépôts détectés et sépare les dépôts par des retours à la ligne.
- Les états de CI sont rendus en phrases courtes (`CI green`, `CI red`, `CI running`) plutôt qu'en champs abrégés.
- S'il n'y a qu'un seul dépôt détecté, il tente en plus de récupérer le statut du pipeline avec `glab api projects/<id>/merge_requests/<iid>`; un timeout `glab` est affiché dans le contexte sans bloquer la session.
- S'il y a plusieurs dépôts, il reste léger et n'affiche que la présence ou l'absence d'un MR pour chaque dépôt, sans requête détaillée de pipeline.
- L'absence de `glab`, une authentification invalide ou un timeout sont des états de contexte, pas des erreurs bloquantes. Les skills de review doivent refaire une lecture détaillée lorsque les commentaires ou la CI sont nécessaires.

## Amélioration du workflow de review, (et même de dev?)

Lié à /address-mr-comments & /get-mr-comments

Mon soucis est que souvent mes reviwevers, ou moi même remontons des pbs similaires. C'est un peu chiant. Quand c'est moi ça va, mais ça px agacer mes reviewers. Y'a bien le soucis d'instructions locales &à ajuster, mais de façon rélaliste, les agents non déterministes les oublient souvent.

Je me demande si faudrait pas gérer ça mieux :
3 idées :

- générer un historique de mes commentaires de review, les stocker sous un format défini, un code, un type, un lien vers le commentaire ?
  Forcément tout ça se base sur glab, j'aurais ptet même un skill chronicle like pour checker toutes mes PRs & les comms & comment j'ai répondu.
- A chaque retour de review, check les commentaires du reviewer et déterminer si on ajouter une occurence, à un existant, trouver pq on l'a pas appliqué si existe déjà, sinon rajouter une occurence ? mais pas cq commentaire le mériterait nnplus.
- Faire un skill d'implem, qui globalement fais l'implem, puis lance une review en sub agent qd tout est ok? Aec ces règles spécifiques?
- Faudrait aussi en vrai que même en plan mode on utilise ça...

Voilà, c'est pas encore clair.

Je sais psa bien si on utilise la memory, si on utilise in fichier versionné, si on utilise un fichier non versionné, si on utilise un autre tool ?

Pbs :

- Je change souvent d erepo
- Je suis des fois sur un repo "racine" avec 5 sub repos, et faut bien avoir les insftructions/erreurs de review de cq. Certaines sont globales, mais pas toutes...
- Si je switch de PC / provider d'iA, / GHCP CLI, vs GHCP vsc, vs codex cli, vs ???

Autre point, un peu lié y'aurait une histoire de scope.
SI on est dans du frontend, vue en mode clean archi ('jai ça au taffe), si on est en twig, si on est en backend symfonny, api platform, etc ... de la CI:CD ? du helm ?
ça permettrait ptet de déjà filtrer tout le bordel...
