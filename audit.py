from datetime import datetime
from loading import read_csv


def audit_adherents(path):
    adherents = read_csv(path)

    anomalies = {
        "adherent_id_missing": 0,
        "adherent_id_not_integer": 0,
        "adherent_id_duplicate": 0,
        "pseudo_missing": 0,
        "pseudo_duplicate": 0,
        "age_missing": 0,
        "age_not_integer": 0,
        "age_negative": 0,
        "ville_missing": 0,
        "formule_missing": 0,
        "formule_invalid": 0,
        "date_adhesion_missing": 0,
        "date_adhesion_invalid": 0,
    }

    ids_seen = []
    pseudos_seen = []

    formules_valides = ["Individuel", "Famille", "Étudiant"]

    for ad in adherents:

        # adhérent_id
        identifiant = ad.get("adherent_id", "")

        if identifiant == "":
            anomalies["adherent_id_missing"] += 1
        elif identifiant != identifiant.strip():
            anomalies["adherent_id_not_integer"] += 1
        else:
            try:
                int(identifiant)

                if identifiant in ids_seen:
                    anomalies["adherent_id_duplicate"] += 1
                else:
                    ids_seen.append(identifiant)

            except ValueError:
                anomalies["adherent_id_not_integer"] += 1

        # pseudo
        pseudo = ad.get("pseudo", "")

        if pseudo == "":
            anomalies["pseudo_missing"] += 1
        elif pseudo in pseudos_seen:
            anomalies["pseudo_duplicate"] += 1
        else:
            pseudos_seen.append(pseudo)

        # âge
        age = ad.get("age", "")

        if age == "":
            anomalies["age_missing"] += 1
        elif age != age.strip():
            anomalies["age_not_integer"] += 1
        else:
            try:
                age_nombre = int(age)

                if age_nombre < 0:
                    anomalies["age_negative"] += 1

            except ValueError:
                anomalies["age_not_integer"] += 1

        # ville
        ville = ad.get("ville", "")

        if ville == "":
            anomalies["ville_missing"] += 1

        # formule
        formule = ad.get("formule", "")

        if formule == "":
            anomalies["formule_missing"] += 1
        elif formule not in formules_valides:
            anomalies["formule_invalid"] += 1

        # date adhésion
        date_adhesion = ad.get("date_adhesion", "")

        if date_adhesion == "":
            anomalies["date_adhesion_missing"] += 1
        else:
            try:
                datetime.strptime(date_adhesion, "%Y-%m-%d")
            except ValueError:
                anomalies["date_adhesion_invalid"] += 1

    return anomalies


def audit_jeux(path):
    jeux = read_csv(path)

    anomalies = {
        "jeu_id_missing": 0,
        "jeu_id_not_integer": 0,
        "jeu_id_duplicate": 0,
        "nom_missing": 0,
        "editeur_missing": 0,
        "annee_missing": 0,
        "annee_invalid": 0,
        "categories_missing": 0,
        "categories_invalid": 0,
        "age_min_missing": 0,
        "age_min_not_integer": 0,
        "nb_joueurs_missing": 0,
        "nb_joueurs_invalid": 0,
        "duree_partie_missing": 0,
        "duree_partie_not_integer": 0,
        "date_ajout_missing": 0,
        "date_ajout_invalid": 0,
    }

    ids_seen = []

    categories_valides = [
        "Adresse",
        "Ambiance",
        "Aventure",
        "Cartes",
        "Coopératif",
        "Déduction",
        "Enfants",
        "Famille",
        "Gestion",
        "Mots",
        "Réflexion",
        "Stratégie",
    ]

    for jeu in jeux:

        # jeu_id
        jeu_id = jeu.get("jeu_id", "")

        if jeu_id == "":
            anomalies["jeu_id_missing"] += 1
        elif jeu_id != jeu_id.strip():
            anomalies["jeu_id_not_integer"] += 1
        else:
            try:
                int(jeu_id)

                if jeu_id in ids_seen:
                    anomalies["jeu_id_duplicate"] += 1
                else:
                    ids_seen.append(jeu_id)

            except ValueError:
                anomalies["jeu_id_not_integer"] += 1

        # nom et éditeur
        nom = jeu.get("nom", "")
        if nom == "":
            anomalies["nom_missing"] += 1

        editeur = jeu.get("editeur", "")
        if editeur == "":
            anomalies["editeur_missing"] += 1

        # année
        annee = jeu.get("annee", "")

        if annee == "":
            anomalies["annee_missing"] += 1
        elif annee != annee.strip() or len(annee) != 4:
            anomalies["annee_invalid"] += 1
        else:
            try:
                int(annee)
            except ValueError:
                anomalies["annee_invalid"] += 1

        # catégories
        categories = jeu.get("categories", "")

        if categories == "":
            anomalies["categories_missing"] += 1
        else:
            liste_categories = categories.split("|")

            if len(liste_categories) > 2:
                anomalies["categories_invalid"] += 1
            else:
                for categorie in liste_categories:
                    if categorie not in categories_valides:
                        anomalies["categories_invalid"] += 1
                        break

        # âge minimum
        age_min = jeu.get("age_min", "")

        if age_min == "":
            anomalies["age_min_missing"] += 1
        elif age_min != age_min.strip():
            anomalies["age_min_not_integer"] += 1
        else:
            try:
                int(age_min)
            except ValueError:
                anomalies["age_min_not_integer"] += 1

        # nombre de joueurs
        nb_joueurs = jeu.get("nb_joueurs", "")

        if nb_joueurs == "":
            anomalies["nb_joueurs_missing"] += 1
        else:
            morceaux = nb_joueurs.split("-")

            if len(morceaux) != 2:
                anomalies["nb_joueurs_invalid"] += 1
            else:
                try:
                    minimum = int(morceaux[0])
                    maximum = int(morceaux[1])

                    if minimum < 1 or maximum < minimum:
                        anomalies["nb_joueurs_invalid"] += 1

                except ValueError:
                    anomalies["nb_joueurs_invalid"] += 1

        # durée partie
        duree_partie = jeu.get("duree_partie", "")

        if duree_partie == "":
            anomalies["duree_partie_missing"] += 1
        elif duree_partie != duree_partie.strip():
            anomalies["duree_partie_not_integer"] += 1
        else:
            try:
                int(duree_partie)
            except ValueError:
                anomalies["duree_partie_not_integer"] += 1

        # date ajout
        date_ajout = jeu.get("date_ajout", "")

        if date_ajout == "":
            anomalies["date_ajout_missing"] += 1
        else:
            try:
                datetime.strptime(date_ajout, "%Y-%m-%d")
            except ValueError:
                anomalies["date_ajout_invalid"] += 1

    return anomalies


