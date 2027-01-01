import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

players = pd.read_csv("data/processed/players.csv")

# Count the different lanes in each team of each game (should be 5)
lane_count = players.groupby(["game_id", "side"])["lane"].transform("nunique")
problem = players[lane_count != 5]

print(problem.to_string(index=False))

# Which lanes do these heroes and players normally play?
for row in problem[problem["lane"] == "Jungle"].itertuples():
    print(f"\nHero {row.hero_id} lanes:")
    print(players[players["hero_id"] == row.hero_id]["lane"].value_counts())
    print(f"\nPlayer {row.player} lanes:")
    print(players[players["player"] == row.player]["lane"].value_counts())