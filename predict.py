"""Predict the finishing order of F1 races using only pre-race information.

For each test season the model is trained on earlier seasons only, then compared
to a simple baseline: everyone finishes where they start.

    python build_db.py
    python predict.py      # writes results/06_*.csv and index.html
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression

ROOT = Path(__file__).resolve().parent
FEATURES = ["grid", "quali_gap_pct", "driver_form", "team_form"]
TEST_SEASONS = [2022, 2023, 2024, 2025, 2026]


def load_features(con):
    df = pd.read_sql_query((ROOT / "sql" / "06_model_features.sql").read_text(), con)
    # No lap set, or a wrecked session: treat as 5% off pole.
    df["quali_gap_pct"] = df.quali_gap_pct.clip(upper=5).fillna(5)
    # New teams start with a below-average form, new drivers with their team's.
    df["team_form"] = df.team_form.fillna(14)
    df["driver_form"] = df.driver_form.fillna(df.team_form)
    return df


def add_predictions(df):
    """Train on every season before the test season, then rank each race."""
    parts, coefs = [], []
    for season in TEST_SEASONS:
        train, test = df[df.season < season], df[df.season == season].copy()
        model = LinearRegression().fit(train[FEATURES], train.result)
        test["score"] = model.predict(test[FEATURES])
        parts.append(test)
        coefs.append({"season": season, **dict(zip(FEATURES, model.coef_.round(3)))})
    out = pd.concat(parts).sort_values(["race_id", "score", "grid"])
    out["predicted"] = out.groupby("race_id").cumcount() + 1
    return out, pd.DataFrame(coefs)


def score(df, order):
    """Grade a predicted order. Average miss counts classified finishers only."""
    df = df.sort_values(["race_id", order])
    place = df.groupby("race_id").cumcount() + 1
    done = df[df.finish.notna()]
    miss = (done.groupby("race_id").cumcount() + 1
            - done.groupby("race_id").finish.rank()).abs()
    return {
        "races": df.race_id.nunique(),
        "winners": int((df.finish[place == 1] == 1).sum()),
        "podium": int((df.finish[place <= 3] <= 3).sum()),
        "avg_miss": round(miss.groupby(done.race_id).mean().mean(), 2),
    }


def main():
    con = sqlite3.connect(ROOT / "f1.db")
    pred, coefs = add_predictions(load_features(con))

    rows = []
    for season, g in [*pred.groupby("season"), ("All", pred)]:
        model, grid = score(g, "predicted"), score(g, "grid")
        rows.append({"season": season, "races": model["races"],
                     **{f"{k}_{who}": s[k] for k in ("winners", "podium", "avg_miss")
                        for who, s in (("model", model), ("grid", grid))}})
    card = pd.DataFrame(rows)
    card.to_csv(ROOT / "results" / "06_model_vs_grid.csv", index=False)
    coefs.to_csv(ROOT / "results" / "06_model_coefficients.csv", index=False)
    print(card.to_string(index=False), "\n\n", coefs.to_string(index=False), sep="")

    names = dict(con.execute("SELECT driver_id, name FROM drivers"))
    teams = dict(con.execute("SELECT constructor_id, name FROM constructors"))
    races = pd.read_sql_query("SELECT * FROM races", con).set_index("race_id")
    con.close()
    data = []
    for race_id, g in pred.groupby("race_id"):
        r = races.loc[race_id]
        data.append({
            "season": int(r.season), "round": int(r["round"]), "date": r.date,
            "name": r.grand_prix.replace("-", " ").title(),
            "rows": [[names[x.driver_id], teams[x.constructor_id],
                      "Pit" if x.pit_lane else int(x.grid),
                      int(x.finish) if pd.notna(x.finish) else x.status]
                     for x in g.sort_values("predicted").itertuples()]})
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    page = page.replace("__RACES__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    page = page.replace("__CARD__", card.astype(object).to_json(orient="records"))
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print("\nOpen index.html to browse the predictions.")


if __name__ == "__main__":
    main()
