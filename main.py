import streamlit as st
import pandas as pd
from src.analyse import load_nba_team_game_logs, load_nba_player_game_logs, load_nba_team_advanced_stats, load_nba_player_shotchart, draw_court
from src.ml_predictions import prepare_data_and_train_model
from src.database import update_table_with_new_data, get_data_from_db
import os
import matplotlib.pyplot as plt

st.title("NBA Game & Player Data Dashboard 🏀")

# Sidebar pour les paramètres
st.sidebar.header("Paramètres")
season = st.sidebar.selectbox("Choisissez la saison", ["2022-23", "2023-24", "2024-25", "2025-26"])
data_type = st.sidebar.radio("Type de données", ["Équipes", "Joueurs", "Modèle 🤖 (Machine Learning)"])

# Bouton pour charger les données
if st.sidebar.button("Télécharger / Mettre à jour les données"):
    with st.spinner(f'Récupération des données {data_type.lower()} depuis l\'API NBA...'):
        os.makedirs("export_data", exist_ok=True)
        
        if data_type == "Équipes":
            # 1. Obtenir les données fraîches depuis l'API
            df = load_nba_team_game_logs([season], "export_data")
            # 2. Envoyer ces données à la Base de Données (SQLite) au lieu d'un simple CSV
            # On utilise Team_ID + Game_ID pour être sûr que les doublons sont ignorés
            update_table_with_new_data(df, "team_stats_history", ['TEAM_ID', 'GAME_ID'])
            
            # --- ANCIEN SYSTÈME CSV (Gardé pour la rétrocompatibilité des autres scripts) ---
            file_path = "export_data/nba_team_stats.csv"
            df.to_csv(file_path, index=False)
            
            df_adv = load_nba_team_advanced_stats([season], "export_data")
            # Enregistrer les Advanced Stats dans SQLite (clé: Team_ID + Saison)
            update_table_with_new_data(df_adv, "team_advanced_history", ['TEAM_ID', 'SEASON'])
            
            file_path_adv = "export_data/nba_team_stats_advanced.csv"
            df_adv.to_csv(file_path_adv, index=False)
            
            st.success("Base de données Équipes synchronisée avec succès ! (0 doublons ajoutés)")
        else:
            # Données Joueurs
            df = load_nba_player_game_logs([season], "export_data")
            update_table_with_new_data(df, "player_stats_history", ['PLAYER_ID', 'GAME_ID'])
            
            file_path = "export_data/nba_player_stats.csv"
            df.to_csv(file_path, index=False)
            st.success("Base de données Joueurs synchronisée avec succès ! (0 doublons ajoutés)")


