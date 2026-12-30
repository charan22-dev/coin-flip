# Coin Flip

Was your A/B test winner real, or just a coin flip?

Status: Day 3 of 4 done. Next: the live app and one-page memo.

## Finding 1: when the traffic split broke

- 753 of 4,873 real tests (15.5%) failed the traffic-split check. About 5 would fail by chance.
- The search picked 24 Jun 2013 to 12 Jan 2014. The archive's authors published 25 Jun 2013 to 10 Jan 2014.
  The search works in whole weeks (Monday to Sunday), so this is the closest match it could give.
- In the published period 70.0% of tests fail. Outside it, 0.5% do.
- The search picks the same weeks with cut-offs of 0.05, 0.01, 0.001 and 0.0001.

The code never uses the published dates to search, but we had read them before writing it.

**Decision:** drop every test from the published period, including the 315 that passed the check.
They ran on the same faulty system, and passing only means no problem was detected.
The 18 failures outside the period are dropped too, leaving 3,805 tests.

## Finding 2: most "winners" are not proven

| Out of 100 tests | Planned rule | After correction |
|---|---|---|
| A hurried team would announce a winner | 69 | 67 |
| One version provably beats every other | **2.9** | **2.2** |

- **Luck alone is convincing.** With clicks dealt out at random, the hurried method still finds a winner in 26 of 100 tests.
- **Wins look about twice as big as they are.** Picking winners on half the viewers showed a typical lift of 72%.
  The other half showed 35%, and 19 in 100 of those winners were no better at all.
- **"Not proven" is not "no effect".** In about 36 of 100 tests the versions do differ. The data just cannot say which is best.
- **The tests were too small.** A typical version had 3,156 viewers and a 1.3% click rate, enough to reliably find only
  a lift of about 61%. Finding a 20% lift needs about 29,500 viewers per version.

**How we judged it:** the rules were committed before the run ([docs/day2-rules.md](docs/day2-rules.md)). One assumption in
them was wrong. The same file says what, how we noticed, and why the answer still holds.

## Finding 3: half of early wins vanish

We replayed 78 real ASOS experiments (381 races: one new version, one measure) as if a team looked every day
and stopped at the first good result.

- **58 of 113 early wins (51%) were gone by the end of the test.** The 95% range is 38% to 66%.
- **They stopped very early:** typically 13% of the way through.
- **Daily checking quadruples false alarms.** With no real difference, one look at the end is wrong 5% of the time. Daily looks: 21%.
- **A safer rule helps but is no cure.** A test built for daily checking cuts false alarms to 1%, yet 16 of its 53 early
  wins (30%) still vanished. Luck alone cannot explain that many. Some effects probably fade, or early readings were faulty.

**Checked against the paper:** our end-of-test results match Liu et al. (2021) on all four measures (26, 27, 25 and 27 significant).

**Limits:** "vanished" means no longer proven, not proven false. ASOS hides what each measure is, so we assume higher is better.
Letting bad results stop the test too gives 54%. Rules were committed before the run: [docs/day3-rules.md](docs/day3-rules.md).

## Run it

1. `get_data.command` downloads both datasets and checks them against published checksums.
2. `python src/load.py` loads them into DuckDB.
3. `python src/run_day1.py` prints Finding 1.
4. `python src/run_day2.py` (about 2 minutes) and `python src/day2_followup.py` print Finding 2.
5. `python src/run_day3.py` prints Finding 3.
6. `pytest` runs the tests.

Data: Upworthy Research Archive (Matias et al., 2021) and ASOS Digital Experiments (Liu et al., 2021).
