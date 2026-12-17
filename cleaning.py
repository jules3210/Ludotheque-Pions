from collections import Counter
from loading import read_csv
from datetime import datetime
import json
import os


def clean_id(raw_id, ids_seen, next_id, actions):
    id_text = str(raw_id).strip()

    if id_text.isdigit() and int(id_text) not in ids_seen:
        id_int = int(id_text)
    else:
        id_int = next_id
        next_id += 1
        actions.append("created new ID")

    ids_seen.append(id_int)
    return id_int, next_id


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

    if age == "" or not age.isdigit():
        actions.append("age is null or not a digit")
        return 1

    if not 1 <= int(age) <= 110:
        actions.append("age out of range")
        return 1

    if age != str(raw_age):
        actions.append("age format normalized")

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

    for f in ["Individuel", "Famille", "Étudiant"]:
        if f.lower() == formule:
            if f != original:
                actions.append("formule format normalized")
            return f

    actions.append("formule not valid")
    return "Individuel"


def clean_date(raw_date, actions):
    original = str(raw_date or "")

    try:
        valid_date = datetime.strptime(original.strip(), "%Y-%m-%d")
    except ValueError:
        actions.append("date_adhesion invalid or missing")
        return datetime.today().strftime("%Y-%m-%d")

    membership_date = valid_date.strftime("%Y-%m-%d")

    if membership_date != original:
        actions.append("date_adhesion format normalized")

    return membership_date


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
            member.get("adherent_id", ""), ids_seen, next_id, actions
        )
        member["pseudo"] = clean_pseudo(member.get("pseudo"), pseudo_seen, actions)
        member["age"] = clean_age(member.get("age"), actions)
        member["ville"] = clean_ville(member.get("ville"), actions)
        member["formule"] = clean_formule(member.get("formule"), actions)
        member["date_adhesion"] = clean_date(member.get("date_adhesion"), actions)

    folder = "data/clean"
    os.makedirs(folder, exist_ok=True)

    json_path = os.path.join(folder, "adherents.json")

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(adherents, file, ensure_ascii=False, indent=4)

    return Counter(actions)


def test():
    log = []

    assert clean_id("12", [], 301, log) == (12, 301)
    assert clean_id("12", [12], 301, log) == (301, 302)
    assert clean_id("abc", [], 301, log) == (301, 302)

    assert clean_pseudo("tour7", [], log) == "tour7"
    assert clean_pseudo("", [], log) == "anon"
    assert clean_pseudo("tour7", ["tour7"], log) == "tour7_1"

    assert clean_age("31", log) == 31
    assert clean_age("", log) == 1
    assert clean_age("-3", log) == 1
    assert clean_age("999", log) == 1

    assert clean_ville("Rouen ", log) == "rouen"
    assert clean_ville("BIHOREL", log) == "bihorel"
    assert clean_ville(None, log) == ""

    assert clean_formule("FAMILLE", log) == "Famille"
    assert clean_formule("étudiant", log) == "Étudiant"
    assert clean_formule("VIP", log) == "Individuel"

    today = datetime.today().strftime("%Y-%m-%d")
    assert clean_date("2026-01-05", log) == "2026-01-05"
    assert clean_date("", log) == today
    assert clean_date("2026-02-30", log) == today


def clean_reference(raw_id, valid_ids, rule, actions):
    id_text = str(raw_id or "").strip()

    if id_text.isdigit() and int(id_text) in valid_ids:
        return int(id_text)

    actions.append(rule)
    return None


def clean_jeu_id(raw_id, duplicate_games, actions):
    id_text = str(raw_id or "").strip()

    if not id_text.isdigit():
        actions.append("jeu_id invalid")
        return None

    jeu_id = int(id_text)

    if jeu_id in duplicate_games:
        actions.append("jeu_id moved to kept game")
        return duplicate_games[jeu_id]

    return jeu_id


def parse_date(raw_date):
    for date_format in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(
                str(raw_date or "").strip(), date_format
            ).strftime("%Y-%m-%d")
        except ValueError:
            pass

    return None


def clean_date_emprunt(raw_date, actions):
    loan_date = parse_date(raw_date)

    if loan_date is None:
        actions.append("date_emprunt invalid or missing")
        return datetime.today().strftime("%Y-%m-%d")

    if loan_date != raw_date:
        actions.append("date_emprunt format normalized")

    return loan_date


def clean_date_retour(raw_date, actions):
    original = str(raw_date or "")

    if original.strip() == "":
        return ""

    return_date = parse_date(original)

    if return_date is None:
        actions.append("date_retour invalid")
        return ""

    if return_date != original:
        actions.append("date_retour format normalized")

    return return_date


def clean_note(raw_note, actions):
    note = str(raw_note or "").strip()

    if note == "":
        return ""

    if note.isdigit() and 1 <= int(note) <= 5:
        return int(note)

    actions.append("note out of range")
    return ""


def cleaning_emprunts(path, member_ids, duplicate_games):
    loans = read_csv(path)
    actions = []
    cleaned_loans = []
    seen_rows = set()
    ids_seen = []

    ids_text = [str(loan.get("emprunt_id", "")).strip() for loan in loans]
    next_id = max((int(i) for i in ids_text if i.isdigit()), default=0) + 1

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
            loan.get("emprunt_id", ""), ids_seen, next_id, actions
        )
        loan["adherent_id"] = member_id
        loan["jeu_id"] = clean_jeu_id(
            loan.get("jeu_id"), duplicate_games, actions
        )

        date_is_valid = parse_date(loan.get("date_emprunt")) is not None
        loan["date_emprunt"] = clean_date_emprunt(
            loan.get("date_emprunt"), actions
        )
        loan["date_retour"] = clean_date_retour(
            loan.get("date_retour"), actions
        )

        if (
            date_is_valid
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


def test_emprunts():
    log = []

    assert clean_reference("61", {61}, "x", log) == 61
    assert clean_reference("303", {61}, "x", log) is None
    assert clean_reference("", {61}, "x", log) is None

    assert clean_jeu_id("90", {}, log) == 90
    assert clean_jeu_id("173", {173: 12}, log) == 12
    assert clean_jeu_id("abc", {}, log) is None

    assert clean_date_emprunt("2025-09-01", log) == "2025-09-01"
    assert clean_date_emprunt("30/11/2025", log) == "2025-11-30"
    assert clean_date_emprunt("", log) == datetime.today().strftime("%Y-%m-%d")

    assert clean_date_retour("2025-09-15", log) == "2025-09-15"
    assert clean_date_retour("", log) == ""
    assert clean_date_retour("abc", log) == ""

    assert clean_note("3", log) == 3
    assert clean_note("", log) == ""
    assert clean_note("0", log) == ""
    assert clean_note("10", log) == ""


test()

for rule, count in cleaning_adherents("data/raw/adherents.csv").items():
    print(f"{rule} : {count}")

test_emprunts()

with open("data/clean/adherents.json", encoding="utf-8") as file:
    member_ids = {member["adherent_id"] for member in json.load(file)}

duplicate_games = {}

for rule, count in cleaning_emprunts(
    "data/raw/emprunts.csv", member_ids, duplicate_games
).items():
    print(f"{rule} : {count}")