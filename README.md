# NBA-Game-Data 🏀

Ce projet est une application complète (Data Engineering, Analyse, Machine Learning et Visualisation) permettant d'extraire, stocker et analyser les statistiques de la NBA via la bibliothèque `nba_api`. L'outil fournit un tableau de bord interactif pour visualiser les performances des équipes et des joueurs.

## 🚀 Fonctionnalités Implémentées
* **Data Pipeline (ETL & SQLite)** : Extraction dynamique des données via l'API, nettoyage et stockage persistant sans doublon dans une base de données locale (`nba_database.db`).
* **Statistiques Avancées** : Intégration de l'Offensive/Defensive/Net Rating, Pace, et True Shooting Percentage.
* **Visualisation Interactive (Streamlit)** : 
  * Classement dynamique des équipes.
  * Comparaisons Face-à-Face pour les équipes (Head-to-Head Bar Charts).
  * Comparaisons en Radar Chart (Toile d'araignée) normalisées sur les records de la ligue pour les joueurs.
  * Cartographie des Tirs (Shot Chart) affichant les réussites et échecs directement sur un terrain officiel dessiné avec Matplotlib.
* **Machine Learning (Scikit-Learn)** : Un modèle Random Forest capable d'entraîner en temps réel sur la saison en cours pour déterminer "l'importance des facteurs" (Feature Importance) menant à la victoire.

## 🛠️ Prérequis et Installation

Assurez-vous d'avoir Python 3.8 ou supérieur installé.

1. Clonez ce dépôt (ou placez-vous dans le dossier) :
   ```bash
   cd NBA-Game-Data
   ```

2. Créez un environnement virtuel et installez les dépendances requises :
   ```bash
   pip install pandas numpy nba_api matplotlib streamlit plotly altair scikit-learn
   ```

## 💻 Utilisation

L'application fonctionne désormais comme un Dashboard Web local. Pour la lancer, exécutez la commande suivante dans votre terminal :

```bash
streamlit run main.py
```

Une fenêtre s'ouvrira dans votre navigateur web. Vous pourrez y naviguer entre :
1. **Équipes** : Pour les classements, historiques et comparaisons avancées.
2. **Joueurs** : Pour les statistiques individuelles, cartes de tir (Shot Charts) et Radar Charts.
3. **Modèle 🤖** : Pour lancer l'intelligence artificielle et analyser les facteurs de victoire.

## 📈 Roadmap Future (V2)
- [ ] Déploiement en ligne gratuit (via Streamlit Community Cloud).
- [ ] Prédiction des futurs matchs de la nuit avec le modèle de Machine Learning.
- [ ] Ajout d'une gestion de requêtes asynchrone pour accélérer le téléchargement depuis l'API.
