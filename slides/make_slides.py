"""Génère les slides de la présentation (PPTX) et leurs graphiques.

Utilisation, depuis la racine du dépôt :
    python slides/make_slides.py
Prérequis : data/crimes_sample.csv, data/monthly_counts.csv, data/weather_chicago.csv
(créés par download_data.py et par le notebook), python-pptx, matplotlib.

Sortie : slides/figures/*.png et slides/SAIFOUDINE_slides.pptx
Les fonctions d'analyse sont reprises du notebook (aucune formule n'est recopiée ici).
"""
import json
import os
import sys
import warnings
from unittest.mock import MagicMock

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

warnings.filterwarnings("ignore")
FIG_DIR = os.path.join("slides", "figures")
OUT_PPTX = os.path.join("slides", "SAIFOUDINE_slides.pptx")

NAVY, BLUE, ORANGE = "#1F2A44", "#257DE0", "#E8743B"
GREY, LIGHT = "#6B7280", "#F3F5F9"
FONT = "Calibri"


# ----------------------------------------------------------------------------
# Calculs : on réutilise les fonctions du notebook
# ----------------------------------------------------------------------------
# Function for loading the functions defined in the notebook
# Input: path of the notebook
# Output: a dict (namespace) containing every function and constant of the notebook,
#         plus STATSMODELS_OK (False if statsmodels could not be imported)
def load_notebook_functions(path="SAIFOUDINE_notebook.ipynb"):
    statsmodels_ok = True
    try:
        import statsmodels.tsa.holtwinters  # noqa: F401
        import statsmodels.tsa.seasonal  # noqa: F401
        import statsmodels.tsa.statespace.sarimax  # noqa: F401
    except Exception:
        statsmodels_ok = False
        for loaded in [m for m in sys.modules if m.startswith("statsmodels")]:
            del sys.modules[loaded]  # retire les modules à moitié chargés
        # Les graphiques de ces slides n'utilisent pas la prévision : si statsmodels est
        # indisponible (par exemple bloqué par le système), on le remplace par un faux module.
        for name in ["statsmodels", "statsmodels.tsa", "statsmodels.tsa.holtwinters",
                     "statsmodels.tsa.statespace", "statsmodels.tsa.statespace.sarimax",
                     "statsmodels.tsa.seasonal", "statsmodels.tsa.api", "statsmodels.api"]:
            sys.modules[name] = MagicMock()
    nb = json.load(open(path, encoding="utf-8"))
    code = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
    namespace = {"__name__": "notebook", "STATSMODELS_OK": statsmodels_ok}
    exec(compile(code[:code.index("if __name__")], "notebook", "exec"), namespace)
    return namespace


# Function for the style shared by all figures
# Input: an axes
# Output: the same axes without top/right borders, in the slide palette
def style_axes(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#BBBBBB")
    ax.tick_params(colors=GREY, labelsize=13)
    return ax


# Function for the arrest rate figure (slide 3)
# Input: by_type, the table returned by query_groupby (key "by_type"); mean_rate in %
# Output: path of the saved png
def figure_arrest(by_type, mean_rate):
    top = by_type.head(10)
    labels = [n.title() for n in top.index]
    colors = [ORANGE if n == "NARCOTICS" else BLUE for n in top.index]
    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=200)
    ax.barh(labels, top["arrest_rate"], color=colors, height=0.65)
    ax.invert_yaxis()
    ax.axvline(mean_rate, color="#C4C9D2", ls="--", lw=1.5, zorder=0)
    ax.text(mean_rate + 1.5, -0.95, f"moyenne : {mean_rate:.1f} %", color=GREY, fontsize=12, va="center")
    for y, v in enumerate(top["arrest_rate"]):
        ax.text(v + 1.5, y, f"{v:.1f} %", va="center", fontsize=12, color=NAVY,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2))  # lisible sur la ligne
    ax.set_xlim(0, 112)
    ax.set_ylim(9.6, -1.4)
    ax.set_xlabel("Taux d'arrestation (%)", color=GREY, fontsize=13)
    style_axes(ax)
    ax.set_title("Les 10 types de crimes les plus fréquents", loc="left", color=NAVY, fontsize=15)
    path = os.path.join(FIG_DIR, "arrest_rate.png")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


