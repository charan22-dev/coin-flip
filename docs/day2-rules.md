# Day 2 rules, written before looking at any click results

**Question:** out of 100 tests, how many have a real winner, not luck?

**Tests used:** the 3,805 left after Day 1. Versions of a test with the same headline and image are
merged, because the archive says viewers saw only those. Tests with one version left after merging
are kept aside as same-vs-same tests: they cannot have a real winner.

**Lucky-looking win (hurried team):** the version with the top click rate beats at least one other
version at p < 0.05, with no correction.

**Real winner (our rule):** the top version beats *every* other version. The p-value is the largest of
its pairwise p-values, then Benjamini-Hochberg at 5% across all tests. This is the number that scores
the guess. It counts winners we can prove, so it is a floor: small real effects are missed.

**Checks**
1. Same-vs-same tests: how often does each rule claim a win where none can exist?
2. Shuffle: hand each test's clicks out at random by viewers, 200 times, and count false wins.
3. Split: put viewers at random into halves A and B, 50 times. Pick wins using A, measure lift in B.
   Lift is the top version's click rate against all the others combined.
