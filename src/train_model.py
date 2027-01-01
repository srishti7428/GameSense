import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss, roc_auc_score

CUTOFF = "2026-10-10"
games = pd.read_csv("data/processed/games.csv")

# Elo: each gap uses only results from games played earlier
ratings, gaps = {}, []
for g in games.itertuples():
    r1 = ratings.get(g.team1, 1500)
    r2 = ratings.get(g.team2, 1500)
    gaps.append((r1 - r2) / 100)
    expected = 1 / (1 + 10 ** ((r2 - r1) / 400))
    change = 32 * (g.team1_won - expected)
    ratings[g.team1] = r1 + change
    ratings[g.team2] = r2 - change

X = np.array(gaps).reshape(-1, 1)
y = games["team1_won"].to_numpy()
train = (pd.to_datetime(games["date"]) < CUTOFF).to_numpy()
test = ~train

model = LogisticRegression(alpha=10, max_iter=1000)
model.fit(X[train], y[train])
prob = model.predict_proba(X[test])[:, 1]
base = np.full(test.sum(), y[train].mean())

results = {}
for name, p in [("baseline", base), ("strength_model", prob)]:
    results[name] = {
        "accuracy": round(float(accuracy_score(y[test], p >= 0.5)), 3),
        "log_loss": round(float(log_loss(y[test], p)), 3),
        "roc_auc": round(float(roc_auc_score(y[test], p)), 3),
    }
    print(name, results[name])

saved = {
    "coefficient": float(model.coef_[0][0]),
    "intercept": float(model.intercept_[0]),
    "ratings": {str(team): round(float(r), 1) for team, r in ratings.items()},
    "test_games": int(test.sum()),
    "test_results": results,
}
Path("models/strength_model.json").write_text(
    json.dumps(saved, indent=2), encoding="utf-8")
print("Saved models/strength_model.json")