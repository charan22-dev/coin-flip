# Coin Flip

Was your A/B test winner real, or just a coin flip?

Status: Day 1 of 4 done. Next: real winners vs lucky ones.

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

## Run it

1. `get_data.command` downloads both datasets and checks them against published checksums.
2. `python src/load.py` loads them into DuckDB.
3. `python src/run_day1.py` prints Finding 1.
4. `pytest` runs the tests.

Data: Upworthy Research Archive (Matias et al., 2021) and ASOS Digital Experiments (Liu et al., 2021).
