# W147 — Test registered passage cores for a shared reversal symmetry (Codex worker, GPT-6.2 Sol, 2026-12-03 17:59:29–18:24:37 UTC)

## Result

I tested the 18 registered passage pairs and eight fixed cross-atlas pairs for a shared glyph involution under reflection.  
None of the 52 tests qualified. All 29 unique intervals failed whole-window equality under reversal, and the half comparisons fell below the repeat floor.  
Matched reversal plants passed, and the literal-count reference gave qualifying hits a very small probability.  
Masking up to two reflected columns still yielded zero joint or individual fits.  
The result is limited to these atlas coordinates and the stated rules. Plaintext and other reversal constructions remain unresolved.

## Test as fixed before running

Protocol recorded at 2026-12-03T18:00:37Z, before opening corpus values or scoring symmetry. The input allowlist is the endpoint table in `notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md` and the derived `trigrams.csv` and `messages.json`. Use the atlas's zero-based half-open coordinates in `values[1:]` and natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Independently check the two derived transcriptions, the registration of all 18 forward maps and endpoint overlap. The corpus normalizer documents the reading and writes outside the work-item paths, so use its read-only helpers.

I2240-17 and its checker propose two distinct parameterized palindrome predicates. The atlas established forward equality partitions and registered flanks. W059 tested nonzero rotation of registered windows, W094 tested rotation across the boundaries, and W123 tested a fixed marker that reverses the next two positions in a halo. The targeted ledger and map search also found source/key reversal contracts and palindrome-themed encoder tests. The new comparison is self-reflection at each registered window, with a single involution on literal glyphs across two windows.

- Use the 18 same-core comparisons of both legs and the first eight lexically ordered unordered pairs of atlas IDs whose left-leg intervals are disjoint and come from different bodies. Use both modes in every comparison, for 52 fixed tests. Individual-leg results are descriptive. A body pair is the unordered set of the two scored slice bodies, including for a cross-atlas comparison.
- In half mode compare the first floor(width/2) cells to the reversed last floor(width/2) cells. In whole mode compare every cell to its reflection, including the fixed center in odd widths. A tested half needs at least two distinct repeated glyph types. For whole mode apply the same floor to the full tested sequence and also tabulate the stricter floor on its physical halves, so the two readings of the repeat condition remain visible.
- First test whether the aligned sequences have identical equality partitions. Check every position's prescribed arrow and its inverse under the involution rule. Reject incompatible assignments, including one glyph forced to occupy two different two-cycles or to be fixed and swapped. Unassigned glyphs may be fixed. The score is 1 only when both legs meet the mode's repeat floor and their union extends to an involution with at least two forced, distinct nonidentity swaps. Score 0 otherwise. Record ordinary bijections, single-leg involutions, joint conflicts and witnesses separately.
- For each of the 26 comparisons draw 1,999 accepted pairs. Shuffle each full slice's literal multiset uniformly with rejection of internal doubles. In each same-core pair, draw the left slice and apply its registered forward bijection to get the right slice. For each cross-atlas pair, draw the slices independently, preserving the literal shared-label set. Use one draw for both modes and reproducible streams seeded by 147224017 and the comparison number. Full-slice multiplicities are conditioned, and half-repeat eligibility is scored again on each draw. Use the inclusive upper tail p = (1 + number of reference scores at least the Eye score) / 2,000 and Holm adjustment over all 52 rows, including ineligible rows.
- A lead needs, within one mode, significant eligible witnesses at adjusted p ≤ .05 on at least two distinct physical body pairs. The witnesses on those two pairs must also extend to one involution. Report overlap, including exact endpoint aliases, and agreement under the stricter physical-half floor for whole hits. Zero qualifying joint compatibility with demonstrated synthetic opportunity gives NOTHING for the exact registered premise. Compatible but insufficient evidence gives UNCLEAR. A failed implementation check suspends grading until corrected and replayed.
- Verify equality partitions and literal arrows through a second implementation. Use matched positive reflections with at least two swaps and repeated types in the tested halves wherever the observed width and repeat budget allow, and half-only controls with a bijection that cannot extend to an involution. Preserve widths and multiplicity profiles in the controls, checking the same registered coupling where applicable. Report any geometry or multiplicity obstruction separately from a test failure.

