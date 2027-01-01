import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from collections import Counter
from src.role_stats import hero_names, hero_stats

st.set_page_config(page_title="GameSense", layout="wide")
st.title("GameSense: Honor of Kings pro analytics")
st.caption("KPL professional matches, June to November 2026. Not ranked games.")

players = pd.read_csv("data/processed/players.csv")
names = hero_names()

role_tab, match_tab, draft_tab = st.tabs(
    ["Role insights", "Match estimate", "Draft analysis"])

with role_tab:
    lanes = ["Clash Lane", "Roamer", "Jungle", "Mid", "Farm Lane"]
    lane = st.selectbox("Lane", lanes)
    min_games = st.slider("Minimum games", 5, 50, 20)

    table = hero_stats(players, lane, min_games)
    table["hero"] = table.index.map(names)
    table["plus"] = table["high_%"] - table["win_%"]
    table["minus"] = table["win_%"] - table["low_%"]

    fig = px.scatter(table, x="hero", y="win_%", error_y="plus",
                     error_y_minus="minus", hover_data=["games", "pick_%"],
                     title=f"{lane}: win rate with 95% range")
    fig.add_hline(y=50, line_dash="dash")
    st.plotly_chart(fig)
    st.dataframe(table[["hero", "games", "pick_%", "win_%", "low_%", "high_%"]],
                 hide_index=True)

with match_tab:
    model = json.loads(Path("models/strength_model.json").read_text(encoding="utf-8"))
    with open("data/raw/kpl-bp-studio/data/snapshot.json", encoding="utf-8") as f:
        team_names = {str(t["id"]): t["name"] for t in json.load(f)["teams"]}

    teams = sorted(model["ratings"], key=lambda t: team_names.get(t, t))
    team1 = st.selectbox("Team listed first", teams, format_func=team_names.get)
    team2 = st.selectbox("Opponent", teams, index=1, format_func=team_names.get)

    if team1 == team2:
        st.info("Choose two different teams.")
    else:
        gap = (model["ratings"][team1] - model["ratings"][team2]) / 100
        score = model["intercept"] + model["coefficient"] * gap
        probability = 1 / (1 + np.exp(-score))
        st.metric(f"{team_names[team1]} win estimate", f"{probability:.0%}")
        st.warning("Experimental: on later test games, accuracy was no better "
                   "than the baseline. Listing order also affects the estimate.")
        st.json(model["test_results"])
with draft_tab:
    games = pd.read_csv("data/processed/games.csv").fillna("")
    picked, banned, contested = Counter(), Counter(), Counter()

    for g in games.itertuples():
        picks = {int(h) for side in (g.team1_picks, g.team2_picks)
                 for h in str(side).split("|") if h}
        bans = {int(h) for side in (g.team1_bans, g.team2_bans)
                for h in str(side).split("|") if h}
        picked.update(picks)
        banned.update(bans)
        contested.update(picks | bans)  # picked OR banned

    draft = pd.DataFrame([
        {"hero": names.get(h, h),
         "picked_%": round(100 * picked[h] / len(games), 1),
         "banned_%": round(100 * banned[h] / len(games), 1),
         "picked_or_banned_%": round(100 * n / len(games), 1)}
        for h, n in contested.most_common()
    ])

    st.plotly_chart(px.bar(draft.head(15), x="hero", y="picked_or_banned_%",
                           title="15 most contested heroes"))
    st.dataframe(draft, hide_index=True)
    st.caption(f"Based on {len(games)} games. Some games have missing bans, "
               "so ban rates may be slightly low.")