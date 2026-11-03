---
name: worktree-set-up
description: Équiper un dépôt d'un contrat Make autonome pour ses worktrees Git, avec ou sans Docker. À utiliser pour installer les cibles, adapter un environnement, vérifier son isolation ou réparer un contrat signalé incomplet par le hook.
---

# Préparer les worktrees

Installer dans le dépôt un outillage utilisable par les personnes, les agents et les scripts sans ce plugin. Le plugin définit le [contrat Make](references/make-contract.md) ; le dépôt possède son implémentation. Consulter `documentation:documentation` pour intégrer ses instructions existantes.

## 1. Examiner le dépôt

Lire les consignes, les commandes de tests et la base Git. Identifier les fichiers ignorés nécessaires et les ressources modifiables. Pour Compose, appliquer l'[audit d'isolation](references/compose-isolation.md) et vérifier les cibles ordinaires, y compris leurs fichiers `-f` explicites. Pour un environnement natif, repérer dépendances, caches, ports et bases de test.

Terminer quand chaque ressource est attribuée au checkout principal, au worktree ou à un partage en lecture seule. Préserver les règles qui limitent actuellement les worktrees tant que cette préparation n'est pas validée.

## 2. Définir l'adaptation

Présenter les fichiers et décisions nécessaires : base, limite, branches admises, copie ou installation des dépendances, emplacement des worktrees et accès depuis l'IDE. Faire décider les changements touchant les ressources existantes, par exemple renommer les volumes du principal. Réutiliser une décision déjà donnée par l'utilisateur.

Docker est facultatif. L'exemple Git seul fournit des opérations d'environnement vides ; les recettes du dépôt peuvent ajouter des outils natifs ou des services. L'exemple Symfony couvre les tests et la qualité ; le serveur de développement et les tests navigateur restent dans le principal.

## 3. Installer le contrat

- Copier [worktree.mk](assets/worktree.mk) et son aide [worktree.sh](assets/worktree.sh) dans `.make/`, puis inclure `.make/worktree.mk` depuis le Makefile racine. Le script devient une aide du dépôt, adaptable comme les autres fichiers copiés.
- Adapter [worktree.conf](assets/worktree.conf) et le copier en `.worktree.conf`. Ne pas y mettre le chemin personnel `WT_HOME`.
- Si nécessaire, écrire les recettes `worktree-env-*`. Pour Symfony/Compose, copier les trois fichiers de [l'adaptateur](assets/symfony/worktree-env.mk) dans `.make/`, et son [modèle Compose](assets/symfony/compose.worktree.tpl.yaml) à la racine. Inclure `.make/worktree-env.mk` après le contrat. Adapter les services, volumes, chemins et la cible de préparation de la base.
- Intégrer les [instructions autonomes](assets/worktrees.md) dans le guide du dépôt, normalement `docs/worktrees.md`. Conserver ses adaptations. Ajouter dans `AGENTS.md` un court renvoi vers ce guide et les cibles Make ; le skill reste une aide facultative.
- Pour les worktrees hors du workspace, rendre les fichiers accessibles à l'éditeur et à l'agent, et conserver l'accès aux consignes communes. Un workspace contenant plusieurs dépôts conserve un contrat par dépôt.

Terminer quand le dépôt contient tous les fichiers exécutés. Aucune cible ne doit référencer le cache d'un plugin ou un chemin personnel de son auteur.

## 4. Vérifier sans le plugin

Dans une copie temporaire du dépôt contenant les fichiers candidats, sans invoquer de fichier du plugin :

1. Vérifier les dix cibles avec `make -n worktree-<cible>` ; les cibles `check`, `advise`, `list` et `path` doivent être en lecture seule.
2. Appeler `worktree-advise`, créer une branche de vérification, préparer son worktree et lancer un test pertinent avec la cible habituelle du dépôt. Démontrer que le test lit le code du worktree.
3. Pour Compose, comparer les identifiants des conteneurs du principal avant et après, vérifier les ressources résolues et préserver ses données. Utiliser les cibles Make du projet pour cette observation.
4. Provoquer une réparation échouée : le marqueur doit disparaître et `worktree-up` doit refuser. Réparer puis vérifier une nouvelle préparation réussie.
5. Retirer le worktree de vérification et ses ressources. Le retrait est autorisé dans ce cycle de vérification du setup ; aucun autre worktree ne doit être retiré.
6. Vérifier ensuite le hook depuis le dépôt, un worktree et le workspace : il appelle uniquement la cible d'état. Son absence ne doit changer aucune commande du cycle précédent.

Terminer quand les étapes applicables passent, sans dépendance au plugin installé. Une configuration Compose seule ne prouve pas que les tests ou l'isolation réelle fonctionnent ; distinguer ces validations dans le compte rendu.