# Affichage des données ÉQUIPE
if data_type == "Équipes" and os.path.exists("export_data/nba_database.db"):
    # --- On lit dorénavant depuis la Base de Données `nba_database.db` ---
    df_all_saved = get_data_from_db("team_stats_history")
    
    if not df_all_saved.empty:
        # Comme la DB contient potentiellement PLUSIEURS saisons, on filtre pour afficher celle demandée
        # Les dates de Game_ID NBA permettent de séparer (ex: les matchs d'Oct 2022 à Avril 2023)
        # Mais pour faire simple, on va juste utiliser les données chargées en mémoire 
        # (Si on voulait filtrer par Date SQL on ferait `WHERE GAME_DATE BETWEEN`)
        
        # Pour l'instant, on reste sur le fichier CSV qui ne contient QUE la saison en cours
        df_saved = pd.read_csv("export_data/nba_team_stats.csv")
        
        st.subheader("Aperçu des données d'Équipe")
        st.dataframe(df_saved)
        
        # --- NOUVEAU : CLASSEMENT DES ÉQUIPES ---
        st.subheader("🏆 Classement de la Ligue (Moyennes par saison)")
        st.info("Voici le classement des équipes basé sur les statistiques traditionnelles et avancées.")
        
        # Charger les Advanced Stats si disponibles
        if os.path.exists("export_data/nba_team_stats_advanced.csv"):
            df_adv_saved = pd.read_csv("export_data/nba_team_stats_advanced.csv")
        else:
            df_adv_saved = pd.DataFrame() # DataFrame vide pour éviter l'erreur si non généré
        
        metrics = ['PTS', 'REB', 'AST', 'FG_PCT', 'FG3_PCT']
        if all(m in df_saved.columns for m in metrics):
            # On calcule les moyennes par équipe pour l'ensemble de la saison
            team_avg = df_saved.groupby('TEAM_NAME')[metrics].mean().round(3).reset_index()
            
            # Dictionnaire pour un affichage plus lisible
            stat_labels = {
                'PTS': 'Points par match (PTS)',
                'REB': 'Rebonds par match (REB)',
                'AST': 'Passes par match (AST)',
                'FG_PCT': 'Pourcentage au Tir Global (FG%)',
                'FG3_PCT': 'Pourcentage à 3 Points (FG3%)'
            }
            
            # Ajouter les métriques avancées au menu
            adv_metrics = ['OFF_RATING', 'DEF_RATING', 'NET_RATING', 'PACE', 'TS_PCT']
            if not df_adv_saved.empty and all(m in df_adv_saved.columns for m in adv_metrics):
                metrics.extend(adv_metrics)
                stat_labels.update({
                    'OFF_RATING': 'Offensive Rating (Points/100 poss)',
                    'DEF_RATING': 'Defensive Rating (Points encaissés/100 poss)',
                    'NET_RATING': 'Net Rating (Différence Off/Def)',
                    'PACE': 'Pace (Possessions/48 min)',
                    'TS_PCT': 'True Shooting % (Efficacité globale avec LF)'
                })
            
            # Utilisation d'un format_func pour afficher les noms propres
            rank_stat = st.selectbox("Catégorie de classement :", metrics, format_func=lambda x: stat_labels.get(x, x))
            
            # Déterminer depuis quel dataframe récupérer les données pour le classement
            if rank_stat in adv_metrics and not df_adv_saved.empty:
                sorting_ascending = True if rank_stat == 'DEF_RATING' else False # Le plus petit Rating def est le meilleur
                team_avg_sorted = df_adv_saved[['TEAM_NAME', rank_stat]].sort_values(by=rank_stat, ascending=sorting_ascending).reset_index(drop=True)
                chart_data = team_avg_sorted.copy()
            else:
                # Stats traditionnelles
                team_avg_sorted = team_avg.sort_values(by=rank_stat, ascending=False).reset_index(drop=True)
                chart_data = team_avg.copy()

            team_avg_sorted.index = team_avg_sorted.index + 1 # Pour que le classement commence à 1
            
            col_chart, col_data = st.columns([2, 1])
            with col_chart:
                # Ajustements graphiques Streamlit : Les meilleures valeurs en haut/à droite
                if rank_stat == 'DEF_RATING':
                    st.bar_chart(chart_data.sort_values(by=rank_stat, ascending=False).set_index('TEAM_NAME')[rank_stat])
                elif rank_stat in adv_metrics:
                    st.bar_chart(chart_data.sort_values(by=rank_stat, ascending=True).set_index('TEAM_NAME')[rank_stat])
                else:
                    st.bar_chart(chart_data.sort_values(by=rank_stat, ascending=True).set_index('TEAM_NAME')[rank_stat])

            with col_data:
                st.dataframe(team_avg_sorted[['TEAM_NAME', rank_stat]])

        st.divider()

        # Sélection d'équipe pour une analyse plus ciblée
        st.subheader("Analyse par Équipe")
        all_teams = sorted(df_saved['TEAM_NAME'].unique())
        selected_team = st.selectbox("Sélectionnez une équipe", all_teams)
        
        team_data = df_saved[df_saved['TEAM_NAME'] == selected_team]
        st.write(f"Matchs de {selected_team} : {len(team_data)}")
        
        # Affichage des moyennes de l'équipe
        st.markdown(f"### Moyennes de {selected_team} sur la saison {season}")
        col1, col2, col3, col4, col5 = st.columns(5)
        
        if all(col in team_data.columns for col in ['PTS', 'AST', 'REB', 'TOV', 'FG_PCT', 'FG3_PCT']):
            col1.metric("Points", round(team_data['PTS'].mean(), 1))
            col2.metric("Passes", round(team_data['AST'].mean(), 1))
            col3.metric("Rebonds", round(team_data['REB'].mean(), 1))
            col4.metric("Turnovers", round(team_data['TOV'].mean(), 1))
            col5.metric("Tir 3PT", f"{round(team_data['FG3_PCT'].mean() * 100, 1)}%")
        
        # Graphique des statistiques de jeu
        st.subheader(f"Statistiques Offensives de {selected_team} au cours de la saison")
        stat_to_plot = st.selectbox(
            "Choisissez la statistique à visualiser (Équipe)", 
            ["PTS", "AST", "REB", "TOV", "FG_PCT", "FG3_PCT"],
            key="team_stat"
        )
        
        if stat_to_plot in team_data.columns and 'GAME_DATE' in team_data.columns:
            team_data_sorted = team_data.sort_values(by='GAME_DATE')
            st.line_chart(team_data_sorted.set_index('GAME_DATE')[stat_to_plot])
            
        st.divider()

        # --- NOUVEAU : COMPARAISON ENTRE DEUX ÉQUIPES ---
        st.subheader("⚔️ Comparaison (Head-to-Head) des Advanced Stats")
        if not df_adv_saved.empty:
            colA, colB = st.columns(2)
            with colA:
                team_a = st.selectbox("Équipe A", all_teams, index=all_teams.index("Los Angeles Lakers") if "Los Angeles Lakers" in all_teams else 0)
            with colB:
                team_b = st.selectbox("Équipe B", all_teams, index=all_teams.index("Boston Celtics") if "Boston Celtics" in all_teams else 1)

            if team_a and team_b:
                team_a_adv = df_adv_saved[df_adv_saved['TEAM_NAME'] == team_a].iloc[0] if not df_adv_saved[df_adv_saved['TEAM_NAME'] == team_a].empty else None
                team_b_adv = df_adv_saved[df_adv_saved['TEAM_NAME'] == team_b].iloc[0] if not df_adv_saved[df_adv_saved['TEAM_NAME'] == team_b].empty else None
                
                if team_a_adv is not None and team_b_adv is not None:
                    # Création du tableau de comparaison
                    comparison_data = {
                        'Statistique': ['Offensive Rating', 'Defensive Rating', 'Net Rating', 'Pace', 'True Shooting %'],
                        team_a: [team_a_adv['OFF_RATING'], team_a_adv['DEF_RATING'], team_a_adv['NET_RATING'], team_a_adv['PACE'], team_a_adv['TS_PCT']],
                        team_b: [team_b_adv['OFF_RATING'], team_b_adv['DEF_RATING'], team_b_adv['NET_RATING'], team_b_adv['PACE'], team_b_adv['TS_PCT']]
                    }
                    df_comparison = pd.DataFrame(comparison_data)
                    
                    # Personnalisation de l'affichage métrique par métrique
                    st.markdown("##### " + team_a + " 🆚 " + team_b)
                    comp_col1, comp_col2, comp_col3 = st.columns(3)
                    
                    # Offensive Rating (Plus grand est meilleur)
                    diff_off = round(team_a_adv['OFF_RATING'] - team_b_adv['OFF_RATING'], 1)
                    comp_col1.metric("Offensive Rating", 
                                     f"{team_a_adv['OFF_RATING']} vs {team_b_adv['OFF_RATING']}", 
                                     f"{diff_off} (A par rapport à B)")
                    
                    # Defensive Rating (Plus petit est meilleur)
                    diff_def = round(team_a_adv['DEF_RATING'] - team_b_adv['DEF_RATING'], 1)
                    comp_col2.metric("Defensive Rating", 
                                     f"{team_a_adv['DEF_RATING']} vs {team_b_adv['DEF_RATING']}", 
                                     f"{diff_def} (A par rapport à B)", delta_color="inverse")
                    
                    # Net Rating (Plus grand est meilleur)
                    diff_net = round(team_a_adv['NET_RATING'] - team_b_adv['NET_RATING'], 1)
                    comp_col3.metric("Net Rating", 
                                     f"{team_a_adv['NET_RATING']} vs {team_b_adv['NET_RATING']}", 
                                     f"{diff_net} (A par rapport à B)")
                    
                    # Visualisation Radar/Bar chart 
                    st.markdown("##### Comparatif Graphique")
                    df_comparison_melted = pd.melt(df_comparison, id_vars=['Statistique'], value_vars=[team_a, team_b], var_name='Équipe', value_name='Valeur')
                    
                    import altair as alt
                    fig = alt.Chart(df_comparison_melted).mark_bar().encode(
                        x=alt.X('Équipe:N', title=None),
                        y=alt.Y('Valeur:Q'),
                        color='Équipe:N',
                        column=alt.Column('Statistique:N', header=alt.Header(title=None, labelOrient='bottom'))
                    ).properties(width=100, height=300)
                    
                    st.altair_chart(fig)
        else:
            st.warning("Veuillez télécharger les données des équipes pour générer la comparaison des statistiques avancées.")
            
