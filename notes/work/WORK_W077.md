# W077 — Measure Parker detection of one mislabelled transition (Codex worker, GPT-6.2 Sol, 2026-12-03 11:04:06–11:23:02 UTC)

## Result

The three local Parker checks caught 7 of 8 prescribed single-letter errors at dose 24, with zero rejections in 48 clean or relabelled controls across all doses.
All eight prescribed dose-24 replacements were outside the plants' six-letter alphabets. In two fresh within-alphabet sweeps at dose 24, the local checks caught 62.1% and 63.3%.
All 825 locally invisible errors in the fresh repair sweep also had alternative legal Parker keys that reproduced every disclosed transition.
In the worst case, 82 distinct original differences guarantee detection and 83 guarantee unique correction. A no-double packet at 82 differences had two exact single-row repairs.
The filter is qualified for supplied, charted transitions. Eye data, chart inference and plaintext recovery were outside the test.

## Test as fixed before running

Recorded at 2026-12-03 11:04:59 UTC. The input is eight fresh synthetic, 512-transition Parker feedback traces in a supplied common chart over `F83`. Reuse W013's quadratic orthomorphism constructor and positive trace sampling law. With `random.Random(20261203077)`, sample eight different ordered multiplier pairs from W013's 1,560 eligible pairs in lexicographic order. For each pair draw a uniform table shift, six distinct sorted letters, a uniform initial state and 512 independent choices from those letters. Omit W013's random draws used solely for its two negative arms. Produce `(s,b,t)` rows by `t=s+θ(b−s)` and carry `t` into the next state. Use no Eye data.

Take the shortest chronological prefix containing each of 12, 24 and 32 distinct true differences, retaining repeated differences. In each prefix change the letter at zero-based index `floor((length−1)/2)` to `(b+1) mod 83`. Keep its entering and exiting states and every other row. Run the same audit on the clean prefix and on that clean prefix with `11 × case_number mod 83` added to state, letter and output. All case numbers start at one. Replay those controls from the planted table with the corresponding chart shift. The fixed menu has eight cases, three doses and three arms, for 72 packets.

Use the W013 audit for equal differences `d=b−s` forcing equal increments `y=t−s`, and injectivity of `d→y` and `d→z` where `z=t−b`. Reject a packet if any condition fails. Independently compare every unordered raw-row pair using state, letter and output displacements. Verify per-condition conflict counts and replay the recorded first witnesses against physical row indices. Report all three doses and per-condition counts. The dose-24 screen qualifies as TOOL at six or more of eight single-error rejections and zero rejections across the 48 controls. A smaller dose-24 count with clean controls closes that qualification for this error law and is NOTHING. An unresolved control or replay discrepancy leaves it UNCLEAR. The other doses describe sensitivity. These are control counts under prescribed interventions with no population p-value or plaintext-recovery gate.

W013 checked systematic two-letter swaps and independent random moves, and explicitly proposed this single-row test. Targeted Parker, orthomorphism, idea-ID and wrong-letter searches in the ledger and research map located the algebra and prior proposals. The prefix-dose, single-row intervention is new to the located record. The 2246 audit explains why observed copy arrows alone do not supply attributed letter moves. [W013](WORK_W013.md), [W013 implementation](../../scripts/work/W013/qualify.py), [ideas ledger](../IDEAS.md), [research map](../../data/research-map.json), [2246 check](../check/CHECK_2246.md).

### Follow-up 1 — All error locations and letter choices

Recorded at 2026-12-03 11:07:31 UTC after the fixed screen and before running this follow-up. At the same three doses, enumerate every row and all 82 wrong field labels of the eight primary prefixes and 16 fresh W013 traces from seed `20261203177`. For each fresh trace generate a paired trace from the same key, six letters, start and chronological letter proposals. When a proposed letter would fix the current state, choose uniformly among the nonfixing ones via `random.Random(20261203178)`, in case and trace order. Also score the first-occurrence-only deduplication of each prefix. Each packet is used once per corruption, with the original packet as its paired control. Report the full 82-letter menu and the subset of five alternatives inside the six true letters. Keep these denominators separate from the primary benchmark.

