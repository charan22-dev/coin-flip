import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from winners import bh, judge, judge_all, lift, pair_p, shuffle, split

rng = np.random.default_rng(3)


def make(rates, n=4000):
    n = np.full(len(rates), n)
    return rng.binomial(n, rates), n


def test_pair_p_matches_known_value():
    # 200/1000 vs 250/1000: pooled z = 2.678, p = 0.0074
    assert abs(pair_p(200, 1000, 250, 1000) - 0.0074) < 0.0002


def test_zero_clicks_is_not_a_win():
    assert judge([0, 0], [100, 100])[1:] == (1.0, 1.0)


def test_bh_worked_example():
    assert bh([0.001, 0.008, 0.039, 0.041, 0.9]).tolist() == [True, True, False, False, False]


def test_lift():
    assert abs(lift([20, 10, 10], [100, 100, 100], 0) - 1.0) < 1e-9


def test_a_tie_at_the_top_is_not_a_real_winner():
    d = judge_all([(np.array([200, 199, 100]), np.array([4000] * 3))])
    assert d.hurried[0] and not d.real[0]


def test_no_real_difference_gives_almost_no_real_winners():
    d = judge_all([make([0.015] * 4) for _ in range(2000)])
    assert d.real.sum() <= 2 and d.hurried.mean() > 0.1


def test_finds_planted_winners_with_few_mistakes():
    truth = np.arange(2000) < 300
    d = judge_all([make([0.03, 0.015, 0.015] if w else [0.015] * 3) for w in truth])
    assert d.real[truth].mean() > 0.8
    assert (d.real & ~truth).sum() / d.real.sum() < 0.08


def test_split_and_shuffle_keep_totals():
    t = [make([0.02, 0.01, 0.03])]
    a, b = split(t, rng)
    assert (a[0][0] + b[0][0] == t[0][0]).all() and (a[0][1] + b[0][1] == t[0][1]).all()
    assert shuffle(t, rng)[0][0].sum() == t[0][0].sum()
