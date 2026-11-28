# Trimmed Eye windows · Step 2013

With 1,200 CPU seconds per sheet, the frozen step 2011 model found checked
solutions for **0 of 4** fresh practice sheets. The implication gate was
skipped. Both 600-second Eye checks capped with feasibility unresolved.
No readable text appeared.

## Intake and window repair

Both solver binary hashes, all 31 source pins and the 12 archived seed bundles
matched step 2011. The Eye window packet matched its archived release hash.
The four-glyph trim left 269 unique aligned pairs, with conflicts in the
E4/W4 offset +3 and E4/E5 offset +1 unions. Composing charts also found
contradictions. One same-position chain through E3 and E4 would identify
glyphs 70 and 75 on E5 at clock 76.

I kept one contiguous span for each of the 18 original window IDs. The
endpoint repair favored the fewest unique pairs lost at each step. It
dropped 23 unique pairs, leaving **246**. All 18 spans, all 12
same-alignment unions and the composed charts passed injectivity checks.
Four archived keys reproduced all the retained arrows and all **5,976**
map entries. The receipt records the clock pairs removed
at each step. [Intake and exact trims](../results/windowimply_2013_20261128/STAGE0.json)

The freeze was pushed before drawing four fresh zero-double plants on the
same repaired geometry and opening tree. The true key passed physical
replay at all six rungs on every sheet and the full pinned SAT check.
English plants use 1–12-letter words and Finnish plants use 1–16-letter
words. Each blind search received 1,200 CPU seconds under its own word
limit. [Protocol](../results/windowimply_2013_20261128/FREEZE.json) ·
[Practice packets and true-key checks](../results/windowimply_2013_20261128/PACKETS.json)

## Blind practice

All **four plants capped at every rung**. The final rung alone received
956.5–964.6 CPU seconds per sheet. Search including model construction
used 1,199.57–1,199.68 CPU seconds per sheet. Whole-process accounting
including Python startup used 1,201.87–1,202.35 seconds.

| Sheet | 1 window | 2 | 4 | 8 | 12 | 18 |
| --- | ---: | ---: | ---: | ---: | ---: |
| EN1 | 24.38 | 30.31 | 43.21 | 54.44 | 79.31 | 964.51 |
| EN2 | 24.33 | 31.33 | 43.02 | 54.75 | 78.14 | 964.60 |
| FI1 | 24.37 | 30.24 | 41.99 | 60.69 | 77.98 | 960.85 |
| FI2 | 24.40 | 40.73 | 42.01 | 54.15 | 78.23 | 956.51 |

Table entries are solver CPU seconds. The trial establishes a lower bound
on the budget needed by this search, with no measured solve time. A
48-hour, two-worker job could give the four plants and two Eye premises
about 14 CPU hours each at the observed throughput, or up to 16 on two
continuously available cores, before overhead. The pilot gives no basis
to expect that budget to find solutions. [Per-rung receipt](../results/windowimply_2013_20261128/STAGE1.json)

The failed P1 gate skipped P2, including the checks of planted truth
against implied ranges and the W4 and glyph-shuffle comparisons. There
are no measured bit scores. The list of 31 proposed stretches is in
the freeze. [Gate disposition](../results/windowimply_2013_20261128/STAGE2.json)

## Eye feasibility

| Word limit | Deepest rung | Search CPU seconds | Result |
| --- | ---: | ---: | --- |
| E, 1–12 letters | 18 | 599.59 | Capped |
| F, 1–16 letters | 18 | 600 cap | Capped by the process timer |

After the failed practice gate, only confirmed infeasibility could count.
Both checks used the archived glyphs restricted to the retained alignment
and opening cells. They produced no exclusion, implied range or join
clause. The freeze, four practice packets and their true-key audits,
and the per-rung practice and Eye profiles are retained.
[Eye receipt](../results/windowimply_2013_20261128/STAGE3.json)
