import json
from pathlib import Path

import pandas as pd

DATA_FILE = Path("data/raw/kpl-bp-studio/data/snapshot.json")
OUTPUT = Path("data/processed")

LANES = {"对抗路": "Clash Lane", "打野": "Jungle", "中路": "Mid",
         "发育路": "Farm Lane", "游走": "Roamer"}

with open(DATA_FILE, encoding="utf-8") as f:
    data = json.load(f)

games, players = [], []
hero_mismatches = lane_problems = 0

for g in data["battles"]:
    row = {"game_id": g["id"], "season": g["season"], "series_id": g["mid"],
           "game_no": g["seq"], "date": g["date"],
           "team1": g["t"][0], "team2": g["t"][1],
           "team1_won": int(g["w"] == 1)}

    for i, side in enumerate([1, 2]):
        row[f"team{side}_picks"] = "|".join(map(str, g["p"][i]))
        row[f"team{side}_bans"] = "|".join(map(str, g["b"][i]))

        lineup = [p for p in g["pl"] if p[0] == side]
        if {p[1] for p in lineup} != set(g["p"][i]):
            hero_mismatches += 1
        if sorted(p[3] for p in lineup) != sorted(LANES):
            lane_problems += 1

    games.append(row)

    for side, hero_id, player, lane in g["pl"]:
        players.append({"game_id": g["id"], "side": side, "hero_id": hero_id,
                        "player": player, "lane": LANES.get(lane, lane),
                        "won": int(side == g["w"])})

games = pd.DataFrame(games).sort_values(["date", "series_id", "game_no"])
players = pd.DataFrame(players)
# Manual correction: this team was recorded with two junglers and no Clash Laner.
# Hero 536 is listed as Clash Lane in every other game, so we infer that lane.
fix = ((players["game_id"] == "1054884368_148_1791728915")
       & (players["side"] == 2)
       & (players["hero_id"] == 536))
players.loc[fix, "lane"] = "Clash Lane"
print("Lane labels corrected:", fix.sum())
OUTPUT.mkdir(parents=True, exist_ok=True)
games.to_csv(OUTPUT / "games.csv", index=False, encoding="utf-8-sig")
players.to_csv(OUTPUT / "players.csv", index=False, encoding="utf-8-sig")

print("Games table:", games.shape)
print("Players table:", players.shape)
print("Lineups not matching picks:", hero_mismatches)
print("Teams without exactly one player per lane:", lane_problems)
print(players["lane"].value_counts())