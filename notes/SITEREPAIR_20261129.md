# Site-withheld Separator deck repair · Step 2075

**P19 passed.** With the move supplied and the site withheld, sw2075-v1 recovered all four reset decks from 24 scrambled cards. Three of four fresh sheets met the owner's 98% plaintext and exact re-encryption rule. One text matched character for character. All four recovered keys reproduced all nine bodies, and all four controls stayed keyless. [Sealed P19 grade](../results/siterepair_2075_20261129/STAGE2.json)

| Date | Step | Solver and version | Supplied | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2075 | sw2075-v1 around frozen br2061-v1, Separator | Nine glyph bodies, full space move, unmarked deck with 24 scrambled cards | 0 | Pilot 8/8 exact texts. P19 3/4 certified reads, 1/4 identical texts, 0/4 control keys. | Two workers. 1,200 CPU s per sheet. Pilot 413.717 CPU s and P19 5,344.335 CPU s. |

## Correctness and pilot

Both rebuilds matched their frozen hashes. The known-key development sheet read 1,027/1,027 and re-encrypted all nine bodies at zero. A closeout check reproduced that result with the rebuilt reader given the true deck, move and site. [Stage 0](../results/siterepair_2075_20261129/STAGE0.json) · [Native check](../results/siterepair_2075_20261129/NATIVE_CONFIRM.json)

For a candidate site `s`, rotating left puts the emitted card at `(s−1) mod 83`. Reject `s` exactly when `pull[s] = (s−1) mod 83`, which would put that card back at the separator. At a remaining site, the letter bank excludes the separator, its two neighbors, and the destination of the emitted card, `pull.index((s−1) mod 83)`. At least one alternating set of 40 positions survives these exclusions, so 26 nonadjacent letter sites fit every remaining candidate. The pilot had three sheets with 82 legal sites and five with 83, for a median of 83. The fresh plants had counts 83, 83, 83 and 82. The supplied move reveals its size through its nonfixed entries. No planted site or reader names entered the sweep.

Protocol `908179523` fixed a 10.7 CPU s descent per legal site, ranked by score and ascending site index, and allocated the remaining CPU to frozen K repair at the top three in rank order. All eight pilot sites ranked first, seven reached zero during initial descent, and the remaining sheet reached zero after 7.481 CPU s of K repair. All eight texts and decks were exact. [Protocol](../results/siterepair_2075_20261129/PROTOCOL.json) · [Pilot](../results/siterepair_2075_20261129/STAGE1.json)

## Fresh P19

| Sheet | Site / rank | Scout S | Best other scout S | Correct characters | CPU s |
| --- | --- | ---: | ---: | ---: | ---: |
| English 1 | 33 / 1 | 81 | 376 | 1,004 / 1,027 | 157.408 |
| English 2 | 46 / 1 | 0 | 371 | 1,027 / 1,027 | 123.611 |
| Finnish 1 | 15 / 1 | 0 | 360 | 1,026 / 1,027 | 154.846 |
| Finnish 2 | 0 / 1 | 0 | 380 | 1,026 / 1,027 | 128.436 |

English 1 needed 27.086 CPU s of K repair. Its deck was exact and its legal named key re-encrypted every body, but 1,004 characters fell below the required 1,007. Two exchanged letter labels accounted for 22 of its 23 differences. Each fresh winner finished at zero, and no other tested site reached zero. The W4, shuffle, independent random-key and wrong-move controls finished at scores 360, 375, 367 and 361. [Inputs](../results/siterepair_2075_20261129/STAGE2_INPUTS.json) · [Output seal](../results/siterepair_2075_20261129/STAGE2_SEAL.json)

A tool interruption cut off W4 and shuffle after 972.771 CPU s in completed trials, plus two partial trials without CPU receipts. Both controls restarted on unchanged packets with the frozen cap. The original fresh outputs stayed sealed, and all archived scores were positive. Panel CPU covers the eight scored runs. [Resume receipt](../results/siterepair_2075_20261129/STAGE2_RESUME.json)

## Report-only extension

| Supply and corruption | Site / rank | Wrong cards left | Final S | Correct characters | CPU s |
| --- | --- | ---: | ---: | ---: | ---: |
| Site withheld, 32 scrambled | 44 / 1 | 0 | 0 | 1,027 / 1,027 | 132.654 |
| Site withheld, 48 scrambled | 52 / 1 | 0 | 0 | 1,026 / 1,027 | 234.436 |
| Site supplied, 16 scrambled, 1 move edit | 54 / supplied | 16 | 180 | — | 155.007 |
| Site supplied, 16 scrambled, 2 move edits | 18 / supplied | 20 | 202 | — | 155.008 |
| Site supplied, 16 scrambled, 4 move edits | 13 / supplied | 64 | 368 | — | 155.008 |

Both site-withheld decks were exact and re-encrypted all bodies. The move edits transposed disjoint pull entries while preserving move size and legality of the planted reader bank. Each edited-move trial stayed keyless. The extension used 832.113 CPU s of 1,800. [Extension](../results/siterepair_2075_20261129/STAGE3.json)

The run started at 07:39:18 UTC. Research finished at 6,104.296 measured awake seconds, and the pilot, P19 and extension used 6,590.165 scored CPU s. The audit verified 1,508 trial receipts. The task directory retains 10.37 MB of builds, sealed sheets, final decks and replay certificates, alongside the committed wrapper and protocol. [Audit](../results/siterepair_2075_20261129/AUDIT.json) · [Retention](../results/siterepair_2075_20261129/RETAINED.json)
