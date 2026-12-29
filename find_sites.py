"""Score Delhi, test the score, check the rent and pick five places for a premium cafe."""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from prepare_data import distance_km

HERE = Path(__file__).parent
DATA, OUT = HERE / "data", HERE / "results"
WALK_KM = 0.8

# --- rent maths ------------------------------------------------------------------------------
STARBUCKS_SALES = 1367e7      # Tata Starbucks sales, year to March 2026, rupees
STARBUCKS_STORES = 500        # "over 500 stores"
RENT_SHARE = 0.20             # upper end of the usual 15-20% of sales
STORE_SQ_FT = 1000            # my assumption
ORDER_VALUE = 400             # my assumption, rupees per bill before tax

# --- picking rules ---------------------------------------------------------------------------
PICKS, APART_KM, MAX_PREMIUM, TOP_SHARE = 5, 3.0, 2, 0.20
WEIGHTS = {"price_level": 0.30, "eating_out": 0.25, "shops": 0.20, "offices_hotels": 0.15, "metro": 0.10}


def score_areas():
    db = sqlite3.connect(":memory:")
    for t in ("areas", "places", "area_places"):
        pd.read_csv(DATA / f"{t}.csv").to_sql(t, db, index=False)
    db.executescript((HERE / "sql" / "score_areas.sql").read_text(encoding="utf8"))
    return pd.read_sql("SELECT * FROM area_scores ORDER BY area_id", db)


def add_rent(s):
    r = pd.read_csv(DATA / "market_rents.csv")
    d = distance_km(s.lat, s.lon, r.lat, r.lon)
    near, rent = d.argmin(1), ((r.rent_low + r.rent_high) / 2).to_numpy()
    close = d.min(1) <= WALK_KM
    return s.assign(rent_market=np.where(close, r.market.to_numpy()[near], ""),
                    rent=np.where(close, rent[near], np.nan))


def affordable_rent(size=STORE_SQ_FT):
    """Highest rent per sq ft a month an average Starbucks-sized business could carry."""
    return STARBUCKS_SALES / STARBUCKS_STORES / 12 * RENT_SHARE / size


def orders_per_day(rent, size=STORE_SQ_FT):
    return rent * size / RENT_SHARE / 30 / ORDER_VALUE


def test_score(s):
    """Do places near a real Third Wave store score higher than places without one?"""
    stores = pd.read_csv(DATA / "third_wave_stores.csv")
    d = distance_km(s.lat, s.lon, stores.lat, stores.lon)
    near = d.min(1) <= WALK_KM
    busy = s.eating_out + s.shops + s.offices_hotels
    rows = [("My score", s.score), ("Restaurants only", s.eating_out),
            ("Counting everything on the map", busy), ("Price level only", s.price_level),
            ("People living there", s.people_per_sq_km)]
    out = pd.DataFrame([(n, round(roc_auc_score(near, v), 3)) for n, v in rows], columns=["measure", "result"])
    closest = d.argmin(0)
    beats = [round((s.score < s.score.iloc[i]).mean() * 100) for i in closest]
    stores = stores.assign(score=s.score.to_numpy()[closest], better_than_pct_of_areas=beats, km=d.min(0).round(2))
    return out, stores.sort_values("score", ascending=False)


def pick(s, score=None, apart=APART_KM, max_premium=MAX_PREMIUM, max_rent=None, n=PICKS):
    """Best score first, skipping places that break a rule or sit too close to one already picked."""
    score = s.score if score is None else score
    max_rent = affordable_rent() if max_rent is None else max_rent
    ok = (score >= score.quantile(1 - TOP_SHARE)) & (s.premium_cafes <= max_premium) & ~(s.rent > max_rent)
    left, chosen = s[ok].assign(rank_by=score[ok]).sort_values(["rank_by", "area_id"], ascending=[False, True]), []
    while len(left) and len(chosen) < n:
        top = left.iloc[0]
        chosen.append(int(top.area_id))
        left = left[distance_km(left.lat, left.lon, [top.lat], [top.lon])[:, 0] >= apart]
    return s.set_index("area_id").loc[chosen].reset_index()


def stress_test(s, picks, runs=1000):
    """Change the weights and rules at random; how often does each pick (or a spot within 1 km) survive?"""
    rng, hits = np.random.default_rng(7), np.zeros(len(picks))
    ranks = pd.DataFrame({c: (s[c].rank(method="min") - 1) / (len(s) - 1) for c in WEIGHTS})
    others = {}
    for _ in range(runs):
        w = np.array(list(WEIGHTS.values())) * rng.uniform(0.5, 1.5, len(WEIGHTS))
        trial = pick(s, 100 * ranks @ (w / w.sum()), rng.choice([2.0, 3.0, 4.0]), rng.choice([1, 2, 3]),
                     affordable_rent(rng.choice([800, 1000, 1200])))
        close = distance_km(picks.lat, picks.lon, trial.lat, trial.lon) <= 1.0
        hits += close.any(1)
        for a in trial.area_id[~close.any(0)]:
            others[a] = others.get(a, 0) + 1
    return hits / runs, pd.Series(others).sort_values(ascending=False) / runs


def main():
    OUT.mkdir(exist_ok=True)
    s = add_rent(score_areas())
    tests, stores = test_score(s)
    picks = pick(s)
    survive, others = stress_test(s, picks)
    picks["picked_again_pct"] = (survive * 100).round(0)
    rents = pd.read_csv(DATA / "market_rents.csv")
    mid = (rents.rent_low + rents.rent_high) / 2
    rents = rents.assign(rent=mid, orders_per_day=orders_per_day(mid).round(0),
                         times_average=(mid / affordable_rent()).round(2)).drop(columns=["lat", "lon"])
    s.to_csv(OUT / "all_areas.csv", index=False)
    picks.to_csv(OUT / "five_picks.csv", index=False)
    tests.to_csv(OUT / "score_test.csv", index=False)
    stores.to_csv(OUT / "third_wave_check.csv", index=False)
    rents.to_csv(OUT / "rent_check.csv", index=False)
    print(f"{len(s)} areas scored; affordable rent about Rs {affordable_rent():.0f} per sq ft a month")
    for t in (tests, picks, rents.drop(columns=["source", "period"]), stores.drop(columns=["source", "precision"])):
        print("\n" + t.to_string(index=False))
    print("\nMost common replacements\n" + others.head(8).to_string())


if __name__ == "__main__":
    main()
