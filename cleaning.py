from collections import Counter
from datetime import date, datetime
from loading import read_csv
import json
import os


# ---------- Nettoyage des jeux ----------

def convert_age(age):
    if isinstance(age, int):
        return age
    if age is None or str(age).strip() == "":
        return 18

    try:
        age = int(str(age).strip())
        return age if age >= 0 else None
    except ValueError:
        return None


def convert_year(year):
    if isinstance(year, int):
        return year
    if year is None or str(year).strip() == "":
        return date.today().year

    try:
        return int(str(year).strip())
    except ValueError:
        return None


def convert_category(category):
    categories_allowed = [
        "adresse", "ambiance", "aventure", "cartes",
        "coopératif", "déduction", "enfants", "famille",
        "gestion", "mots", "réflexion", "stratégie"
    ]

    if category is None or str(category).strip() == "":
        return "Unknown"

    categories = str(category).split("|")
    categories = [item.strip().lower() for item in categories]
    categories = [
        item if item in categories_allowed else "Unknown"
        for item in categories
    ]
    return "|".join(categories)


def convert_duration(duration):
    if duration is None or str(duration).strip() == "":
        return None

    duration = str(duration).strip()
    return int(duration) if duration.isdigit() else None


def convert_date(raw_date):
    if raw_date is None or str(raw_date).strip() == "":
        return date.today().isoformat()

    raw_date = str(raw_date).strip()

    for date_format in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw_date, date_format).date().isoformat()
        except ValueError:
            pass

    return None


def convert_player(player):
    if player is None or str(player).strip() == "":
        return "1"

    players = str(player).strip().split("-")

    if len(players) != 2:
        return "1"

    minimum, maximum = players[0].strip(), players[1].strip()

    if not minimum.isdigit() or not maximum.isdigit():
        return "1"

    if minimum == maximum:
        return minimum

    return minimum + "-" + maximum


def convert_name(name):
    if name is None or str(name).strip() == "":
        return "Unknown"
    return str(name).strip().capitalize()


def convert_publisher(publisher):
    if publisher is None or str(publisher).strip() == "":
        return "Unknown"
    return str(publisher).strip().capitalize()


def cleaning_jeux(path):
    games = read_csv(path)
    actions = Counter()

    for game in games:
        fields = {
            "age_min": convert_age,
            "annee": convert_year,
            "categories": convert_category,
            "duree_partie": convert_duration,
            "date_ajout": convert_date,
            "nb_joueurs": convert_player,
            "nom": convert_name,
            "editeur": convert_publisher,
        }

        for field, converter in fields.items():
            old_value = game.get(field)
            new_value = converter(old_value)

            if old_value != new_value:
                actions[f"conversion_{field}"] += 1

            game[field] = new_value

    os.makedirs("data/clean", exist_ok=True)
    with open("data/clean/jeux.json", "w", encoding="utf-8") as file:
        json.dump(games, file, ensure_ascii=False, indent=4)

    return games, actions


# ---------- Nettoyage des adhérents ----------

def clean_id(raw_id, ids_seen, next_id, actions):
    id_text = str(raw_id or "").strip()

    if id_text.isdigit() and int(id_text) not in ids_seen:
        id_value = int(id_text)
    else:
        id_value = next_id
        next_id += 1
        actions.append("created new ID")

    ids_seen.append(id_value)
    return id_value, next_id


def clean_pseudo(raw_pseudo, pseudo_seen, actions):
    original = str(raw_pseudo or "")
    pseudo = original.strip()

    if pseudo == "":
        pseudo = "anon"
        actions.append("created new pseudo")
    elif pseudo != original:
        actions.append("pseudo spaces removed")

    base_pseudo = pseudo
    number = 1

    while pseudo in pseudo_seen:
        pseudo = f"{base_pseudo}_{number}"
        number += 1

    if number > 1:
        actions.append("added number after pseudo")

    pseudo_seen.append(pseudo)
    return pseudo


