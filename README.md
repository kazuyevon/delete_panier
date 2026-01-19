# Maintenance des Paniers - Nettoyage Automatique

Ce projet contient un script Python permettant de nettoyer automatiquement les paniers d'achat obsolètes ou orphelins via l'API de l'Imprimerie Européenne.

## Problématique Métier

Le système peut accumuler des articles "en sommeil" dans les paniers des clients. Si un atelier modifie son offre ou supprime un produit, le prix peut tomber à 0€ lors de la validation du panier. Pour éviter cette situation et maintenir une base de données propre, ce script supprime les articles qui n'ont pas été transformés en commande après un certain délai.

## Fonctionnalités

Le script `run.py` effectue les actions suivantes :

1.  **Suppression des paniers orphelins** : Tous les paniers n'ayant pas d'identifiant client (`account_id` à `None`) sont supprimés.
2.  **Nettoyage par délai** : Les articles datant de plus de **3 mois** sont supprimés s'ils appartiennent aux ateliers suivants :
    *   Atelier 26 (ID: 7)
    *   Atelier 99 (ID: 46)
    *   Atelier 17 (ID: 2)
    *   Atelier 74 (ID: 3)
    *   Atelier 33 (ID: 39)
3.  **Suppression des paniers vides** : Si suite au nettoyage des articles, un panier se retrouve vide, il est intégralement supprimé.

## Installation

Assurez-vous d'avoir Python installé, puis installez les dépendances :

```bash
pip install -r requirements.txt
```

## Utilisation

Le script nécessite le module `login_ing.py` pour l'authentification. Pour lancer le nettoyage :

```bash
python run.py
```

Le script vous demandera d'appuyer sur Entrée une fois le traitement terminé.

## Fichiers du projet

*   `run.py` : Script principal de maintenance.
*   `login_ing.py` : Gestion de l'authentification API.
*   `config.data` : Configuration locale (utilisée par `login_ing.py`).
*   `requirements.txt` : Liste des dépendances Python.
