import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss, roc_auc_score

games = pd.read_csv("data/processed/games.csv")


def picks(column):
    return [set(map(int, text.split("|"))) for text in games[column]]


team1, team2 = picks("team1_picks"), picks("team2_picks")
heroes = sorted(set().union(*team1, *team2))

# One column per hero: +1 if team 1 picked it, -1 if team 2 did, otherwise 0
X = np.array([[int(h in a) - int(h in b) for h in heroes]
              for a, b in zip(team1, team2)])
y = games["team1_won"].to_numpy()

# Split by date: train on earlier games, test on later ones
dates = pd.to_datetime(games["date"])
cutoff = dates.sort_values().iloc[int(len(games) * 0.8)]
train = (dates < cutoff).to_numpy()
test = ~train

model = LogisticRegression(C=0.1, max_iter=1000)
model.fit(X[train], y[train])
model_prob = model.predict_proba(X[test])[:, 1]

# Baseline: ignore the draft and use how often team 1 won in training
base_prob = np.full(test.sum(), y[train].mean())

print("Cutoff date:", cutoff.date())
print("Train games:", train.sum(), "| Test games:", test.sum())

for name, prob in [("Baseline", base_prob), ("Draft model", model_prob)]:
    print(f"\n{name}")
    print("  Accuracy:", round(accuracy_score(y[test], prob >= 0.5), 3))
    print("  Log loss:", round(log_loss(y[test], prob), 3))
    print("  ROC AUC: ", round(roc_auc_score(y[test], prob), 3))