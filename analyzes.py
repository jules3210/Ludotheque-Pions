
import json
from collections import Counter
from datetime import datetime

# ==========================================
# 1. CHARGEMENT DES DONNEES NETTOYEES
# ==========================================

with open("data/clean/jeux.json", encoding="utf-8") as f:
    jeux = json.load(f)

with open("data/clean/adherents.json", encoding="utf-8") as f:
    adherents = json.load(f)

with open("data/clean/emprunts.json", encoding="utf-8") as f:
    emprunts = json.load(f)

print("\n========== EXEMPLES DE DONNEES ==========")

print("Premier jeu :", jeux[0])
print("Premier emprunt :", emprunts[0])
print("Deuxième emprunt :", emprunts[1])


# ==========================================
# 2. VERIFICATION DES IDENTIFIANTS
# ==========================================

jeu_ids = {
    str(jeu["jeu_id"]).strip()
    for jeu in jeux
    if jeu.get("jeu_id") is not None
}

emprunt_jeu_ids = {
    str(emprunt["jeu_id"]).strip()
    for emprunt in emprunts
    if emprunt.get("jeu_id") is not None
}

ids_manquants = emprunt_jeu_ids - jeu_ids

print("========== VERIFICATION DES DONNEES ==========")

print("Nombre de jeux :", len(jeux))
print("Nombre d'adhérents :", len(adherents))
print("Nombre d'emprunts :", len(emprunts))

print("\nIdentifiants de jeux absents :", sorted(ids_manquants))


# ==========================================
# 3. VERIFICATION DES REFERENCES ADHERENTS
# ==========================================

adherent_ids = {
    str(adherent["adherent_id"]).strip()
    for adherent in adherents
    if adherent.get("adherent_id") is not None
}

emprunt_adherent_ids = {
    str(emprunt["adherent_id"]).strip()
    for emprunt in emprunts
    if emprunt.get("adherent_id") is not None
}

adherents_manquants = emprunt_adherent_ids - adherent_ids

print("\nIdentifiants d'adhérents absents :", sorted(adherents_manquants))

print("\n========== BILAN DES DONNEES ==========")
print("Jeux :", len(jeux))
print("Adhérents :", len(adherents))
print("Emprunts :", len(emprunts))

# ==========================================
# 4. ANALYSE 1 : NOMBRE D'EMPRUNTS PAR JEU
# ==========================================

compteur_jeux = Counter(
    emprunt["jeu_id"] for emprunt in emprunts
)

print("\n========== EMPRUNTS PAR JEU ==========")
print(compteur_jeux)

# ==========================================
# 5. TOP 10 DES JEUX LES PLUS EMPRUNTES
# ==========================================

jeux_par_id = {
    int(jeu["jeu_id"]): jeu
    for jeu in jeux
}

top_10 = compteur_jeux.most_common(10)

for jeu_id, nombre_emprunts in top_10:
    jeu = jeux_par_id[jeu_id]
    print(jeu["nom"], "-", nombre_emprunts, "emprunts")




from collections import Counter
from datetime import datetime

# Dictionnaire pour retrouver rapidement un jeu grâce à son ID
jeux_par_id = {
    int(jeu["jeu_id"]): jeu
    for jeu in jeux
}

# Initialisation des compteurs
counter_cate = Counter()
somme_notes = Counter()
nombre_notes = Counter()
somme_durees = Counter()
nombre_durees = Counter()
nombre_retards = Counter()
nombre_emprunts_termines = Counter()

# Parcours des emprunts
for emprunt in emprunts:

    jeu_id = emprunt["jeu_id"]
    jeu = jeux_par_id.get(jeu_id)

    # On ignore les emprunts sans jeu correspondant
    if jeu is None:
        continue

    # Récupération des catégories
    categories = jeu["categories"].split("|")

    # Récupération de la note
    note = emprunt["note"]

    # Récupération des dates
    date_emprunt = emprunt["date_emprunt"]
    date_retour = emprunt["date_retour"]

    # Parcours de chaque catégorie
    for categorie in categories:

        # 1. Nombre d'emprunts
        counter_cate[categorie] += 1

        # 2. Moyenne des notes
        if note != "":
            somme_notes[categorie] += int(note)
            nombre_notes[categorie] += 1

        # 3 et 4. Durée moyenne et retards
        # On ne prend que les emprunts rendus
        if date_retour != "":

            debut = datetime.strptime(date_emprunt, "%Y-%m-%d")
            fin = datetime.strptime(date_retour, "%Y-%m-%d")

            duree = (fin - debut).days

            somme_durees[categorie] += duree
            nombre_durees[categorie] += 1

            # Un emprunt est en retard au-delà de 21 jours
            if duree > 21:
                nombre_retards[categorie] += 1

            nombre_emprunts_termines[categorie] += 1


