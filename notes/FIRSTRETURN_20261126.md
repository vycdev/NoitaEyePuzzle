# FIRSTRETURN1803 · First-return hazard on practice decks

**Advance-then-front missed the bilingual power gate.** It scored 0/10 against
each control in both languages. All null alarm counts were zero.
The Eye comparison stayed closed, so there is no Eye tail probability or
recovery protocol. No readable text appeared. [Pilot](../results/firstreturn_1803_20261126/STAGE2.json) · [Eye gate](../results/firstreturn_1803_20261126/STAGE3.json) · [Protocol gate](../results/firstreturn_1803_20261126/STAGE4.json)

## Checks and freeze

The ledger had first-return tests of other moves and all-return tests of this
move. Two nine-body decks per rule round-tripped all 4,108 characters for
advance-then-front and pure advance. An independent counter matched 60 seeded
cases and explicit fork and censoring examples. The published Eye receipt
replayed **678 returns in 57,686 opportunities** without opening the Eye
messages. All 800 archived 1799 controls regenerated with their original
return profiles. [Checks](../results/firstreturn_1803_20261126/STAGE0.json)

At gap 1 the emitted card is at site 0, which the matched non-adjacent
banks exclude. At gap 2 it is at site 82. After that it can stall below
the current reader or move one site left, so the first high reader limits
the earliest return. Pure advance instead puts the card at its initial
reader minus the gap modulo 83. Short-gap directions depend on the bank.
In training, the largest hazard drops for front versus pure were at gaps
8 and 2 (−1.31 and −1.29 events per 1,000 at-risk trials). The largest
rises were at gaps 44 and 25 (+2.21 and +2.15). [Training](../results/firstreturn_1803_20261126/TRAINING.json)

The gap 1–60 hazard counts each at-risk start and endpoint history once.
Trials before a shared opening forks count once, then each branch
contributes its own trials. Message ends censor. A composite log-likelihood
ratio used 160 matched training sets per language. The strict threshold
was **12.978886**, the highest training 95th percentile across the null
groups, set by the Finnish same-rule shuffles. Commit `372666e72` was
pushed before the pilot. The four public books passed the tracked source
audit, and training and pilot used disjoint thirds.
[Frozen protocol](../results/firstreturn_1803_20261126/FREEZE.json) · [Source audit](../results/firstreturn_1803_20261126/SOURCES.json) · [Rose of the World](https://www.gutenberg.org/ebooks/55696) · [A Set of Rogues](https://www.gutenberg.org/ebooks/10727) · [Ankarat tähdet](https://www.gutenberg.org/ebooks/74722) · [Aunolan perhe](https://www.gutenberg.org/ebooks/71265)

## Fresh pilot

Each hit had to clear the cutoff and beat its matched control at the same
text, layout and reset. W4 used up to four-card moves. Shuffles kept each
body's letter counts and shared opening, then used the same rule and key.
The gate required 8/10 hits against each control and at most 1/10 alarms
in each null group in both languages.

| Rule | Language | Pure hits | W4 hits | Pure alarms | W4 alarms | Shuffle alarms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Advance then front | English | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| Advance then front | Finnish | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| Swap two sites forward, same score | English | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| Swap two sites forward, same score | Finnish | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |

Before applying the cutoff, front beat pure advance on 4/10 English and
6/10 Finnish pairs, and W4 on 5/10 in each language. This score supplies
no reader-bank constraint. Replay matched all 20 sets and independently
recomputed 120 scores. The logged stages and replay used **225.281 CPU
seconds**. The run started at **01:35:32 UTC** and the research closed at
**546.058 awake seconds**. About 1.86 MiB of ignored scratch remains, chiefly
the four pinned books for replay. [Verification](../results/firstreturn_1803_20261126/VERIFY.json) · [Clock and storage](../results/firstreturn_1803_20261126/CLOSE.json)

NEXT: Validate the gap-2/gap-3 incompatibility for advance-then-front on fresh practice decks and measure its rejection rate against pure advance and W4.