For each trial predict the number of conflicting row pairs from the multiplicities of three Parker differences. Replay it independently from physical row-pair displacements, and cross-check one escaped and one detected example per available dose/cohort with W013's audit. Also compare the raw counts on one common additive shift of each packet, using the same fixed shift of 17. Count detection when at least one pair conflicts and unique location by pair incidence when at least two distinct neighbors conflict. With exactly one bad row a single edge implicates either endpoint. Split detection by whether the changed row's original difference appears elsewhere. For singleton differences give the exact uniform-distinct-occupancy baseline, where the other `K−1` values are sampled uniformly without replacement from 82. Use descriptive counts only. One replayed escape suffices to rule out universal local detection at that dose under the corresponding disclosed packet and letter menu. Treat a disagreement between routes as an audit failure.

### Follow-up 2 — Exact completion and one-row repair inside the known alphabet

Recorded at 2026-12-03 11:09:59 UTC. The field-rank benchmark used an out-of-alphabet replacement in all eight dose-24 cases. Generate 16 further W013 traces from seed `20261203277`, take only dose 24, and enumerate every row and all five wrong labels inside the six true letters. When the packet has a local conflict, intersect the endpoints of every conflicting pair and recheck all five alternate labels on each remaining suspect row. Local repair is unique only when exactly one row-and-letter pair survives. Verify each survivor against W013's audit. Independently search all row-and-letter alternatives on the first detected error, first ambiguous detected error and first undetected error in each case, in ascending row then replacement-letter order. Report comparative rates and whether the planted row and letter are present. The clean prefixes are zero-edit controls.

Run W013's exact orthomorphism completion on every locally unflagged corrupted packet in this fresh menu, every clean paired prefix, and the locally unflagged packets from the primary 24 errors. Give each call 4,096 visited nodes, with a 12-minute total computation cap for this follow-up. For the first ambiguous detected error per fresh case, also run completion on every local repair to test whether it resolves the ambiguity. For every SAT result replay all physical transitions with the completed key, prove that both full table columns are permutations, and check the altered attribution fails under the original key. A re-encrypting witness certifies a real ambiguity in the unrestricted Parker family. Independently corroborate any additional UNSAT using a spare minimum-domain DFS with the same per-call cap but reversed ordering and state represented as row/column masks. Require matching exhaustions for credit. A cap, missing coverage or uncorroborated exhaustion is UNKNOWN. A verified additional UNSAT demonstrates lift from exact completion, while zero supplies no such evidence in this menu. No new qualification threshold is attached to these complete finite counts.

### Follow-up 3 — Sharp detection guarantee near full coverage

Recorded at 2026-12-03 11:12:59 UTC. The coverage replay indicates that a singleton error at `d` is locally invisible exactly when two different clean differences are absent, `d′=d+h` and the unique `u` satisfying `θ(u)−u=θ(d)−d−h`. Test the resulting universal bound of 82 distinct original differences and whether it is tight even after exact completion. At coverage 81, build the locally invisible packet for each original difference and nonzero shift by omitting exactly `d′` and `u`. This fixes 80 clean assignments and one reassigned output. Enumerate the two remaining output orders independently of the closed-form three-position switch criterion. Check every such menu cell against both methods for eight fresh W013 full tables from seed `20261203377` and all 81 affine slopes `a=2..82` with zero constant. Audit the same methods against direct full-permutation comparisons at orders 3, 5 and 7. At coverage 82, prove that at least one of the two obstructing differences must be present. The proof applies also to repeated-row packets, where a second occurrence of the true difference gives a direct conflict.

An explicit legal alternative at 81 is sufficient to prove the bound sharp for unrestricted Parker, even when using exact completion. Attempt a stronger witness on the first exact nonlinear switch in case order, then ascending difference and shift. Shift the table's outputs by a constant so `θ(d′)=0`. Use letters `0`, `h` and the four smallest other ranks. Starting at the source for the erroneous row with true letter `0`, route between supplied cells by shortest directed paths under the true six moves, using ascending letters in breadth-first search and excluding fixed moves. Disclose the one chosen row for each of the 81 retained differences and leave any routing rows undisclosed. Verify the original chronological trace and both legal keys on the disclosed packet. This stronger witness requires that the changed letter is in the six-letter alphabet, all trace transitions change glyph, and all 81 disclosed transitions agree with the alternative key after the single edit. An unreachable required cell or absence of a switch leaves that construction unqualified.

