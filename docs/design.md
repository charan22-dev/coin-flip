# Coin Flip: design (29 Dec 2026)

**Question:** which A/B test "winners" should a company not have trusted?

**User:** a product or marketing team about to ship a winning variant.

**Data:** Upworthy exploratory set (public, per-arm viewers and clicks) and ASOS Digital
Experiments (78 experiments, results over time). Confirmatory Upworthy data is not used:
the archive's site describes it as restricted, although OSF lists the file publicly.

**Approaches considered**
1. Audit thousands of real tests, then ship the checks as a tool (chosen).
2. Cookie Cats game test: easy, but a common Kaggle project.
3. Simulated experiment only: known truth, but no real company. Used here just for code tests.

**Parts:** (1) traffic-split check, (2) real vs lucky winners, (3) early-stopping replay on ASOS,
(4) Streamlit app returning Ship / Don't ship / Can't trust, README and one-page memo.

**Outside proof:** Upworthy's authors published the period when randomization likely broke
(25 Jun 2013 to 10 Jan 2014). The search never sees that flag or those dates.
We had read the dates before writing the code, so the *algorithm* is blind, not the authors.

**Limits:** clicks, not sales. ASOS hides what was tested. No money-saved claim.
