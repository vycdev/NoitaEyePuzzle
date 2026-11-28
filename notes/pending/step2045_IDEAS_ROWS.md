# Step 2045 Tier 1 rows

Splitting the practice reader into restartable searches passed the replay checks, but every planted search at 24 and 27 opening cells stalled before it recovered a key. One control was proved keyless and the shuffled control still had an open search, so no 48-hour job was requested.

| Tier | Idea | Expected observation | Test | Result |
| --- | --- | --- | --- | --- |
| 1 | Make js2005-v1 resumable using reader-site bands | Split enumeration preserves keys and replay classes, and a restart skips closed work | Exhaustive toys, two archived 36-cell sheets, interrupted and uninterrupted sweeps | PASS. 17 toys, 74 cubes, 368 keys, 322 replay classes. Both archived keys matched exactly and replayed nine bodies each. Restart repeated zero closed cubes. [Correctness](../../results/longcrib_2045_20261128/STAGE1.json) |
| 1 | Price the 24-cell sweep for a 48-hour job | At least three plants price at ≤50,000 CPU s, every reached true cube reads, controls prove keyless | Eight bands per sheet, four archived plants and two controls, 1,200 CPU s apiece | UNCLEAR for eventual exhaustion. Zero of four finite prices or reads. Both English sheets resolved 0/8, Finnish 1 resolved 7/8 and Finnish 2 resolved 2/8. W4 resolved 8/8 and the shuffle 7/8, with zero legal keys. Gate J failed. [Grade](../../results/longcrib_2045_20261128/STAGE2.json) |
| 1 | Price the 27-cell sweep for a 48-hour job | At least three plants price at ≤50,000 CPU s and every reached true cube reads | Same partition and budget, same four archived plants | UNCLEAR for eventual exhaustion. Zero of four finite prices or reads. Both English sheets resolved 0/8 and both Finnish sheets resolved 7/8. Gate J failed. [Report](../LONGCRIB_20261128.md) |

| Date | Step | Reader | Supplied | Rung | Development result | Budget |
| --- | ---: | --- | --- | --- | --- | --- |
| 2026-11-28 | 2045 | js2005-v1 cube split | Opening equality pattern, no key components or letter names | 24 cells per message | 0/4 reads, 9/32 cubes resolved, 0/4 finite prices. Controls returned zero keys, with 1/2 proved keyless. | 1,200 CPU s per sheet, two workers |
| 2026-11-28 | 2045 | js2005-v1 cube split | Opening equality pattern, no key components or letter names | 27 cells per message | 0/4 reads, 14/32 cubes resolved, 0/4 finite prices. Fresh practice record remains 30. | 1,200 CPU s per sheet, two workers |