Control implementation recorded at 2026-12-03T18:13:54Z after screening, before generating controls. Use the actual literal multisets and atlas coupling in all five support-positive rows. Reorder their mirror columns to obtain 16 fresh layouts per row. Generate 16 ordinary but non-involutive rich half fits for each same-core row with at least four repeat occurrences beyond first occurrences. Draw matched half histograms and assign a bijection within count classes, selecting only raw no-double layouts with a direct incompatibility. Also test 16 rich odd-center failures and 16 individually compatible but jointly conflicting whole fits from the supported P04 comparison. For each of the four whole support-positive comparisons, use 32 one-transposition damage controls on newly ordered whole plants. Grade them against exhaustive masking, classifying the minimum cost rather than assigning it from the nominal perturbation. Use seed 147413 and a cap of 4,096 proposals per requested layout. Record shortages and any placement caps.

### Follow-up 1 — Determine whether the references had opportunities

Fixed at 2026-12-03T18:05:25Z after the primary score and before the additional test. For each of the 52 rows, determine whether any arrangement can score 1 under the exact full-slice label counts, no doubles and coupled forward map of the primary reference. In odd widths exhaust every possible center label, coupling centers through the atlas map for same-core pairs. Remove center counts from the two mirror halves and require its fixed point in whole mode only. A candidate involution must preserve the residual count vector across both slices, and for coupled slices it must commute with the atlas map restricted to the remaining cells. Use component types of this directed partial bijection to certify forced fixed points and the maximum attainable swaps and half repeats. Any possible case requires an explicit no-double positional witness. If the count and graph constraints pass and the placement search caps, retain UNKNOWN for that case. Independently validate the support rule against exhaustive small no-double words and direct permutation witnesses. Also analyze a more tightly conditioned reference that shuffles separately within the observed halves, leaving the center unchanged. Report its exact support from the fixed repeat floor where that suffices. These are checks of conditional opportunity. The primary 52 tails and decision rule stay as recorded above.

Added at 2026-12-03T18:12:07Z, after the opportunity rows were known and before computing probability bounds. For every row whose primary support is possible or unknown, upper-bound the reference hit probability by counting layouts that can reflect each residual multiset after removing the center, allowing doubles and dropping the joint chart and repeat requirements in the numerator. The denominator is the exact count of no-double multiset layouts. Use the left-slice bound for coupled rows and the product for independent rows. Sum the resulting bounds over 1,999 draws per row to bound the expected number of hits. Validate both integer counts against explicit small multiset arrangements. This calculation diagnoses null sparsity.

Refinement fixed at 2026-12-03T18:19:27Z before the chart-aware count. Tighten this upper bound by retaining the common literal chart and any prescribed fixed centers in the numerator, still allowing doubles and omitting the swap and half-repeat floors. Sum over compatible exchanges of weighted paths and cycles, with exact arrangement counts for each type. Verify the resulting integer numerator by explicit small multiset enumeration in both modes and with both coupling rules.

### Follow-up 2 — Test a small number of damaged mirror columns

Fixed at 2026-12-03T18:09:28Z after the exact screen and initial support calculation, before evaluating any damaged-column setting. Use the same 26 comparisons in whole mode only. Test whether masking at most two reflected columns leaves a shared involution with at least two forced swaps and at least two repeated types on each retained leg. One column is two equally distant physical positions about the registered center. A mask applies to both copies at the same column for an atlas pair, or to one individual column at a time for cross-atlas pairs. Keep all odd centers and no other substitutions, offsets or width choices. Retained positions keep their original adjacency. Score 3, 2, 1 or 0 for minimum costs 0, 1, 2 or over 2. Compare the score to the saved 1,999 multiset draws and a second finite reference enumerating all no-double internal cyclic phases. Couple phases through the atlas map for same-core pairs and enumerate the phase product for cross-atlas pairs. Include phase zero and all phase ties in the exact phase tail. Apply Holm over all 26 rows within each reference. An exploratory damaged-reflection lead requires both adjusted tails at most .05 on two physical body pairs with compatible arrows. Independently enumerate every eye mask and verify the fast search on reference draws and damaged positive controls. No cost or threshold changes follow the outcome.