# Function for the hot spot map (slide 5)
# Input: result, dict returned by query_spatial_clustering ("points" with a "cluster" column, 0 = no hot spot)
# Output: path of the saved png
def figure_map(result):
    pts = result["points"]
    noise = pts[pts["cluster"] == 0]  # cluster 0 = hors point chaud
    hot = pts[pts["cluster"] != 0]
    fig, ax = plt.subplots(figsize=(5.2, 6.2), dpi=200)
    ax.scatter(noise["longitude"], noise["latitude"], s=1.5, c="#CCCCCC", linewidths=0)
    ax.scatter(hot["longitude"], hot["latitude"], s=4, c=ORANGE, linewidths=0)
    ax.set_aspect(1 / np.cos(np.radians(41.85)))  # corrige la déformation est-ouest
    ax.axis("off")
    path = os.path.join(FIG_DIR, "hot_spots_map.png")
    fig.tight_layout(pad=0.2)
    fig.savefig(path)
    plt.close(fig)
    return path


# Function for the weather figure (slide 6)
# Input: weather_results, dict returned by query_weather ("monthly" and "monthly_fit")
# Output: path of the saved png
def figure_weather(weather_results):
    table, fit = weather_results["monthly"], weather_results["monthly_fit"]
    fig, ax = plt.subplots(figsize=(6.4, 4.4), dpi=200)
    ax.scatter(table["temperature"], table["crimes"], s=28, c=BLUE, alpha=0.8, linewidths=0)
    xs = np.linspace(table["temperature"].min(), table["temperature"].max(), 50)
    ax.plot(xs, fit["intercept"] + fit["slope"] * xs, color=ORANGE, lw=2.5)
    ax.set_xlabel("Température moyenne du mois (°C)", color=GREY, fontsize=13)
    ax.set_ylabel("Crimes par mois (toute la base)", color=GREY, fontsize=13)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v / 1000:.0f} k"))
    ax.text(0.04, 0.94, f"r = {fit['r']:.2f}".replace(".", ",") + f"  ·  {fit['months']} mois (hors Covid)",
            transform=ax.transAxes, fontsize=13, color=NAVY, va="top")
    style_axes(ax)
    path = os.path.join(FIG_DIR, "weather_monthly.png")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


# Function for the forecast figure (slide 4)
# Input: results, dict returned by query_forecast ("series", "forecast", "recent", "best_model")
# Output: path of the saved png (observed series, forecast with its 95 % interval, known months)
def figure_forecast(results):
    observed = results["series"]["observed"]
    forecast, recent = results["forecast"], results["recent"]
    fig, ax = plt.subplots(figsize=(12.1, 3.9), dpi=200)
    ax.fill_between(forecast.index, forecast["lower"], forecast["upper"], color=BLUE, alpha=0.15,
                    linewidth=0, label="intervalle à 95 %")
    ax.plot(observed.index, observed, color=NAVY, lw=1.8, label="observé")
    ax.plot(forecast.index, forecast["forecast"], color=BLUE, lw=3,
            label=f"prévision ({results['best_model']})")
    if len(recent) > 0:  # mois déjà connus de l'année prévue : contrôle de la prévision
        ax.scatter(recent.index, recent, color=ORANGE, s=40, zorder=5, label="déjà observé")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v / 1000:.0f} k"))
    ax.set_ylabel("Crimes par mois", color=GREY, fontsize=13)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, frameon=False, fontsize=12, labelcolor=NAVY)
    style_axes(ax)
    path = os.path.join(FIG_DIR, "forecast.png")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


# Function for cropping the dashboard forecast screenshot (slide 4)
# Input: path of results/capture_prevision.png
# Output: path of the cropped png (title and legend kept, tabs and toolbar removed)
def crop_forecast(path=os.path.join("results", "capture_prevision.png")):
    img = Image.open(path)
    cropped = img.crop((20, 245, 1800, 870))
    out = os.path.join(FIG_DIR, "forecast.png")
    cropped.save(out)
    return out


# ----------------------------------------------------------------------------
# Mise en page
# ----------------------------------------------------------------------------
def rgb(hex_color):
    return RGBColor.from_string(hex_color.lstrip("#"))


