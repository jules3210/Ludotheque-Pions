# Ludothèque Pions & Compagnie — Audit, nettoyage et analyse de données

Outil en ligne de commande, écrit en Python, qui permet à l'association **Pions & Compagnie** (ludothèque de Rouen) de :

1. **auditer** ses exports CSV (catalogue, adhérents, emprunts) et mesurer leurs anomalies ;
2. **nettoyer** ces données selon des règles explicites, puis les exporter en JSON ;
3. **calculer des chiffres clés** pour le conseil d'administration ;
4. obtenir une **recommandation de jeux** à partir du nom d'un jeu.

Projet réalisé en binôme dans le cadre du projet Python B2D (Need For School, décembre 2026). Il constitue la première étape avant un futur système de suggestions personnalisées pour le catalogue en ligne.

---

## Contexte

La ludothèque prête environ 150 jeux à près de 300 adhérents, pour 3 semaines à chaque fois. Les données proviennent de trois exports CSV d'un logiciel de prêt, saisis en partie à la main par des bénévoles : formats variables, champs vides, jeux saisis deux fois, etc.

| Fichier | Contenu | Volume approximatif |
|---|---|---|
| `jeux.csv` | Catalogue des jeux | ≈ 150 lignes |
| `adherents.csv` | Adhérents et formule d'adhésion | ≈ 300 lignes |
| `emprunts.csv` | Historique des emprunts (sept. 2025 → nov. 2026) | ≈ 3 500 lignes |

> Les fichiers bruts ne sont **jamais modifiés** : toute correction passe par le code, afin de pouvoir être rejouée sur un nouvel export.

---

## Prérequis

- **Python 3.12 ou plus récent**
- Aucune dépendance externe pour le moment (bibliothèque standard uniquement : `csv`, `json`, `datetime`, `collections`). `requirements.txt` est vide ; il accueillera `pandas` et `matplotlib` pour la comparaison prévue.

## Installation

```bash
git clone https://github.com/jules3210/Ludotheque-Pions.git
cd Ludotheque-Pions
git checkout develop

# Optionnel : environnement virtuel
python -m venv .venv
# Windows : .venv\Scripts\activate
# macOS / Linux : source .venv/bin/activate
```

## Lancement

Depuis la racine du dépôt (les chemins `data/raw` et `data/clean` sont relatifs) :

```bash
python main.py
```

Le menu interactif propose :

| Choix | Action | État |
|---|---|---|
| `1` | Audit des données (adhérents, jeux, emprunts) | ✅ |
| `2` | Nettoyage des données et génération des JSON | ✅ |
| `3` | Affichage des chiffres clés | ✅ |
| `4` | Recommandation de jeux | ✅ |
| `5` | Génération du rapport | 🚧 non implémenté (message seulement) |
| `0` | Quitter | ✅ |

> **Ordre conseillé :** lancer le nettoyage (`2`) avant les chiffres clés (`3`) et la recommandation (`4`), car ils lisent les fichiers de `data/clean/`.

Chaque module peut aussi être lancé seul :

```bash
python audit.py
python cleaning.py
python analyzes.py
python recommendation.py   # démo : « Le donjon des ombres », même nom en majuscules, nom inconnu
```

---

## Structure du projet

```text
Ludotheque-Pions/
├── main.py              # Menu en ligne de commande
├── loading.py           # read_csv() : lecture des CSV avec le module csv
├── audit.py             # Audit : compte les anomalies sans rien corriger
├── cleaning.py          # Nettoyage : règles de conversion, journal des corrections (Counter)
├── analyzes.py          # Chiffres clés (Python pur)
├── recommendation.py    # Recommandation de jeux
├── warm-up.py           # Exercice d'échauffement (liste de jeux écrite en dur)
├── data/
│   ├── raw/             # CSV fournis, jamais modifiés
│   └── clean/           # JSON générés par le nettoyage
├── SPECIFICATIONS.md    # Cahier des charges
├── AUDIT.md             # Résultats de l'audit
├── CLEANING.md          # Règles de nettoyage documentées
├── rapport.md           # Rapport de chiffres clés
└── requirements.txt
```

---

## Fonctionnalités

### 1. Audit (`audit.py`)

