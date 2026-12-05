# W381 — Check whether any glyph order makes the bodies zigzag (Codex worker, GPT-6.2 Sol, 2026-12-05 05:39:48–05:55:35 UTC)

## Result

No shared glyph ranking makes the nine Eye bodies strictly zigzag. All 512 uninterrupted phase vectors fail, and the certified row-restart proof covers all 2^43 phase vectors.
A twelve-glyph window in E3 suffices to rule out both versions. Two rows in E1 and W2 that each zigzag individually also require incompatible starts under a shared chart.
All 199 histogram-matched controls fail the uninterrupted test. The shortest Eye obstruction is ordinary among the adjacent-pair-preserving controls.
The exclusions apply to strict alternation in the two specified framings. The test yields no plaintext or new cipher signal.

## Test as fixed before running

Frozen at 2026-12-05 05:40:47 UTC before reading the derived payloads or computing the Eye result. Inputs are `data/derived/messages.json` and `data/derived/trigrams.csv`, with framing from `data/README.md` and `notes/EYE_FACTS.md` facts 1–2. Traverse E1,W1,E2,W2,E3,W3,E4,W4,E5. Drop exactly glyph index 0 from each panel. Use original row-pair membership and zero-based body positions. Require exact agreement on values and membership between JSON and CSV and audit the physical rows through `scripts/corpus.py`'s `triangles()` without invoking its write-producing CLI. The note, task scripts, results and generated directories named in the work order are the only owned write paths.

Prior overlap is I2237-20 in `notes/IDEAS.md` and its checked ruling in `notes/check/CHECK_2237.md`. The checked idea proposes alternating comparisons in a declared order. Fact 163's step 1998 tests clock-adjusted collisions in value orders. The other ledger hits concern block transposition, signed-difference codes or cyclic deck ranks. The targeted ledger and map searches found no previous all-orders test for strictly alternating body comparisons. W381 keeps the checked exact prediction and quantifies over every shared total order. Numeric ascending values supply a fixed chart for the first logged diagnostic, without assuming authorship.

1. **Fixed sorted chart.** Count ascents, descents, ties, successive comparison pairs that fail strict alternation, and minimum violated edges over the two starts of each segment. Log the uninterrupted chart first, and report the same diagnostic with native row-pair restarts. A segment passes only if every comparison alternates strictly.
2. **Uninterrupted menu.** Enumerate all 512 vectors, all nine bodies contributing every adjacent pair. A bit of 1 requires a rising first comparison and 0 a falling first comparison. At odd offsets invert the sign. Add each required direction as an edge from smaller to larger. Treat a repeated label as a loop. A vector passes exactly when the graph is acyclic. Use original comparison indices in every cycle and replay each topological witness against every literal comparison. Count all passing vectors, with reversal counted as its own vector.
3. **Native row-pair companion.** Use one start bit per retained row pair in natural order, zero comparison across a row-pair break, shared chart across all panels. Find a Boolean model consistent with the learned clauses. Orient all original comparisons and either emit a topological witness or find a directed cycle and forbid the exact conjunction of starts used by that cycle. Retain the original comparison identities. Stop with a witness, complete sign coverage by verified cycle clauses, or a cap. Use an independently checked Boolean split proof whose leaves each falsify a verified clause. Replay the uninterrupted proof for every individual vector and the row proof for complete assignment coverage, both from CSV. No change of framing, skipped glyphs, or approximate ranking.
4. **Controls.** Exhaust all five-label words of lengths 1–6, including repeats, against direct brute force over all 120 label orders. Also test every interior split of length 2–6 words as the native-restart analogue. Compare the literal oracle with graph decisions and check tiny cycle and topological witness certificates. Test the no-double ten-glyph control `0,1,3,4,1,2,3,4,2,0`, whose two starts give opposite directed triangles. Generate eight whole-body and eight row-restart shared-order plants with the Eye geometry, a seeded shuffled 83-label chart, and draws from its lower 41 and upper 42 ranks on alternating positions. Whole-body starts are seeded per panel. Restart starts are seeded per row except that the first two eligible rows of E1 carry the same increasing pair at opposite uninterrupted edge parities, forcing an uninterrupted contradiction. Use `random.Random` seeds `W381|continuous-plant|0..7` and `W381|row-plant|0..7`. Redraw panels with cross-row doubles before admit. Require whole-body positives to pass both variants and restart-specific positives to fail uninterrupted and pass row restart. Their supplied charts are also replayed. Generate 199 null packets with seeds `W381|body-null|0..198`. Independently uniformly shuffle each body, rejecting proposals with adjacent equal glyphs, keeping the panel multiset and lengths. Cap each panel draw at 100,000 proposals. Run the entire uninterrupted menu per packet.