# Function for adding a text box
# Input: slide, position and size in inches, paragraphs (list of str or (str, dict) tuples)
# Output: the shape; each paragraph accepts size, bold, color, space_after
def add_text(slide, x, y, w, h, paragraphs, size=20, color=NAVY, bold=False,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = Inches(0.05)
    for i, item in enumerate(paragraphs):
        text, opts = (item, {}) if isinstance(item, str) else item
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.alignment = align
        p.space_after = Pt(opts.get("space_after", 8))
        run = p.add_run()
        run.text = text
        run.font.name = FONT
        run.font.size = Pt(opts.get("size", size))
        run.font.bold = opts.get("bold", bold)
        run.font.color.rgb = rgb(opts.get("color", color))
    return box


# Function for adding a filled rectangle
def add_rect(slide, x, y, w, h, fill, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if line:
        shape.line.color.rgb = rgb(line)
    else:
        shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


# Function for adding the title, the footer and the notes of a content slide
# Input: prs, the presentation; title, str; number, slide number; notes, speaker notes
# Output: the new slide
def new_slide(prs, title, number, notes):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # mise en page vide
    add_rect(slide, 0, 0, 13.333, 0.12, BLUE)
    add_text(slide, 0.6, 0.35, 12.1, 1.0, [title], size=30, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, 0.6, 7.0, 10, 0.35,
             ["Chicago Crimes · Chicago Police Department · Nayl SAIFOUDINE, Pierre BOUDRAA, Franck TANKHAPANYA, Sina BALAEI"],
             size=11, color=GREY)
    add_text(slide, 12.0, 7.0, 0.8, 0.35, [str(number)], size=11, color=GREY, align=PP_ALIGN.RIGHT)
    slide.notes_slide.notes_text_frame.text = notes
    return slide


# Function for adding a picture scaled to fit a box (keeps the ratio)
# Input: slide, png path, box position and size in inches
# Output: the picture shape, centered in the box
def add_picture_fit(slide, path, x, y, w, h):
    width, height = Image.open(path).size
    scale = min(w / width, h / height)
    pw, ph = width * scale, height * scale
    return slide.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2),
                                    Inches(pw), Inches(ph))


# Function for adding a big number with a caption (key figure)
def add_stat(slide, x, y, w, number, caption, color=BLUE):
    add_text(slide, x, y, w, 0.8, [number], size=36, bold=True, color=color)
    add_text(slide, x, y + 0.75, w, 0.9, [caption], size=15, color=GREY)