# Affichage des données JOUEURS
elif data_type == "Joueurs" and os.path.exists("export_data/nba_player_stats.csv"):
    st.subheader("Aperçu des données des Joueurs")
    df_players = pd.read_csv("export_data/nba_player_stats.csv")
    st.dataframe(df_players.head(100)) # Limité pour performance
    
    st.subheader("Analyse par Joueur")
    all_players = sorted(df_players['PLAYER_NAME'].unique())
    selected_player = st.selectbox("Sélectionnez un joueur", all_players)
    
    player_data = df_players[df_players['PLAYER_NAME'] == selected_player]
    st.write(f"Matchs de {selected_player} : {len(player_data)}")
    
    # Affichage des moyennes du joueur
    st.markdown(f"### Moyennes de {selected_player} sur la saison {season}")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    if all(col in player_data.columns for col in ['PTS', 'AST', 'REB', 'TOV', 'FG_PCT', 'FG3_PCT']):
        col1.metric("Points", round(player_data['PTS'].mean(), 1))
        col2.metric("Passes", round(player_data['AST'].mean(), 1))
        col3.metric("Rebonds", round(player_data['REB'].mean(), 1))
        col4.metric("Turnovers", round(player_data['TOV'].mean(), 1))
        col5.metric("Tir 3PT", f"{round(player_data['FG3_PCT'].mean() * 100, 1)}%")

    st.subheader(f"Statistiques de {selected_player} au cours de la saison")
    stat_to_plot_player = st.selectbox(
        "Choisissez la statistique à visualiser (Joueur)", 
        ["PTS", "AST", "REB", "TOV", "MIN", "FG_PCT", "FG3_PCT"],
        key="player_stat"
    )
    
    if stat_to_plot_player in player_data.columns and 'GAME_DATE' in player_data.columns:
        player_data_sorted = player_data.sort_values(by='GAME_DATE')
        st.bar_chart(player_data_sorted.set_index('GAME_DATE')[stat_to_plot_player])
        
    st.divider()
    
    # --- NOUVEAU : SHOT CHART (CARTOGRAPHIE DES TIRS) ---
    st.subheader(f"🎯 Cartographie des Tirs (Shot Chart) - {selected_player}")
    if st.button("Générer la carte des tirs"):
        with st.spinner(f"Récupération des positions de tir pour {selected_player}..."):
            # Obtenir le Player_ID (nécessaire pour l'API ShotChartDetail)
            player_id = player_data['PLAYER_ID'].iloc[0]
            
            # Requête API
            df_shots = load_nba_player_shotchart(player_id, season)
            
            if not df_shots.empty:
                st.write(f"Nombre total de tirs tentés : {len(df_shots)}")
                
                # Configuration du graphique
                fig, ax = plt.subplots(figsize=(10, 9))
                # Filtrer les tirs réussis (Made) et ratés (Missed)
                made_shots = df_shots[df_shots['SHOT_MADE_FLAG'] == 1]
                missed_shots = df_shots[df_shots['SHOT_MADE_FLAG'] == 0]
                
                # Dessiner le terrain
                draw_court(ax)
                
                # Placer les points (LOC_X et LOC_Y sont les coordonnées fournies par l'API)
                ax.scatter(made_shots['LOC_X'], made_shots['LOC_Y'], c='green', label='Réussi', s=20, alpha=0.7)
                ax.scatter(missed_shots['LOC_X'], missed_shots['LOC_Y'], c='red', label='Raté', s=20, alpha=0.3, marker='x')
                
                # Ajustement de la perspective (le panier est à (0,0))
                ax.set_xlim(-250, 250)
                ax.set_ylim(422.5, -47.5) # Inversé pour que le demi-terrain de face
                ax.set_xticks([])
                ax.set_yticks([])
                ax.legend(loc='lower right')
                plt.title(f"Carte des Tirs : {selected_player} ({season})")
                
                # Afficher le graphique dans Streamlit
                st.pyplot(fig)
            else:
                st.warning("Aucune donnée de tir disponible pour ce joueur sur cette saison.")

    st.divider()

    # --- NOUVEAU : COMPARAISON DE DEUX JOUEURS (RADAR CHART) ---
    st.subheader("⚔️ Comparaison (Head-to-Head) des Joueurs")
    
    colA, colB = st.columns(2)
    with colA:
        player_a = st.selectbox("Joueur A", all_players, index=all_players.index(selected_player) if selected_player in all_players else 0)
    with colB:
        player_b = st.selectbox("Joueur B", all_players, index=1 if len(all_players) > 1 else 0)

    if player_a and player_b and player_a != player_b:
        player_a_data = df_players[df_players['PLAYER_NAME'] == player_a]
        player_b_data = df_players[df_players['PLAYER_NAME'] == player_b]
        
        if not player_a_data.empty and not player_b_data.empty:
            # Calculer les moyennes
            metrics_to_compare = ['PTS', 'AST', 'REB', 'STL', 'BLK']
            metrics_labels = ['Points', 'Passes', 'Rebonds', 'Interceptions', 'Contres']
            
            # S'assurer que les stats défensives (STL, BLK) sont dans le df
            actual_metrics = [m for m in metrics_to_compare if m in df_players.columns]
            actual_labels = [metrics_labels[i] for i, m in enumerate(metrics_to_compare) if m in df_players.columns]

            if actual_metrics:
                import plotly.graph_objects as go
                
                a_means = player_a_data[actual_metrics].mean()
                b_means = player_b_data[actual_metrics].mean()
                
                # --- NOUVEAU : Affichage textuel explicite ---
                st.markdown(f"#### {player_a} 🆚 {player_b}")
                cols = st.columns(len(actual_metrics))
                for i, col in enumerate(cols):
                    metric_name = actual_labels[i]
                    val_a = round(a_means[actual_metrics[i]], 1)
                    val_b = round(b_means[actual_metrics[i]], 1)
                    diff = round(val_a - val_b, 1)
                    col.metric(metric_name, f"{val_a} vs {val_b}", f"{diff} (A / B)")
                
                # --- AMÉLIORATION DU RADAR CHART ---
                # Calculer le maximum de la ligue pour chaque stat afin d'avoir une échelle juste (0 à 100%)
                # Sinon, les Points (ex: 30) écrasent les Contres/Interceptions (ex: 2) sur le graphique
                league_max = df_players.groupby('PLAYER_NAME')[actual_metrics].mean().max()
                
                a_norm = (a_means / league_max * 100).tolist()
                b_norm = (b_means / league_max * 100).tolist()
                
                # Préparer les vraies valeurs pour le survol au lieu des pourcentages
                a_real = a_means.round(1).tolist()
                b_real = b_means.round(1).tolist()
                
                # Ajouter la première valeur à la fin pour fermer le polygone du Radar Chart
                a_norm.append(a_norm[0])
                b_norm.append(b_norm[0])
                a_real.append(a_real[0])
                b_real.append(b_real[0])
                
                categories = actual_labels + [actual_labels[0]]

                # --- NOUVEAU : Calculer la limite pour "Zoomer" sur les données ---
                # Au lieu de toujours forcer le cercle à aller jusqu'à 100%, 
                # on va s'arrêter juste au-dessus du meilleur résultat des deux joueurs.
                max_val = max(max(a_norm), max(b_norm))
                upper_bound = max_val * 1.15  # +15% de marge visuelle au-dessus du plus grand point

                fig = go.Figure()

                fig.add_trace(go.Scatterpolar(
                    r=a_norm,
                    theta=categories,
                    fill='toself',
                    name=player_a,
                    line_color='blue',
                    customdata=a_real,
                    hovertemplate="%{theta}: <b>%{customdata}</b> (%{r:.1f}% du max NBA)<extra></extra>"
                ))
                fig.add_trace(go.Scatterpolar(
                    r=b_norm,
                    theta=categories,
                    fill='toself',
                    name=player_b,
                    line_color='red',
                    customdata=b_real,
                    hovertemplate="%{theta}: <b>%{customdata}</b> (%{r:.1f}% du max NBA)<extra></extra>"
                ))

                fig.update_layout(
                    polar=dict(
                        radialaxis=dict(
                            visible=True,
                            range=[0, upper_bound], # <-- C'est ici qu'on "zoome" sur la forme !
                            ticks="outside",
                            ticksuffix="%",
                            showline=False,
                            gridcolor="lightgrey"
                        ),
                        domain=dict(x=[0, 1], y=[0, 1])
                    ),
                    showlegend=True,
                    title="Profils comparés (Échelle centrée sur le meilleur du duel)",
                    margin=dict(t=50, b=10, l=10, r=10),
                    height=600
                )

                st.plotly_chart(fig, use_container_width=True)

