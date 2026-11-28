# Separator16 at K12 with the space site supplied · Step 1994

**Supplying the true space site recovered all 1,027 English practice characters after one renaming, and all nine messages re-encrypted exactly.** The first key took 209.23 CPU seconds. Finnish still capped at 600 CPU seconds with zero keys. The English read exceeded the 25.53-second threshold needed to justify a round-robin over the remaining sites. [Pilot](../results/siteround_1994_20261128/STAGE1.json)

| Deck | Step 1992 with site withheld | Step 1994 with true site supplied | Time needed for round-robin gate |
| --- | --- | --- | --- |
| EN1 | 1,200 CPU s, 56,344 nodes, zero keys, 47 of 51 root sites unresolved | Site 14, first key at 209.227 CPU s, 9,560 nodes, exact read | At most 25.532 CPU s |
| FI1 | 1,200 CPU s, 56,196 nodes, zero keys, all 83 root sites unresolved | Site 21, cap at 600.001 CPU s, 27,606 nodes, zero keys | At most 14.458 CPU s |

The gate doubles the first exact read time and multiplies it by the number of unresolved sites in step 1992. English gave 19,667 CPU seconds against the 2,400-second allowance. The English run stopped at its first legal key, so the table measures time to read. The reset deck and ordinary reader sites were hidden in both practice runs. The space move and space flags at the first 12 cells per message were supplied. Shared prefixes left 39 distinct opening cells per deck. [Frozen plan](../results/siteround_1994_20261128/PILOT_PLAN.json)

## What remained in the Finnish search

At 600 CPU seconds the search was still on the first side of its very first space-or-ordinary decision. That branch assumed a space at a later cell. The planted key takes the ordinary-letter branch, which was still unvisited. The interrupted node had 2,862 candidate reset positions across 83 glyphs, with 73 glyphs still ambiguous. Of those entries, 2,779 were above one per glyph. The tightest visited node still had 2,230 entries. The remaining search included 21 unvisited space-or-ordinary sibling subtrees along the interrupted path. Glyph paths accounted for 94.8% of Finnish CPU and 93.9% of English CPU. [Frontier](../results/siteround_1994_20261128/DIAGNOSTICS.json)

## Wrong sites and gates

The six seeded wrong sites per deck came from the sites still open in step 1992. English exhausted three keyless at 0.028, 0.035 and 115.047 CPU seconds and capped on three. All six Finnish sites capped. Every cap used 120 CPU seconds and all 12 probes produced zero keys. English used 475.112 CPU seconds across its six probes, with 1–6,041 nodes per site. Finnish used 720.002 CPU seconds, with 5,074–6,354 nodes per site. The pooled mean was 99.6 CPU seconds per wrong site. The nine capped sites still have unsearched branches. [Per-site verdicts](../results/siteround_1994_20261128/STAGE1.json)

The gate kept the round-robin, the K12 W4 and post-fork shuffle controls, and all fresh plants and controls from running. Wrong-schedule pricing and the Finnish schedule-list projections remain unmeasured at K12. [Round-robin gate](../results/siteround_1994_20261128/STAGE2.json) · [Fresh gate](../results/siteround_1994_20261128/STAGE3.json)

## Replay

The archived binary and English K18 witness matched their hashes. The witness reproduced all nine synthetic messages in an independent re-encryption. The diagnostic build reproduced the K18 witness, all 204 archived toy witness streams and the exact per-site partition across 109 forced-site runs on eight of those toys. Six full witness streams matched even though the existing native orbit counter reached its storage limit. The pilot kept the original reset value order. [Intake](../results/siteround_1994_20261128/STAGE0.json) · [Oracle](../results/siteround_1994_20261128/TRACE_ORACLE.json) · [Replay commands](../results/siteround_1994_20261128/REPRODUCE.md)

| Date | Step | Solver | Key supplied | Opening clue | Development and fresh results | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1994 | cc1992-v1, Separator16, supplied-site trace | Space move and site | Spaces only, 12 cells per message | Development 1/2 exact, nine wrong-site caps and three keyless exhaustions, fresh gated with zero run | 600 CPU s per true site, 120 per wrong site, two workers |

The run started at 07:13:01 UTC and sealed the pilot after 25.5 awake minutes and 2,004.34 search CPU seconds. Both frozen binaries and the seeded practice inputs, logs and witnesses remain under this step's ignored generated directory, about 1.9 MiB total. The work used synthetic data. [Tracked row](../results/siteround_1994_20261128/TRACKED_ROW.json) · [Retention manifest](../results/siteround_1994_20261128/CLOSEOUT.json)
