import sqlite3
import pandas as pd
import os

DB_PATH = "export_data/nba_database.db"

def init_db():
    """Initialise la base de données SQLite."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    return conn

def update_table_with_new_data(df, table_name, pk_cols):
    """
    Insère un DataFrame dans une table SQLite. 
    Si la table existe, on s'assure de ne pas insérer de doublons grâce aux clés primaires.
    """
    conn = init_db()
    
    # 1. Vérifier si la table existe
    cursor = conn.cursor()
    cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'")
    table_exists = cursor.fetchone()
    
    if not table_exists:
        # Si la table n'existe pas, on insère la totalité de notre DataFrame
        df.to_sql(table_name, conn, index=False, if_exists='replace')
        print(f"Table {table_name} créée et alimentée ({len(df)} lignes).")
    else:
        # Si la table existe déjà, on charge les données existantes
        df_existing = pd.read_sql(f"SELECT * FROM {table_name}", conn)
        
        # On concatène les nouvelles et anciennes données
        df_combined = pd.concat([df_existing, df], ignore_index=True)
        
        # On retire les doublons en se basant sur les colonnes clés (ex: Game_ID + Team_ID)
        df_new = df_combined.drop_duplicates(subset=pk_cols, keep='last')
        
        rows_added = len(df_new) - len(df_existing)
        
        # On remplace l'ancienne table par la nouvelle (plus propre et incluant les nouveaux matchs)
        df_new.to_sql(table_name, conn, index=False, if_exists='replace')
        print(f"Table {table_name} mise à jour. Nouvelles lignes insérées: {rows_added}")
        
    conn.close()

def get_data_from_db(table_name, season=None):
    """
    Récupère les données depuis la base SQLite.
    Filtre par saison si demandé.
    """
    if not os.path.exists(DB_PATH):
        return pd.DataFrame()
        
    conn = init_db()
    query = f"SELECT * FROM {table_name}"
    
    # L'API ne stocke pas toujours la "Season" dans TeamGameLogs, c'est pour ça qu'on
    # a triché dans 'advanced_stats'. Pour les matchs, on devra filtrer post-requête ou dans la fonction main
    try:
        df = pd.read_sql(query, conn)
    except sqlite3.OperationalError:
        df = pd.DataFrame() # Table non existante
        
    conn.close()
    return df
