from loading import read_csv
from collections import Counter
from datetime import date


jeux = read_csv ("data/raw/jeux.csv")
annee = {y["annee"]for y in jeux}
age = {a["age_min"] for a in jeux}
print(age)
print(annee)



def convert_age (age):

    if isinstance(age, int):
        return age

    if age is None:
        return 18


    age= age.strip()

    if age == "":
        return 18

    try:
        age= int(age)
        if age <0:
            return None

        return age

    except ValueError:
        return None

assert convert_age("25") == 25
print("Résultat pour une chaîne vide :", repr(convert_age("")))
assert convert_age("") == 18
assert convert_age("-3") is None
assert convert_age("abc") is None
assert convert_age("250") == 250
assert convert_age(125) == 125
assert convert_age(None) == 18
assert convert_age("   ") == 18

my_counter = Counter()

for a in jeux:
    ancienne_valeur = a["age_min"]

    a["age_min"] = convert_age(a["age_min"])

    if ancienne_valeur != a["age_min"]:
        my_counter["conversion_age"] += 1

def convert_year (year):


    if isinstance(year, int):
        return year

    if year is None:
        return date.today().year

    year= year.strip()
    if year == "":
        return date.today().year

    try:
        year= int(year)

        return year
    except ValueError:
        return None

assert convert_year("2020") == 2020
assert convert_year("") == date.today().year
assert convert_year("abc") is None
assert convert_year(" 1998 ") == 1998
assert convert_year(2020) == 2020
assert convert_year(None) == date.today().year
assert convert_year("   ") == date.today().year


for y in jeux:
    ancienne_annee = y["annee"]

    y["annee"] = convert_year(y["annee"])
    if ancienne_annee != y["annee"]:
        my_counter["conversion_annee"] += 1

def convert_category (category):

    if category is None:
        return "Unknown"

    category = category.strip()

    if category == "":
        return "Unknown"

print("Nettoyage", my_counter)
print("Tout est good")