### Follow-up 4 — Resolve capped completions with small key changes

Recorded at 2026-12-03 11:15:35 UTC. W013 completion is returning caps on some locally invisible errors, so use the known planted table as a witness construction aid. Test all primary and fresh `UNKNOWN` or `NOT_RUN` single-error packets from Follow-up 2, plus the first SAT packet per fresh case and every primary SAT packet as comparator controls. This is a fixed selection from the prior receipt, with no change to its classifications. For each trial keep every clean observed table cell fixed, put the original increment at the wrong difference, and seek a legal orthomorphism at Hamming distances 3 through 7 from the known original. A changed row consumes an original `y` owner and an original `z` owner, forcing both owners into the support. Branch over all assignments satisfying those ownership rules and the support limit. Cap at 50,000 total visits per packet and eight minutes overall. Validate minimal distances on 64 synthetic packets per field at orders 3, 5 and 7 using brute full orthomorphism enumeration and `random.Random(20261203477)`.

A full inverse-move replay of a distinct legal key resolves an exact-cover cap to certified ambiguity for the observed packet. Exhaustion without a witness only excludes distances up to seven and leaves unrestricted feasibility UNKNOWN. This follow-up compares ambiguity certificates and minimum support where resolved. It assumes the planted key is available to the witness builder.

### Follow-up 5 — Distinguish guaranteed detection from guaranteed correction

Recorded at 2026-12-03 11:18:07 UTC. Reuse the first legal three-position switch from Follow-up 3. Shift the table's outputs so the difference at the shifted-increment blocker has zero increment, omit just that difference, and retain the other 82. The two retained switched differences each admit a different reassignment under the alternative key. Change the reported letter only on the first of those rows and test whether the same packet then has two different single-row repairs under the two keys. Use the same shortest-path routing as Follow-up 3 with six allowed letters including both changed labels and zero. Require a no-double chronological plant, a local contradiction, and replayed exact repairs at different positions. Compare all six-letter single-row repairs using both the incidence filter and brute enumeration. Prove the universal correction bound at 83 from the minimum distance of three between legal orthomorphisms, with full-enumeration audits at 3, 5 and 7. A replayed 82-difference counterexample establishes sharpness, while a routing failure does not.

As a final adjudication of the three still-unresolved single-error packets, run the same support search through nine with up to 1,000,000 visits each. For the eight capped alternative repairs from Follow-up 2, run the independent 4,096-node completion routine once per repair. Re-encrypt any returned witness and preserve unsuccessful calls as UNKNOWN. Cap this follow-up at six minutes. No revised qualification rule.

## What was run

One Python 3.9.6 process per run, with `python3 -B` and the script paths below, using the standard library and the existing W013 routines. Every setting and seed is fixed above. No target, private or historical answer input was opened or hashed. No software was installed. The six compact receipts total about 458 kB.

| Stage | Script and receipt | Trials | Script runtime |
| --- | --- | ---: | ---: |
| Fixed screen | [screen.py](../../scripts/work/W077/screen.py), [screen.json](../../results/work/W077/screen.json) | 72 packets | 0.10 s |
| All-position sweep | [coverage.py](../../scripts/work/W077/coverage.py), [coverage.json](../../results/work/W077/coverage.json) | 490,442 field-label edits, including 29,905 within six letters | 4.41 s |
| Exact completion and repair | [repair.py](../../scripts/work/W077/repair.py), [repair.json](../../results/work/W077/repair.json) | 2,250 fresh errors, 16 clean exact controls, eight primary escapes and 69 selected repairs | 245.61 s |
| Detection bound | [bound.py](../../scripts/work/W077/bound.py), [bound.json](../../results/work/W077/bound.json) | 54,448 quadratic, 551,286 affine and 5,904 tiny menu cells | about 4 s |
| Small changes to capped keys | [trades.py](../../scripts/work/W077/trades.py), [trades.json](../../results/work/W077/trades.json) | 106 full-field packets and 192 tiny oracle tests | about 3 s |
| Correction bound and adjudication | [correction.py](../../scripts/work/W077/correction.py), [correction.json](../../results/work/W077/correction.json) | one routed correction example, three remaining single errors, eight capped repairs and three tiny key enumerations | 4.35 s |