def clean_age(raw_age, actions):
    age = str(raw_age or "").strip()

    if not age.isdigit() or not 1 <= int(age) <= 110:
        actions.append("age missing, invalid or out of range")
        return 1

    return int(age)


def clean_ville(raw_ville, actions):
    original = str(raw_ville or "")
    ville = original.strip().lower()

    if ville == "":
        actions.append("no ville")
    elif ville != original:
        actions.append("ville format normalized")

    return ville


def clean_formule(raw_formule, actions):
    original = str(raw_formule or "")
    formule = original.strip().lower()

    for allowed in ["Individuel", "Famille", "Étudiant"]:
        if allowed.lower() == formule:
            if original != allowed:
                actions.append("formule format normalized")
            return allowed

    actions.append("formule not valid")
    return "Individuel"


def clean_date(raw_date, actions):
    original = str(raw_date or "")

    try:
        parsed_date = datetime.strptime(original.strip(), "%Y-%m-%d")
        cleaned_date = parsed_date.strftime("%Y-%m-%d")
    except ValueError:
        actions.append("date_adhesion invalid or missing")
        return datetime.today().strftime("%Y-%m-%d")

    if cleaned_date != original:
        actions.append("date_adhesion format normalized")

    return cleaned_date


def cleaning_adherents(path):
    adherents = read_csv(path)
    actions = []

    max_id = 0
    for member in adherents:
        id_text = str(member.get("adherent_id", "")).strip()
        if id_text.isdigit():
            max_id = max(max_id, int(id_text))

    ids_seen = []
    pseudo_seen = []
    next_id = max_id + 1

    for member in adherents:
        member["adherent_id"], next_id = clean_id(
            member.get("adherent_id"),
            ids_seen,
            next_id,
            actions,
        )
        member["pseudo"] = clean_pseudo(
            member.get("pseudo"), pseudo_seen, actions
        )
        member["age"] = clean_age(member.get("age"), actions)
        member["ville"] = clean_ville(member.get("ville"), actions)
        member["formule"] = clean_formule(member.get("formule"), actions)
        member["date_adhesion"] = clean_date(
            member.get("date_adhesion"), actions
        )

    os.makedirs("data/clean", exist_ok=True)
    with open("data/clean/adherents.json", "w", encoding="utf-8") as file:
        json.dump(adherents, file, ensure_ascii=False, indent=4)

    return adherents, Counter(actions)


# ---------- Nettoyage des emprunts ----------

def clean_reference(raw_id, valid_ids, rule, actions):
    id_text = str(raw_id or "").strip()

    if id_text.isdigit() and int(id_text) in valid_ids:
        return int(id_text)

    actions.append(rule)
    return None


def clean_jeu_id(raw_id, valid_game_ids, duplicate_games, actions):
    id_text = str(raw_id or "").strip()

    if not id_text.isdigit():
        actions.append("jeu_id invalid")
        return None

    game_id = int(id_text)

    if game_id in duplicate_games:
        game_id = duplicate_games[game_id]
        actions.append("jeu_id moved to kept game")

    if game_id not in valid_game_ids:
        actions.append("jeu_id unknown game")
        return None

    return game_id


def parse_date(raw_date):
    raw_date = str(raw_date or "").strip()

    for date_format in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw_date, date_format).strftime("%Y-%m-%d")
        except ValueError:
            pass

    return None


def clean_date_emprunt(raw_date, actions):
    cleaned_date = parse_date(raw_date)

    if cleaned_date is None:
        actions.append("date_emprunt invalid or missing")
        return datetime.today().strftime("%Y-%m-%d")

    if cleaned_date != raw_date:
        actions.append("date_emprunt format normalized")

    return cleaned_date


def clean_date_retour(raw_date, actions):
    original = str(raw_date or "")

    if original.strip() == "":
        return ""

    cleaned_date = parse_date(original)

    if cleaned_date is None:
        actions.append("date_retour invalid")
        return ""

    if cleaned_date != original:
        actions.append("date_retour format normalized")

    return cleaned_date


