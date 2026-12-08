"""Téléchargement des données Chicago Crimes (API Socrata, jeu ijzp-q8t2).

Produit deux fichiers dans le dossier data/ (non versionnés, voir .gitignore) :
  - crimes_sample.csv  : incidents détaillés d'une période, échantillonnés au hasard
  - monthly_counts.csv : nombre de crimes par mois sur toute la base (pour la prévision)

Utilisation :
    python download_data.py                      # 2015-2024, 20 % des lignes
    python download_data.py --start 2018 --end 2024 --frac 0.1
"""
import argparse
import os
import time

import pandas as pd
import requests

BASE_URL = "https://data.cityofchicago.org/resource/ijzp-q8t2.csv"
DATA_DIR = "data"
PAGE_SIZE = 50000
# Colonnes conservées : on n'envoie pas location, x_coordinate, y_coordinate
# ni updated_on (redondantes avec latitude/longitude ou sans intérêt analytique).
COLUMNS = [
    "id", "case_number", "date", "block", "iucr", "primary_type", "description",
    "location_description", "arrest", "domestic", "beat", "district", "ward",
    "community_area", "fbi_code", "year", "latitude", "longitude",
]


def fetch_csv(params, retries=6):
    """Appelle l'API Socrata et retourne un DataFrame.

    Entrée : params (dict SoQL), retries (nombre d'essais en cas d'erreur 503 ou réseau).
    Sortie : un DataFrame pandas.
    """
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(BASE_URL, params=params, timeout=120)
            if response.status_code == 200:
                from io import StringIO
                return pd.read_csv(StringIO(response.text), low_memory=False)
            print(f"  HTTP {response.status_code}, nouvel essai {attempt}/{retries}")
        except requests.RequestException as err:
            print(f"  Erreur réseau ({err}), nouvel essai {attempt}/{retries}")
        time.sleep(10 * attempt)
    raise RuntimeError(f"Échec de la requête après {retries} essais : {params}")


def download_year(year, frac, seed):
    """Télécharge les incidents d'une année mois par mois, puis en garde une fraction.

    Le découpage par mois évite les pages à grand décalage ($offset élevé), qui font
    souvent échouer l'API (erreur 503). Un mois contient environ 20 000 incidents.

    Entrée : year (int), frac (float entre 0 et 1), seed (int pour la reproductibilité).
    Sortie : DataFrame de l'année, échantillonné.
    """
    pages = []
    for month in range(1, 13):
        start = pd.Timestamp(year=year, month=month, day=1)
        end = start + pd.offsets.MonthBegin(1)  # premier jour du mois suivant
        params = {
            "$select": ",".join(COLUMNS),
            "$where": f"date >= '{start:%Y-%m-%dT%H:%M:%S}' and date < '{end:%Y-%m-%dT%H:%M:%S}'",
            "$order": "id",
            "$limit": PAGE_SIZE,
        }
        page = fetch_csv(params)
        pages.append(page)
    df = pd.concat(pages, ignore_index=True)
    print(f"  {year} : {len(df):,} lignes récupérées")
    return df.sample(frac=frac, random_state=seed) if frac < 1 else df


def download_monthly_counts():
    """Télécharge le nombre de crimes par mois sur toute la base (agrégation côté serveur).

    Entrée : aucune.
    Sortie : DataFrame avec les colonnes month (date) et n (nombre de crimes).
    """
    params = {
        "$select": "date_trunc_ym(date) as month, count(*) as n",
        "$group": "month",
        "$order": "month",
        "$limit": 500,
    }
    df = fetch_csv(params)
    df["month"] = pd.to_datetime(df["month"])
    return df


def main():
    """Point d'entrée : lit les arguments puis écrit les deux fichiers CSV dans data/."""
    parser = argparse.ArgumentParser(description="Télécharge les données Chicago Crimes.")
    parser.add_argument("--start", type=int, default=2015, help="première année (défaut 2015)")
    parser.add_argument("--end", type=int, default=2024, help="dernière année (défaut 2024)")
    parser.add_argument("--frac", type=float, default=0.2, help="fraction conservée (défaut 0.2)")
    parser.add_argument("--seed", type=int, default=42, help="graine aléatoire (défaut 42)")
    args = parser.parse_args()

    os.makedirs(DATA_DIR, exist_ok=True)

    print("Comptes mensuels (toute la base)...")
    monthly = download_monthly_counts()
    monthly.to_csv(os.path.join(DATA_DIR, "monthly_counts.csv"), index=False)
    print(f"  {len(monthly)} mois enregistrés")

    print(f"Incidents {args.start}-{args.end}, fraction {args.frac}...")
    frames = [download_year(y, args.frac, args.seed) for y in range(args.start, args.end + 1)]
    sample = pd.concat(frames, ignore_index=True)
    sample.to_csv(os.path.join(DATA_DIR, "crimes_sample.csv"), index=False)
    print(f"  {len(sample):,} lignes enregistrées dans data/crimes_sample.csv")


if __name__ == "__main__":
    main()
