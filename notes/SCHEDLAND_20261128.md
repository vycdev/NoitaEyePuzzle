# Schedule landscape with the move supplied · Step 2033

**The score rose away from the planted schedule, and the frozen annealer recovered zero of four schedules from random starts.** The best plant schedules still differed from truth at 162–209 decisions. There was no recovered reset deck or readable text in G1. [Landscape](../results/schedland_2033_20261128/LANDSCAPE.json) · [G1 results](../results/schedland_2033_20261128/STAGE2.json)

## Correctness and evaluation speed

sl2033-v1 fixes the width-16 move and unit advance. A space schedule sets the card paths through all nine resets and bodies. For each possible separator site, every scheduled space proposes a glyph–reset-slot assignment. The grade combines two losses, one from selecting the best glyph per slot and one from selecting the best slot per glyph after subtracting ordinary reads that would hit the separator or its forbidden site. It takes twice the sum. A zero grade triggers an exact fit of the remaining slots and a common, separated 27-reader bank. A failed exact fit costs one. The score $V$ is the minimum over separator sites, so $V=0$ certifies a legal replay. Native opening decisions are tied, spaces cannot touch and words have at most 20 letters. No letters, copy-window ties or language scores enter $V$.

An independent physical oracle checked 697,320 deck/bank candidates on 24 toys, including eight glyph perturbations. The native score gave zero on exactly 66 of 3,223 grammar-legal schedules. Every value matched a separate literal grade calculation. On the eight practice sheets, $V=0$ on every planted schedule and all eight returned the planted deck with exact re-encryption of 8,216 glyphs. Incremental updates reuse the unaffected bodies and prefixes. Over 23,040 incremental evaluations the measured rate was 1,145–1,217 per CPU second by sheet, or 1,086–1,156 including proposal selection and periodic full recomputes. [Intake and oracle](../results/schedland_2033_20261128/STAGE0.json)

## Landscape

Each distance uses 50 legal perturbations of the planted schedule. Distance counts an opening decision once. The random column uses uniform legal assignments on the prefix trees. All cells show median $V$.

| Sheet | d=1 | 2 | 4 | 8 | 16 | 32 | 64 | 128 | Random |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| price-en1 | 7 | 18 | 38 | 78 | 138 | 230 | 343 | 416 | 687 |
| price-en2 | 8 | 14 | 36 | 65 | 122 | 202 | 293 | 343 | 686 |
| price-fi1 | 8 | 16 | 33 | 54 | 96 | 163 | 199 | 214 | 686 |
| price-fi2 | 6 | 12 | 30 | 52 | 94 | 155 | 192 | 209 | 693 |

Descent was 50/50 in every bin, including uniform random, for 1,800/1,800 overall. The shell draws kept median space counts close to the planted counts. The uniform draws had more spaces, with 256–260 median tied decisions versus 118–178 in the plantings, so the random contrast also reflects density. At the true schedules of EN1 and FI1, an independent wrong derangement gave $V=402$ and $206$. The corresponding wrong moves retaining 12 of 16 active arrows gave $V=234$ and $128$. All four sheets met all three Gate L criteria. [Per-bin results and wrong moves](../results/schedland_2033_20261128/LANDSCAPE.json)

## G1 search from random schedules

The annealer started each 100-CPU-second epoch from a uniform legal schedule. It alternated unrestricted epochs and wide space-density bands drawn from the two pilot sheets per language. Workers received the ciphertext, move and language. All seven outputs were sealed before grading against the archived plant answers. [G1 freeze](../results/schedland_2033_20261128/G1_FREEZE.json) · [Sealed outputs](../results/schedland_2033_20261128/G1_SEAL.json)

| Sheet | Best V | Best banded V | Best / planted spaces | Distance at best V |
| --- | ---: | ---: | ---: | ---: |
| price-en3 | 2 | 82 | 76 / 159 | 189 |
| price-en4 | 2 | 104 | 73 / 160 | 209 |
| price-fi3 | 4 | 6 | 75 / 118 | 171 |
| price-fi4 | 1 | 4 | 75 / 117 | 162 |
| W4 control | 1 | 6 | 70 / — | — |
| Shuffle control | 2 | 80 | 74 / — | — |
| 12/16 wrong move control | 2 | 88 | 81 / — | — |

Every case used 1,200 CPU seconds, with 30,118,629 evaluations in 8,400.009 CPU seconds. All seven best scores came from unrestricted epochs. The winning schedules on the plants used 42–87 fewer spaces than the plantings. Both scores of one had consistent space anchors at some separator site and failed the full-bank fit. A cold replay and a separate grade calculation reproduced all seven best scores. G1 recovered 0/4 plant schedules and found 0/3 legal control replays. The co2000 reader had no deck to name and Stage 3 stayed gated. [Independent audit](../results/schedland_2033_20261128/G1_AUDIT.json) · [Stage 3 disposition](../results/schedland_2033_20261128/STAGE3.json)

The UTC clock began at 19:49:52. G1 closed at 5,945.622 awake seconds. The recorded intake, landscape and final score audit used 26.012, 8.240 and 2.134 CPU seconds. The frozen build, protocols, landscape table and small synthetic packet and seal files are retained for replay. No large sample files or caches were generated. The run used synthetic glyphs only. [Clock](../results/schedland_2033_20261128/START.json) · [Retention](../results/schedland_2033_20261128/RETAINED.json) · [Reproduction](../results/schedland_2033_20261128/REPRODUCE.md)

NEXT: Test a graded full-bank violation score on fixed-density synthetic schedules.