def audit_emprunts(path):
    emprunts = read_csv(path)

    anomalies = {
        "emprunt_id_missing": 0,
        "emprunt_id_not_integer": 0,
        "emprunt_id_duplicate": 0,
        "adherent_id_missing": 0,
        "adherent_id_not_integer": 0,
        "jeu_id_missing": 0,
        "jeu_id_not_integer": 0,
        "date_emprunt_missing": 0,
        "date_emprunt_invalid": 0,
        "date_retour_invalid": 0,
        "date_retour_before_emprunt": 0,
        "note_not_integer": 0,
        "note_out_of_range": 0,
    }

    emprunt_ids_seen = []

    for emprunt in emprunts:

        # emprunt_id
        emprunt_id = emprunt.get("emprunt_id", "")

        if emprunt_id == "":
            anomalies["emprunt_id_missing"] += 1
        elif emprunt_id != emprunt_id.strip():
            anomalies["emprunt_id_not_integer"] += 1
        else:
            try:
                int(emprunt_id)

                if emprunt_id in emprunt_ids_seen:
                    anomalies["emprunt_id_duplicate"] += 1
                else:
                    emprunt_ids_seen.append(emprunt_id)

            except ValueError:
                anomalies["emprunt_id_not_integer"] += 1

        # adhérent_id
        adherent_id = emprunt.get("adherent_id", "")

        if adherent_id == "":
            anomalies["adherent_id_missing"] += 1
        elif adherent_id != adherent_id.strip():
            anomalies["adherent_id_not_integer"] += 1
        else:
            try:
                int(adherent_id)
            except ValueError:
                anomalies["adherent_id_not_integer"] += 1

        # jeu_id
        jeu_id = emprunt.get("jeu_id", "")

        if jeu_id == "":
            anomalies["jeu_id_missing"] += 1
        elif jeu_id != jeu_id.strip():
            anomalies["jeu_id_not_integer"] += 1
        else:
            try:
                int(jeu_id)
            except ValueError:
                anomalies["jeu_id_not_integer"] += 1

        # date emprunt
        date_emprunt = emprunt.get("date_emprunt", "")
        date_emprunt_obj = None

        if date_emprunt == "":
            anomalies["date_emprunt_missing"] += 1
        else:
            try:
                date_emprunt_obj = datetime.strptime(
                    date_emprunt, "%Y-%m-%d"
                )
            except ValueError:
                anomalies["date_emprunt_invalid"] += 1

        # date retour
        date_retour = emprunt.get("date_retour", "")

        if date_retour != "":
            try:
                date_retour_obj = datetime.strptime(
                    date_retour, "%Y-%m-%d"
                )

                if (
                    date_emprunt_obj is not None
                    and date_retour_obj < date_emprunt_obj
                ):
                    anomalies["date_retour_before_emprunt"] += 1

            except ValueError:
                anomalies["date_retour_invalid"] += 1

        # note
        note = emprunt.get("note", "")

        if note != "":
            if note != note.strip():
                anomalies["note_not_integer"] += 1
            else:
                try:
                    note_nombre = int(note)

                    if note_nombre < 1 or note_nombre > 5:
                        anomalies["note_out_of_range"] += 1

                except ValueError:
                    anomalies["note_not_integer"] += 1

    return anomalies

print(audit_adherents("data/raw/adherents.csv"))
print(audit_jeux("data/raw/jeux.csv"))
print(audit_emprunts("data/raw/emprunts.csv"))