Descriptive check fixed at 2026-12-03T18:21:32Z before evaluating individual masks. Apply the same 0–2 mask menu to each unique physical interval in isolation. Count how many joint failures already occur at the individual shape stage, and whether any joint row has two individually admissible legs. No individual result enters the lead rule.

## What was run

Run with the system Python 3.9.6 and its standard library. The atlas and two derived inputs reproduce all 18 forward registrations. The independent physical read rebuilt 3,108 eye orientations into 1,036 trigrams and agreed with every CSV value and JSON value. Dropping the first value of each message leaves 1,027 body values. Input SHA-256 values are in the primary receipt.

| Script under `scripts/work/W147/` | Executed menu | Runtime |
| --- | --- | ---: |
| `screen.py` | 26 window pairs × 2 modes, 1,999 accepted draws per pair | 13.90 s |
| `replay.py` | 104 observed leg-mode checks and 103,948 reference-mode scores | 11.63 s |
| `opportunity.py` | Full-count and fixed-half reference support across 104 rows | 0.65 s |
| `audit_support.py` | 3,360 literal center choices and 192 small exhaustive cases | 7.63 s |
| `bounds.py` | Count-only bound and 52,652 enumerated arrangements across 216 small profiles | 2.06 s |
| `chart_bounds.py` | Chart-conditioned bound and 144 independent small numerator checks | 1.32 s |
| `damaged.py` | 4,727 joint and 3,168 individual Eye masks, 51,974 multiset draws and 6,090 phase pairs | 19.64 s |
| `controls.py` | 80 exact positive, 160 targeted distinction and rejection, and 128 damage layouts | 1.77 s |

Regenerate from the repository root with these commands. The primary draw stream shuffles whole slices with Python's `random.Random(147224017 * 100 + comparison_index)`, with indices starting at one. It made 93,356 shuffle proposals for 67,966 accepted independently drawn legs, yielding 51,974 pairs after forward coupling. The proposal cap is 19,990 shuffles per independent draw. The control seed is 147413. The small literal support and chart-count audit seeds are 1474132 and 147221.

```sh
mkdir -p results/work/W147 generated/work_W147
python3 -B scripts/work/W147/screen.py
python3 -B scripts/work/W147/replay.py
python3 -B scripts/work/W147/opportunity.py
python3 -B scripts/work/W147/audit_support.py
python3 -B scripts/work/W147/bounds.py
python3 -B scripts/work/W147/chart_bounds.py
python3 -B scripts/work/W147/damaged.py
python3 -B scripts/work/W147/controls.py
rm generated/work_W147/primary_draws.bin.gz
```

The temporary draw bank contains 2,904,547 uncompressed bytes, SHA-256 `fd9557683df2835664d848bc52297ba3bbd7336ded9212c3feee336cca8fa821`. It was removed after replay because the worktree exposes this generated path as untracked. The receipts total 192,504 bytes across eight JSON files. [Compact receipts](../../results/work/W147/)

## Results

### Exact registered reflections

| Outcome | Half versus reflected half | Whole versus reversal |
| --- | ---: | ---: |
| Fixed joint comparisons | 26 | 26 |
| Both legs met the mode's repeat floor | 0 | 26 |
| Both legs met the physical-half repeat floor | 0 | 0 |
| Both legs matched ordinary equality partitions | 2 | 0 |
| Both legs admitted one literal involution | 0 | 0 |
| Qualifying Eye comparisons | 0 | 0 |
| Qualifying full-count reference pairs | 0 / 51,974 | 0 / 51,974 |
| Inclusive raw and Holm-adjusted tails | 1 in every row | 1 in every row |

Only the four legs of P02 and P05 matched halves after general relabelling. Those halves had no internal repeated types and failed the involution rule. In the P02 left leg, 67 would have to swap with both 62 and 25. Every whole-window equality partition already failed before joining the charts. I inspected the four ordinary half fits and the five qualifying support witnesses as glyph constraints. The run produced no plaintext candidate. [Primary screen](../../results/work/W147/screen.json) · [Independent replay](../../results/work/W147/replay.json)

