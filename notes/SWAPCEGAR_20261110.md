# SWAPCEGAR — step 1255, lane 2

**No increase over frozen 1253: both have k*=4 on this two-plant ladder.**
SWAPCEGAR certifies 2/2 at k=4, 1/2 at k=8, 0/2 at k=16, 0/2 at k=26; 1253 certifies
2/2 at k=4, 1/2 at k=8, 0/2 at k=16, 0/2 at k=26. No newly readable text appeared; the entire plaintext was supplied.
The full family's known-letter minimum remains **not established**. The cohort,
matched nulls, s=4 and unknown-B stages are ineligible and not run. Capped searches
remain UNKNOWN for family exclusion; no Eye run, SIGNAL or recovery-gate credit.

|Unknown swaps k|SWAPCEGAR: certified; inclusive seconds EN, FI|Frozen 1253: certified; inclusive seconds EN, FI|
|---:|---|---|
|4|2/2; 1.51, 1.10|2/2; 31.36, 0.13|
|8|1/2; 297.85, 1.24|1/2; 298.27, 1.57|
|16|0/2; 297.04, 300.14|0/2; 298.12, 298.11|
|26|0/2; 297.26, 299.72|0/2; 298.22, 298.12|

Failures are capped. Foreground cutoffs: FI SWAPCEGAR k=16: 300.14s including termination/reap; small inclusive overshoots
are termination overhead and no key is credited. Other failed calls return
their own CAPPED result before 300s.

The law is the unchanged 1250/1253 encoder: U_a(x)=B[T_a(x)], emit before update,
83 cards, A27 readers 3a, nine reset bodies/1,027 characters. Plants have exact
support 2; legal solutions allow identity or one swap; no no-double filter.
The fixed order is a through z; space is supplied at every k. Whole text, card
names q, B and all other swaps are supplied. **B supplied gives more than the
family allows.** Success is any legal key re-encrypting every body exactly,
checked by the inherited independent physical, pull and decode certifier.

NOVELTY1255: Unlike 1250's global residual CP-SAT and 1253's explicit first-hit
branching, incremental Glucose4 chooses support cells and retains exact simulation
nogoods across proposals. Each letter has zero or two true cells, using python-sat
sequential at-most-two plus no-singleton clauses. A missed endpoint fixes every
visited false cell and, whenever a swap is hit, both true support cells. Those two
cells force the whole swap by cardinality. Induction preserves the entire backward
path under these restrictions, so their negation is sound. Every mismatch is
batched; repeated occurrences share one swap. No optional strengthening is used.
This is repository-relative novelty. Freeze **2f0445e1a** was pushed before the
ladder plants; baseline engine bytes match **216b1e024** and remain unchanged.

Correctness passes ten full-size known-key plants/**10,270 characters**, 18 reduced
6–10-card sets/**22,152 complete keys**, exact enumerated solution-set agreement,
**1,817,655** antecedent/endpoint checks and **8,424** solution/clause checks.
Both injected reset/interior faults are rejected. Reuse audit proves all 14
encoder/generator/certifier functions identical to 1250/1253 apart from receipt names.

|k|SWAPCEGAR EN: rounds / distinct nogoods / mean length|FI: same metrics|
|---:|---|---|
|4|26 / 732 / 10.11|2 / 178 / 11.79|
|8|1 / 256 / 24.34|3 / 284 / 16.23|
|16|1 / 405 / 40.74|terminal counters lost|
|26|1 / 545 / 50.91|1 / 603 / 62.54|

English k=8/16/26 each simulates only the initial identity proposal, then spends
about 296s in CDCL seeking a second proposal; simulation takes .028/.044/.063s.
The support-cover clauses, rather than simulation speed, are the observed bottleneck.
Finnish k=8 uses only four of its eight unknown letters (a,d,e,h); English uses
all eight. The k*=4 result is conditional on this order and these two plants.
Foreground-killed terminal counters remain unavailable; `ANATOMY1255.json`
separately reproduces the deterministic first proposal without an endpoint-constrained
SAT call, never substituting it for missing totals.

Reserved before plants: PG75562 (*The Assassination Bureau, Ltd.*), PG75565
(*The man with a grouch*), Wikisource *Jumalien hämäryydessä* and *Kykenemätön*.
The 1253 provider-ID/title/linked Gutenberg–Runeberg alias audit includes 1254's
pushed reservation. It is not an exhaustive anthology census. Two English genre
preflight mistakes (PG75563/75564) were replaced before every plant; superseded
receipts are retained. Pinned A27-folded prose uses the inherited S3 projection:
patched prose, not untouched natural windows. The same EN/FI plants serve both
solvers at every k. Each rung's outputs are hash-sealed before answer files open;
this is procedural separation, not OS blinding.

Start **2026-11-10T12:41:25Z**; deadline **16:11:25Z**. Research/replay checkpoint
**2026-11-10T13:38:44.126837+00:00**, **3439.1 charged awake seconds** (UTC elapsed on the nonsleeping
Mac). Stage/call clocks and the ≥6 GiB launch floor pass. One single-thread solver
child at a time, at most two compute workers; every child is reaped.
Only public sources were fetched; no package install, Eye/private/
historical-answer input, forbidden generated directory, game/account, external
research post, other-process intervention, settings or power/event-log access.
Shared ledgers/maps are untouched by this step. Compact receipts:
`results/swapcegar_1255_20261110/`; ignored bulk: `generated/sc1255/`.
`sc1255_restore.py --fetch-sources` reproduces input/answer hashes without reading
retained answers; the bulk manifest gives commands, dependencies and seeds.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1255|SWAPCEGAR v1|B supplied, s=2, k=4/8/16/26; 83 cards/A27; space swap supplied|Not established; all 98–136 letters/body (1,027 total) supplied; no qualifying four-plant cohort|300s/call; conditional 600s cohort ineligible|

NEXT: Prove and add conditional forced-partner clauses to SWAPCEGAR on reduced exhaustive decks, then test fresh k=8 plants with B supplied.