# Affichage des résultats
print("\n========== ANALYSE 2 : STATISTIQUES PAR CATEGORIE ==========")

for categorie in counter_cate:

    # Moyenne des notes
    if nombre_notes[categorie] > 0:
        moyenne_note = somme_notes[categorie] / nombre_notes[categorie]
    else:
        moyenne_note = None

    # Durée moyenne
    if nombre_durees[categorie] > 0:
        moyenne_duree = somme_durees[categorie] / nombre_durees[categorie]
    else:
        moyenne_duree = None

    # Pourcentage de retards
    if nombre_emprunts_termines[categorie] > 0:
        pourcentage_retard = (
            nombre_retards[categorie]
            / nombre_emprunts_termines[categorie]
        ) * 100
    else:
        pourcentage_retard = None

    print("\nCatégorie :", categorie)
    print("Nombre d'emprunts :", counter_cate[categorie])
    print("Moyenne des notes :", moyenne_note)
    print("Durée moyenne :", moyenne_duree, "jours")
    print("Pourcentage de retards :", pourcentage_retard, "%")

# ========== ANALYSE 3 : REPARTITION PAR FORMULE ==========

formules = [adherent["formule"] for adherent in adherents]

counter_adherent_formule = Counter(formules)

total_adherents = len(adherents)

print("\n========== ANALYSE 3 : ADHERENTS PAR FORMULE ==========")

for formule, nombre in counter_adherent_formule.items():
    pourcentage = (nombre / total_adherents) * 100

    print("\nFormule :", formule)
    print("Nombre d'adhérents :", nombre)
    print("Pourcentage :", round(pourcentage, 2), "%")

# ========== ANALYSE 4 : EMPRUNTS PAR MOIS ==========

counter_emprunts_mois = Counter()

for emprunt in emprunts:
    date_emprunt = emprunt["date_emprunt"]

    # Récupération de l'année et du mois
    annee_mois = date_emprunt[:7]

    # Comptage des emprunts
    counter_emprunts_mois[annee_mois] += 1


print("\n========== ANALYSE 4 : EMPRUNTS PAR MOIS ==========")

for mois, nombre in sorted(counter_emprunts_mois.items()):
    print(mois, ":", nombre, "emprunts")


# ========== ANALYSE 5 : TOP 3 DES CATEGORIES PAR TRANCHE D'AGE ==========

# Création de dictionnaires pour retrouver rapidement les adhérents et les jeux
adherents_par_id = {
    int(adherent["adherent_id"]): adherent
    for adherent in adherents
}

jeux_par_id = {
    int(jeu["jeu_id"]): jeu
    for jeu in jeux
}

# Un compteur par tranche d'âge
compteurs_categories = {
    "Enfants": Counter(),
    "Jeunes adultes": Counter(),
    "Adultes": Counter(),
    "Seniors": Counter()
}

emprunts_non_classes = 0

# Parcours de tous les emprunts
for emprunt in emprunts:

    adherent_id = emprunt["adherent_id"]
    jeu_id = emprunt["jeu_id"]

    # Retrouver l'adhérent et le jeu
    adherent = adherents_par_id.get(adherent_id)
    jeu = jeux_par_id.get(jeu_id)

    # Ignorer les emprunts sans adhérent ou sans jeu associé
    if adherent is None or jeu is None:
        emprunts_non_classes += 1
        continue

    # Récupérer l'âge de l'adhérent
    age = adherent["age"]

    if age is None:
        emprunts_non_classes += 1
        continue

    age = int(age)

    # Déterminer la tranche d'âge
    if age < 18:
        tranche = "Enfants"
    elif age <= 25:
        tranche = "Jeunes adultes"
    elif age <= 59:
        tranche = "Adultes"
    else:
        tranche = "Seniors"

    # Récupérer les catégories du jeu
    categories = jeu["categories"].split("|")

    # Compter chaque catégorie dans la tranche correspondante
    for categorie in categories:
        categorie = categorie.strip()
        compteurs_categories[tranche][categorie] += 1


# Affichage du Top 3 pour chaque tranche d'âge
print("\n========== ANALYSE 5 : TOP 3 DES CATEGORIES PAR AGE ==========")

for tranche, compteur in compteurs_categories.items():

    print("\nTranche d'âge :", tranche)

    top_3 = compteur.most_common(3)

    for categorie, nombre in top_3:
        print(categorie, ":", nombre, "emprunts")

print("\nEmprunts non classés :", emprunts_non_classes)