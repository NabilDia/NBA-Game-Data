import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

def prepare_data_and_train_model():
    """
    Cette fonction prend les données historiques des matchs (Team Stats)
    et entraîne un modèle de Random Forest pour prédire l'issue ('WL' : Victoire ou Défaite).
    """
    file_path = "export_data/nba_team_stats.csv"
    
    # 1. Vérifier si les données existent
    import os
    if not os.path.exists(file_path):
        return None, "Erreur : Téléchargez d'abord les données des 'Équipes' via l'application principale."
    
    # 2. Charger les données
    df = pd.read_csv(file_path)
    
    # S'assurer qu'on a bien la colonne cible 'WL' (Win/Loss)
    if 'WL' not in df.columns:
         return None, "Erreur : La colonne 'WL' est manquante dans les données."
         
    # 3. Supprimer les lignes vides (Certains matchs reportés n'ont pas de résultat)
    df = df.dropna(subset=['WL'])
    
    # Convertir WL ('W'=Victoire, 'L'=Défaite) en valeur cible (1 ou 0)
    df['TARGET'] = (df['WL'] == 'W').astype(int)
    
    # 4. Sélectionner les "Features" (Variables Prédictives)
    # On va entraîner le modèle sur ces 6 indicateurs mathématiques.
    features = ['FGM', 'FG_PCT', 'FG3_PCT', 'REB', 'AST', 'TOV']
    
    # S'assurer qu'il n'y a pas de valeurs manquantes dans ces colonnes
    df = df.dropna(subset=features)
    
    X = df[features]
    y = df['TARGET']
    
    # 5. Découper (Split) les données : 80% pour l'entraînement, 20% pour tester la fiabilité
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 6. Créer et Entraîner le Modèle (Random Forest)
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # 7. Évaluer le modèle sur les 20% qu'il ne connaît pas
    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    
    return model, accuracy
