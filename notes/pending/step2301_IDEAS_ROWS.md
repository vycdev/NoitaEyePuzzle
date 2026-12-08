# Step 2301 — Tier 1 rows for lane 1 to fold into notes/IDEAS.md

Gathering only; nothing was run. Full note: `notes/gather/GATHER_2301.md`; receipts:
`results/gather_2301_20261208/`. Counts: 49 counted sources (50 rows, one a policy page noted-not-counted) /
53 information items / 10 ideas (none tested). No readable text appeared and nothing in the step is a finding
about the eyes.

**Summary (two sentences, plain English).** Two sittings read the material the previous step found but did not
open: an outside party's acceptance pages for unsolved ciphers and scripts, a reproduction harness's papers and
cases, four 2026 decipherment programmes' grading, audit and execution records, and the unread sections of three
2026 papers. No readable text appeared; the useful result is a precise picture of what a "two passages share a
key or a text" claim must show, and of the gates that have to be passed *before* such a claim is scored —
expressibility of the answer in the supply, demonstration on known answers, a measured minimum detectable
effect, and honest handling of near-copies and duplicate units.

| id | idea | hypothesis, expected observation, test | result | one numerical line |
|---|---|---|---|---|
| I2301-1 | Shared-key label support | If one key serves both panels of a body, no label can occur in one panel only beyond frequency expectation. Test: count per body the labels confined to one panel, against a frequency-matched expectation. | NOTHING (Tier 1 test, unrun) | Proposed: the confined-label count and its expectation, per body |
| I2301-2 | Split-edge MI with the embargo | If the splits are maker unit edges, the split-edge mutual information survives removing every split-adjacent pair that occurs elsewhere in the body; if the windows are formulaic reuse it falls to the marginal baseline. Test: MI at and around the splits, before and after the embargo. | NOTHING (Tier 1 test, unrun) | Published attrition to expect: AUC 0.763→0.695, code gain 0.102→0.052 bits (2610.08861) |
| I2301-3 | Repeat families vs occurrences | If the excess is one repeated passage, counting families rather than occurrences removes most of it; the comparison must be a length-conditioned, frequency-matched grammar null. Test: both counts per body against that null. | NOTHING (Tier 1 test, unrun) | Published shape: 145 short repeats observed against 151 expected [129–174]; 34 long repeats against 8 (p=0.002) |
| I2301-4 | Marginal statistics are reproducible by a surrogate | A surrogate matching the marginal label distribution exactly and breaking only order should reproduce the label-count, entropy, singleton and repeat-marginal statistics, leaving only edge/split statistics to discriminate. Test: build the surrogate, compare. | NOTHING (Tier 1 test, unrun) | Context: at ~60–83 labels a single-sign matcher saturates (Linear B fails its own Greek gate at Z=0.503) |
| I2301-5 | Nominate the held-out body first | Pre-register one body (or panel) left out entirely; under a single family rule its repeat structure should fall inside the range predicted from the other eight. Test: fit on eight, predict the ninth. | NOTHING (Tier 1 test, unrun) | Published bar shape: ≥2 messages of the same date under one key; ≥10 aligned positions at p<0.001 |
| I2301-6 | Label 66 is two populations | The enrichment of the first glyph (label 66) should differ by about 3× between a panel's first row and its other rows, with at least one other label reversing sign. Test: split rows by class. | NOTHING (Tier 1 test, unrun) | Published analogue: line-start JSD 0.528 vs 0.179, pooled 0.203 concealing a 2.9× difference |
| I2301-7 | The pairs certify a pairing, not a value list | If the aligned pairs are a set-level signal, few label correspondences recur across independent pairs. Test: take each matched correspondence and count the independent pairs it recurs in. | NOTHING (Tier 1 test, unrun) | Published shape: a passing 15-pair set recovered only 1–2.5 of 10 values |
| I2301-8 | Editorial splits must fail a boundary-transfer test | If the split marks are a transcriber's furniture, a boundary score trained on one body's splits will not transfer to another body's splits. Prediction: transfer at chance; a homologous corpus gives 0.510 on withheld parallel material. | NOTHING (Tier 1 test, unrun) | Bar shape: ≥3 lines or ≥15 signs with ≤10 % mismatches, target unnamed in the record, shuffled-line null |
| I2301-9 | A one-glyph header has no successor dependence | If the first glyph (label 66) is a fixed formula entry, its successor distribution equals its marginal; opener→closer structure appears only through the adjacent-sign chain. Test: MI(first, second) against a within-body label-preserving shuffle. | NOTHING (Tier 1 test, unrun) | Published analogue: "no opener–closer dependency beyond the adjacent-sign chain" (slot_novelty T3) |
| I2301-10 | The trial count is the number of window families | In small corpora, repeated impressions of one object were counted as independent units until merged (12 "hits" from one seal; 41 of 138 "new" texts counted twice). Test: merge aligned pairs by shared window and count families. | NOTHING (Tier 1 test, unrun) | Published attrition: a cross-group rho 0.474 falls to 0.27 when shared text families are dropped |

Notes for the fold: all ten are unrun and earn no SIGNAL. Several further results from this step are method
notes, not ideas, and should not be promoted as rows: the expressibility audit before thresholds are set; the
admissibility rule that a channel must recover known answers before it may be scored; the requirement to print a
minimum detectable effect before calling a failure an exclusion; the "no power" versus "null" distinction; and
the rule that near-copies and repeated units be merged before a count is treated as independent trials.
