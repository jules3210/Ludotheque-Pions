import csv

def read_csv(path):
    lines = []
    with open(path) as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            lines.append(row)
    return lines

adherents = read_csv("data/raw/adherents.csv")
jeux = read_csv("data/raw/jeux.csv")
emprunts = read_csv("data/raw/emprunts.csv")

