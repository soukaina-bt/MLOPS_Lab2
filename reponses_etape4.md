# Étape 4 : réponses aux questions

## 1. Pourquoi se placer sur `develop` avant de commiter le workflow ?

Parce que `develop` est ma branche de travail dans GitFlow, je ne touche pas à `main` directement. Et comme mes futures branches (`feature/*`, `release/*`) partent de `develop`, elles auront déjà le fichier du workflow. Sans ce fichier dans la branche, GitHub Actions ne lance rien.

## 2. Pourquoi `cd` ne s'exécute pas sur une branche `feature/*` ?

Dans le workflow, `cd` est limité aux push sur `main`. En plus, il a besoin de `ml_validation` qui est lui aussi ignoré sur les features et en général on ne livre pas du code qui est encore en cours de dev.

## 3. Quel est le rôle de `needs: ci` ?

Ça force `ml_validation` à attendre que `ci` soit passé. Si le code a une erreur de syntaxe, `ci` échoue vite et on ne perd pas du temps à entraîner le modèle pour rien, sans `needs`, les jobs partiraient tous en même temps.

## 4. Différence entre le cache pip et les artefacts ML ?

- Le **cache pip** sert juste à gagner du temps : on ne retélécharge pas les paquets Python à chaque run. Si on le perd, ça marche quand même, juste plus lentement.
- Les **artefacts ML** (`models/`, `registry/`, `reports/`) sont les résultats du pipeline. On les garde et on les passe au job `cd`, donc eux sont importants.

## 5. Que se passe-t-il si le F1 est inférieur au seuil ?

Le script de Quality Gate s'arrête avec `Quality Gate FAILED`, donc le job `ml_validation` devient rouge. Les artefacts ne sont pas publiés et `cd` est ignoré , ce qui donne comme résultat un modèle pas assez bon et qui n'est jamais livré.

## 6. Pourquoi plus de contrôles sur `release/*` que sur `feature/*` ?

Une release va finir sur `main`, donc elle doit être sérieusement testée (entraînement + seuil F1). Une feature, c'est du travail qui change tout le temps, un simple contrôle rapide avec `ci` suffit pour avoir un retour vite.

## 7. Pourquoi réintégrer les corrections de release dans `develop` ?

Si je corrige quelque chose dans `release/*` et que je ne le remets pas dans `develop`, la correction disparaît à la prochaine release et le bug revient. Ça évite aussi que `main` et `develop` partent chacun de leur côté. 

## 8. Comment ajouter une approbation manuelle avant la production ?

On va crée un environnement `production` dans Settings (Environments) et puis on active **Required reviewers**. Ensuite, dans le job de livraison, on ajoute `environment: production`. Le job se met en pause tant qu'un relecteur n'a pas validé.
