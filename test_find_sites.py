import numpy as np
import pandas as pd
import pytest

import find_sites as f
from prepare_data import distance_km


@pytest.fixture(scope="module")
def areas():
    return f.add_rent(f.score_areas())


def test_picks_follow_the_rules(areas):
    p = f.pick(areas)
    assert len(p) == 5
    assert (p.premium_cafes <= 2).all()
    assert not (p.rent > f.affordable_rent()).any()
    assert (p.score >= areas.score.quantile(0.8)).all()
    d = distance_km(p.lat, p.lon, p.lat, p.lon)
    assert d[~np.eye(5, dtype=bool)].min() >= 3


def test_saved_picks_match_a_fresh_run(areas):
    assert pd.read_csv(f.OUT / "five_picks.csv").area_id.tolist() == f.pick(areas).area_id.tolist()


def test_cafes_do_not_feed_the_score(areas):
    """Recalculate the score without cafes; it must match the one from SQL."""
    ranks = pd.DataFrame({c: (areas[c].rank(method="min") - 1) / (len(areas) - 1) for c in f.WEIGHTS})
    mine = sum(100 * w * ranks[c] for c, w in f.WEIGHTS.items())
    assert np.allclose(mine, areas.score, atol=0.051)


def test_weights_add_up():
    assert sum(f.WEIGHTS.values()) == pytest.approx(1)


def test_rent_maths():
    # 1,367 crore over 500 stores is 22.8 lakh a month; a fifth of that over 1,000 sq ft
    assert f.affordable_rent() == pytest.approx(455.7, abs=0.1)
    # at the highest affordable rent, a store needs exactly an average Starbucks's bills
    assert f.orders_per_day(f.affordable_rent()) == pytest.approx(1367e7 / 500 / 12 / 30 / 400)


def test_distance():
    assert distance_km([28.6], [77.2], [28.7], [77.2])[0, 0] == pytest.approx(11.12, abs=0.01)
