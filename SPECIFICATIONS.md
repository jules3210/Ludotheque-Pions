# Cahier des charges — Outil d’audit et d’analyse de la ludothèque

**Projet :** Pions & Compagnie  
**Cliente :** Inès Garnier, coordinatrice  
**Équipe :** binôme  
**Durée :** 5 jours  
**Langage :** Python 3.12 ou version ultérieure  
**Livraison :** vendredi, avec une démonstration de 15 minutes suivie de 10 minutes de questions

---

## 1. Contexte

L’association Pions & Compagnie, située à Rouen, gère une ludothèque d’environ 150 jeux et 300 adhérents. Elle souhaite, à terme, proposer des recommandations personnalisées dans son catalogue en ligne.

Les données disponibles proviennent de trois exports CSV du logiciel de prêt et couvrent la période de septembre 2025 à novembre 2026. Elles ont été saisies par plusieurs bénévoles et peuvent contenir des erreurs, des champs vides, des formats incohérents ou des doublons.

Le projet consiste à évaluer la qualité de ces données, à les rendre réutilisables et à produire des indicateurs utiles à l’association. Il doit également fournir un premier prototype de recommandation de jeux.

---

## 2. Objectifs

L’outil devra permettre de :

1. **Réaliser un audit des données** et quantifier les anomalies repérées dans chaque fichier.
2. **Nettoyer les données** selon des règles explicites, documentées et rejouables.
3. **Préserver les liens entre les données**, notamment en rattachant les emprunts aux jeux conservés lorsqu’un doublon est fusionné.
4. **Produire les indicateurs demandés** pour aider le conseil d’administration à comprendre l’activité de la ludothèque.
5. **Générer des recommandations** à partir des emprunts partagés par les adhérents.
6. **Fournir un programme facile à relancer** sur de nouveaux exports, avec un code compréhensible par la personne qui reprendra le projet.

---

## 3. Données d’entrée

Les fichiers fournis sont placés dans `data/brut/` et ne doivent jamais être modifiés à la main.

| Fichier | Contenu attendu |
|---|---|
| `jeux.csv` | Catalogue des jeux : identifiant, nom, éditeur, année, catégories, âge minimum, nombre de joueurs, durée et date d’ajout |
| `adherents.csv` | Adhérents : identifiant, pseudo, âge, ville, formule et date d’adhésion |
| `emprunts.csv` | Emprunts : identifiants de l’emprunt, de l’adhérent et du jeu, dates d’emprunt et de retour, note éventuelle |

Les fichiers sont encodés en UTF-8 et séparés par des virgules. La lecture devra utiliser le module Python `csv` afin de gérer correctement les noms de jeux contenant une virgule.

---

## 4. Périmètre fonctionnel

### 4.1 Chargement et exploration

Le programme devra lire les trois fichiers CSV et permettre de consulter des informations générales, notamment :

- le nombre de lignes dans chaque fichier ;
- les valeurs distinctes des catégories, des villes et des formules ;
- les âges, les durées de partie et les notes minimaux et maximaux.

### 4.2 Audit des données

Le programme devra repérer et compter au moins **10 types d’anomalies**, en comparant les données au format attendu.

Les contrôles porteront notamment sur les champs manquants, les formats invalides, les valeurs incohérentes, les identifiants non uniques, les références manquantes entre fichiers et les jeux potentiellement saisis en double.

Les résultats seront présentés dans `AUDIT.md`. Pour chaque anomalie, le rapport indiquera :

- le fichier concerné ;
- le nombre de lignes touchées ;
- un exemple représentatif.

L’audit décrira les problèmes sans modifier les fichiers d’origine.

### 4.3 Nettoyage et traçabilité

Le nettoyage devra produire les fichiers suivants dans `data/propre/` :

- `jeux.json` ;
- `adherents.json` ;
- `emprunts.json`.

Chaque règle de nettoyage devra être expliquée dans `NETTOYAGE.md`. Le programme devra également enregistrer dans un journal le nombre de lignes concernées par chaque règle.

Les doublons de jeux devront être traités avec précaution : les emprunts associés au jeu fusionné devront être rattachés au jeu conservé, sans perte d’historique.

Le nettoyage devra être **rejouable** : exécuté plusieurs fois sur les mêmes fichiers d’entrée, il devra produire les mêmes résultats.

### 4.4 Indicateurs d’activité

Le programme devra produire les indicateurs suivants :

1. les **10 jeux les plus empruntés** ;
2. pour chaque catégorie :
   - le nombre d’emprunts ;
   - la note moyenne ;
   - la durée moyenne d’emprunt en jours ;
   - la proportion d’emprunts rendus en retard, selon une durée de prêt prévue de 21 jours ;
3. la répartition des formules d’adhésion, en nombre et en pourcentage ;
4. le nombre d’emprunts par mois ;
5. les trois catégories les plus empruntées par tranche d’âge.

Les tranches d’âge et les règles de calcul des retards devront être définies, justifiées et documentées. Le traitement des emprunts encore en cours devra également être précisé.

### 4.5 Recommandation de jeux

À partir du nom d’un jeu, l’outil devra proposer jusqu’à **cinq autres jeux** les plus empruntés par les adhérents ayant emprunté le jeu recherché.

La recherche devra ignorer les différences entre majuscules et minuscules. L’outil devra avertir l’utilisateur si le jeu n’existe pas et exclure le jeu recherché des recommandations.

### 4.6 Comparaison avec pandas

Au moins trois indicateurs devront être recalculés avec pandas et comparés à la version réalisée en Python pur.

Les résultats devront être cohérents. Toute différence devra être expliquée. Au moins un graphique devra être produit avec matplotlib.

---

## 5. Interface et utilisation

Le livrable sera un programme en ligne de commande, sans interface graphique.

Le fichier `main.py` proposera un menu permettant de lancer :

- l’audit ;
- le nettoyage ;
- le calcul des chiffres clés ;
- une recommandation ;
- la génération du rapport.

Le programme devra pouvoir être relancé facilement sur de nouveaux exports, sans modification manuelle des fichiers CSV fournis.

---

## 6. Contraintes techniques et pédagogiques

- Le langage utilisé est **Python 3.12 ou version ultérieure**.
- Du lundi au mercredi, seule la bibliothèque standard Python sera utilisée.
- Pandas sera introduit jeudi après-midi pour comparer les analyses.
- Les fichiers CSV d’origine ne devront jamais être modifiés à la main.
- Le code devra être organisé en modules, lisible et compréhensible par les deux membres du binôme.
- Les erreurs attendues, comme un fichier absent ou une valeur impossible à convertir, devront être gérées proprement.

---

## 7. Livrables

Le dépôt Git devra contenir au minimum l’arborescence suivante :

```text
ludotheque-data/
├── README.md
├── CAHIER_DES_CHARGES.md
├── AUDIT.md
├── NETTOYAGE.md
├── requirements.txt
├── data/
│   ├── brut/
│   └── propre/
├── echauffement.py
├── chargement.py
├── audit.py
├── nettoyage.py
├── analyses.py
├── recommandation.py
├── analyses_pandas.py
├── main.py
└── rapport.md