# Two-mover deck repair · Step 2087

**The site-withheld pilot passed with 7/8 certified reads. Three of four fresh P26 practice sheets met the same rule. The random-deck control reached the awake cutoff before its full budget.**

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2087 | tr2087-v1 | tm2073 two-mover Separator, widths 8–16 and 4–12 | 0 | The site-withheld pilot passed with 7/8 certified reads. P26 remained incomplete at the awake cutoff. | 1,200 CPU s per Stage 1 arm. 1,800 per Stage 2 and P26 case. Two workers. |

The 2046 scorer and the 2061/2075 native tools matched their frozen hashes. All four 2075 wrapper sources matched. The archived kick repair replayed identically apart from timing. Independent bank enumeration agreed with S2 on 2,916 scores from 27 toys, including 20 overlapping supports, 3 identity moves and a body without the extra letter on every deck. Identity S2 matched the frozen scorer on four Separator16 sheets, each at true and scrambled decks. The full-size known-key check read 1,027/1,027 and replayed all nine bodies. [Stage 0](../results/twomoverrepair_2087_20261129/STAGE0.json)

S2 replays both mover sites, finds the best separated bank containing both, and counts the inherited word penalties. Each mover’s emitted card must land outside the bank. The kick draws and acceptance rule are unchanged, and conflict votes still use the one-mover replay. Naming starts after score zero. All repair starts used a 24-card scramble and the committed 2073 generator. Each pilot used four English and four Finnish books. P26 used four different books. [Frozen protocol](../results/twomoverrepair_2087_20261129/PROTOCOL.json)

## Supplied second site

All eight true decks scored zero. The new solver gave **7/8 certified reads**, 4/8 exact text, and 7/8 zero scores in 1,347.410 CPU s. The same sheets, scrambles and seeds gave 0/8 certified reads and 0/8 zeros with frozen br2061-v1 in 9,599.277 CPU s. True-deck baselines used 125.469 CPU s. [Pilot](../results/twomoverrepair_2087_20261129/STAGE1.json)

| Book | S2 | Correct | Wrong deck cards (on extra support) | Space-only S |
| ---: | ---: | ---: | ---: | ---: |
| 1260 | 315 | — | 32 (6/12) | 366 |
| 1400 | 0 | 1027 | 0 (0/6) | 243 |
| 65928 | 0 | 1023 | 0 (0/11) | 339 |
| 2081 | 0 | 1026 | 0 (0/7) | 278 |
| 34219 | 0 | 1027 | 0 (0/12) | 341 |
| 11879 | 0 | 1027 | 0 (0/8) | 284 |
| 43000 | 0 | 1026 | 0 (0/10) | 326 |
| 11940 | 0 | 1027 | 0 (0/9) | 318 |

## Withheld second site

The read bank was hidden, so the sweep scored all legal coordinates on the starting deck and sent the best 26 to descent. It then continued the top three by final scout score. True-site ranks were 1, 1, 1, 1, 1, 1, 1, 12, giving 7/8 in the top three. The sweep gave **7/8 certified reads**, 3/8 identical texts, and 7/8 zero scores in 2,003.269 CPU s. [Sweep settings](../results/twomoverrepair_2087_20261129/SWEEP_PROTOCOL.json) · [Sweep result](../results/twomoverrepair_2087_20261129/STAGE2.json)

The unsuccessful sheet's true site moved from fifth on the cold ranking to 12th after scouting. Its chosen deck had 17 wrong cards, one on the extra support.

Seven sealed pilot cases met both bars while the eighth continued. P26 started with one worker after that decision and its freeze push. The last pilot kept its full budget. [Early decision](../results/twomoverrepair_2087_20261129/STAGE2_EARLY.json)

## Sealed P26 subset

Three of four fresh plants met the 98% rule and re-encrypted all nine bodies in 1,893.361 CPU s total. The W4 and glyph-shuffle controls stayed keyless at scores 386 and 397 in 3,596.016 CPU s. [Partial seal](../results/twomoverrepair_2087_20261129/STAGE3_PARTIAL_SEAL.json) · [Partial grades](../results/twomoverrepair_2087_20261129/STAGE3_PARTIAL.json)
The random-deck control reached the awake cutoff at a best score of 372 after 1,250.952 native CPU s of its 1,800 CPU s allowance. Its third repair trial stopped after 37.417 of its allotted 584.428 CPU s. P26 remains open.

The run started at 11:58:12 UTC. Research ended at 12,360.245 awake seconds, leaving four minutes for closeout. The ignored directory retains 11.80 MiB of builds, pinned public books, sealed sheets, and replay certificates for reproduction. Initial filename discovery listed more of results/ than allowed. Content reads used named files, and the original puzzle glyphs stayed closed. [Retention manifest](../results/twomoverrepair_2087_20261129/RETAINED.json)

NEXT: Finish the interrupted P26 random-deck control from its sealed input under the frozen settings.