The 36 atlas endpoint occurrences represent 29 distinct intervals. Across distinct occurrences there are 74 intersecting pairs, nine of them exactly coincident. The atlas legs cover 363 physical body positions. The tested comparisons span 11 unordered body pairs. Of 123 cross-atlas candidates, the eight selected lexically are P01/P02 through P01/P09, all sharing the P01 left leg. They supply three additional body pairs and no independent replication of that leg. [Atlas passage table](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md) · [Overlap receipt](../../results/work/W147/screen.json)

### Reference opportunity and controls

| Reference law | Half support | Whole support |
| --- | ---: | ---: |
| Full-slice literal counts and registered coupling | 1 / 26 possible | 4 / 26 possible |
| Fixed observed literal counts in each half, center held | 0 / 26 possible | 0 / 26 possible |

P04 allowed half and whole hits in the primary reference. P02, P01/P04 and P01/P05 allowed whole hits only. There were 1,776 half-repeat-eligible draws spread across eight same-core comparisons. A qualifying chart needed more than that repeat floor. The proof uses the directed components of the active forward map. A legal involution preserves the two residual counts of each glyph and exchanges equal weighted paths or cycles. Within a directed cycle, a nonidentity involution can use a half-turn if the weights agree. Prescribing a fixed glyph fixes its component. Odd residual counts on fixed glyphs obstruct mirror pairing. A separate literal partner search agreed on all 3,360 center choices and all 150 centers that supported a witness. The fixed-half reference could never match the observed whole count vectors under exchange of left and right. [Reference support](../../results/work/W147/opportunity.json) · [Independent support audit](../../results/work/W147/support_audit.json)

The first arrangement bound put at most 0.571 expected hits across the 103,948 primary reference scores. Keeping the common chart and applicable fixed centers in the numerator tightened that bound to 0.0001125. The denominator counts no-double permutations exactly. The numerator still gives the symmetry every chance by allowing doubles and omitting the swap and half-repeat floors. The probability of any primary reference hit is therefore at most 0.0113% under the frozen shuffle law. The empty reference tail was expected under this conditioning. [Count-only bound](../../results/work/W147/bounds.json) · [Chart-conditioned bound](../../results/work/W147/chart_bounds.json)

All 80 matched positive layouts passed their designated mode. All 128 rich ordinary half fits with incompatible arrows were rejected, spanning six widths from 25 to 34. Sixteen rich P04 layouts passed the half test and failed at the fixed odd center in the whole test. Sixteen whole P04 controls reflected individually and failed the common chart. The controls preserve the exact width, literal multiplicities and, where applicable, the atlas forward map. [Controls](../../results/work/W147/controls.json)

### Damaged columns

Every joint and individual Eye mask was evaluated by exact enumeration as well as by the conflict search. Even with two masked columns none of the 26 joint comparisons or 29 individual intervals qualified. The 51,974 shuffled pairs and 6,090 legal phase pairs also yielded zero hits, so every adjusted tail was 1 under both laws. The fast search agreed with exhaustive masking on 416 reference pairs and on all 128 matched one-transposition controls. Those controls had 23 exact fits, 36 one-column repairs, 58 two-column repairs and 11 failures within the budget. The Eye obstruction already occurs within individual shapes at this damage budget. [Damaged-column screen](../../results/work/W147/damaged.json) · [Controls](../../results/work/W147/controls.json)

## Limits

The atlas was selected for forward shape agreement and includes overlapping and identical intervals. The reference laws are conditional on that catalogue and cannot estimate the prevalence of reflection in fresh windows. The fixed-half law is an exact support diagnostic. The finite phase law holds each slice's circular order and literal counts fixed.

The supported null cases are opportunities proved by explicit arrangements. Seven tiny placement cases were conservatively UNKNOWN for the constructive routine and resolved by brute force. No full-size support row or Eye comparison was UNKNOWN. An initial damage-screen launch stopped on Python 3.9's lack of `int.bit_count` before scoring. The portable replacement reproduced the frozen search.

This closes the stated exact reversal premise and the two-column masking variant on these intervals at the stated repeat and swap floors. Other centers, widths, representations and reversal mechanisms remain open. No key recovery or decryption was attempted.

## Next

None within this item's fixed premise. The exhaustive menus, independent replays, support certificates and matched controls leave no qualifying window to investigate. Further offsets, widths or larger masks would test different premises.

WORK_SUMMARY id=W147 verdict=NOTHING readable=no gate=none eye_data=yes minutes=25
