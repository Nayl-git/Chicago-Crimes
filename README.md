# Chicago Crimes – Projet final Programming for Data Science (ESILV)

Prototype de visualisation construit sur le jeu **Chicago Crimes (Chicago Police Department)**, en suivant le processus KDD.

## Dataset
- Nom : « Crimes – 2001 to Present », Chicago Data Portal
- Identifiant : `ijzp-q8t2`
- Lien : https://data.cityofchicago.org/resource/ijzp-q8t2
- Dimensions : temporelle (`date`), spatiale (`latitude`, `longitude`, `district`, `community_area`…), analytique (`primary_type`, `arrest`, `domestic`…)

## Équipe
- Chef d'équipe : `Prénom NOM`
- Membres : `Prénom NOM`, `Prénom NOM`

## Contenu du projet
| Étape | Description |
|---|---|
| 1 | Chargement et exploration des données |
| 2a | Requête de regroupement (`groupby`) |
| 2b | Motifs fréquents (Apriori) |
| 2c | Prévision temporelle et clustering spatial |
| 3 | Tableau de bord Dash |

Le code est organisé en fonctions, toutes appelées depuis le bloc `main` du notebook.

## Installation et lancement
```bash
pip install -r requirements.txt
jupyter notebook
```
Ouvrir le notebook, puis exécuter toutes les cellules. Le bloc `main` charge les données, calcule les indicateurs et lance le tableau de bord.

## Données
Les fichiers CSV volumineux ne sont pas versionnés. Le notebook récupère les données via l'API Socrata (requêtes SoQL, avec `$limit` et `$offset`).

## Résultats et captures
À compléter.