## Results

### Fixed screen

The fixed rule qualifies as TOOL. Constraint columns can overlap within a packet. Indices in the receipts and examples are zero-based.

| Dose | Single-error packets rejected | Equal `d` with different `y` | Equal `y` with different `d` | Equal `z` with different `d` | Clean / relabelled rejections |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 2/8 | 0 | 2 | 0 | 0/8 each |
| 24 | 7/8 | 0 | 4 | 4 | 0/8 each |
| 32 | 7/8 | 3 | 5 | 4 | 0/8 each |

At dose 24, case 1 edits row 14 from `(74,51,44)` to `(74,52,44)`. Row 1, `(22,82,75)`, and the edited row both imply increment 53 at different differences. Case 8 edits row 11 from `(49,47,59)` to `(49,48,59)` and passes all three checks. A second legal Parker key reproduces all 24 of that case's disclosed transitions under the wrong label. All eight primary escapes across the three doses ultimately have verified alternative keys. The fixed rule uses the three algebraic tests without an alphabet-membership check.

### Coverage, location and repair

Each sweep counts every row against all field replacements, with a within-alphabet subset. Matched no-double traces changed 78 proposals to nonfixing letters. Their ordinary partners contained 97 fixed transitions over the 16 full traces.

| Cohort | Dose | Detection, all field labels | Detection, within six | Unique row by pair incidence, within six |
| --- | ---: | ---: | ---: | ---: |
| Primary | 12 | 3,207/8,610 | 201/525 | 48/525 |
| Primary | 24 | 11,688/18,614 | 691/1,135 | 328/1,135 |
| Primary | 32 | 20,150/26,404 | 1,221/1,610 | 682/1,610 |
| Fresh ordinary | 12 | 6,432/17,220 | 402/1,050 | 93/1,050 |
| Fresh ordinary | 24 | 23,148/36,900 | 1,397/2,250 | 569/2,250 |
| Fresh ordinary | 32 | 38,790/51,660 | 2,338/3,150 | 1,226/3,150 |
| Fresh no-double | 12 | 6,840/17,384 | 415/1,060 | 83/1,060 |
| Fresh no-double | 24 | 24,829/37,966 | 1,481/2,315 | 631/2,315 |
| Fresh no-double | 32 | 40,136/52,644 | 2,428/3,210 | 1,317/3,210 |

Let `C(d)` count occurrences of the true difference. An edit `b→b+h` preserves `y` and changes `d→d+h` and `z→z−h`. Let `u` be the original difference whose `z` equals the changed `z`. The number of conflicting row pairs is exactly `C(d)−1+C(d+h)+C(u)`. The three terms cover disjoint neighbor rows because `d`, `d+h` and `u` are distinct. All errors at repeated differences were detected. After deduplication, the primary field-label rates were 25.15%, 48.22% and 61.55%, compared with 25.17%, 48.48% and 61.61% under the uniform singleton null. The exact null detection probability is `1−(83−K)(82−K)/(82×81)` when the other `K−1` occupied differences are drawn uniformly. The raw displacement replay agreed for every enumerated edit and its translated counterpart.

On a further 16 fresh dose-24 prefixes, the six-letter repair screen found 1,425/2,250 errors, uniquely located 778 and gave a unique letter correction for 546. The known six-letter menu removes possible repairs that raw pair incidence alone permits. All 16 clean controls had exact completions. Among the 825 locally invisible errors, the original exact-cover run verified 743 alternative keys, capped on 82 and proved zero infeasibilities. Plant-guided searches found alternatives for 79 of the caps within seven changed key cells and the last three at minimum distance eight. This gives verified compatibility for all 825 altered packets. The three sorts of evidence are the local conflict graph, unrestricted exact-cover witnesses and near-original witnesses found with the original synthetic key supplied.

