# Step 2301 — Tier 1 rows for lane 1 to fold into notes/IDEAS.md

Gathering only; nothing was run. Full note: `notes/gather/GATHER_2301.md`; receipts:
`results/gather_2301_20261208/`. Counts after the third sitting: 63 counted sources (64 rows, two noted-not-counted) / 68 information items /
14 ideas (none tested). No readable text appeared and nothing in the step is a finding
about the eyes.

**Summary (two sentences, plain English).** Three sittings read the material the previous step found but did not
open: an outside party's acceptance pages for unsolved ciphers and scripts, a reproduction harness's papers and
cases, four 2026 decipherment programmes' grading, audit and execution records, the unread sections of three
2026 papers, and then three further target pages and eleven experiment folders of one of those programmes. No readable text appeared; the useful result is a precise picture of what a "two passages share a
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
| I2301-11 | A two-account claim is graded by exact closures | If two panels are two accounts of one total, one global rule must close both; the Linear A gate fixes integers, forbids per-record values, fits leave-one-record-out, and counts sections that close *exactly* against the best published baseline. | NOTHING (Tier 1 test, unrun) | Published analogue: ≥2 more sections closed than the baseline, no new failures, exact permutation distribution printed because N is small |
| I2301-12 | A value is a free parameter until a withheld one is recovered | Any reading that asserts values should recover a value withheld and named beforehand, confirmed on independent re-occurrences (Khitan p1 form). | NOTHING (Tier 1 test, unrun) | Published analogue: one value withheld, recovered from training clusters, ≥3 held-out confirmations, permutation p<0.01; claim capped at "candidate value" |
| I2301-13 | Class claims replicate per item, not pooled | A class defined on one body and pooled over the rest hides non-replicating members (detached signs: 3 of 5 replicate, all on the last line). | NOTHING (Tier 1 test, unrun) | Published shape: held-out 5 of 17 tokens against 0.09 expected (p=8e-9) at class level, M93 0/2 and M326 0/6 per sign |
| I2301-14 | The windows may be excerpts, not parallel passages | Containment of one occurrence in order inside the other's run separates abridgement from alignment; the null swaps the short text's core signs for others of the same frequency. | NOTHING (Tier 1 test, unrun) | Published shape: 51 % contained against 35.5 % null (95th pct 37.8 %), p=0.001; long repeats elsewhere "exist only as re-attestations" |

Notes for the fold: all fourteen are unrun and earn no SIGNAL. Several further results from this step are method
notes, not ideas, and should not be promoted as rows: the expressibility audit before thresholds are set; the
admissibility rule that a channel must recover known answers before it may be scored; the requirement to print a
minimum detectable effect before calling a failure an exclusion; the "no power" versus "null" distinction; and
the rule that near-copies and repeated units be merged before a count is treated as independent trials; a
pairing null's attainable minimum p at the realised k (0.083 at k ≤ 4 with one shared unit); a key having to be
worse on a generator's output than on the real text; a list-dependent p called a fragility when the effect size
holds; and a count gate's removals stated as "the association was never computed".
