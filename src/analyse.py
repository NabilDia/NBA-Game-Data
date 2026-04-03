import pandas as pd
import numpy as np
from nba_api.stats.endpoints import TeamGameLogs, PlayerGameLogs, LeagueDashTeamStats, ShotChartDetail
import os
import datetime
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Arc


def draw_court(ax=None, color='black', lw=2, outer_lines=False):
    if ax is None:
        ax = plt.gca()
    hoop = Circle((0, 0), radius=7.5, linewidth=lw, color=color, fill=False)
    backboard = Rectangle((-30, -7.5), 60, -1, linewidth=lw, color=color)
    outer_box = Rectangle((-80, -47.5), 160, 190, linewidth=lw, color=color, fill=False)
    inner_box = Rectangle((-60, -47.5), 120, 190, linewidth=lw, color=color, fill=False)
    top_free_throw = Arc((0, 142.5), 120, 120, theta1=0, theta2=180, linewidth=lw, color=color, fill=False)
    bottom_free_throw = Arc((0, 142.5), 120, 120, theta1=180, theta2=0, linewidth=lw, color=color, linestyle='dashed')
    restricted = Arc((0, 0), 80, 80, theta1=0, theta2=180, linewidth=lw, color=color)
    corner_three_a = Rectangle((-220, -47.5), 0, 140, linewidth=lw, color=color)
    corner_three_b = Rectangle((220, -47.5), 0, 140, linewidth=lw, color=color)
    three_arc = Arc((0, 0), 475, 475, theta1=22, theta2=158, linewidth=lw, color=color)
    
    court_elements = [hoop, backboard, outer_box, inner_box, top_free_throw, bottom_free_throw, restricted, corner_three_a, corner_three_b, three_arc]
    if outer_lines:
        outer_lines_rect = Rectangle((-250, -47.5), 500, 470, linewidth=lw, color=color, fill=False)
        court_elements.append(outer_lines_rect)

    for element in court_elements:
        ax.add_patch(element)
    return ax


def load_nba_team_game_logs(season_years, export_dir):
    os.makedirs(export_dir, exist_ok=True)  # Create directory if it doesn't exist

    games = pd.DataFrame()

    for season_year in season_years:
        print(f"Fetching data for season {season_year}...")
        
        gamedatapull = TeamGameLogs(
            league_id_nullable='',
            team_id_nullable='',
            season_nullable=season_year,
            season_type_nullable='Regular Season'
        )
        
        games_season = gamedatapull.get_data_frames()[0]
        print(f"  - Retrieved rows: {len(games_season)}")
        
        games = pd.concat([games, games_season], ignore_index=True)

    print(f"Total rows for all seasons: {len(games)}")

    # Convert 'GAME_DATE' to datetime format
    games['GAME_DATE'] = pd.to_datetime(games['GAME_DATE'])
    games['GAME_DATE'] = games['GAME_DATE'].dt.strftime('%m/%d/%Y')

    # Drop "Rank" columns
    rank_cols = [col for col in games.columns if col.endswith('_RANK')]
    games.drop(columns=rank_cols, inplace=True, errors='ignore')

    # Sort by date
    games = games.sort_values('GAME_DATE').reset_index(drop=True)

    return games


def load_nba_player_shotchart(player_id, season_year):
    print(f"Fetching shot chart for player {player_id} in {season_year}...")
    # L'API demande team_id=0 pour avoir tous les tirs du joueur, même s'il a été transféré
    shotchart = ShotChartDetail(
        team_id=0, 
        player_id=player_id, 
        season_nullable=season_year,
        context_measure_simple='FGA'
    )
    return shotchart.get_data_frames()[0]


def load_nba_team_advanced_stats(season_years, export_dir):
    os.makedirs(export_dir, exist_ok=True)

    adv_stats = pd.DataFrame()

    for season_year in season_years:
        print(f"Fetching advanced team data for season {season_year}...")
        
        # Requête pour les Advanced Stats
        adv_pull = LeagueDashTeamStats(
            season=season_year,
            measure_type_detailed_defense='Advanced'
        )
        
        stats_season = adv_pull.get_data_frames()[0]
        stats_season['SEASON'] = season_year
        
        adv_stats = pd.concat([adv_stats, stats_season], ignore_index=True)

    print(f"Total advanced team rows: {len(adv_stats)}")
    return adv_stats


def load_nba_player_game_logs(season_years, export_dir):
    os.makedirs(export_dir, exist_ok=True)  # Create directory if it doesn't exist

    games = pd.DataFrame()

    for season_year in season_years:
        print(f"Fetching player data for season {season_year}...")
        
        gamedatapull = PlayerGameLogs(
            league_id_nullable='',
            season_nullable=season_year,
            season_type_nullable='Regular Season'
        )
        
        games_season = gamedatapull.get_data_frames()[0]
        print(f"  - Retrieved player rows: {len(games_season)}")
        
        games = pd.concat([games, games_season], ignore_index=True)

    print(f"Total player rows for all seasons: {len(games)}")

    # Convert 'GAME_DATE' to datetime format
    games['GAME_DATE'] = pd.to_datetime(games['GAME_DATE']).dt.strftime('%m/%d/%Y')

    # Drop "Rank" columns
    rank_cols = [col for col in games.columns if col.endswith('_RANK')]
    games.drop(columns=rank_cols, inplace=True, errors='ignore')

    # Sort by date
    games = games.sort_values('GAME_DATE').reset_index(drop=True)

    return games

