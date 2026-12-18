import json
from collections import Counter

DATA_DIR = "data/clean"


def load(filename, data_dir=DATA_DIR):
    with open(f"{data_dir}/{filename}.json", encoding="utf-8") as file:
        return json.load(file)


def recommendation(name, data_dir=DATA_DIR, top=5):
    games = load("jeux", data_dir)
    loans = load("emprunts", data_dir)

    game_ids = [int(g["jeu_id"]) for g in games if g["nom"].lower() == name.lower()]

    if not game_ids:
        print(f"No game matches the name '{name}'.")
        return False

    members = [loan["adherent_id"] for loan in loans if loan["jeu_id"] in game_ids]

    counter = Counter(
        loan["jeu_id"]
        for loan in loans
        if loan["adherent_id"] in members and loan["jeu_id"] not in game_ids
    )

    names = {int(g["jeu_id"]): g["nom"] for g in games}
    return [(names[game_id], count) for game_id, count in counter.most_common(top)]


if __name__ == "__main__":
    for game_name in ["Le donjon des ombres", "LE DONJON DES OMBRES", "Unknown game"]:
        print(f"\n--- {game_name}")
        result = recommendation(game_name)
        if result:
            for rank, (game, count) in enumerate(result, 1):
                print(f"{rank}. {game} ({count} loans)")