def clean_note(raw_note, actions):
    note = str(raw_note or "").strip()

    if note == "":
        return ""

    if note.isdigit() and 1 <= int(note) <= 5:
        return int(note)

    actions.append("note out of range")
    return ""



def cleaning_emprunts(path, member_ids, valid_game_ids, duplicate_games):
    loans = read_csv(path)
    actions = []
    cleaned_loans = []
    seen_rows = set()
    ids_seen = []

    id_texts = [
        str(loan.get("emprunt_id", "")).strip()
        for loan in loans
    ]
    next_id = max(
        (int(value) for value in id_texts if value.isdigit()),
        default=0,
    ) + 1

    for loan in loans:
        row = tuple(str(value or "").strip() for value in loan.values())

        if row in seen_rows:
            actions.append("duplicate row removed")
            continue
        seen_rows.add(row)

        member_id = clean_reference(
            loan.get("adherent_id"),
            member_ids,
            "row removed: unknown adherent",
            actions,
        )

        if member_id is None:
            continue

        loan["emprunt_id"], next_id = clean_id(
            loan.get("emprunt_id"), ids_seen, next_id, actions
        )
        loan["adherent_id"] = member_id

        loan["jeu_id"] = clean_jeu_id(
            loan.get("jeu_id"),
            valid_game_ids,
            duplicate_games,
            actions
        )

        date_emprunt_valide = parse_date(loan.get("date_emprunt")) is not None

        loan["date_emprunt"] = clean_date_emprunt(
            loan.get("date_emprunt"), actions
        )
        loan["date_retour"] = clean_date_retour(
            loan.get("date_retour"), actions
        )

        if (
            date_emprunt_valide
            and loan["date_retour"]
            and loan["date_retour"] < loan["date_emprunt"]
        ):
            loan["date_emprunt"], loan["date_retour"] = (
                loan["date_retour"],
                loan["date_emprunt"],
            )
            actions.append("dates swapped")

        loan["note"] = clean_note(loan.get("note"), actions)
        cleaned_loans.append(loan)

    os.makedirs("data/clean", exist_ok=True)

    with open("data/clean/emprunts.json", "w", encoding="utf-8") as file:
        json.dump(cleaned_loans, file, ensure_ascii=False, indent=4)

    return Counter(actions)


def run_cleaning():

# ---------- Lancement des nettoyages ----------

    jeux_nettoyes, actions_jeux = cleaning_jeux("data/raw/jeux.csv")
    valid_game_ids = {
    int(jeu["jeu_id"]) for jeu in jeux_nettoyes
    }
    print("Nettoyage des jeux :", actions_jeux)

    adherents_nettoyes, actions_adherents = cleaning_adherents(
     "data/raw/adherents.csv"
    )
    print("Nettoyage des adhérents :", actions_adherents)

    member_ids = {
        member["adherent_id"]
        for member in adherents_nettoyes
    }

# To be filled in if you have a mapping between duplicate game IDs
# and the game ID is retained. Example: {173: 12}
    duplicate_games = {}

    actions_emprunts = cleaning_emprunts(
        "data/raw/emprunts.csv",
        member_ids,
        valid_game_ids,
        duplicate_games,
    )

    from loading import read_csv

    jeux_bruts = read_csv("data/raw/jeux.csv")
    emprunts_bruts = read_csv("data/raw/emprunts.csv")

    ids_jeux = {
        str(j["jeu_id"]).strip()
        for j in jeux_bruts
        if str(j["jeu_id"]).strip().isdigit()
    }

    ids_emprunts = {
        str(e["jeu_id"]).strip()
        for e in emprunts_bruts
        if str(e["jeu_id"]).strip().isdigit()
    }

    print(sorted(ids_emprunts - ids_jeux, key=int))

    print("Nettoyage des emprunts :", actions_emprunts)

if __name__ == "__main__":
    run_cleaning()