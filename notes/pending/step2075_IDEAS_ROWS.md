# Step 2075 · Tier 1 handoff

With the space move supplied, the sweep found the planted site and restored the deck on all four fresh 24-card scrambles, and three texts met the owner's 98% rule with exact re-encryption. All four controls stayed keyless, and even one transposition edit to the supplied move blocked the read on the single sheet tested at that distance.

| Step / tier | Question | Check | Result |
| --- | --- | --- | --- |
| 2075 / 1 / correctness | Can the frozen reader and scorer be rebuilt, and which sites does the supplied move rule out? | Match br2061-v1 and 2046 hashes, check a known-key replay, and count move-legal sites independently. | **PASS.** 1,027/1,027 and all nine bodies at zero. Median 83 legal sites. [Stage 0](../../results/siterepair_2075_20261129/STAGE0.json) |
| 2075 / 1 / pilot | Does descending at every legal site put the planted site first? | Eight development sheets with new 24-card scrambles and frozen 10.7 CPU s descent per site, then K repair at the top three. | **PASS.** 8/8 first ranks, exact texts and decks. 413.717 CPU s. [Pilot](../../results/siterepair_2075_20261129/STAGE1.json) |
| 2075 / 1 / P19 | Can frozen sw2075-v1 read fresh sheets at 24 scrambled cards with site withheld? | Four sealed plants and W4, shuffle, random-key and wrong-move controls. Up to 1,200 CPU s per sheet. | **PASS.** 3/4 certified reads, 1/4 identical, 4/4 exact decks and first ranks, zero wrong-site zeros, 0/4 control keys. 5,344.335 scored CPU s. Two interrupted control attempts were archived and restarted from unchanged packets. [P19](../../results/siterepair_2075_20261129/STAGE2.json) |
| 2075 / 1 / extension | How do larger scrambles and edited moves affect recovery? | One site-withheld sheet each at 32 and 48 wrong cards, and one supplied-site sheet each with 1, 2 and 4 move edits at 16 wrong cards. | **REPORT ONLY.** Two exact decks and certified reads with site withheld. Edited-move cases left 16, 20 and 64 wrong cards at S = 180, 202 and 368. 832.113 CPU s. [Extension](../../results/siterepair_2075_20261129/STAGE3.json) |

| Date | Step | Solver and version | Supplied | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2075 | sw2075-v1 around br2061-v1, Separator | Glyphs, space move and unmarked 24-card scramble | 0 | Pilot 8/8 exact, P19 3/4 98% plus exact re-encryption and all controls keyless. | Two workers, 1,200 CPU s per sheet, 6,590.165 scored CPU s across pilot, P19 and extension. [Report](../SITEREPAIR_20261129.md) |
