# Step 1569 · NGRAMWALL

Zero-count letter pairs rejected 5 of 200 held-out English passages and 138 of 200 Finnish passages, above the 1% stop limit. They also ruled out both previously readable Finnish puzzles using the supplied letters alone, so the paired searches never launched.

| Step / tier | Hypothesis and check | Result |
| --- | --- | --- |
| 1569 / Tier 1 | Append zero-count bigrams or bigrams and trigrams to frozen 1549 E+P, with its unchanged C1 selector. Require at most 1% prose exclusions and an EN0 build below 3 GiB before a paired search. | **NGRAM-UNSAFE.** Stage 0 passed 60 exhaustive toy comparisons and both baseline keyed replays. Either order rejects 21/21 wrong English development texts, 798/798 wrong held-out FI0 texts and every exact text in those archives. Pairs alone reject all five evaluator keys. No new reads, paired searches or gate credit. [Report](../NGRAMWALL_20261121.md) |

**Tracked numbers** · L1249, floor readers, 29 cards, Eye geometry, untied, 330 known letters. Pairs added 110,089 EN0 clauses. English/Finnish holdout exclusion was 2.5%/69.0% for pairs and 86.5%/100% for triples, so neither order advanced.
