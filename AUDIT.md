Ce tableau présente les anomalies détectées par `audit.py`. Le nombre indiqué correspond au compteur de l’audit pour chaque type de problème. Une même ligne peut apparaître dans plusieurs catégories ; les nombres ne doivent donc pas être additionnés pour obtenir le nombre de lignes distinctes.

| Problème | Fichier | Nombre de lignes | Exemple |
|---|---|---:|---|
| Âge manquant | `adherents.csv` | 9 | `adherent_id=30` : âge vide |
| Âge négatif | `adherents.csv` | 1 | `adherent_id=186` : âge `-3` |
| Formule non conforme au format attendu | `adherents.csv` | 68 | `adherent_id=21` : `FAMILLE` au lieu de `Famille` |
| Identifiant de jeu en double | `jeux.csv` | 4 | `jeu_id=104` apparaît deux fois |
| Année de sortie manquante | `jeux.csv` | 5 | `jeu_id=57` : année vide |
| Catégorie(s) non conforme(s) au format attendu | `jeux.csv` | 83 | `jeu_id=134` : `AMBIANCE|mots` |
| Durée de partie manquante | `jeux.csv` | 4 | `jeu_id=62` : durée vide |
| Durée de partie non entière | `jeux.csv` | 13 | `jeu_id=20` : `15 min` |
| Date d’ajout invalide | `jeux.csv` | 34 | `jeu_id=126` : `26/05/2024` |
| Identifiant d’emprunt en double | `emprunts.csv` | 25 | `emprunt_id=999` apparaît deux fois |
| Date d’emprunt invalide | `emprunts.csv` | 41 | `emprunt_id=149` : `30/11/2025` |
| Date de retour antérieure à la date d’emprunt | `emprunts.csv` | 14 | `emprunt_id=543` : retour le `2026-03-05`, emprunt le `2026-03-15` |
| Note hors de la plage autorisée (1 à 5) | `emprunts.csv` | 16 | `emprunt_id=119` : note `10` |