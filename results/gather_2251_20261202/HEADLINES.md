# Step 2251 — the four plan headlines traced to their files

Repository `CptButtocks/NoitaEyes`, clone at `generated/gather2251/cptbuttocks`, commits
`7d7cfc6` (2026-02-04), `682b6d5` (2026-02-05), `1ebb59c` (2026-02-09). All quotes are from
the files as committed; no experiment was re-run.

## 1. 86 covered / 19 correct

Plan: `plans/deciphering-plan-2026-02-06b.md` (Rev 2), Phase 1 summary:
> "Side-specific bins increase overlap (avg 0.544�0.567) but bin constraints reduce decoding
> coverage (86 covered, 19 correct)."

File: `experiments/rowpair8-side-conditional-bins.md`, Results:
> "Side-specific global bin overlap (avg Jaccard): **0.544**
> Side-specific per-column bin overlap (avg Jaccard): **0.567**
> Bin-constrained decoding: covered **86**, correct **19**"

Verdict: exact. The mojibake arrow in the plan is the plan's own artefact, not a compression.

## 2. 98 covered / 53 correct and 110 covered / 51 correct

Plan: `plans/deciphering-plan-2026-02-06c.md` (Rev 3), Phase 1 summary:
> "Conditional digit mapping: bottom|top covered 98, correct 53; top|bottom covered 110,
> correct 51."

File: `experiments/rowpair8-digit-two-stage.md`, Results:
> "bottom | top: covered **98**, correct **53**
> top | bottom: covered **110**, correct **51**"

Verdict: exact, and both numbers come from the same run of the same script.

## 3. 114 covered / 24 correct

Plan: Rev 3, Phase 2 summary:
> "Adaptive scoring matches the baseline (covered 114, correct 24)."

File: `experiments/rowpair8-adaptive-constraints.md`, Results:
> "Adaptive scoring: pairs **8**, aligned **147**, covered **114**, correct **24**"

Verdict: exact. The same 114/24 (with the same pairs = 8, aligned = 147) is printed as the
baseline in:

- `rowpair8-length-bucket-decoding.md` — "Overall: pairs=8, aligned=147, covered=114, correct=24"
- `rowpair8-stateful-prevn.md` — same, for both prev2 and prev3
- `rowpair8-stateful-bucket-key.md` — same numbers, but 26 correct for the bucketed key
- `rowpair8-stateful-constrained.md` — same
- `rowpair8-column-substitution.md` — same, under "run position"
- `rowpair8-early-late-alignment.md` — the same total split as 16/54 + 8/60 = 24/114

So "the digit models do not beat the baseline" is a comparison against **one** decoder
configuration, evaluated repeatedly, not against a family.

## 4. Other plan claims checked while tracing (not headline numbers)

| plan claim | file | printed value |
| --- | --- | --- |
| "East-only mapping conflicts are high (54/93)" | `rowpair8-side-specific-models.md` | "conflicts: **54 / 93**" — exact |
| "Normalized bucket sweeps (3/4/5) show nearly identical accuracy (0.224–0.226)" | `rowpair8-normalized-bucket-sweep.md` | 26/115 = 0.226, 26/115 = 0.226, 26/116 = 0.224 — exact |
| "Digit overlap … top 0.328, bottom 0.360" | `rowpair8-digit-and-hybrid-constraints.md` | "top-digit avg Jaccard: **0.328**; bottom-digit avg Jaccard: **0.360**" — exact |
| "47 shared order-2 contexts; coverage rate 0.162; 132/165; 4.686" | `shared-order2-grammar.md` | all four values printed as stated |
| "Source vs engine messages match after removing line-break marker 5 (9/9/0)" | `data-audit.md` | "sourceCount 9, engineCount 9, mismatchCount 0" |
| "Early columns outperform late (16/54 vs 8/60)" | `rowpair8-early-late-alignment.md` | "early covered 54, correct 16; late covered 60, correct 8" |

## Where the plan text is wrong or loose (recorded, not counted)

- Rev 2's "0.544�0.567" is a mojibake arrow; the file prints two separate averages.
- `sources/Noita Eye Message Music.md` (Fryke's document, credited S2159-1) says "a=0" and
  "a=4" for the two note orderings; in the same document these mean the A-first and A-last
  orderings of "A, D, D#, E, G".
- The plans mark every phase "Completed (2026-02-05/06)" including the negative ones, which
  follows the repository's `AGENTS.md` rule ("If a hypothesis is proven false, add tests that
  confirm the negative result").
