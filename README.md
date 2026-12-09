# Chicago Crimes – Projet final Programming for Data Science (ESILV)

Prototype de visualisation construit sur le jeu **Chicago Crimes (Chicago Police Department)**, en suivant le processus KDD.

## Dataset
- Nom : « Crimes – 2001 to Present », Chicago Data Portal
- Identifiant : `ijzp-q8t2`
- Lien : https://data.cityofchicago.org/resource/ijzp-q8t2
- Dimensions : temporelle (`date`), spatiale (`latitude`, `longitude`, `district`, `community_area`…), analytique (`primary_type`, `arrest`, `domestic`…)

## Équipe
Les membres sont les collaborateurs du dépôt (pseudos GitHub) :
- Nayl-git (chef d'équipe) : données, chargement et nettoyage
- PierreBoudraa : requêtes de regroupement et de motifs fréquents
- francktank
- SinaESILV

## Avancement
| Étape | Description | Statut |
|---|---|---|
| 1 | Chargement et exploration des données | Terminé |
| 2a | Requête de regroupement (`groupby`) | Terminé |
| 2b | Motifs fréquents (Apriori) | Terminé |
| 2c | Prévision temporelle et clustering spatial | À faire |
| 3 | Tableau de bord Dash | À faire |

Le code est organisé en fonctions, toutes appelées depuis le bloc `main` du notebook.

## Installation et lancement
```bash
pip install -r requirements.txt
python download_data.py      # télécharge les données dans data/ (quelques minutes)
jupyter notebook Chicago_Crimes_notebook.ipynb
```
Dans le notebook, exécuter toutes les cellules. Le bloc `main` charge les données, calcule les indicateurs et affichera le tableau de bord quand il sera ajouté.

## Données
Les fichiers CSV volumineux ne sont pas versionnés. Le script `download_data.py` les récupère via l'API Socrata (requêtes SoQL) :
- `data/crimes_sample.csv` : échantillon aléatoire de 20 % des incidents de 2015 à 2024 (environ 505 000 lignes) ;
- `data/monthly_counts.csv` : nombre de crimes par mois sur toute la base, pour la prévision.

L'API renvoie parfois une erreur 503 : le script réessaie automatiquement.

## Résultats
- **Regroupement (2a)** : le vol, les coups et les dégradations représentent plus de la moitié des crimes. Le taux d'arrestation moyen est de 17,5 % mais atteint 99 % pour les stupéfiants. Le district 11 compte le plus de crimes.
- **Motifs fréquents (2b)** : 277 ensembles fréquents et 126 règles d'association. Les arrestations sont surtout associées aux stupéfiants, aux armes, aux intrusions et au trottoir.

Les chiffres portent sur l'échantillon de 20 %. Les captures d'écran du tableau de bord seront ajoutées avec l'étape 3.