A certificate accepted by independent replay is the feasibility rule. If no witness and coverage is complete, the stated family is exactly excluded, irrespective of how often the null also fails. A missing proof, sampling or computation cap, or failed required control yields UNCLEAR for the affected scope. For any positive uninterrupted result use the upper-tail add-one rank of the count of feasible vectors among the 199 matched controls, with a threshold of .05 for the one whole-menu statistic. A row-restart witness alone would show feasibility and would need its own calibrated comparison for SIGNAL. This structural test outputs inequalities and possible orders. There is no plaintext recovery or gate run. Reserve 600 of the 1,800 CPU seconds for independent checks and replays, leaving 1,200 CPU seconds for search and follow-ups.

### Follow-up 1 — Local witnesses and a matched adjacent-pair control

Fixed at 2026-12-05 05:46:23 UTC after the two whole-scope exclusions and before local analysis. Find the shortest contiguous window in each original body and native row pair that cannot zigzag in any chart. A fixed window may start either way, since changing its start reverses every edge and preserves whether a directed cycle exists. Use online reachability for all window starts. Report how many individual bodies/rows suffice to prove the exclusion, the shortest window per segment and every tied shortest witness. Independently validate the minima by testing every possible window of the reported minimum and immediately shorter lengths by removing zero-indegree vertices, and validate both orientations of every reported witness. A minimum length is certified only if all shorter windows pass by containment. The no-double triangle control and all five-label words of lengths 1–5 validate localization.

Use a stronger matched control for the two global minimum lengths. Within each native row, propose reversing the substring between two uniformly chosen distinct positions only when their labels match. Each move preserves the endpoints and the exact unordered adjacent-pair multiset of that row, so panel histograms, row breaks, and absence of doubles are preserved. Run 256 proposals per row from the Eyes to an anchor (`W381|pair-anchor`), then 199 independent 256-proposal-per-row branches (`W381|pair-null|0..198`) from that anchor. Each proposal is a symmetric involution, so under the uniform null on the connected set the observed branch and the 199 synthetic branches are exchangeable given the anchor. Record how much the branches move. Use the same shortest-window statistic under both uninterrupted and native framings, measured in glyphs with infinity for no obstruction. Report the two-sided equal-tail ranks, doubling the smaller inclusive add-one tail, then Bonferroni-adjust the two tests. These are diagnostics of exclusion strength against a more restricted null. An all-order exclusion remains a negative even if a diagnostic is extreme.

### Follow-up 2 — Direct parity proof and robustness to removing comparisons

Fixed at 2026-12-05 05:46:23 UTC before extracting this result. Two occurrences of the same unordered glyph pair must require the same low-to-high direction. From their signs and positional parities derive an XOR equation on the two segment starts, including the case of one segment compared with itself. For both original framings, use shortest paths between opposite parity states to look for the smallest inconsistent chain of these equations. Independently replay each original comparison and verify that adding the equations cancels every start and gives 0 = 1. Then greedily pack such chains, removing only the comparisons already used in a proof. This gives a certified lower bound on the number of busted comparisons in any chart and phases. Positions and phase parity stay fixed throughout. For uninterrupted bodies also enumerate all 512 sign vectors minimizing the total minority orientation count across unordered glyph pairs. This is the exact minimum when different pair directions are allowed to be mutually cyclic. Independently recompute the 512 values from per-pair bit columns. A three-row control with a triangle of relative-sign equations must contradict only when all three equations are active. A supplied-order chain must have no XOR conflict. The bounds diagnose how strong the exact exclusion is and do not estimate the error rate of another cipher family.

### Follow-up 3 — Test the shared-chart constraint apart from the one bad row

