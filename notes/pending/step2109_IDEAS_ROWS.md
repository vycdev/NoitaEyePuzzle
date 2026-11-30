# Step 2109 · Tier 1 rows

P34 passed with 3 of 4 synthetic plants meeting the recovery rule and 4 of 4 controls keyless. The consistency pilot failed, with 10 of 10 one-mover plants and 8 of 10 matched shuffles reaching clock 30.

| Date | Step | Solver | Family and setting | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-30 | 2109 | rs2102-v1 arm A | P34, exact deck, advance and space site supplied, second site withheld | 0 | PASS, 3/4 certified, 3 exact, 4/4 controls keyless, 4/4 at full budget | 900 CPU s per case, 18 s naming reserve, one worker, 6,206.833 CPU s used |
| 2026-11-30 | 2109 | bf2107-v1 | Bank-free word-like opening consistency | 0 | FAIL, 10/10 Separator, 8/10 shuffle, 4/4 two-mover | 30 CPU s per sheet, one worker |

| Idea | Expected observation | Test | Result |
| --- | --- | --- | --- |
| 2109 / 1 · P34 | At least 3/4 planted reads with all four controls keyless | Previously sealed wires, unchanged race, all outputs sealed before evaluator | **SIGNAL**. 3/4 certified, 4/4 keyless. [Report](../P34GATE_20261130.md) |
| 2109 / 2 · Opening compatibility | Frozen word-like pattern search separates Separator16 openings from tree-preserving shuffles | 10 pairs, 4 report-only two-mover plants, then the puzzle only if separation holds | **NOTHING**. **10/10 Separator plants**, depth 30, 0 CPU caps. **8/10 matched shuffles**, depth 22–30, 2 CPU caps. **4/4 two-mover plants**, depth 30, 0 CPU caps. Stage 3 stayed closed because the pilot missed its separation bar. Eye glyph reads 0. [Report](../P34GATE_20261130.md) |

Research map · Link [step 2109](../P34GATE_20261130.md) to the step 2102 site-withheld race and 2107 bank-free prefix nodes. P34 PASS with 3/4 certified and 4/4 controls keyless. Opening pilot FAIL with 10/10 Separator plants and 8/10 shuffles at clock 30. Stage 3 stayed closed because the pilot missed its separation bar. Eye glyph reads 0.
