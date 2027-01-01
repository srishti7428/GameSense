import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import TimeSeriesSplit

games = pd.read_csv("data/processed/games.csv")

# Elo rating: record the gap BEFORE each game, then update with the result
ratings, gaps = {}, []
for g in games.itertuples():
    r1 = ratings.get(g.team1, 1500)
    r2 = ratings.get(g.team2, 1500)
    gaps.append((r1 - r2) / 100)
    expected = 1 / (1 + 10 ** ((r2 - r1) / 400))
    change = 32 * (g.team1_won - expected)
    ratings[g.team1] = r1 + change
    ratings[g.team2] = r2 - change
strength = np.array(gaps).reshape(-1, 1)

team1 = [set(map(int, s.split("|"))) for s in games["team1_picks"]]
team2 = [set(map(int, s.split("|"))) for s in games["team2_picks"]]
heroes = sorted(set().union(*team1, *team2))
draft = np.array([[int(h in a) - int(h in b) for h in heroes]
                  for a, b in zip(team1, team2)])

# Keep only the training period (the same cutoff as before)
dates = pd.to_datetime(games["date"])
train = (dates < "2026-10-10").to_numpy()
y = games["team1_won"].to_numpy()[train]

options = {"Draft only": draft[train],
           "Strength only": strength[train],
           "Draft + strength": np.hstack([draft, strength])[train]}

splitter = TimeSeriesSplit(n_splits=5)  # always train on past, check on future

for name, X in options.items():
    actual, predicted, baseline = [], [], []
    for past, future in splitter.split(X):
        model = LogisticRegression(alpha=10, max_iter=1000)
        model.fit(X[past], y[past])
        actual.extend(y[future])
        predicted.extend(model.predict_proba(X[future])[:, 1])
        baseline.extend([y[past].mean()] * len(future))
    print(f"{name:18} log loss {log_loss(actual, predicted):.3f} "
          f"(baseline {log_loss(actual, baseline):.3f}) "
          f"AUC {roc_auc_score(actual, predicted):.3f}")