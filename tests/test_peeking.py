import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from peeking import RACE, first_true, load, luck, replay, safe_limit


def race(zs, exp="e", size=1000):
    k = np.arange(1, len(zs) + 1)
    n = k * size
    return pd.DataFrame({"experiment_id": exp, "variant_id": 1, "metric_id": 1, "count_c": n, "count_t": n,
                         "z": zs, "diff": np.array(zs) * np.sqrt(2 / n), "info": n / 2})


def test_win_that_fades_is_vanished_and_one_that_holds_is_not():
    r = replay(pd.concat([race([1, 2.5, 1], "fades"), race([1, 2.5, 3], "holds"), race([1, 1, 2.5], "late")]))
    r = r.set_index("experiment_id")
    assert r.early.to_dict() == {"fades": True, "holds": True, "late": False}
    assert r.vanished.to_dict() == {"fades": True, "holds": False, "late": False}


def test_flip_to_the_other_side_counts_as_vanished_in_either_direction():
    assert replay(race([2.5, 0, -2.5])).vanished_any[0]


def test_daily_reading_is_the_last_of_each_day(tmp_path):
    f = tmp_path / "a.csv"
    pd.DataFrame({"experiment_id": "e", "variant_id": 1, "metric_id": 1, "time_since_start": [0.5, 1.0, 1.5, 2.0],
                  "count_c": 100, "count_t": 100, "mean_c": 1.0, "mean_t": [1, 2, 3, 4.0],
                  "variance_c": 1.0, "variance_t": 1.0}).to_csv(f, index=False)
    d = load(f)
    assert d["day"].tolist() == [1, 2] and d["diff"].tolist() == [1, 3]


def test_luck_one_look_is_5_percent_daily_is_far_more_and_safe_rule_holds():
    one, daily, safe = luck(race([0.0] * 40), np.random.default_rng(1), runs=20000)
    assert abs(one - 0.05) < 0.006 and daily > 0.25 and safe < 0.05


def test_safe_limit_is_always_stricter():
    assert (safe_limit(np.arange(1, 50)) > 1.96).all()
