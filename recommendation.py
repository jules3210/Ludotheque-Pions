import json

def recommendation(name):

    with open("data/clean/adherents.json", encoding="utf-8") as fichier:
        adherents = json.load(fichier)
    with open("data/clean/jeux.json", encoding="utf-8") as fichier:
        jeux = json.load(fichier)
    with open("data/clean/emprunts.json", encoding="utf-8") as fichier:
        emprunts = json.load(fichier)

    not_find = False
    i = 0
    for j in jeux:
        i += 1
        print(i)
        print(f"{j["nom"]} / {name}")
        if name == j["nom"]:
            id = j["jeu_id"]
            not_find = False
        else:
            not_find = True
    if not_find:
        print("aucun nom de jeu ne correspond")
        return False

    emprunts_jeu = []
    for e in emprunts:

        if id == e["jeu_id"]:

            emprunts_jeu.append(e)

    print(emprunts_jeu)



recommendation("Le donjon des ombres")