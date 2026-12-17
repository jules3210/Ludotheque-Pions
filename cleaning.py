from loading import read_csv
from collections import Counter
from datetime import date, datetime
import json
import os

jeux = read_csv("data/raw/jeux.csv")

my_counter = Counter()


def convert_age(age):
    if isinstance(age, int):
        return age

    if age is None:
        return 18

    age = age.strip()

    if age == "":
        return 18

    try:
        age = int(age)
        if age < 0:
            return None
        return age
    except ValueError:
        return None


def convert_year(year):
    if isinstance(year, int):
        return year

    if year is None:
        return date.today().year

    year = year.strip()

    if year == "":
        return date.today().year

    try:
        return int(year)
    except ValueError:
        return None


def convert_category(category):
    if category is None:
        return "Unknown"

    category = category.strip()

    if category == "":
        return "Unknown"

    categories = category.split("|")

    categories_allowed = [
        "adresse", "ambiance", "aventure", "cartes",
        "coopératif", "déduction", "enfants", "famille",
        "gestion", "mots", "réflexion", "stratégie"
    ]

    for i in range(len(categories)):
        categories[i] = categories[i].strip().lower()

        if categories[i] not in categories_allowed:
            categories[i] = "Unknown"

    return "|".join(categories)


def convert_duration(duration):
    if isinstance(duration, int):
        return duration

    if duration is None:
        return None

    duration = duration.strip()

    if duration == "":
        return None

    if not duration.isdigit():
        return None

    return int(duration)


def convert_date(raw_date):
    if raw_date is None or raw_date.strip() == "":
        return date.today().isoformat()

    try:
        return datetime.strptime(raw_date.strip(), "%Y-%m-%d").date().isoformat()
    except ValueError:
        try:
            return datetime.strptime(raw_date.strip(), "%d/%m/%Y").date().isoformat()
        except ValueError:
            return None


def convert_player(player):
    if player is None:
        return "1"

    player = player.strip()

    if player == "":
        return "1"

    players = player.split("-")

    if len(players) != 2:
        return "1"

    if not players[0].strip().isdigit() or not players[1].strip().isdigit():
        return "1"

    minimum = players[0].strip()
    maximum = players[1].strip()

    if minimum == maximum:
        return minimum

    return minimum + "-" + maximum


def convert_name(nom):
    if nom is None:
        return "Unknown"

    nom = nom.strip()

    if nom == "":
        return "Unknown"

    return nom.capitalize()


def convert_publisher(editeur):
    if editeur is None:
        return "Unknown"

    editeur = editeur.strip()

    if editeur == "":
        return "Unknown"

    return editeur.capitalize()


def cleaning_jeux(jeux):
    for jeu in jeux:
        ancienne_valeur = jeu["age_min"]
        jeu["age_min"] = convert_age(jeu["age_min"])
        if ancienne_valeur != jeu["age_min"]:
            my_counter["conversion_age"] += 1

        ancienne_valeur = jeu["annee"]
        jeu["annee"] = convert_year(jeu["annee"])
        if ancienne_valeur != jeu["annee"]:
            my_counter["conversion_annee"] += 1

        ancienne_valeur = jeu["categories"]
        jeu["categories"] = convert_category(jeu["categories"])
        if ancienne_valeur != jeu["categories"]:
            my_counter["conversion_categories"] += 1

        ancienne_valeur = jeu["duree_partie"]
        jeu["duree_partie"] = convert_duration(jeu["duree_partie"])
        if ancienne_valeur != jeu["duree_partie"]:
            my_counter["conversion_duree"] += 1

        ancienne_valeur = jeu["date_ajout"]
        jeu["date_ajout"] = convert_date(jeu["date_ajout"])
        if ancienne_valeur != jeu["date_ajout"]:
            my_counter["conversion_date"] += 1

        ancienne_valeur = jeu["nb_joueurs"]
        jeu["nb_joueurs"] = convert_player(jeu["nb_joueurs"])
        if ancienne_valeur != jeu["nb_joueurs"]:
            my_counter["conversion_joueurs"] += 1

        ancienne_valeur = jeu["nom"]
        jeu["nom"] = convert_name(jeu["nom"])
        if ancienne_valeur != jeu["nom"]:
            my_counter["conversion_nom"] += 1

        ancienne_valeur = jeu["editeur"]
        jeu["editeur"] = convert_publisher(jeu["editeur"])
        if ancienne_valeur != jeu["editeur"]:
            my_counter["conversion_editeur"] += 1

    return jeux


assert convert_age("25") == 25
assert convert_age("") == 18
assert convert_age("-3") is None
assert convert_age("abc") is None
assert convert_age(125) == 125
assert convert_age(None) == 18

assert convert_year("2020") == 2020
assert convert_year("") == date.today().year
assert convert_year("abc") is None
assert convert_year(None) == date.today().year

assert convert_category("AMBIANCE|mots") == "ambiance|mots"
assert convert_category(" Famille | STRATÉGIE ") == "famille|stratégie"
assert convert_category("AMBIANCE|sport") == "ambiance|Unknown"
assert convert_category(None) == "Unknown"

assert convert_duration("45") == 45
assert convert_duration("15 min") is None
assert convert_duration("") is None
assert convert_duration(None) is None

assert convert_date("2024-05-26") == "2024-05-26"
assert convert_date("26/05/2024") == "2024-05-26"
assert convert_date("abc") is None

assert convert_player("3-3") == "3"
assert convert_player("2-4") == "2-4"
assert convert_player(" 2 - 4 ") == "2-4"
assert convert_player("") == "1"
assert convert_player(None) == "1"

assert convert_name("  LES AVENTURIERS DU RAIL ") == "Les aventuriers du rail"
assert convert_name("") == "Unknown"
assert convert_name(None) == "Unknown"

assert convert_publisher("ASMODEE") == "Asmodee"
assert convert_publisher(" days of wonder ") == "Days of wonder"
assert convert_publisher(None) == "Unknown"


jeux_nettoyes = cleaning_jeux(jeux)

print("Nettoyage terminé")
print("Nombre de corrections par règle :")
print(my_counter)

os.makedirs("data/clean", exist_ok=True)

with open("data/clean/jeux.json", "w", encoding="utf-8") as fichier:
    json.dump(jeux_nettoyes, fichier, ensure_ascii=False, indent=4)

print("Fichier jeux.json créé avec succès !")
