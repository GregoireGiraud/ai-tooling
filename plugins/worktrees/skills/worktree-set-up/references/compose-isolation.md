# Isolation Compose

Cette adaptation est facultative et demande Docker Compose 2.24.4+ pour `!override`. Le [contrat Make](make-contract.md) fonctionne aussi avec des outils natifs ou Git seul.

## Audit

| Ressource                           | Risque                                        | Adaptation                                                                                                              |
| ----------------------------------- | --------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `container_name`                    | Nom global partagé                            | Retirer le nom dans le principal si ses utilisateurs l'acceptent, sinon `container_name: !reset null` dans la surcharge |
| Ports publiés                       | Collision sur l'hôte                          | `ports: !reset []` dans les services du worktree                                                                        |
| Réseau externe ou nommé globalement | Alias DNS partagés                            | Attacher les services à un réseau privé ; effacer les propriétés `name` et `external` héritées de ce réseau             |
| Volume nommé ou externe             | Données partagées avec le principal           | Effacer explicitement `name` et `external`, puis vérifier le nom résolu                                                 |
| Stockage hôte modifiable            | Écritures dans les fichiers du principal      | Utiliser un chemin propre au worktree ; les partages voulus doivent être en lecture seule                               |
| Image construite sans `image:`      | Image différente selon le projet              | Choisir une image réutilisable ; construire les images depuis le principal                                              |
| URLs et noms d'hôtes                | Appel à la base ou API du principal           | Pointer vers les services privés ou simuler la dépendance dans les tests                                                |
| Services de développement           | Consommateurs, serveur web ou outils inutiles | Les placer dans un profil du principal et vérifier les dépendances des services conservés                               |

Omettre une propriété dans une surcharge ne l'efface pas. Un volume de base `name: main-data, external: true` reste partagé si la surcharge contient seulement `{}`. Le [modèle](../assets/symfony/compose.worktree.tpl.yaml) utilise :

```yaml
volumes:
  postgres-data:
    name: !reset null
    external: !reset false
```

Vérifier le résultat de `docker compose config` : le nom doit être préfixé par `WT_ID` et le volume ne doit plus être externe. Éviter de renommer les volumes du principal pour préparer les worktrees ; cela demande une décision sur ses données existantes.

## Exemple Symfony

Copier `worktree-env.mk`, `worktree-compose.sh` et `worktree-compose-check.py` depuis `assets/symfony/` vers `.make/`. Copier `compose.worktree.tpl.yaml` à la racine. Adapter les services `app` et `db`, les volumes et `WT_TEST_DB_TARGET` avant adoption. Inclure `.make/worktree-env.mk` après `.make/worktree.mk`.

La préparation copie `WT_COPY` si les fichiers manquent, rend `compose.worktree.yaml` puis vérifie la configuration résolue. Ignorer ce fichier généré dans Git. Le validateur examine tous les services de la configuration résolue, y compris les profils activés, et toutes ses déclarations de volumes et réseaux. Il refuse les ports, noms et réseaux partagés, les volumes non isolés et les stockages modifiables hors worktree. Les fichiers copiés peuvent être obsolètes par rapport au lockfile ; la recette du projet doit installer les dépendances nécessaires avant les tests.

Dans un worktree lié, l'adaptateur exporte la sélection `compose.yaml:compose.worktree.yaml` et neutralise un nom de projet hérité. Ainsi, les recettes habituelles utilisant `docker compose` appliquent la même surcharge. Le `compose.override.yaml` existant du principal reste intact et n'est pas chargé dans le worktree. Une surcharge manquante provoque un échec au lieu de cibler le principal.

Auditer les recettes qui passent leurs propres `-f`, `-p`, `--env-file` ou un chemin de conteneur : ces options peuvent contourner la sélection. Vérifier aussi les sous-Makefiles et les commandes de fixtures ou migrations. Un test de contrôle doit montrer que la cible habituelle utilise les fichiers et la base du worktree.

Le démarrage réutilise les images sans reconstruction, vérifie `docker/`, attend PostgreSQL puis appelle la cible de préparation de la base de test. Adapter cette attente pour une autre base. Les serveurs de développement et tests navigateur restent dans le principal pour cet exemple.