Fixed at 2026-12-05 05:50:38 UTC after the single-row census. Look for an inclusion-minimal certificate made solely of same-pair XOR equations linking individually admissible rows from different panels. Take a shortest chain of such equations and replay the literal comparisons, cancellation and absence of a shorter chain independently. Since 62 of the 199 adjacent-pair controls let each row zigzag individually, check the exact joint row-restart decision on the all-locally-admissible members of a fresh 199-branch cohort using the same 256-proposal kernel (`W381|cross-panel-anchor`, `W381|cross-panel-null|0..198`). Verify the eligibility and every joint witness or full coverage proof. Report the resulting conditional counts descriptively. This tests whether the shared-order requirement carries information beyond inspection of each row by itself.

Tighten the row-pair omission lower bound by exactly minimizing the sum of minority orientations over row phases, with a binary factor for each repeated unordered pair. Eliminate one phase at a time by minimizing both possible values while retaining the whole boundary table. Replay with an independent sum-of-majorities maximization in a different elimination order and verify the minimizing phase vector directly on the original comparisons. Both solvers must match exhaustive phase enumeration on 256 seeded small five-label panels with repeated glyphs and three to six rows. Treat the row-pair relaxation as UNKNOWN if either solver needs a table on more than 18 variables or reaches its fixed 180 or 80 CPU-second cap. The exact minimum here is a lower bound for a transitive shared chart.

Certificate-checker audit fixed at 2026-12-05 05:53:37 UTC. The five in-memory corruptions omit an uninterrupted decision, repeat an edge in a cycle, flip a learned clause's start in only one of its two rows, omit one final Boolean branch, and reverse a supplied topological order while keeping its start vector. Require the independent checker to reject all five.

## What was run

First fixed-chart log (2026-12-05 05:43:00 UTC), before the all-order trials. In sorted numeric order all nine bodies have violations, each with its first at body indices 1–3. There are 513 ascents, 505 descents, zero ties, and 333/1,009 violating triples. Choosing the better phase separately for each body still leaves 465/1,018 violated comparisons. With 43 native row pairs, there are 500 ascents, 484 descents, zero ties, and 310/941 violating triples, with a minimum 398/984 violated comparisons over row phases. See `results/work/W381/sorted.json`.

A loader guard initially checked for 66 at raw index 0 and stopped before the fixed-chart statistic. CSV and physical replay put 66 at raw index 1 in every panel. Raw index 0 is the per-panel frame and remains the only dropped glyph, as frozen. The first plant run also stopped on a Python version difference in bit counting. The rerun replaced that operation without changing the rule. `python` was absent from PATH, so the commands use the existing Python 3.9.6 with bytecode writes disabled.

