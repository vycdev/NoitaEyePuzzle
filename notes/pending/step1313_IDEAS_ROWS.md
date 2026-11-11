# Step 1313 — pending Tier 1 rows for lane 1

We gave the solver the complete practice messages: it found a matching key in all four cases with reader positions supplied and in none when it had to infer them. No new readable Eye text appeared; next, test joint reader and move repairs on fresh 43-card practice cases, starting with card names supplied.

|Date / step|Tier 1 hypothesis and test|Result / numerical scope|Receipts|
|---|---|---|---|
|2026-11-11 / 1313|Nonzero advance at prime deck size is absorbed by reader and card-coordinate relabeling.|CONTROL PASS: algebra plus 6/6 nine-message checks at 43/59, 6,162 characters, zero mismatches; 6/6 random-layout round trips and six rotations. No cipher SIGNAL.|notes/TCREADERS_20261111.md; results/tcreaders_1313_20261111/CORRECTNESS.json|
|2026-11-11 / 1313|The names-unknown 1283 annealer can infer reader positions at 43 cards.|UNCLEAR for general recovery; baseline 2/2 and clamped 2/2; whole-text supplied readers 4/4 versus unknown readers 0/4, each 3/27 readers up to rotation. Stages 2/3 and fresh nulls not run under the Stage 1 stop rule. No Eye fit or new validated tracked number.|notes/TCREADERS_20261111.md; results/tcreaders_1313_20261111/SUMMARY.json|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-11|1313|Legal annealing/LM, Hungarian names, exact rounding, variable readers|L1249, names and reader layout unknown, 43 cards|Not established: 0/4 with all 1027 supplied; development only|1200 s inclusive/call; at most two workers|
