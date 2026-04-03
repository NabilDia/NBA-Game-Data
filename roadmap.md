
---

### 2. Cahier des charges (Orienté Visualisation Interactive)

**1. Contexte du Projet**
L'objectif est de créer un outil local permettant de centraliser les statistiques des équipes NBA et de visualiser dynamiquement leurs performances pour identifier des tendances (sabermétrie).

**2. Objectifs Fonctionnels**
* **Module d'Extraction (ETL) :**
  * S'interfacer avec `nba_api` pour lire les logs de matchs ("TeamGameLogs").
  * Nettoyer les données (formatage des dates, retrait des rangs).
  * Exporter un format structuré (CSV) en local.
* **Module de Visualisation Interactive :**
  * Créer une application locale (ex: via *Streamlit*).
  * Permettre à l'utilisateur de sélectionner une équipe et une ou plusieurs saisons.
  * Afficher les tendances au fil de la saison : évolution des victoires/défaites, évolution de l'adresse au tir (`FG_PCT`, `FG3_PCT`), et comparaison avec les moyennes de la ligue.

**3. Objectifs Techniques**
* **Langage :** Python 3.8+
* **Librairies back-end :** `nba_api` (récupération de données), `pandas`, `numpy` (traitement des données).
* **Librairies front-end / visualisation :** `matplotlib` (pour les graphiques statiques de base) et `Streamlit` ou `Dash` (pour le tableau de bord interactif).
* **Architecture :** Séparer la logique de récupération (`analyse.py`) de la logique d'interface utilisateur (un futur `app.py`).

**4. Étapes de développement (Roadmap)**
* **Phase 1 (Achevée/En cours) :** Script d'extraction et nettoyage de base (`analyse.py`).
* **Phase 2 :** Génération locale du fichier CSV de données propres.
* **Phase 3 :** Développement de fonctions de génération de graphiques spécifiques (ex: fonction `plot_win_loss_trend(...)`).
* **Phase 4 :** Création du tableau de bord interactif permettant de filtrer les données à la volée sur une interface web locale.---