# --- NOUVEAU : MACHINE LEARNING ---
elif data_type == "Modèle 🤖 (Machine Learning)":
    st.subheader("🤖 Modèle de Prédiction des Victoires")
    st.write(
        "Ce modèle de **Machine Learning (Random Forest)** apprend des statistiques "
        "historiques (Tirs marqués, Pourcentages, Rebonds, Passes, Pertes de balle) "
        "pour déterminer quels sont les éléments les plus décisifs pour gagner un match NBA."
    )

    if st.button("Entraîner le modèle de prédiction"):
        with st.spinner("Entraînement en cours (cela prend quelques secondes)..."):
            model, accuracy_or_error = prepare_data_and_train_model()
            
            if model is None:
                st.error(accuracy_or_error)
            else:
                st.success("✅ Modèle entraîné avec succès !")
                
                col1, col2 = st.columns([1, 2])
                with col1:
                    # Afficher la précision brute calculée sur un jeu de test de 20%
                    st.metric(
                        "Précision (Accuracy)",
                        f"{round(accuracy_or_error * 100, 1)}%",
                        "Sur les données de test"
                    )

                with col2:
                    st.markdown("### Importance des Facteurs")
                    st.write("Ce graphique montre (selon le modèle) **quelle statistique a eu le plus d'impact** sur les victoires de la saison sélectionnée.")
                    # Extraire l'importance calculée par le Random Forest (feature_importances_)
                    features = ['FGM (Tirs Marqués)', 'FG% (Adresse globale)', '3PT% (Adresse à 3 pts)', 'REB (Rebonds)', 'AST (Passes)', 'TOV (Ballons Rendus)']
                    importances = model.feature_importances_
                    
                    df_importance = pd.DataFrame({
                        "Facteurs": features,
                        "Importance (%)": importances * 100
                    }).sort_values(by="Importance (%)", ascending=False)
                    
                    import altair as alt
                    chart = alt.Chart(df_importance).mark_bar().encode(
                        x='Importance (%):Q',
                        y=alt.Y('Facteurs:N', sort='-x'),
                        color=alt.Color('Importance (%):Q', scale=alt.Scale(scheme='blues'))
                    ).properties(height=250)
                    
                    st.altair_chart(chart, use_container_width=True)

# Gérer le cas où aucun fichier n'existe du tout
elif not os.path.exists("export_data/nba_team_stats.csv") and not os.path.exists("export_data/nba_player_stats.csv"):
    st.info("Aucune donnée locale trouvée. Veuillez cliquer sur 'Télécharger' dans le menu à gauche.")