# Function for building the whole presentation
# Input: figures, dict with the png paths; numbers, dict with the values shown
# Output: the Presentation object
def build_presentation(figures, numbers):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    # Métadonnées du fichier (sinon python-pptx laisse celles de son modèle par défaut)
    team = "Nayl SAIFOUDINE, Pierre BOUDRAA, Franck TANKHAPANYA, Sina BALAEI"
    props = prs.core_properties
    props.title = "Chicago Crimes - Programming for Data Science (ESILV)"
    props.subject = "Projet final : Chicago Crimes, Chicago Police Department"
    props.author = team
    props.last_modified_by = team
    props.comments = ""

    # --- Slide 1 : titre -------------------------------------------------------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, 13.333, 7.5, NAVY)
    add_rect(s, 0.8, 2.15, 0.12, 1.75, ORANGE)
    add_text(s, 1.1, 2.0, 11, 1.2, ["Chicago Crimes"], size=54, bold=True, color="#FFFFFF")
    add_text(s, 1.1, 3.1, 11, 1.0,
             ["La criminalité à Chicago, 2015-2025 : dans le temps, dans l'espace"],
             size=26, color="#DCE6F5")
    add_text(s, 1.1, 4.7, 11, 1.4, [
        ("Programming for Data Science · ESILV", {"size": 18, "color": "#DCE6F5"}),
        ("Nayl SAIFOUDINE · Pierre BOUDRAA · Franck TANKHAPANYA · Sina BALAEI", {"size": 20, "color": "#FFFFFF", "bold": True}),
        ("github.com/Nayl-git/Chicago-Crimes", {"size": 16, "color": "#9FB6D9"}),
    ])
    s.notes_slide.notes_text_frame.text = (
        "Problème : comment la criminalité à Chicago évolue-t-elle dans le temps et dans l'espace, "
        "et que peut-on en dire de façon factuelle avec les données publiques de la police ? "
        "Quatre requêtes (regroupement, motifs fréquents, prévision, points chauds), un tableau de bord "
        "et un second dataset (météo).")

    # --- Slide 2 : dataset ----------------------------------------------------
    s = new_slide(prs, "8,7 millions d'incidents, trois dimensions", 2, (
        "Source : Chicago Data Portal, jeu Crimes 2001 to Present (ijzp-q8t2). "
        "Nous travaillons sur un échantillon aléatoire de 20 % de 2015 à 2024 (environ 505 000 incidents) "
        "pour garder Dash fluide ; les comptes mensuels, eux, portent sur toute la base. "
        "Colonnes retirées : location, x_coordinate, y_coordinate doublonnent latitude et longitude ; "
        "updated_on n'a pas de lien avec le crime. Données téléchargées par script via l'API Socrata."))
    cards = [("QUAND", "Dimension temporelle", "date, heure, année"),
             ("OÙ", "Dimension spatiale", "latitude, longitude, district, quartier"),
             ("QUOI", "Dimension analytique", "type de crime, lieu, arrestation")]
    for i, (tag, name, cols) in enumerate(cards):
        x = 0.6 + i * 4.1
        add_rect(s, x, 1.7, 3.8, 2.3, LIGHT)
        add_rect(s, x, 1.7, 0.1, 2.3, BLUE)
        add_text(s, x + 0.3, 1.85, 3.4, 0.6, [tag], size=26, bold=True, color=BLUE)
        add_text(s, x + 0.3, 2.5, 3.4, 0.5, [name], size=18, bold=True)
        add_text(s, x + 0.3, 3.0, 3.4, 0.9, [cols], size=16, color=GREY)
    add_stat(s, 0.6, 4.4, 3.8, "505 000", "incidents analysés : échantillon aléatoire de 20 %, 2015-2024")
    add_stat(s, 4.7, 4.4, 3.8, "8,7 M", "lignes dans la base complète, utilisée pour la prévision")
    add_stat(s, 8.8, 4.4, 3.8, "4", "colonnes redondantes ou inutiles retirées, justifiées dans le notebook",
             color=ORANGE)

    # --- Slide 3 : regroupement et motifs -----------------------------------------
    s = new_slide(prs, "Le taux d'arrestation dépend surtout du type de crime", 3, (
        "2a : vol 22,5 %, coups et blessures 18,3 %, dégradations 11,1 % des incidents. "
        "Taux d'arrestation moyen 17,5 %, mais 99,4 % pour les stupéfiants : ces infractions sont constatées "
        "lors d'une intervention, l'incident et l'arrestation sont enregistrés ensemble. "
        "Le district 11 a le plus de crimes (6,5 %) et un taux de 34,0 % ; sans les stupéfiants il tombe à 18,6 %. "
        "2b : Apriori, support minimal 1 %, 277 ensembles fréquents, 126 règles. Support = part des incidents "
        "contenant A et B ; confiance = probabilité de B quand A est présent ; lift = confiance divisée par la "
        "fréquence normale de B."))
    add_picture_fit(s, figures["arrest"], 0.5, 1.5, 7.3, 5.3)
    add_text(s, 8.1, 1.6, 4.7, 5.2, [
        ("Regroupement (2a)", {"size": 14, "color": BLUE, "bold": True, "space_after": 2}),
        ("Vol, coups et dégradations : plus de la moitié des crimes", {"size": 18, "space_after": 6}),
        ("District 11 : le plus touché, 34 % d'arrestations, mais 18,6 % sans les stupéfiants",
         {"size": 18, "space_after": 18}),
        ("Motifs fréquents (2b)", {"size": 14, "color": BLUE, "bold": True, "space_after": 2}),
        ("Apriori : 277 ensembles fréquents, 126 règles", {"size": 18, "space_after": 6}),
        ("Arrestation plus probable pour stupéfiants (lift 5,7), armes (3,7), intrusions (2,7) "
         "et sur le trottoir (2,0)", {"size": 18}),
    ])

    # --- Slide 4 : prévision --------------------------------------------------------
    s = new_slide(prs, "Prévision 2026 : environ 225 600 crimes, 5 % de moins qu'en 2025", 4, (
        "Série mensuelle 2015-2025 de toute la base. Les mois Covid de 2020 sont corrigés, l'année en cours "
        "est exclue car incomplète. Décomposition : tendance, saisonnalité (juillet-août hauts, février bas). "
        "Modèles testés sur 2025, année non vue à l'entraînement : Holt-Winters MAPE 4,0 %, SARIMA 4,1 %, "
        "référence naïve 9,2 %. Holt-Winters retenu, mais les deux se valent. Ils surestiment 10 mois sur 12 : "
        "la baisse de 2025 n'était pas prévisible."))
    add_picture_fit(s, figures["forecast"], 0.6, 1.4, 12.1, 3.9)
    add_stat(s, 0.6, 5.35, 4.0, "4,0 %", "erreur moyenne sur 2025, contre 9,2 % pour la référence naïve")
    add_text(s, 5.0, 5.5, 3.6, 1.3, [("Tendance stable avant 2020, creux Covid, remontée en 2023",
             {"size": 16})])
    add_text(s, 8.9, 5.5, 3.8, 1.3, [("Saisonnalité nette (pic en juillet, creux en février) ; "
             "l'incertitude s'élargit avec l'horizon", {"size": 16})])

    # --- Slide 5 : points chauds ----------------------------------------------------
    s = new_slide(prs, "Environ un incident sur cinq se trouve dans un point chaud", 5, (
        "DBSCAN sur latitude et longitude, rayon de 250 m. Choisi plutôt que K-Means car il n'impose pas de "
        "nombre de clusters, trouve des formes libres et écarte les points isolés. "
        "Tous les crimes : 40 points chauds, 20,7 % des incidents (échantillon de 30 000 incidents) ; le plus "
        "gros est le Near North Side (6,2 %). Stupéfiants : 10 points chauds, 35,1 % des incidents, tous dans "
        "le West Side. Ces points chauds montrent aussi où la police intervient."))
    add_picture_fit(s, figures["map"], 0.6, 1.4, 5.2, 5.5)
    add_stat(s, 6.3, 1.6, 3.0, "40", "points chauds pour tous les crimes, soit 20,7 % des incidents")
    add_stat(s, 9.6, 1.6, 3.2, "10", "points chauds pour les stupéfiants, soit 35,1 % des incidents", color=ORANGE)
    add_text(s, 6.3, 3.9, 6.5, 3.0, [
        ("Le plus gros point chaud : Near North Side, 6,2 % des incidents (centre touristique et commercial)",
         {"size": 18, "space_after": 10}),
        ("Stupéfiants : tous dans le West Side (districts 10, 11, 15), plus de 99 % d'arrestations",
         {"size": 18, "space_after": 10}),
        ("DBSCAN : pas de nombre de groupes à fixer, les points isolés sont écartés",
         {"size": 18, "color": GREY}),
    ])

    # --- Slide 6 : tableau de bord et bonus météo ---------------------------------------
    s = new_slide(prs, "Bonus : la saisonnalité suit la température", 6, (
        "Second dataset : météo quotidienne d'Open-Meteo (réanalyse ERA5), 2015-2025, centre-ville de Chicago. "
        "Corrélation mensuelle entre température et crimes : 0,66, soit environ 169 crimes de plus par degré. "
        "À mois égal, le résultat le plus solide : +0,86 % de crimes par degré au-dessus de la normale du mois. "
        "Agressions, dégradations et coups sont les plus sensibles à la chaleur (environ x 1,4) ; les stupéfiants "
        "baissent les jours chauds, ce qui reflète l'activité policière. Ce sont des corrélations, pas des causes. "
        "Tableau de bord Dash : un onglet par requête, filtres sur la requête 2a, export HTML comme preuve."))
    add_picture_fit(s, figures["weather"], 0.5, 1.5, 7.0, 4.4)
    add_stat(s, 7.9, 1.6, 2.4, "+0,86 %", "de crimes par °C au-dessus de la normale du mois")
    add_stat(s, 10.5, 1.6, 2.4, "× 1,4", "agressions, dégradations et coups les jours chauds vs froids", color=ORANGE)
    add_text(s, 7.9, 3.9, 5.0, 2.0, [
        ("Corrélation, pas causalité : l'effet « à mois égal » retire la saison", {"size": 17, "space_after": 8}),
        ("Stupéfiants : moins nombreux les jours chauds, reflet de l'activité policière", {"size": 17}),
    ])
    add_rect(s, 0.6, 6.15, 12.1, 0.7, LIGHT)
    add_text(s, 0.8, 6.2, 11.7, 0.6, [
        "Tableau de bord Dash : un onglet par requête, filtres sur le regroupement, export HTML fourni"],
        size=17, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    # --- Slide 7 : limites et conclusion ------------------------------------------------
    s = new_slide(prs, "Ce que disent les données, et leurs limites", 7, (
        "Conclusion : une tendance en baisse avec une saisonnalité nette, des crimes concentrés dans quelques "
        "zones, des arrestations liées au type de crime plus qu'au lieu. Limites : échantillon de 20 %, un seul "
        "point météo pour toute la ville, pas de taux par habitant, dates parfois imprécises (1er du mois, minuit). "
        "Rester factuel : aucun jugement sur les quartiers."))
    add_rect(s, 0.6, 1.7, 5.9, 4.9, LIGHT)
    add_rect(s, 0.6, 1.7, 5.9, 0.1, BLUE)
    add_text(s, 0.9, 1.95, 5.4, 0.6, ["Ce que nous retenons"], size=22, bold=True, color=BLUE)
    add_text(s, 0.9, 2.65, 5.4, 3.9, [
        ("Une baisse sur dix ans, un creux Covid, une saisonnalité nette", {"size": 19, "space_after": 12}),
        ("Des crimes dispersés, avec quelques zones denses", {"size": 19, "space_after": 12}),
        ("Des arrestations liées au type de crime, donc à l'activité policière", {"size": 19, "space_after": 12}),
        ("Une température qui accompagne la saisonnalité", {"size": 19}),
    ])
    add_rect(s, 6.9, 1.7, 5.9, 4.9, LIGHT)
    add_rect(s, 6.9, 1.7, 5.9, 0.1, ORANGE)
    add_text(s, 7.2, 1.95, 5.4, 0.6, ["Limites"], size=22, bold=True, color=ORANGE)
    add_text(s, 7.2, 2.65, 5.4, 3.9, [
        ("Échantillon de 20 % : les volumes sont à multiplier par 5", {"size": 19, "space_after": 12}),
        ("Pas de taux par habitant : aucun jugement sur les quartiers", {"size": 19, "space_after": 12}),
        ("Un seul point météo, données de réanalyse", {"size": 19, "space_after": 12}),
        ("Des corrélations, pas des causes", {"size": 19}),
    ])
    return prs


def main():
    """Calcule les figures, construit la présentation et l'enregistre."""
    os.makedirs(FIG_DIR, exist_ok=True)
    nb = load_notebook_functions()
    df = nb["clean_data"](nb["load_data"](os.path.join("data", "crimes_sample.csv")))
    monthly = nb["load_monthly_counts"](os.path.join("data", "monthly_counts.csv"))
    weather = nb["load_weather"](os.path.join("data", "weather_chicago.csv"))

    groupby = nb["query_groupby"](df)
    spatial = nb["query_spatial_clustering"](df, eps_m=250, min_samples=50)
    weather_results = nb["query_weather"](df, monthly, weather)
    # Prévision : calculée seulement si statsmodels fonctionne, sinon on recadre la capture du dashboard
    forecast_results = nb["query_forecast"](monthly) if nb["STATSMODELS_OK"] else None
    if forecast_results is not None:
        total = forecast_results["forecast"]["forecast"].sum()
        last_year = forecast_results["series"]["observed"].iloc[-12:].sum()
        print(f"Prévision sur 12 mois : {total:,.0f} crimes ({(total / last_year - 1) * 100:+.1f} % "
              f"vs les 12 derniers mois complets) ; MAPE {forecast_results['metrics']['MAPE (%)'].min()} %")

    figures = {
        "arrest": figure_arrest(groupby["by_type"], df["arrest"].mean() * 100),
        "map": figure_map(spatial),
        "weather": figure_weather(weather_results),
        "forecast": figure_forecast(forecast_results) if forecast_results else crop_forecast(),
    }
    prs = build_presentation(figures, {})
    prs.save(OUT_PPTX)
    print("Slides enregistrées :", OUT_PPTX)


if __name__ == "__main__":
    main()