Reproduction from the repository root, in order. The fixed-chart receipt was logged before the main search. All receipts are in `results/work/W381/`. The retained runs used about 220 CPU seconds, including 111 seconds for independent checks. No completed test hit a cap.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 scripts/work/W381/zigzag.py sorted --cpu-cap 20
python3 scripts/work/W381/zigzag.py search --cpu-cap 700
python3 scripts/work/W381/zigzag.py tiny --cpu-cap 150
python3 scripts/work/W381/verify.py big --cpu-cap 150
python3 scripts/work/W381/verify.py tiny --cpu-cap 300
python3 scripts/work/W381/obstructions.py --cpu-cap 250
python3 scripts/work/W381/verify_obstructions.py --cpu-cap 120
python3 scripts/work/W381/row_robustness.py --cpu-cap 180
python3 scripts/work/W381/verify_row.py --cpu-cap 80
```

## Results

### Whole-scope decisions and controls

| Framing | Comparisons | Starts | Eye result | Independent replay |
| --- | ---: | ---: | --- | --- |
| Uninterrupted | 1,018 | 512 | 0 feasible | Every vector has a replayed two-edge cycle. The independent pair-orientation test eliminates all 512 before transitive closure. |
| Native row-pair restart | 984 | 8,796,093,022,208 | 0 feasible | All 21 cycle clauses use two-edge cycles. The independently checked Boolean split tree covers every assignment. |

The eight continuous plants each admit exactly two uninterrupted starts, related by reversing the chart. The eight deliberate row-restart plants fail uninterrupted, and all 16 plants pass the row-restart test with witnessed orders. The verifier replayed all recovered witnesses and all 16 supplied orders. Both orientations of the odd-cycle control fail after passing the opposed-pair filter, so the transitive-closure route has a negative control that needs it. The five-label oracle agreed for 19,530 words and 92,775 word/split cases. It found 6,225 admissible words, 39,225 admissible split cases and 10,305 cases rescued by the split. All five deliberately corrupted proofs were rejected.

The 199 whole-body null packets took 7,008 panel proposals for 1,791 accepted shuffles, with 1–33 proposals per panel. Every accepted packet preserved the original panel histograms and absence of doubles. All 199 failed the full 512-start menu. The feasible-count upper tail is 200/200. No selected Eye output was available to read. The outputs were structural certificates and synthetic ranking witnesses.

### Follow-up 1 results

The first E3 row pair has the unique shortest obstruction in either framing. At zero-based body positions 5–16 inclusive it reads `2 60 29 40 78 47 60 75 67 71 60 2`. The comparisons beginning at positions 5 and 15 have the same phase parity and opposite literal pairs, `2,60` and `60,2`. One phase requires both `2 < 60` and `60 < 2`. Reversing the phase still requires both. Independent topological tests establish that no shorter window fails and confirm the local minima below. The same check matched all 3,905 five-label localization controls and the odd-cycle control.

| Body | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shortest impossible window, glyphs | None | 96 | 44 | 33 | 12 | 44 | 29 | 31 | 59 |

Eight of nine bodies and one of 43 row pairs are impossible even with an order chosen separately for that segment. All 199 pair-preserving branches were distinct. They changed a median 437 of 1,027 glyph positions (range 373–531) and 34 row pairs (range 28–38). The shortest obstruction score for both Eye framings has inclusive lower and upper ranks 102/200 and 145/200, with adjusted two-sided p=1. The native control had 62 packets with no locally impossible row. The uninterrupted control had at least one locally impossible body in every packet.

### Follow-ups 2 and 3 results

The disjoint XOR certificates force at least 51 violated comparisons uninterrupted and 23 with row restarts. They use 204 and 140 distinct original comparisons respectively. Independent optimization tightens the lower bounds to **52 of 1,018** and **24 of 984**. Each bound is exact if unordered pairs can be oriented independently. The row minimum was reproduced with both elimination orders, each with a maximum boundary table over 14 variables including the eliminated phase. Both matched exhaustive enumeration on all 256 tiny controls. Their minimizing phase vectors replay on the literal comparisons.

The smallest cross-panel certificate needs two equations. Both E1 native row pair 0 and W2 native row pair 2 are individually admissible. In E1 the ordered pair `(62,13)` occurs at row offset 3, and in W2 it occurs at offset 14. The parity difference requires opposite starts. The ordered pair `(66,62)` occurs at offsets 11 and 13, which require equal starts. These four comparisons alone rule out a shared chart even if the E3 obstruction is omitted. Independent checking confirmed both equations, cancellation, and minimality within the cross-panel pair-equation test.

In the fresh 199-branch pair-preserving cohort, 147 packets had a locally impossible row. Each of the remaining 52 had all 43 rows locally admissible, yet every joint proof still excluded a shared chart. This conditional control demonstrates how often the shared-order constraint rejects packets that pass the local screen in this matched orbit.

## Limits

The exact exclusions cover one fixed strict ranking over the 83 observed glyphs, with phase freedom only at body starts or native row-pair starts. Comparisons are in the orthodox trigram order after the one-glyph frame. The omission bounds hold for fixed positions and phases when individual comparisons may be discarded, and the exact optimum under transitivity remains undetermined. The matched shuffles are conditional on the specified margins or reversible-move orbit. They do not model an authored encoder. The structural test carries no recovery-gate credit.

## Next

None within the strict tests. Both framings have literal minimal obstructions, the cross-panel test isolates the effect of sharing a chart, and both matched controls show these failures are common. The work ended before the planned hour because continuing under the same prediction would repeat settled tests.

WORK_SUMMARY id=W381 verdict=NOTHING readable=no gate=none eye_data=yes minutes=16
