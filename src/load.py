"""Load raw Upworthy data into DuckDB.

The archive's own "problem" flag is moved to a separate answer_key table,
so the traffic-split check cannot use it.
"""
import sys
import duckdb

FLAGS = ("problem", "randomization_imbalance_risk")


def load(csv="data/raw/upworthy_exploratory.csv", db="data/coinflip.duckdb"):
    con = duckdb.connect(db)
    con.execute("CREATE OR REPLACE TEMP TABLE raw AS SELECT * FROM read_csv_auto(?, sample_size=-1)", [csv])
    cols = [r[0] for r in con.execute("DESCRIBE raw").fetchall()]
    flag = next((c for c in FLAGS if c in cols), None)
    con.execute("""
        CREATE OR REPLACE TABLE arms AS
        SELECT clickability_test_id AS test_id,
               CAST(created_at AS TIMESTAMP) AS created_at,
               CAST(impressions AS BIGINT) AS impressions,
               CAST(clicks AS BIGINT) AS clicks,
               headline, eyecatcher_id
        FROM raw WHERE clickability_test_id IS NOT NULL""")
    con.execute("DROP TABLE IF EXISTS answer_key")
    if flag:
        con.execute(f"CREATE TABLE answer_key AS SELECT clickability_test_id AS test_id, "
                    f"max(CAST({flag} AS INT)) AS problem FROM raw "
                    f"WHERE clickability_test_id IS NOT NULL GROUP BY 1")
    return con, flag


if __name__ == "__main__":
    con, flag = load(*sys.argv[1:])
    # Row counts and data-quality checks only. No results are printed here.
    print(con.execute("""SELECT count(*) arms, count(DISTINCT test_id) tests,
        min(created_at) first_day, max(created_at) last_day,
        count(*) FILTER (impressions IS NULL OR impressions <= 0) no_impressions,
        count(*) FILTER (clicks > impressions) clicks_over_impressions FROM arms""").df().T)
    print("Answer key column:", flag or "not in this file (use the published dates)")
