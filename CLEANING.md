 # Nettoyage des données — Ludothèque Pions & Compagnie

## Vue d'ensemble

Le nettoyage lit les fichiers bruts de `data/raw/` (CSV) et écrit les fichiers propres dans `data/clean/` (JSON).

| Étape | Entrée | Sortie |
|---|---|---|
| 1. Jeux | `data/raw/jeux.csv` | `data/clean/jeux.json` |
| 2. Adhérents | `data/raw/adherents.csv` | `data/clean/adherents.json` |
| 3. Emprunts | `data/raw/emprunts.csv` | `data/clean/emprunts.json` |

L'ordre est imposé : les emprunts sont nettoyés en dernier, car ils vérifient leurs références (`adherent_id`, `jeu_id`) contre les adhérents et les jeux déjà nettoyés.

Chaque étape renvoie un compteur (`Counter`) qui indique combien de fois chaque règle s'est appliquée. Le nom du compteur de chaque règle est donné dans les tableaux ci-dessous.

Deux types de valeurs de repli sont utilisés quand une donnée est absente ou invalide :

- **`None` ou chaîne vide** : la donnée est considérée comme inconnue ;
- **une valeur par défaut** (`"Unknown"`, `18`, `1`, la date du jour…) : la donnée est remplacée.

---

## 1. Jeux (`cleaning_jeux`)

Chaque champ est traité par une fonction de conversion. Le compteur `conversion_<champ>` augmente chaque fois que la valeur change, y compris pour une simple conversion de type (par exemple `"12"` devenant `12`). Il compte donc toutes les modifications, pas uniquement les erreurs corrigées.

| Règle | Champ | Cas | Traitement |
|---|---|---|---|
| J1 | `age_min` | Entier | Conservé tel quel |
| | | Vide ou `None` | Remplacé par `18` |
| | | Texte numérique ≥ 0 | Converti en entier |
| | | Négatif ou non numérique | `None` |
| J2 | `annee` | Entier | Conservé tel quel |
| | | Vide ou `None` | Remplacé par l'année en cours |
| | | Texte numérique | Converti en entier |
| | | Non numérique | `None` |
| J3 | `categories` | Vide ou `None` | `"Unknown"` |
| | | Sinon | Découpé sur `\|`, chaque élément est mis en minuscules et sans espaces autour, puis remplacé par `"Unknown"` s'il n'est pas dans la liste autorisée. La chaîne est ensuite recomposée avec `\|`. |
| J4 | `duree_partie` | Vide ou `None` | `None` |
| | | Uniquement des chiffres | Converti en entier |
| | | Autre | `None` |
| J5 | `date_ajout` | Vide ou `None` | Date du jour (format ISO) |
| | | `AAAA-MM-JJ` ou `JJ/MM/AAAA` | Converti au format ISO `AAAA-MM-JJ` |
| | | Autre format | `None` |
| J6 | `nb_joueurs` | Vide ou `None` | `"1"` |
| | | `min-max` avec deux nombres | `"min-max"`, ou simplement `"min"` si les deux valeurs sont égales |
| | | Tout autre format (un seul nombre, texte, plus de deux parties) | `"1"` |
| J7 | `nom` | Vide ou `None` | `"Unknown"` |
| | | Sinon | Espaces retirés, puis `capitalize()` : première lettre en majuscule, **le reste en minuscules** |
| J8 | `editeur` | Vide ou `None` | `"Unknown"` |
| | | Sinon | Même traitement que `nom` |

**Catégories autorisées (J3)** : adresse, ambiance, aventure, cartes, coopératif, déduction, enfants, famille, gestion, mots, réflexion, stratégie.

Exemples :

- `" Aventure | Foo "` donne `aventure|Unknown`.
- `"LE DONJON DES OMBRES"` donne `Le donjon des ombres`.

**Champs non traités** : `jeu_id` reste tel que lu dans le CSV (une chaîne). Aucun dédoublonnage n'est fait sur les jeux.

---

## 2. Adhérents (`cleaning_adherents`)