On the first ambiguous detected edit in each fresh case, exact replay ultimately verified 68 of 69 candidate repairs. At least one alternative to the planted correction was verified in each of the 16 cases. One additional candidate remains UNKNOWN after both search orders hit their node caps.

### Sharp worst-case bounds

With 82 distinct original differences, at most one difference is absent. A singleton error needs both `d+h` and `u` absent to avoid a conflict, so any single wrong letter is detected. If the true difference repeats, a clean occurrence of the original increment forces a conflict regardless of coverage.

At 81 original differences, hiding those two blockers leaves two unfilled entries in the alternative table. Using `d0=d`, `d1=d+h`, `d2=u` and `yi=θ(di)`, the only possible exact alternative cycles the outputs over those three cells. It exists precisely when `y2−d0=y1−d1`, with the last unused `z` fixed by the sum. Both residual orders were checked independently. The 81 affine slopes produced zero exact switches across 551,286 cells, and the eight nonlinear tables produced 1,107 across 54,448 cells. For affine `θ(d)=ad+c`, the switch condition reduces to `a²−a+1=0`. This would require an element of order six in `F83`, whose nonzero group has order 82.

The 81-difference witness uses `d=1`, `h=45` and blockers 46 and 22. Its chronological trace has 283 steps with no adjacent equal glyphs. The retained row `(82,0,61)` was changed to `(82,45,61)`, and both the original and altered 81-row packets replayed under the corresponding legal key. Routing rows were outside the disclosure. This makes 82 a sharp worst-case detection guarantee even if exact completion is used.

At 82 differences, the 286-step no-double correction witness gives one local conflict between disclosed indices 0 and 1. Its reported row 0 is `(82,45,23)` and row 1 is `(37,0,82)`. Either change row 0's letter from 45 to 0 under the original key, or change row 1's letter from 0 to 59 under the alternative key. Each repair replays all 82 disclosed rows exactly and the six-letter local menu has exactly these two repairs.

With 83 original differences, two one-error explanations would agree with at least 81 distinct true differences on the jointly unedited rows. Legal tables have Hamming distance at least three. A single changed output would violate the output permutation, and swapping two distinct outputs cannot preserve the two original `z` values at the same two distinct input positions. The two explanations therefore share one table, and it chooses a unique letter for each supplied state and output. Independent full enumeration gave minimum distances 3, 4 and 3 at orders 3, 5 and 7, respectively. A no-double trace can cover at most 82 differences because the increment permutation has exactly one zero.

A final read-back replay checked 942 saved key certificates across 26,753 physical transition cells using direct forward evaluation. The detection-bound and small-change receipts reproduced their data on rerun, excluding measured runtime. The six receipts occupy 457,526 bytes total.

## Limits

The trial rates are conditional on the supplied chart, six-letter sampling, quadratic planted keys, chronological prefixes and one altered letter. The alternatives range over all legal Parker tables. The absolute coverage bounds apply to the specified error model in any justified common chart. The near-complete witnesses disclose selected rows of chronological traces and certify only those rows. The synthetic key-guided witness search depends on access to the original key. One supplemental alternative repair remains UNKNOWN. The work produced no plaintext output or evidence about the Eye cipher.

The work ended below the hour after completing the fixed menu, resolving every locally invisible edit in the fresh repair sweep and establishing the sharp worst-case guarantees. Further draws in the same model would refine rates. Applying the filter to the puzzle would require independent evidence for a common chart and attributed transitions.

## Next

If independently justified letter-attributed transitions become available, test a fixed packet in a supplied common chart while retaining repeated observations, and replay every conflict and candidate repair. Allow 30–45 minutes once those inputs exist.

WORK_SUMMARY id=W077 verdict=TOOL readable=no gate=none eye_data=no minutes=19
