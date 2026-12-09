# Chicago Crimes – Projet final Programming for Data Science (ESILV)

Prototype de visualisation construit sur le jeu **Chicago Crimes (Chicago Police Department)**, en suivant le processus KDD.

## Dataset
- Nom : « Crimes – 2001 to Present », Chicago Data Portal
- Identifiant : `ijzp-q8t2`
- Lien : https://data.cityofchicago.org/resource/ijzp-q8t2
- Dimensions : temporelle (`date`), spatiale (`latitude`, `longitude`, `district`, `community_area`…), analytique (`primary_type`, `arrest`, `domestic`…)

## Équipe
- **Nayl SAIFOUDINE** (chef d'équipe, GitHub : Nayl-git) : données, chargement et nettoyage, slides
- **Pierre BOUDRAA** (GitHub : PierreBoudraa) : requêtes de regroupement et de motifs fréquents
- **Franck TANKHAPANYA** (GitHub : francktank) : clustering spatial et tableau de bord
- **Sina BALAEI** (GitHub : SinaESILV) : prévision temporelle et bonus météo

## Avancement
| Étape | Description | Responsable | Statut |
|---|---|---|---|
| 1 | Chargement et exploration des données | Nayl SAIFOUDINE | Terminé |
| 2a | Requête de regroupement (`groupby`) | Pierre BOUDRAA | Terminé |
| 2b | Motifs fréquents (Apriori) | Pierre BOUDRAA | Terminé |
| 2c | Prévision temporelle (Holt-Winters, SARIMA) | Sina BALAEI | Terminé |
| 2c | Clustering spatial (DBSCAN) | Franck TANKHAPANYA | Terminé |
| 3 | Tableau de bord Dash | Franck TANKHAPANYA | Terminé |
| Bonus | Second dataset : météo (Open-Meteo) | Sina BALAEI | Terminé |
| 5 | Slides (`slides/SAIFOUDINE_slides.pdf`) | Nayl SAIFOUDINE | Slides rédigées, répétition à faire |

Le code est organisé en fonctions, toutes appelées depuis le bloc `main` du notebook.

## Installation et lancement
```bash
pip install -r requirements.txt
python download_data.py      # télécharge les données dans data/ (quelques minutes)
jupyter notebook SAIFOUDINE_notebook.ipynb
```
Dans le notebook, exécuter toutes les cellules. Le bloc `main` charge les données, calcule les indicateurs, exporte le tableau de bord dans `results/dashboard.html` puis le lance sur http://127.0.0.1:8050.

## Données
Les fichiers CSV volumineux ne sont pas versionnés. Le script `download_data.py` les récupère via l'API Socrata (requêtes SoQL) :
- `data/crimes_sample.csv` : échantillon aléatoire de 20 % des incidents de 2015 à 2024 (environ 505 000 lignes) ;
- `data/monthly_counts.csv` : nombre de crimes par mois sur toute la base, pour la prévision ;
- `data/weather_chicago.csv` : météo quotidienne (second dataset), téléchargée automatiquement par le notebook lors de la première exécution.

L'API renvoie parfois une erreur 503 : le script réessaie automatiquement.

## Résultats
- **Regroupement (2a)** : le vol, les coups et les dégradations représentent plus de la moitié des crimes. Le taux d'arrestation moyen est de 17,5 % mais atteint 99 % pour les stupéfiants. Le district 11 compte le plus de crimes.
- **Motifs fréquents (2b)** : 277 ensembles fréquents et 126 règles d'association. Les arrestations sont surtout associées aux stupéfiants, aux armes, aux intrusions et au trottoir.
- **Prévision (2c)** : Holt-Winters et SARIMA sont testés sur 2025 (erreur moyenne d'environ 4 %) et comparés à une référence naïve. La prévision de 2026 est d'environ 225 600 crimes.
- **Points chauds (2c)** : DBSCAN trouve 40 points chauds pour l'ensemble des crimes (21 % des incidents) et 10 pour les stupéfiants (35 %).
- **Bonus météo** : la saisonnalité suit la température (corrélation mensuelle de 0,66). À mois égal, un jour plus chaud compte environ 0,9 % de crimes en plus par degré.

Les chiffres 2a, 2b et spatiaux portent sur l'échantillon de 20 % ; la prévision utilise les comptes de toute la base. Les résultats détaillés et les interprétations sont dans le notebook.

## Tableau de bord
Un onglet par requête (regroupement, motifs fréquents, prévision, points chauds, météo). Une version HTML statique des cinq onglets (regroupement, motifs fréquents, prévision, points chauds, météo) est dans [results/dashboard.html](results/dashboard.html), générée par le notebook (`results/SAIFOUDINE_dashboard.html` en est la copie à livrer). Captures d'écran, dans `results/` :

![Regroupement](results/capture_2a.png)
![Motifs fréquents](results/capture_2b.png)
![Prévision](results/capture_prevision.png)
![Points chauds](results/capture_points_chauds.png)

## Sources et licences
- **Crimes (jeu principal)** : Chicago Police Department, via le Chicago Data Portal, « Crimes – 2001 to Present » (`ijzp-q8t2`), https://data.cityofchicago.org/resource/ijzp-q8t2. Données publiques de la ville de Chicago, voir les conditions d'utilisation du portail.
- **Météo (bonus)** : Open-Meteo.com, API Historical Weather (https://open-meteo.com), qui s'appuie sur la réanalyse ERA5 de Copernicus / ECMWF. Selon les conditions d'utilisation d'Open-Meteo, les données sont fournies sous licence CC BY 4.0 pour un usage non commercial (ici, un projet pédagogique).
- Les données ne sont pas redistribuées dans ce dépôt : elles sont téléchargées par `download_data.py` et par le notebook.
- Projet réalisé dans un cadre pédagogique (ESILV, Programming for Data Science). Les analyses décrivent des corrélations sur des données publiques et ne portent aucun jugement sur les quartiers.