Compare chaque fichier au format attendu et compte chaque type de problème, sans rien corriger. Les résultats sont synthétisés dans [`AUDIT.md`](AUDIT.md) (13 types d'anomalies relevés), par exemple :

- âges manquants ou négatifs, formules d'adhésion mal écrites (`FAMILLE`) ;
- identifiants de jeu ou d'emprunt en double ;
- catégories mal formatées (`AMBIANCE|mots`), durées non entières (`15 min`), dates invalides (`26/05/2024`) ;
- dates de retour antérieures aux dates d'emprunt, notes hors de la plage 1–5.

### 2. Nettoyage (`cleaning.py`)

Produit `data/clean/jeux.json`, `adherents.json` et `emprunts.json`. Chaque règle incrémente un compteur (`Counter`) affiché à l'écran, ce qui donne le journal des corrections. L'ordre est imposé : jeux, puis adhérents, puis emprunts (qui vérifient leurs références contre les deux premiers).

Toutes les règles (J1–J8, A1–A6, E1–E8) sont détaillées dans [`CLEANING.md`](CLEANING.md).

### 3. Chiffres clés (`analyzes.py`)

- Nombre d'emprunts par jeu (top des jeux les plus empruntés) ;
- par catégorie : nombre d'emprunts, note moyenne, durée moyenne d'emprunt, part d'emprunts rendus en retard ;
- répartition des formules d'adhésion (nombre et pourcentage) ;
- nombre d'emprunts par mois ;
- 3 catégories les plus empruntées par tranche d'âge.

**Définitions retenues :**

| Notion | Définition |
|---|---|
| Retard | Durée d'emprunt strictement supérieure à **21 jours** |
| Emprunt non rendu | Exclu des calculs de durée moyenne et de retards (pas de date de retour) |
| Tranches d'âge | Enfants (< 18 ans), Jeunes adultes (18–25), Adultes (26–59), Seniors (60 et plus) |
| Jeu à plusieurs catégories | L'emprunt est compté dans chacune de ses catégories |

Un exemple de résultat est consigné dans [`rapport.md`](rapport.md).

### 4. Recommandation (`recommendation.py`)

À partir du nom d'un jeu (recherche **insensible à la casse**), l'outil :

1. retrouve les adhérents qui ont emprunté ce jeu ;
2. compte les autres jeux qu'ils ont empruntés ;
3. renvoie les **5 plus fréquents**, hors jeu recherché ;
4. prévient si le jeu n'existe pas.

Exemple :

```text
Les adhérents qui ont emprunté « Le donjon des ombres » ont aussi beaucoup emprunté :
1. Expédition sirius (22 emprunts)
2. Le dossier 47 (16 emprunts)
3. Le manoir blackwood (13 emprunts)
4. La cité engloutie (12 emprunts)
5. Défausse (12 emprunts)
```

> Les noms sont saisis tels qu'ils figurent dans `data/clean/jeux.json`, où ils ont été normalisés par `capitalize()` (« Le donjon des ombres », et non « Le Donjon Des Ombres »).

---

## Limites connues

Elles sont détaillées dans [`CLEANING.md`](CLEANING.md#4-limites-et-points-dattention). Les principales :

- **Jeux en double non fusionnés** : le dictionnaire `duplicate_games` du nettoyage est vide, donc un même jeu peut exister sous plusieurs identifiants et ses emprunts ne sont pas regroupés.
- **Valeurs de repli trompeuses** : âge `1`, `age_min` à `18`, année en cours ou date du jour remplacent des données manquantes. Les adhérents avec `age = 1` doivent être exclus des analyses par âge.
- **Résultat dépendant du jour** : les règles qui utilisent la date du jour ne sont pas strictement rejouables à l'identique d'un jour à l'autre.
- **Emprunts avec jeu inconnu** : 31 emprunts ont un `jeu_id` absent du catalogue et sont ignorés par certaines analyses.
- **Noms de jeux** : `capitalize()` supprime les majuscules internes.
- **Pas encore de rapport automatique** : le choix 5 du menu n'est pas branché, et `rapport.md` n'est pas régénéré par `main.py`.
- **Comparaison pandas / graphiques** : prévus par le cahier des charges, absents du dépôt à ce stade.

## Pistes d'évolution

- Fusionner les jeux en double et rattacher leurs emprunts au jeu conservé ;
- brancher la génération de `rapport.md` sur le menu ;
- recalculer au moins trois indicateurs avec **pandas** et produire un graphique **matplotlib** ;
- éviter que le jeu le plus emprunté domine toutes les recommandations (par exemple en pondérant par la popularité) ;
- ajouter des tests (`pytest`) et des options en ligne de commande (`argparse`).

## Documentation du projet

| Document | Contenu |
|---|---|
| [`SPECIFICATIONS.md`](SPECIFICATIONS.md) | Cahier des charges |
| [`AUDIT.md`](AUDIT.md) | Anomalies repérées et nombre de lignes concernées |
| [`CLEANING.md`](CLEANING.md) | Règles de nettoyage et limites |
| [`rapport.md`](rapport.md) | Chiffres clés pour le conseil d'administration |

## Équipe

Projet réalisé en binôme par **Jules Saint-Sans** et **Mathis** (voir l'historique Git), pour la cliente Inès Garnier, coordinatrice de Pions & Compagnie.
