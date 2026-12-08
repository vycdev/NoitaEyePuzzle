# Step 2301 — Tier 1 rows for lane 1 to fold into notes/IDEAS.md

Gathering only; nothing was run. Full note: `notes/gather/GATHER_2301.md`; receipts:
`results/gather_2301_20261208/`. Counts: 24 sources / 19 information items / 6 ideas (none tested).
No readable text appeared and nothing in the step is a finding about the eyes.

**Summary (two sentences, plain English).** I finished reading the material that last step found but did not
open: an outside party's acceptance pages for seven unsolved ciphers, a reproduction harness's remaining case
files, four 2026 decipherment programmes' grading and audit documents, and the parts of three 2026 papers that
describe how their nulls are built. No readable text appeared; the useful result is a precise picture of what a
"two passages share a key" claim would have to show, and of how badly a short, flat-label corpus leaks and
under-powers at this size.

| id | idea | hypothesis, expected observation, test | result | one numerical line |
|---|---|---|---|---|
| I2301-1 | Shared-key label support | If one key serves both panels of a body, no label can occur in one panel only beyond frequency expectation. Test: count per body the labels confined to one panel, against a frequency-matched expectation. | NOTHING (Tier 1 test, unrun) | Proposed: the confined-label count and its expectation, per body |
| I2301-2 | Split-edge MI with the embargo | If the splits are maker unit edges, the split-edge mutual information survives removing every split-adjacent pair that occurs elsewhere in the body; if the windows are formulaic reuse it falls to the marginal baseline. Test: MI at and around the splits, before and after the embargo. | NOTHING (Tier 1 test, unrun) | Published attrition to expect: AUC 0.763→0.695, code gain 0.102→0.052 bits (2610.08861) |
| I2301-3 | Repeat families vs occurrences | If the excess is one repeated passage, counting families rather than occurrences removes most of it; the comparison must be a length-conditioned, frequency-matched grammar null. Test: both counts per body against that null. | NOTHING (Tier 1 test, unrun) | Published shape: 145 short repeats observed against 151 expected [129–174]; 34 long repeats against 8 (p=0.002) |
| I2301-4 | Marginal statistics are reproducible by a surrogate | A surrogate matching the marginal label distribution exactly and breaking only order should reproduce the label-count, entropy, singleton and repeat-marginal statistics, leaving only edge/split statistics to discriminate. Test: build the surrogate, compare. | NOTHING (Tier 1 test, unrun) | Context: at ~60–83 labels a single-sign matcher saturates (Linear B fails its own Greek gate at Z=0.503) |
| I2301-5 | Nominate the held-out body first | Pre-register one body (or panel) left out entirely; under a single family rule its repeat structure should fall inside the range predicted from the other eight. Test: fit on eight, predict the ninth. | NOTHING (Tier 1 test, unrun) | Published bar shape: ≥2 messages of the same date under one key; ≥10 aligned positions at p<0.001 |
| I2301-6 | Label 66 is two populations | The enrichment of the first glyph (label 66) should differ by about 3× between a panel's first row and its other rows, with at least one other label reversing sign. Test: split rows by class. | NOTHING (Tier 1 test, unrun) | Published analogue: line-start JSD 0.528 vs 0.179, pooled 0.203 concealing a 2.9× difference |

Notes for the fold: all six are unrun and earn no SIGNAL. Two further results from this step are method notes,
not ideas, and should not be promoted as rows: the "no power" versus "null" distinction, and the requirement to
name and count a multiple-comparison family before reporting a p.
