# Day 3 rules, written before looking at any results

**Question:** if a team checks daily and stops at the first good result, how many of 100 wins vanish by the
end of the test?

**Data:** ASOS Digital Experiments: 78 experiments, 99 new versions against a control, 4 measures each. One
version on one measure is a "race". Races with missing variances throughout are left out.
Before writing this we looked only at layout: row counts, dates, gaps and group sizes. No outcomes.

**The team:** looks once a day (the last reading of each day). A win is the new version higher than control
at p < 0.05 (two-sided Welch-type z-test). They stop at the first win.

**Early win:** the first win comes before the final reading.
**Vanished:** at the final reading the new version is no longer higher at p < 0.05.
**Score for the guess:** vanished early wins / all early wins, with a 95% interval from resampling whole
experiments, since races in the same experiment move together.

**Also reported**
1. How much the win shrinks: final difference / difference on the day they stopped (median).
2. Either direction: the same count when "worse" results also stop the test. ASOS hides what each measure
   is, so we cannot be sure that higher is better.
3. Pure luck: 2,000 made-up races per real race, same readings and sizes, no true difference. How often does
   daily checking claim a win or loss, against one look at the end?
4. A safer rule for daily checking: a mixture sequential test (mSPRT family), tuned to the planned end of the
   test (phi = 8), run on the same real and made-up races.

**Checks**
- Outside: our end-of-test results on measure 1 should match the paper (Liu et al., 2021), where the t-test is
  significant in 26 of 99.
- Traffic split: ASOS does not say what split was planned. Main result uses every race. We repeat it without
  versions whose final split differs from 50/50 at p < 0.001, which may be broken or planned that way.

**Limit:** "vanished" means not proven at the end, not proven false.
