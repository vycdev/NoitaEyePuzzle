# Opened copy-tie audit

Count distinct opened ciphertexts. The audit covers the four 1544 plants archived
with keys in 1561 and blind tie evidence in 1553, the four 1554 plants, the four
1558 plants reused in 1561, and 1560 EN0 and EN1. These are the 1560 roots with
stored blind tie files. The 1547 archives used oracle ties, and the other two
1560 roots have no stored blind tie files. The 1561 duplicates add no new roots.
Use the four 1553, four 1554, four 1558 and one 1560 archived matched shuffles.
Read 1560 input copies from local storage after verifying the pinned bytes.

Replay the stored 1558 and 1560 deterministic repair lists. Rerun the 1558
deterministic list on the 1544 and 1554 packets and on shuffles that lack it.
Compare the older time-capped lists where available. Use the intersection of
the closures of each listed repair, with the four-cell trim applied before
closure. A capped list certifies support only over its listed repairs.

Divide by alternating label assignments across the cohorts, with split
membership fixed in the script. Measure the baseline and examine the training
half first. For each candidate, raise the minimum edge distance within the
fixed menu and recompute all closures. The second candidate family also
requires each retained direct edge to survive every listed repair. Pick one
recipe per family by minimizing training key exclusions, maximizing retained
true pairs, then choosing the smallest trim. Save the recipe before evaluating
held-out cases. All inputs were previously opened and the holdout controls
which cases drive the choice.

Verify untied SAT and run the frozen E+P formula with the supplied deck and
move rows for the baseline, the answer-side minimum deletion where needed,
and the two frozen holdout revisions. For each exclusion, all implied pairs
connecting different planted letters must go. Splitting each class by
planted letter retains every other equality and provides the SAT witness.
Report direct window support, nearest edges and listed repair support for
the false pairs. Shuffles have no planted plaintext. Report their pair
counts, conflicts with known prefix letters, and compatibility with the
original plant text and key as separate diagnostics.