| Règle | Champ | Cas | Traitement | Compteur |
|---|---|---|---|---|
| A1 | `adherent_id` | Entier pas encore rencontré | Conservé | |
| | | Vide, non numérique ou déjà utilisé | Nouvel identifiant : plus grand identifiant du fichier + 1, puis incrémenté pour chaque nouveau cas | `created new ID` |
| A2 | `pseudo` | Espaces autour | Retirés | `pseudo spaces removed` |
| | | Vide | Remplacé par `"anon"` | `created new pseudo` |
| | | Déjà utilisé par un adhérent précédent | Suffixe `_1`, `_2`… jusqu'à obtenir un pseudo libre | `added number after pseudo` |
| A3 | `age` | Entier entre 1 et 110 | Conservé | |
| | | Vide, non numérique ou hors de la plage 1–110 | Remplacé par `1` | `age missing, invalid or out of range` |
| A4 | `ville` | Espaces et majuscules | Retirés / mis en minuscules (les accents sont conservés) | `ville format normalized` |
| | | Vide | Chaîne vide | `no ville` |
| A5 | `formule` | Correspond à `Individuel`, `Famille` ou `Étudiant` (casse et espaces ignorés) | Remplacé par la forme officielle | `formule format normalized` (seulement si la valeur d'origine était différente) |
| | | Toute autre valeur | Remplacé par `"Individuel"` | `formule not valid` |
| A6 | `date_adhesion` | Format `AAAA-MM-JJ` valide | Conservé (reformaté si besoin) | `date_adhesion format normalized` (seulement si la valeur a changé) |
| | | Vide ou invalide | Date du jour | `date_adhesion invalid or missing` |

Le format `JJ/MM/AAAA` n'est pas accepté pour `date_adhesion`, contrairement aux dates des jeux et des emprunts.

---

## 3. Emprunts (`cleaning_emprunts`)

Chaque ligne passe par les règles ci-dessous dans cet ordre.

| Règle | Champ | Cas | Traitement | Compteur |
|---|---|---|---|---|
| E1 | Ligne entière | Ligne strictement identique (toutes les valeurs, espaces retirés) à une ligne déjà rencontrée | Ligne supprimée | `duplicate row removed` |
| E2 | `adherent_id` | Entier présent dans les adhérents nettoyés | Conservé | |
| | | Absent, non numérique ou inconnu | **Ligne supprimée** | `row removed: unknown adherent` |
| E3 | `emprunt_id` | Mêmes règles que A1 (identifiant manquant, invalide ou en double remplacé par un nouvel identifiant) | Nouvel identifiant : plus grand identifiant du fichier + 1 | `created new ID` |
| E4 | `jeu_id` | Non numérique | `None` (ligne conservée) | `jeu_id invalid` |
| | | Présent dans le dictionnaire `duplicate_games` | Remplacé par l'identifiant du jeu conservé | `jeu_id moved to kept game` |
| | | Absent des jeux nettoyés | `None` (ligne conservée) | `jeu_id unknown game` |
| E5 | `date_emprunt` | `AAAA-MM-JJ` ou `JJ/MM/AAAA` | Converti au format ISO | `date_emprunt format normalized` (seulement si la valeur a changé) |
| | | Vide ou invalide | Date du jour | `date_emprunt invalid or missing` |
| E6 | `date_retour` | Vide | Chaîne vide : le jeu n'est pas encore rendu (aucun compteur) | |
| | | `AAAA-MM-JJ` ou `JJ/MM/AAAA` | Converti au format ISO | `date_retour format normalized` (seulement si la valeur a changé) |
| | | Invalide | Chaîne vide | `date_retour invalid` |
| E7 | Cohérence des dates | `date_emprunt` valide à l'origine, `date_retour` renseignée et antérieure à `date_emprunt` | Les deux dates sont échangées | `dates swapped` |
| E8 | `note` | Vide | Chaîne vide | |
| | | Entier entre 1 et 5 | Conservé | |
| | | Autre valeur | Chaîne vide | `note out of range` |

Le dictionnaire `duplicate_games` (E4) est prévu pour associer un identifiant de jeu en double à l'identifiant conservé (exemple : `{173: 12}`). Il est actuellement vide : la règle `jeu_id moved to kept game` ne se déclenche donc jamais.

---

## 4. Limites et points d'attention

Ces points décrivent ce que le script fait réellement. Ils sont à connaître avant d'exploiter les données nettoyées.

1. **Valeurs de repli qui ressemblent à des vraies données.** `age = 1` (A3), `age_min = 18` (J1), `nb_joueurs = "1"` (J6), l'année en cours (J2) et les dates du jour (J5, A6, E5) sont des valeurs de remplacement, pas des valeurs réelles. Dans les données, 13 adhérents ont `age = 1` (71 emprunts) : il faut les exclure des analyses par âge.
2. **Résultat dépendant du jour d'exécution.** Les règles qui utilisent la date du jour (J2, J5, A6, E5) donnent un résultat différent selon le jour où le script est lancé.
3. **Aucun contrôle des retours dans le futur.** Les règles E6 et E7 ne comparent pas `date_retour` à la date du jour, et aucune règle ne limite la durée d'un emprunt. Le fichier `emprunts.json` contient ainsi 9 retours datés de 2027, avec des durées de 368 à 646 jours.
4. **Jeux inconnus dans les emprunts.** La règle E4 met `jeu_id` à `None` quand le jeu n'existe pas. Le fichier `emprunts.json` fourni contient pourtant 31 emprunts dont le `jeu_id` est un entier absent de `jeux.json` (17 identifiants différents). Il n'a donc probablement pas été produit par la version actuelle du script et doit être régénéré. Si la règle s'applique, la ligne est conservée avec un `jeu_id` à `null`, contrairement à E2 où la ligne est supprimée.
5. **Doublons dans les jeux.** Aucune règle ne supprime les lignes en double de `jeux.json` (même `jeu_id` présent deux fois), et `duplicate_games` est vide : un même jeu peut donc exister sous plusieurs identifiants (par exemple « Abécédaire », « La ferme de papi », « Le pont des lumières »).
6. **Types d'identifiants différents.** `jeu_id` reste une chaîne dans `jeux.json` (aucune règle ne le convertit) alors que c'est un entier dans `emprunts.json` (E4). Toute comparaison entre les deux fichiers demande une conversion.
7. **Cas particuliers de J6 et A5.**
   - Un nombre de joueurs donné sans intervalle (`"4"`) devient `"1"` : l'information est perdue.
   - La formule `"Etudiant"` sans accent n'est pas reconnue et devient `"Individuel"`.
8. **`capitalize()` (J7, J8).** Les noms de jeux et d'éditeurs perdent leurs majuscules internes (`"Le Donjon Des Ombres"` devient `Le donjon des ombres`).