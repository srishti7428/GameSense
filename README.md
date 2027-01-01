---
title: GameSense
emoji: 🎮
colorFrom: blue
colorTo: purple
sdk: static
app_file: index.html
pinned: false
---

# GameSense: Honor of Kings pro analytics

**[Try the live demo](https://huggingface.co/spaces/Srishti777/GameSense)**

<img width="1859" height="915" alt="GameSense dashboard showing Clash Lane win rates" src="https://github.com/user-attachments/assets/b4cb323e-9ae1-4cc8-9557-069f5b516b4a" />

A dashboard exploring professional (KPL) Honor of Kings matches:
role-based hero statistics, draft priorities and an experimental match estimate.

## Data
- 806 games from the 2026 KPL Summer Split and Grand Finals (data through 14 November 2026).
- Source: official KPL match data, collected via
  [KPL-BP-Studio](https://github.com/AsuraZr/Honor-of-Kings-KPL-BP-Studio).
- This repository includes summary tables and team ratings, not game-by-game records.
- One lane label was manually corrected (inferred from the hero's other games).

## Match model
Logistic regression on the difference in Elo ratings, using only earlier results.
Trained on 639 games before 10 October 2026 and tested on 167 later games.

| Later test games | Accuracy | Log loss | ROC AUC |
|---|---|---|---|
| Baseline | 0.605 | 0.683 | 0.500 |
| Draft-only model | 0.551 | 0.686 | 0.545 |
| Team strength model | 0.599 | 0.681 | 0.611 |

The strength model was chosen using time-ordered validation on training games only.
It was chosen after the draft-only model had been scored on the test games,
so the test is not completely untouched.

## Limitations
- The signal is weak: accuracy is no better than the baseline.
- Pro matches do not represent ranked play.
- Hero win rates show association, not cause.
- Some games have missing bans.
- Not suitable for betting or other high-stakes decisions.

## Reproduce
Download the source data, then rebuild the results:

```
pip install -r requirements.txt
git clone https://github.com/AsuraZr/Honor-of-Kings-KPL-BP-Studio.git data/raw/kpl-bp-studio
python src/prepare_data.py
python src/train_model.py
python src/build_public.py
python -m streamlit run app/streamlit_app.py
```

The source data is updated over time, so rebuilt numbers may differ.

## Disclaimer
Unofficial, non-commercial student project. Not affiliated with Tencent,
Honor of Kings or KPL.
