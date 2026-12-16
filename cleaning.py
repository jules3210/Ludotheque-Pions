from collections import Counter
from loading import read_csv


def cleaning_adherents(path):

    adherents = read_csv(path)
    actions = []

    # Id
    max_id = 0

    for ad in adherents:
        id_text = str(ad.get("adherent_id", "")).strip()

        if id_text.isdigit():
            max_id = max(max_id, int(id_text))

    ids_seen = []
    pseudo_seen = []
    next_id = max_id + 1

    for ad in adherents:

        raw_id = ad.get("adherent_id", "")
        id_text = str(raw_id).strip()

        if id_text.isdigit():
            id_int = int(id_text)

            if id_int not in ids_seen:
                ad["adherent_id"] = id_int
                ids_seen.append(id_int)
            else:
                ad["adherent_id"] = next_id
                ids_seen.append(next_id)
                next_id += 1
                actions.append("created new ID")
        else:
            ad["adherent_id"] = next_id
            ids_seen.append(next_id)
            next_id += 1
            actions.append("created new ID")

        # Pseudo
        pseudo = str(ad.get("pseudo", "") or "").strip()

        if pseudo == "":
            pseudo = "anon"
            actions.append("created new pseudo")

        base_pseudo = pseudo

        number = 1

        while pseudo in pseudo_seen:
            pseudo = f"{base_pseudo}_{number}"
            number += 1

        if number > 1:
            actions.append("add number after pseudo")

        ad["pseudo"] = pseudo
        pseudo_seen.append(pseudo)

        # Age
        age = str(ad.get("age", "") or "").strip()
        if age == "" or not age.isdigit():
            age = 0
            actions.append("age null or not digit")

        ad["age"] = int(age)

        # Ville
        ville = str(ad.get("ville", "") or "").strip()
        if ville == "":
            ville = ""
            actions.append("ville null or not digit")

        else :
            ville = ville.lower()

        ad["ville"] = ville

    print(adherents)
    return Counter(actions)


print(cleaning_adherents("data/raw/adherents.csv"))