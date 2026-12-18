from analyzes import run_analyses
from audit import audit_adherents
from audit import audit_jeux
from audit import audit_emprunts
from cleaning import run_cleaning
from recommendation import recommendation



choix = "19"
while choix != "0":
    print("Choix 1 : Audit des données")
    print("Choix 2 : Nettoyage des données")
    print("Choix 3 : Afficher les chiffres clés")
    print("Choix 4 : Recommandation de jeux")
    print("Choix 5 : Générer le rapport")
    print("Choix 0 : Quitter le menu !")

    choix = input("Votre choix : ")

    if choix == "1":
        print("\n========== AUDIT DES DONNÉES ==========")

        print("\n--- Audit des adhérents ---")
        resultat_adherents = audit_adherents("data/raw/adherents.csv")
        print(resultat_adherents)

        print("\n--- Audit des jeux ---")
        resultat_jeux = audit_jeux("data/raw/jeux.csv")
        print(resultat_jeux)

        print("\n--- Audit des emprunts ---")
        resultat_emprunts = audit_emprunts("data/raw/emprunts.csv")
        print(resultat_emprunts)


    elif choix == "2":

        print("\n========== NETTOYAGE DES DONNÉES ==========")

        run_cleaning()

    elif choix == "3":

        print("\n========== Affichages des chiffres clés ==========")

        run_analyses()


    elif choix == "4":

        print("\n========== RECOMMANDATION DE JEUX ==========")

        game_name = input("Nom du jeu : ").strip()

        result = recommendation(game_name)

        if result:

            print(
                f"\nLes adhérents qui ont emprunté « {game_name} » ont aussi beaucoup emprunté :"
            )

            for rank, (name, count) in enumerate(result, 1):

                print(f"{rank}. {name} ({count} emprunts)")
    elif choix == "5":
        print("Vous avez choisi la Génération d'un rapport")
    elif choix == "0":
        print("Vous avez choisi de Quitter le menu")

    else: print("Votre choix n'est pas valide")




