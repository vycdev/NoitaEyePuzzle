# Do near-copy mismatches look like misread directions? · Step 1840

**The archived copy windows give too few supported predictions to tell.** The
18 S3 windows supplied zero strict mismatch predictions. The separate 1267
S3 repair supplies two conditional predictions, below the three-hit bar.
The practice rule kept Eye scores sealed. No readable text appeared.
[Census](../results/editneigh_1840_20261126/STAGE0.json) ·
[Practice results](../results/editneigh_1840_20261126/PILOT.json)

## Where the glyphs came from

The repository says “Xkeeper's original constants remain reported game data”
and “The local initializer independently constructs all150 of these words”.
The committed audit records “game-constant decode == JSON orientations” and
“physical trigrams == CSV”. The values are documented as exact decodes of
recovered game constants, cross-checked against ngraham's community
transcription. Intentional changes in the stored glyphs remain possible.
The physical rows rebuild 3,108 directions and 1,036 trigrams, including
1,027 body glyphs across 83 labels. [Data provenance](../data/README.md) ·
[Source audit](../data/derived/source_audit.json)

## Cases and frozen test

| Set | Count | Construction |
|---|---:|---|
| A · Strict S3 | 0 | One omitted cell restores a common partial bijection, with the same prediction supported on either side. |
| B · Opening forks | 36 | First difference of every message pair, at body positions 2, 5, 9, 20 or 24. There are 11 distinct sibling-label pairs. |
| C · Other S3 mismatches | 15 | The 18 original bijective windows merge into 12 same-offset spans. Leave-one-out plurality gives 17 directional mismatches at 15 physical targets. Two tied predictions supply no unique glyph. |
| 1267 selected S3 repair | 2 | Separate conditional branch. Predictions use retained observations after both punctures. Neither prediction has the strict two-sided support. |

Earlier tests scored distinct fork siblings (P3), copy arrows and gap-return
neighbours (1743). Step 1836 allows any one-digit replacement. This test uses
numeric ±1 without wrap. All 374 one-step edges and 830 broader edges are
symmetric and stay within the observed labels. The null excludes the observed
glyph and the target cell's immediate neighbours. The bar is **at least 3
hits and exact upper-tail p ≤ .01**. The Poisson-binomial reference assumes
independent draws, so shared fork siblings can overstate evidence. Freeze
`3efbea9ce` was pushed before the pilot. [Protocol](../results/editneigh_1840_20261126/PROTOCOL.json)

## Practice power

Each language used ten fresh decks, five per law, from the L1249/W4 builders
pinned at `5002df50e` and `e0a7eebed`. Each deck had edit-only, two-misread
and four-misread variants. The pilot supplied the expected glyph by reading
the original copied letter at the live deck state.

| Set | English flags at 0 / 2 / 4 misreads | Finnish flags at 0 / 2 / 4 misreads |
|---|---:|---:|
| A · Strict S3 | 0 / 0 / 0 of 10 | 0 / 0 / 0 of 10 |
| C · Other S3 mismatches | 0 / 4 / 10 of 10 | 0 / 0 / 9 of 10 |
| 1267 selected S3 repair | 0 / 0 / 0 of 10 | 0 / 0 / 0 of 10 |

For C, the edit-only decks averaged 0.8195/0.8210 chance hits per deck
(English/Finnish) and showed 9/6 hits over ten decks, with minimum tails
.171/.193. Four-misread companions showed 49/45 hits, with minimum tails
.0000595/.000644. Clean fork controls flagged 1/10 in each language.
All 60 practice variants and 240 score records replayed. The required
8/10 four-misread flags in both languages failed for A, so Eye expectations,
hits and tails stayed sealed and no erasure candidates were issued.
[Replay](../results/editneigh_1840_20261126/REPLAY.json) ·
[Clock](../results/editneigh_1840_20261126/CLOCK.jsonl)

NEXT: Power-test a larger set of independently anchored copy mismatches with a null that renames the glyphs once per draw.
