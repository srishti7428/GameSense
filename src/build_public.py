import json
from collections import Counter
from pathlib import Path

import pandas as pd

from role_stats import hero_names, hero_stats

OUT = Path("data/public")
OUT.mkdir(parents=True, exist_ok=True)

games = pd.read_csv("data/processed/games.csv").fillna("")
players = pd.read_csv("data/processed/players.csv")
names = hero_names()

# 1. Role totals (heroes with fewer than 5 games are left out)
tables = []
for lane in players["lane"].unique():
    table = hero_stats(players, lane, min_games=5)
    table.insert(0, "hero", table.index.map(names))
    table.insert(0, "lane", lane)
    tables.append(table)
pd.concat(tables).to_csv(OUT / "roles.csv", index=False, encoding="utf-8")

# 2. Draft totals
picked, banned, contested = Counter(), Counter(), Counter()
for g in games.itertuples():
    picks = {int(h) for side in (g.team1_picks, g.team2_picks)
             for h in str(side).split("|") if h}
    bans = {int(h) for side in (g.team1_bans, g.team2_bans)
            for h in str(side).split("|") if h}
    picked.update(picks)
    banned.update(bans)
    contested.update(picks | bans)

pd.DataFrame([
    {"hero": names.get(h, h),
     "picked_%": round(100 * picked[h] / len(games), 1),
     "banned_%": round(100 * banned[h] / len(games), 1),
     "picked_or_banned_%": round(100 * n / len(games), 1)}
    for h, n in contested.most_common()
]).to_csv(OUT / "draft.csv", index=False, encoding="utf-8")

# 3. Model weights, ratings and team names
model = json.loads(Path("models/strength_model.json").read_text(encoding="utf-8"))
with open("data/raw/kpl-bp-studio/data/snapshot.json", encoding="utf-8") as f:
    all_names = {str(t["id"]): t["name"] for t in json.load(f)["teams"]}
model["team_names"] = {t: all_names.get(t, t) for t in model["ratings"]}
model["total_games"] = len(games)
(OUT / "model.json").write_text(json.dumps(model, indent=2), encoding="utf-8")

print("Public summaries saved to", OUT)