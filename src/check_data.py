import json
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

DATA_FILE = Path("data/raw/kpl-bp-studio/data/snapshot.json")
with open(DATA_FILE, encoding="utf-8") as f:
    data = json.load(f)

games = data["battles"]

print("=== One full game ===")
print(json.dumps(games[0], ensure_ascii=False))

print("\n=== Quality checks ===")
print("Total games:", len(games))
print("Duplicate IDs:", len(games) - len({g["id"] for g in games}))
print("Games per season:", Counter(g["season"] for g in games))
print("Winner values:", Counter(g["w"] for g in games))
print("Picks per side:", Counter(len(side) for g in games for side in g["p"]))
print("Bans per side:", Counter(len(side) for g in games for side in g["b"]))

# Theory to test: w = 1 means t[0] won, and w = 2 means t[1] won
wins = Counter()
for g in games:
    if g["w"] in (1, 2):
        winner = str(g["t"][g["w"] - 1])
        wins[(g["mid"], winner)] += 1

matched = 0
checked = 0
for s in data["series"]:
    game_score = (wins[(s["id"], str(s["t1"]))], wins[(s["id"], str(s["t2"]))])
    if sum(game_score) == 0:
        continue  # no game records for this series
    checked += 1
    if game_score == (s["s1"], s["s2"]):
        matched += 1

print(f"\nSeries scores that match: {matched} of {checked}")