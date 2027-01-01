import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

DATA = Path("data/public")

st.set_page_config(page_title="GameSense", layout="wide")
st.title("GameSense: Honor of Kings pro analytics")
st.caption("KPL professional matches, June to November 2026. Not ranked games.")

roles = pd.read_csv(DATA / "roles.csv")
draft = pd.read_csv(DATA / "draft.csv")
model = json.loads((DATA / "model.json").read_text(encoding="utf-8"))

role_tab, match_tab, draft_tab = st.tabs(
    ["Role insights", "Match estimate", "Draft analysis"])

with role_tab:
    lane = st.selectbox(
        "Lane", ["Clash Lane", "Roamer", "Jungle", "Mid", "Farm Lane"])
    min_games = st.slider("Minimum games", 5, 50, 20)
    table = roles[(roles["lane"] == lane) & (roles["games"] >= min_games)].copy()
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
    team_names = model["team_names"]
    teams = sorted(model["ratings"], key=team_names.get)
    team1 = st.selectbox("Team listed first", teams, format_func=team_names.get)
    team2 = st.selectbox("Opponent", teams, index=1, format_func=team_names.get)

    if team1 == team2:
        st.info("Choose two different teams.")
    else:
        gap = (model["ratings"][team1] - model["ratings"][team2]) / 100
        score = model["intercept"] + model["coefficient"] * gap
        st.metric(f"{team_names[team1]} win estimate",
                  f"{1 / (1 + np.exp(-score)):.0%}")
        st.warning("Experimental: on later test games, accuracy was no better "
                   "than the baseline. Listing order also affects the estimate.")
        st.json(model["test_results"])

with draft_tab:
    st.plotly_chart(px.bar(draft.head(15), x="hero", y="picked_or_banned_%",
                           title="15 most contested heroes"))
    st.dataframe(draft, hide_index=True)
    st.caption(f"Based on {model['total_games']} games. Some games have missing "
               "bans, so ban rates may be slightly low.")

st.divider()
st.caption("Unofficial, non-commercial student project. Not affiliated with "
           "Tencent or KPL. Summaries are derived from official KPL match data, "
           "collected via KPL-BP-Studio.")