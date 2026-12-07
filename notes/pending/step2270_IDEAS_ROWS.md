# Step 2270 — pending Tier 1 rows (lane 3)

Lane 3, 2026-12-07, step 2270, read-only gathering ("Where a copy changes exemplar: locating the
switch point, and whether it falls at a boundary"). Full note: `notes/gather/GATHER_2270.md`; receipts:
`results/gather_2270_20261207/receipts.md`. Lane 1 folds these into `notes/IDEAS.md`; this file is the
only pending file this step touched.

**Two-sentence summary.** I read eleven bodies on how editors and computational studies locate the
point where a hand-copied text changes exemplar, and found that the located switches are placed by
triangulating textual distribution, physical marks and accessories, with precision ranging from a
single character (two statistical peaks 22 apart in a 5,235-character matrix) down to an unanalysed
gap of seven chapters. The switches fall both at structural or physical boundaries and inside
continuous text — a quire join where the abandoned copy of sixteen verses survives beside its
replacement, and a single word replaced inside a verse — and no source read publishes a false-positive
rate for a *located* switch, only for the existence of one, so the record's I2267-3 prediction that
switches fall at clean physical points is not supported as a rule and is replaced here by an alignment
test.

Gathering mode: no test, script, score, simulation, fit, family narrowing or key was run; no Eye input
file was opened, hashed, searched or measured.

| # | Hypothesis | Test | Result | Numerical line |
| --- | --- | --- | --- | --- |
| G2270-1 | A switch of exemplar can be located to a single point by textual distribution alone. | Read the maximum chi-squared application to the Mahābhārata and record the peak and its spread. | **NOTHING** (record only) | D6/D5 peak at character 3735 (P = 1.5 × 10⁻⁸), D6/Dn1 at 3757 (P = 2.7 × 10⁻⁶): 22 apart in 5,235 |
| G2270-2 | The significance of a located breakpoint can be stated. | Read the significance calculation and its multiple-comparison correction. | **NOTHING** (record only) | 1 − 0.95^(1/64) = 8.014 × 10⁻⁴ for 32 manuscripts; tests existence, not position |
| G2270-3 | Physical marks alone identify a change of exemplar. | Read the handbook caution and the Trier worked case. | **NOTHING** (record only) | Trier f. 33v/34r: gathering end + hand change + explicit, "three different testimonies"; yet hand/ruling/parchment "often has other explanations" |
| G2270-4 | Exemplar switches fall at physical or structural boundaries. | Read five located switches in three traditions and classify where each falls. | **NOTHING** (record only, and a **correction to I2267-3**) | at boundaries: book (Split Gospels), sarga (Mahābhārata, bracketing char 3747), chapter (Egils saga 54/55), quire (Trier), six sheets (VL 22A); inside text: Mark 2:12–6:5, John 10:13 |
| G2270-5 | A change of hand and a change of exemplar can be told apart. | Read the Vaticanus alignment rule and the booklet counter-example. | **NOTHING** (record only) | 1,441 ektheses in 294 pages against 2 in the next 290, "across the books on both sides" → scribe; between-book changes → "mostly different exemplars" |
| G2270-6 | Computational segmentation validates on a known switch. | Read the evaluation thesis and the reference package paper. | **NOTHING** (record only) | algorithms could not "infer the sort of contamination" that "most philologists ... observe ... from the collation alone"; package: segmentation "outside the scope" |
| G2270-7 | A known-clean copying experiment produces no contamination-like signal. | Read the TASCFE corpus report for false positives on known truth. | **NOTHING** (record only) | a diacritic carried across versions "could seem very much like contamination" although the true graph is clean |
| G2270-8 | Exemplar shift is rare enough to be a special case. | Read the prevalence estimates for the *Commedia*. | **NOTHING** (record only) | "around 14%" successive, some 19% any contamination, and "possibly considerably lower than the actual number" |
| G2270-9 | A source change is proved by the manuscripts themselves, not inferred from a stemma. | Read the four *Parzival* cases (T, V, U, O) and record where each switch sits and what fixes it. | **NOTHING** (record only) | T: verses 157.25–158.10 copied at the third/fourth-quire join, first copy erased but legible; O: one word *vant*→*sach* at 388.15 |

**New ideas for `notes/IDEAS.md`** (lane 1 folds these; the full table with sources, predictions and
costs is in `notes/gather/GATHER_2270.md`, rows S2270-1…-11, F2270-1…-34, I2270-1…-10). All ten are
unrun predictions about the published windows or about how they were made; none needs a key.

- I2270-1 — The alignment test. For each East–West block boundary already in the record, ask whether
  it coincides with a structural feature already documented (a header, a reset, a change of reading
  direction, a panel edge) or cuts across one. Prediction: a boundary that cuts across a documented
  feature is a hand or format change, one that coincides is a candidate source change — and because
  2267 predicted the opposite, this test can refute it. 1 h, published maps only.
- I2270-2 — The two-signal rule. Require two independent classes of evidence before calling a message
  "mixed": a distributional signal plus a mark of another class. Prediction: far fewer blocks survive
  both than survive either, and only the survivors are worth reading as a second source. 1–2 h.
- I2270-3 — The per-segment affinity profile. Score every message against every other in each segment
  and record the range across segments rather than the mean, as Fischer's per-passage percentages do.
  Prediction: a mixed message shows a wide range (one manuscript runs 44.1–77.6% across passages)
  where a clean one is flat; the range screens, it does not locate. 2 h.
- I2270-4 — Seam marks. At each block boundary look for a seam: duplicated or restated material, an
  explicit end-formula, a correction, a siglum. Prediction: a copy that changed source often left a
  seam where the exemplars overlapped; a boundary with no seam and no accessory is more likely a hand
  change. 1 h.
- I2270-5 — The form-pair ratio step. Take two interchangeable forms in the glyph stream, compute their
  ratio segment by segment, and use the other messages as the baseline. Prediction: a source change
  produces a step the other messages do not share; a hand change produces a step that cuts across the
  content divisions. 2 h.
- I2270-6 — Detect by removal. Remove one message at a time, measure cross-message contradiction, and
  compare each drop with a permutation null over the nine. Prediction: a genuinely mixed message lowers
  contradiction more than any single removal should by chance. 2 h.
- I2270-8 — The apparatus-offset check. If the repeated windows carry an accessory that is itself
  numbered or positioned, check whether one group's copy of it is displaced by a fixed amount, as the
  exemplar of the Vulgate displaced several Eusebian section numbers by one verse. Prediction: a
  shared one-place-early displacement is a copied accident and marks descent, where a change of
  wording alone marks only a redaction. 1 h.
- I2270-7 — The reversibility check. For every proposed boundary, test the mirror hypothesis that the
  other side is the intruder. Prediction: without an external baseline most boundaries are reversible,
  and one that survives in a single direction is an artefact of the chosen base. 1 h.

- I2270-9 — The duplicate-passage seam. A source change made at a physical join can leave the
  abandoned attempt in place: the same short stretch copied twice, one copy erased or struck. Look for
  a short restatement overlapping a proposed boundary. Prediction: a boundary carrying a duplicated or
  partly erased restatement is a source seam; one with no duplication and no restatement is more
  likely a hand, layout or production change. 1 h.
- I2270-10 — The one-word retouch. A second exemplar can show as a single replaced symbol rather than
  a block; scan each window edge for a lone substitution where the neighbouring windows predict the
  other value. Prediction: a message edge corrected against a second source shows one disagreement
  with the rest of the aligned set while its neighbours do not. 2 h.

**Method note, for the ledger rather than an idea.** The record's I2267-3 predicted that exemplar
switches fall at physical boundaries. The bodies read at this step document several located switches
inside continuous text with no physical mark, and one at a quire join where the boundary is not what
proves the switch, so that prediction should be carried as a hypothesis to test in both directions,
not as a premise.
