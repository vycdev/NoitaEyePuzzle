# W038 — Qualify cyclic Latin-square obstructions on partial moves (Codex worker, GPT-6.2 Sol, 2026-12-03 09:05:05–09:12:10 UTC)

## Result

The 48-cell test found a cyclic-isotope obstruction in two of eight legal Parker plants.
Complete moves gave a certificate in all eight, and the 24-cell test gave zero.
All eight cyclic controls passed at every disclosure level.
The middle dose fell short of the frozen six-of-eight threshold, so the verdict is `UNCLEAR`.
Applying the test to the Eye messages would first require independently established letter transitions.

## Test as fixed before running

Protocol recorded at 2026-12-03 09:06:41 UTC before generating test cases. The inputs are eight synthetic matched pairs of order-83 Latin squares, each disclosing true transitions for six supplied letters. The state, letter and output labels are integers 0–82. One case is one matched pair. The cyclic-isotope arm is the structure-matched control. [Queue](IDEA_QUEUE.md#w038--qualify-cyclic-latin-square-obstructions-on-partial-moves), [gather step 2246](../gather/GATHER_2246.md), [check 2246](../check/CHECK_2246.md).

**Plants.** Use Python `random.Random(20261203038)`. Enumerate the ordered pairs `(a_q,a_n)` with `2≤a_q,a_n≤82` in lexicographic order, retaining distinct multipliers with `a_q a_n` and `(a_q−1)(a_n−1)` nonzero squares mod 83. Exclude the eight W013 multiplier pairs `(39,62), (37,78), (43,46), (34,32), (70,30), (70,49), (20,47), (65,41)` to give fresh multiplier settings. Draw eight pairs without replacement, then for each in sample order draw a uniform shift `s`, independent uniform row, letter and output permutations `R,C,S` via `random.sample(range(83),83)` in that order, and a sorted uniform six-element sample of external letter labels. Define `θ(d)=s+a_q d` on nonzero squares, `θ(d)=s+a_n d` on nonsquares, and `θ(0)=s`. In the field chart the alternatives use `x+θ(b−x)` and the controls use `x+b`. Observe both through the same independent axis permutations in each matched pair, with external cell `(x,b)` evaluated at `(R[x],C[b])` and its result relabelled by `S`. Verify the orthomorphism and every row and column of each complete square. [W013 generator](WORK_W013.md), [generator code](../../scripts/work/W013/qualify.py).

**Disclosure.** Visit the six chosen letters in ascending order. For each, draw sorted, independently sampled subsets of 24 and 48 state rows without replacement using `random.sample`. Use those same subsets on both arms of the pair. The complete dose observes all 83 cells in each of the six moves. Only disclosed cells go into detection. The menu is two arms × eight cases × three doses = 48 packets, with 15 unordered letter pairs and two certificate forms per packet. Treat the forms as one union for the decision. Report counts for both forms, including the case-level results at each dose. The paired controls and exact certificate replay support the finite qualification without a population p-value.

**Certificates.** For each `b<c`, add the edge `M_c(x)→M_b(x)` for each state `x` disclosed in both moves. It is an edge of `M_b ∘ M_c⁻¹`. Record every observed closed cycle of length strictly below 83. In a cyclic isotope this ratio equals `S ∘ T_(C[b]−C[c]) ∘ S⁻¹`, where `T_d` adds `d` in the field. The nonzero translation is one 83-cycle, so a proper closed cycle cannot occur in any partial observation. Separately enumerate pairs of shared states for the exact 2×2 rectangle with outputs `u,v / v,u` and `u≠v`. Each rectangle is exactly a length-two ratio cycle, so the two forms share evidence. Also tabulate the expected number of visible proper cycles under each disclosure design by summing `[(k)_ℓ/(83)_ℓ]²` for full proper cycles of length `ℓ` in a case, with probability zero for `ℓ>k`. Each cycle needs those `ℓ` rows in both sampled letters. This is a descriptive expectation that allows dependent witnesses.

**Audits.** Before the main suite check all `(3!)³` independently permuted addition charts and all `2^9` disclosure masks per chart. At order 3 the expected ratio on each letter pair is a closed 3-cycle only when both columns are complete. Check a fixed order-5 Latin square with rows `01234 / 10342 / 23401 / 34120 / 42013`. Its first two columns on states 0 and 1 give an intercalate, and those columns on states 2, 3 and 4 give a standalone proper 3-cycle. Remove each of the required cells in turn and check that its witness disappears. Independently reconstruct the main squares from their parameters, replay every claimed ratio edge and rectangle using the exact disclosure masks, and compare the reported certificate sets with the full ratio cycles whose cells are all disclosed. Check the complete classification by normalizing each square to a loop at external cell `(0,0)` and testing associativity. A cyclic isotope normalizes to an associative translated addition law. An associative Latin loop of prime order is a cyclic group. Record the first associativity violation in each alternative as an independent noncyclic witness without filtering the sample.

**Decision rule.** With verified legal noncyclic alternatives, zero false rejections in the cyclic controls and a verified certificate at dose 48 in at least six of eight alternatives qualifies as `SIGNAL`. Complete-only results or any weaker partial result are `UNCLEAR`. If every alternative lacks a certificate even at complete disclosure, the verdict is `NOTHING` for discrimination against this sample. A false positive, failed verification or incomplete qualification leaves `UNCLEAR`. The fixed budget is the finite menu and audits above. This tests a supplied-transition diagnostic. The owner plaintext-recovery gate has status `none` and the input is entirely synthetic.

**Prior overlap.** Targeted searches of the ideas ledger and research map for `I2246-2`, `I2246-20`, intercalates, ratio cycles, orthomorphisms and cyclic isotopy locate the two unrun proposals. The 2246 checker establishes the obstruction algebra and distinguishes actual letter moves from the record's copy maps. W013 tests same-move Parker invariants and chart-based prediction. W038 instead measures the survival of two-move cyclic-isotope obstructions at fixed uniform disclosures and reuses the repository's permutation cycle and completion routines. [Ideas ledger](../IDEAS.md), [research map](../../data/research-map.json), [permutation routines](../../scripts/isomorph_sigma_deck_moves_20261024.py).

## What was run

Ran `python3 -B scripts/work/W038/qualify.py` at 09:10:21 UTC and `python3 -B scripts/work/W038/verify.py` at 09:10:30 UTC, sequentially on Python 3.9.6. The screen took 5.391 seconds, including 4.934 seconds for tiny controls and 0.457 seconds for the main suite. The independent replay took 1.194 seconds. There were 1,560 eligible ordered multiplier pairs, with 1,552 remaining after the W013 exclusion. The main run screened 48 disclosure packets, 14,880 disclosed cells in total counting repeated cells across doses, and 720 letter-pair disclosures. The pre-run SHA-256 of the fixed protocol section, including the following heading, was `13912cb3ab81ac718be44adb17b896336df511d950e8aacd7d3f355793163df4`. The two receipts total 134,136 bytes. [Screen](../../scripts/work/W038/qualify.py), [replay](../../scripts/work/W038/verify.py), [qualification receipt](../../results/work/W038/qualification.json), [verification receipt](../../results/work/W038/verification.json).

## Results

Counts are out of eight cases per arm and dose. An intercalate is already counted as a proper cycle of length two.

| Cells per letter | Shared rows per pair, range (mean) | Cyclic cases with either certificate | Parker cases with either certificate | Parker cases with intercalates | Parker proper cycles / intercalates |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 3–12 (6.93) | 0/8 | 0/8 | 0/8 | 0 / 0 |
| 48 | 23–33 (27.94) | 0/8 | 2/8 | 1/8 | 3 / 1 |
| 83 | 83 (83.00) | 0/8 | 8/8 | 1/8 | 450 / 30 |

| Parker case | Multipliers | Proper cycles at 48 | Proper cycles at 83 | Intercalates at 83 | Expected visible cycles at 48 |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | (52, 50) | 1 | 75 | 30 | 3.312071 |
| 2 | (31, 69) | 0 | 45 | 0 | 0.015855 |
| 3 | (67, 53) | 0 | 75 | 0 | 0.00000790 |
| 4 | (27, 65) | 2 | 75 | 0 | 1.231249 |
| 5 | (45, 13) | 0 | 45 | 0 | 0.00000000651 |
| 6 | (76, 34) | 0 | 45 | 0 | 0.169554 |
| 7 | (56, 14) | 0 | 45 | 0 | 0.00000777 |
| 8 | (71, 22) | 0 | 45 | 0 | 0.00000776 |

All three 48-cell witnesses were inspected. Case 1 used letters `(52,62)` at states `(11,34)`, which give output rows `(6,39)` and `(39,6)`. This is the intercalate and forces `6→39→6`. For case 4, letters `(19,76)` gave `23→44→43→23` from states `(68,61,21)` in edge order. Letters `(31,76)` gave `3→38→45→44→3` from `(65,46,73,61)`. All the listed states were disclosed for both letters in their pair. The expected total across the eight alternatives was 0.213 visible cycles at 24 and 4.729 at 48. Most of the expected 48-cell witnesses came from the two cases that produced certificates.

The order-3 control covered 216 charts, 110,592 chart-by-mask packets and 331,776 pair checks. It found exactly the 5,184 expected full 3-cycles, with zero proper cycles or intercalates. The order-5 fixture gave both expected witnesses, and all ten single-cell removals broke their corresponding witness. At order 83, every complete cyclic pair gave one 83-cycle. The independent replay verified all eight seed draws, 110,224 full Latin-square cells, all 720 letter-pair disclosures, 9,969 proper-cycle edges and 31 intercalates across the doses. It found an explicit associativity violation in each normalized Parker square and verified associativity for each cyclic control. All inputs and witnesses were synthetic.

## Limits

A proper cycle is a proof of incompatibility with cyclic isotopy at order 83 when the underlying letter moves and their shared input rows are established. With incomplete data, a quiet result leaves cyclic compatibility and alternative explanations open. Seven certified noncyclic Parker plants had zero intercalates even with complete moves, so an intercalate-only screen had less coverage in this sample. Detection rates apply to this eight-pair generator, six supplied letters and independent row masks. The work leaves letter attribution, the behavior under trajectory-shaped disclosures, and the Eye cipher family unknown. No plaintext was produced.

## Next

- Test shared state-row sampling on fresh plants at 48 and 64 cells per letter when querying true moves is possible. Shared rows would give each full cycle one sampling requirement across its two letters. Estimated cost 20 minutes.
- With three supplied letters, test whether two partial ratios force a noncommuting square using four observed edges. Complete ratios of a cyclic isotope commute, so this could expose violations without observing a whole cycle. Estimated cost 30 minutes.

WORK_SUMMARY id=W038 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=7
