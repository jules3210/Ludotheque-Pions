jeux = [
{"nom": "Rires et gages", "editeur": "Éditions Sablier", "annee": 2019, "categorie": "Ambiance", "age_mini": 11,"nb_joueurs": "4-10", "duree": 90, "date_ajout": "2026-05-20"},
{"nom": "Le Joker", "editeur": "Petit Pion", "annee": 2020, "categorie": "Cartes", "age_mini": 11,"nb_joueurs": "2-4", "duree": 25, "date_ajout": "2020-11-03"},
{"nom": "Contrepèterie", "editeur": "Tours & Détours", "annee": 2011, "categorie": "Mots|Ambiance", "age_mini": 12,"nb_joueurs": "3-8", "duree": 15, "date_ajout": "29/07/2026"},
{"nom": "Qui ment", "editeur": None, "annee": 2017, "categorie": "Ambiance", "age_mini": 11,"nb_joueurs": "4-12", "duree": 25, "date_ajout": "2020-10-07"},
{"nom": "Les Bâtisseurs de ponts", "editeur": "Tours & Détours", "annee": 2019, "categorie": "Famille | Cartes", "age_mini": 7,"nb_joueurs": "2-6", "duree": 65, "date_ajout": "2019-09-14"},
]

for jeu in jeux:
    print (f"Le jeu {jeu["nom"]} est sorti en {jeu["annee"]}.")

    if jeu["duree"] > 60:
        print(f"Ces jeux durent plus d'1 heure -{jeu["nom"]}")

# EXERCICE 2 : Calculer la durée moyenne

total_duree = 0

for jeu in jeux:
    total_duree += jeu["duree"]

moyenne = total_duree / len(jeux)
print(f"Durée moyenne : {moyenne}minutes")

#EXERCICE 3 : Trouver le jeu le plus récent

jeu_recent = jeux[0]
for jeu in jeux:
    if jeu["annee"] > jeu_recent["annee"]:
        jeu_recent = jeu

print(f"Le jeu le plus récent est {jeu_recent['nom']} ({jeu_recent['annee']}).")

#BONUS avec max()

jeu_recent = max(jeux, key=lambda jeu: jeu["annee"])

print(f"Le jeu le plus récent via l'utilisation du max() est {jeu_recent['nom']} ({jeu_recent['annee']}).")