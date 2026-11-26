# Step 1831 · Eye frame checksums

All three planted checksums matched every message, but two of 200 practice sets produced a chance hit where the protocol allowed one. The run stopped before scoring the Eye glyphs, so the first- and last-glyph checksum and index hypotheses remain open.

| Date and tier | Hypothesis | Test and predicted observation | Result |
| --- | --- | --- | --- |
| 2026-11-26 / Tier 1 / 1831-PLAIN | The first or last glyph is a fixed checksum, body glyph or message index. | Freeze 92,463 new whole-glyph rules across both endpoints. Require 5/9 matches, a menu-wide bound below 0.01 and at most 1/200 chance-hit practice sets. Omit the previous Fletcher component, which matched 0/9. | **UNCLEAR.** Bound 0.00334383. Three plants match 9/9 without unplanted hits. Practice 2/200, one at each endpoint. Eye scores and ranks stayed closed. [Report](../FRAMESUM_20261126.md) |
| 2026-11-26 / Tier 1 / 1831-SHARED | One additive constant completes the same checksum or index rule across the nine messages. | Freeze 92,464 whole-glyph rules, 6/9 bar, with a separate bound charging the constant. | **UNCLEAR.** Bound 0.00300743. Three plants match 9/9 at offset zero, with no unplanted hits. Practice 0/200. The joint control rule stopped Eye scoring after the plain-tier failure. [Controls](../../results/framesum_1831_20261126/STAGE1.json) |
