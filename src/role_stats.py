import json
import sys

import numpy as np
import pandas as pd

MIN_GAMES = 20  # hide heroes with very few games


def hero_stats(players, lane, min_games=MIN_GAMES):
    """Pick share and win rate for every hero in one lane."""
    in_lane = players[players["lane"] == lane]
    stats = in_lane.groupby("hero_id")["won"].agg(games="count", wins="sum")

    n = stats["games"]
    p = stats["wins"] / n
    stats["pick_%"] = 100 * n / len(in_lane)
    stats["win_%"] = 100 * p

    # 95% Wilson interval: a plausible range for the win rate
    z = 1.96
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    margin = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    stats["low_%"] = 100 * (centre - margin)
    stats["high_%"] = 100 * (centre + margin)

    stats = stats[stats["games"] >= min_games]
    return stats.sort_values("games", ascending=False).round(1)


def hero_names():
    path = "data/raw/kpl-bp-studio/data/snapshot.json"
    with open(path, encoding="utf-8") as f:
        heroes = json.load(f)["heroes"]

    table = pd.read_csv("data/hero_names_en.csv", encoding="utf-8")
    english = dict(zip(table["chinese"], table["english"]))

    # Keep the Chinese name if we have no English one yet
    return {h["id"]: english.get(h["name"], h["name"]) for h in heroes}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    players = pd.read_csv("data/processed/players.csv")
    names = hero_names()

    for lane in ["Clash Lane", "Roamer"]:
        table = hero_stats(players, lane)
        table.insert(0, "hero", table.index.map(names))
        print(f"\n=== {lane}: 10 most picked ===")
        print(table.head(10).to_string())