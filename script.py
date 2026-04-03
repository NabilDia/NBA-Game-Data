# Import libraries
import numpy as np
import pandas as pd
from nba_api.stats.endpoints import TeamGameLogs
import datetime
import os  # Pour les chemins portables sur Mac/Windows

# List of season years (you can change to your preference)
season_years = ['2022-23', 
                '2021-22',
                '2020-21',
                '2019-20',
                '2018-19',
                '2017-18']

# Dossier d'export (adapte 'ton_nom_utilisateur' à ton nom d'utilisateur Mac)
export_dir = '/Users/mohamednabildia/Documents/'  # Ton nom d'utilisateur réel
os.makedirs(export_dir, exist_ok=True)  # Crée le dossier si nécessaire

# Create an empty DataFrame to store the data
games = pd.DataFrame()

# Loop through the season years and append to the games df
for season_year in season_years:
    print(f"Récupération des données pour la saison {season_year}...")
    
    gamedatapull = TeamGameLogs(
        league_id_nullable='',
        team_id_nullable='',
        season_nullable=season_year,
        season_type_nullable='Regular Season'
    )
    
    games_season = gamedatapull.get_data_frames()[0]
    print(f"  - Lignes récupérées : {len(games_season)}")
    
    games = pd.concat([games, games_season], ignore_index=True)
    
    # OPTION : Exporter un CSV par saison (décommente si tu veux séparer)
    # games_season['GAME_DATE'] = pd.to_datetime(games_season['GAME_DATE']).dt.strftime('%m/%d/%Y')
    # games_season.drop(columns=games_season.loc[:,'GP_RANK':'PLUS_MINUS_RANK'], inplace=True, errors='ignore')
    # season_file = os.path.join(export_dir, f'nba_team_games_{season_year}.csv')
    # games_season.to_csv(season_file, index=False, sep=',')  # Séparateur virgule
    # print(f"  - Exporté : {season_file}")

print(f"Total de lignes pour toutes les saisons : {len(games)}")

# Convert the 'GAME_DATE' column to datetime format
games['GAME_DATE'] = pd.to_datetime(games['GAME_DATE'])

# Convert the datetime format to your desired format
games['GAME_DATE'] = games['GAME_DATE'].dt.strftime('%m/%d/%Y')

# Drop "Rank" columns since they seem to be inaccurate.
# Note: Use errors='ignore' to avoid issues if columns don't exist
rank_cols = [col for col in games.columns if col.endswith('_RANK')]
games.drop(columns=rank_cols, inplace=True, errors='ignore')

# Trier par date pour plus de clarté (optionnel)
games = games.sort_values('GAME_DATE').reset_index(drop=True)

# EXPORT TO CSV GLOBAL (toutes saisons en un fichier)
global_file = os.path.join(export_dir, 'NBA_Team_Game_Data_All_Seasons.csv')
games.to_csv(global_file, index=False, sep=',')  # Changé en virgule pour un vrai CSV
print(f"Export global terminé : {global_file}")

# Vérification rapide : Affiche les premières lignes
print("\nAperçu des données :")
print(games.head())
