# Ciphertext-only Separator16 practice · Step 2000

**With the starting deck and advance supplied, all four synthetic sheets became readable from their glyphs without a crib.** Each recovered key reproduced all nine bodies exactly. Both controls crossed their frozen letter-score cutoffs, so the ceiling gate failed and the deck-repair and deck-withheld stages stayed closed. [Results](../results/cipheronly_2000_20261128/STAGE1.json) · [Gate](../results/cipheronly_2000_20261128/GATES.json)

## What the glyphs revealed with the deck supplied

| Sheet | Correct characters / 1,027 | Unnamed reader sites / 27 | Named reader sites / 27 | Space support and moved arcs | CPU seconds |
| --- | ---: | ---: | ---: | --- | ---: |
| English 1 | 1,025 | 26 | 24 | 16/16 each | 600.001 |
| English 2 | 1,027 | 26 | 26 | 16/16 each | 600.000 |
| Finnish 1 | 1,024 | 22 | 20 | 16/16 each | 600.001 |
| Finnish 2 | 1,021 | 22 | 19 | 16/16 each | 600.001 |

The legal keys reproduced the planted physical read site at every cell, including every space. The 11 changed characters were rare-letter renamings. Independent replay certified all of them as ciphertext-equivalent. On those three sheets, the model gave the renamed text a higher score than the planted text. All four passed the plant requirement of at least 1,007 correct characters and exact replay. [Replay audit](../results/cipheronly_2000_20261128/REPLAY_DETAIL.json)

## Why the gate closed

| Control | Best coverage / 1,027 | Highest letter score (bits) | Frozen cutoff (bits) | Exact replay | CPU seconds |
| --- | ---: | ---: | ---: | --- | ---: |
| English matched glyph shuffle | 595 | −4,895.37 | −5,405.00 | None found | 600.000 |
| Finnish matched W4 | 628 | −4,928.42 | −5,911.87 | None found | 600.001 |

The shuffle preserved the opening tree, each body's glyph counts and zero adjacent repeats. W4 used the parent source, deck and bank. The highest-scoring control projections covered just 479 and 468 glyphs respectively. Their optimized scores exceeded the maxima of the unoptimized random-key references by 510 and 983 bits. This cutoff admitted both incomplete projections. Within the budget, neither control yielded a legal full text. [Reference scores](../results/cipheronly_2000_20261128/REFERENCES.json) · [Results](../results/cipheronly_2000_20261128/STAGE1.json)

## Method and scope

The frozen solver pruned possible first-space sites using the undisturbed opening reads. It annealed the 16-card move and letter names, and refit non-adjacent banks by dynamic programming. Separate 1–4-gram models included word boundaries and used pinned public Gutenberg books disjoint from the plant books. Eight fresh known-key sheets passed all 8,216 characters. The four ceiling sheets and two controls used 3,600.003 CPU seconds total on at most two workers. All six outputs were sealed before grading. The awake clock started at 08:13:25 UTC and the ceiling checkpoint was 2,413.871 seconds later. [Protocol](../results/cipheronly_2000_20261128/PROTOCOL.json) · [Known-key checks](../results/cipheronly_2000_20261128/STAGE0.json) · [Seal](../results/cipheronly_2000_20261128/STAGE1_SEAL.json)

The capped control searches leave their full-key feasibility unresolved. The run used archived framing and synthetic glyphs.

NEXT: Test a deck-repair initializer based on first-space constraints on fresh Separator16 sheets with controlled deck errors.
