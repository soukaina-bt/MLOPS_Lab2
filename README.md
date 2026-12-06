# MLOps Lab

Ce projet consiste à mettre en pratique les fonctionnalités avancées de Git pour gérer les versions d'un projet, organiser le travail en équipe et gérer les données utilisées dans un pipeline de Machine Learning.

Le TP aborde également le versionnement des données avec DVC, l'automatisation d'un pipeline reproductible et son intégration dans un workflow CI/CD avec GitHub Actions.

## Objectifs

- Comprendre le fonctionnement de Git et de ses différentes zones.
- Utiliser GitFlow pour organiser le développement.
- Gérer les branches, les conflits et les modifications temporaires.
- Maîtriser les opérations de réinitialisation et d'annulation.
- Préparer des releases et gérer les corrections urgentes.
- Versionner les données avec DVC.
- Créer et exécuter un pipeline reproductible.
- Connecter le dépôt local à GitHub et configurer variables, secrets et environnements.
- Automatiser la validation du code et du modèle avec GitHub Actions (CI/CD).
- Appliquer un Quality Gate basé sur le score F1 avant toute livraison.

## Étapes réalisées

### Partie 1 : Git, GitFlow et DVC

1. Working Directory, Staging Area et différences.
2. Initialisation de GitFlow.
3. Développement isolé d'une fonctionnalité.
4. Simulation et résolution d'un conflit Git.
5. Gestion des modifications temporaires avec `git stash`.
6. Comprendre `git reset`.
7. Annulation sécurisée d'un commit avec `git revert`.
8. Synchronisation d'une branche avec `git rebase`.
9. Préparation d'une release avec GitFlow et création des tags.
10. Correction urgente avec une branche hotfix.
11. Versionnement des données avec DVC.
12. Création d'un pipeline reproductible avec `dvc.yaml`.
13. Reproduction automatique du pipeline.

### Partie 2 : CI/CD avec GitHub Actions

14. Création du dépôt GitHub `mlops-lab-01`, connexion à `origin` et publication des branches `main` et `develop`.
15. Configuration des variables (`PY_VERSION`, `F1_GATE_THRESHOLD`, `APP_ENV`), du secret `DEMO_SECRET` et de l'environnement `staging`.
16. Création du workflow `.github/workflows/mlops-ci-cd.yml` adapté à GitFlow.
17. Déclenchement et analyse des pipelines sur les branches `develop`, `feature/*`, `release/*` et `main`, avec pull requests et tag `v1.3.0`.

## Workflow CI/CD

Le workflow est composé de trois jobs enchaînés :

| Job | Rôle | Condition d'exécution |
|---|---|---|
| `ci` | Validation rapide du code (installation des dépendances, vérification de la syntaxe Python) | Tous les push et pull requests configurés |
| `ml_validation` | Exécution de `dvc repro`, Quality Gate sur le F1, publication des artefacts ML | Push sur `develop`, `main` ou `release/*`, ou lancement manuel |
| `cd` | Livraison simulée vers `staging` | Push sur `main` uniquement, après réussite de `ml_validation` |

Comportement selon la branche :

| Événement | `ci` | `ml_validation` | `cd` |
|---|---|---|---|
| Push sur `feature/*` | Exécuté | Ignoré | Ignoré |
| Push sur `develop` | Exécuté | Exécuté | Ignoré |
| Push sur `release/*` | Exécuté | Exécuté | Ignoré |
| Push sur `hotfix/*` | Exécuté | Ignoré | Ignoré |
| Push sur `main` | Exécuté | Exécuté | Exécuté |
| Pull request vers `develop` ou `main` | Exécuté | Ignoré | Ignoré |

Si le F1 est inférieur au seuil `F1_GATE_THRESHOLD`, le Quality Gate échoue et la livraison n'a pas lieu.

## Technologies utilisées

- Git & GitHub
- GitFlow
- GitHub Actions (CI/CD)
- Python
- DVC (Data Version Control)

## Conclusion

Ce TP permet de comprendre comment gérer efficacement le code source, les versions et les données d'un projet Machine Learning, tout en assurant la reproductibilité des traitements. Il montre aussi comment automatiser les contrôles avec GitHub Actions : le code est validé à chaque push, le modèle est testé contre un seuil de qualité sur les branches importantes, et la livraison simulée n'a lieu que depuis `main`.