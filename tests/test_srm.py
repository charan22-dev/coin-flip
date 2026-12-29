import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from load import load
from srm import check_tests, find_broken_period


def fake(broken=None, tests=2000, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for t in range(tests):
        day = pd.Timestamp("2013-01-24") + pd.Timedelta(days=int(rng.integers(0, 800)))
        bad = broken and broken[0] <= day <= broken[1] and rng.random() < 0.4
        share = [0.31, 0.33, 0.36] if bad else [1 / 3] * 3
        for n in rng.multinomial(10000, share):
            rows.append((f"t{t}", day, int(n)))
    return pd.DataFrame(rows, columns=["test_id", "created_at", "impressions"])


def test_even_split_passes_and_uneven_fails():
    d = pd.Timestamp("2014-01-01")
    arms = pd.DataFrame({"test_id": ["ok", "ok", "bad", "bad"], "created_at": d,
                         "impressions": [5000, 5010, 5000, 5600]})
    assert check_tests(arms).set_index("test_id")["failed"].to_dict() == {"ok": False, "bad": True}


def test_single_arm_and_empty_arm_tests_are_skipped():
    arms = pd.DataFrame({"test_id": ["a", "b", "b"], "created_at": pd.Timestamp("2014-01-01"),
                         "impressions": [100, 0, 100]})
    assert len(check_tests(arms)) == 0


def test_healthy_data_rarely_fails():
    assert check_tests(fake())["failed"].mean() < 0.005


def test_finds_a_planted_broken_period():
    a, b = pd.Timestamp("2014-03-03"), pd.Timestamp("2014-08-31")
    r = find_broken_period(check_tests(fake((a, b))))
    assert abs((r["start"] - a).days) <= 14 and abs((r["end"] - b).days) <= 14


@pytest.mark.parametrize("col", ["problem", "randomization_imbalance_risk"])
def test_answer_key_is_kept_away_from_the_check(tmp_path, col):
    f = tmp_path / "x.csv"
    f.write_text("created_at,clickability_test_id,impressions,clicks,headline,eyecatcher_id," + col + "\n"
                 "2014-01-01 10:00:00,t1,100,5,A,i1,1\n2014-01-01 10:00:00,t1,110,6,B,i1,1\n")
    con, flag = load(str(f), str(tmp_path / "x.duckdb"))
    assert flag == col
    assert col not in [r[0] for r in con.execute("DESCRIBE arms").fetchall()]
    assert con.execute("SELECT * FROM answer_key").fetchall() == [("t1", 1)]
