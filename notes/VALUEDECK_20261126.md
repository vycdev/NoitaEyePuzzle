# Value-ordered starting decks · Step 1852

**The fresh W4 pilot missed the gate, so the Eye score stayed closed.** The
screen detected ordered L1249 decks in 9/10 English and 10/10 Finnish
cases. W4 reached 7/10 in each language, one below the required 8/10.
No readable Eye text appeared. The real starting deck remains unknown.
[Fresh pilot](../results/valuedeck_1852_20261126/PILOT.json)

## Framing and freeze

The ledger review found no exact duplicate. Related work included step
998, LAG83, progressive decomposition, IDPRIOR, PHASEPOS and GAPLAYOUT. Step 998 supplied the same
720 geometric orders for older exact key searches. This step used a
within-message collision statistic under a rotating reset deck with
narrow moves and unknown reader sites. The physical replay reproduced
all 1,027 body glyphs and all 36 first-fork depths. Sorting the transformed
base-five trigrams reproduced all 720 orders, including numeric order
ID 0. [Ledger and framing receipt](../results/valuedeck_1852_20261126/STAGE0.json)

For each order and advance, the screen counted pairs with equal
`(q[glyph] − m*t) mod 83` along each opening-tree path. A pair shared
by several messages counted once. Development chose **K = 32** from
8, 12, 16, 24 and 32, giving 3,475 pair opportunities per deck. Each null
maximum also scanned all **59,040** hypotheses. The **360** separate
random-start references ranged from 69 to 90 collisions. The inclusive
plus-one tail at 86 was 3/361, making **86** the first count that flagged
at .01. Reversing the order and the advance gives an exact score tie.
Rank one means that no hypothesis scored higher. Commit `94dd9b138`
reached `origin/main` before the pilot. [Development](../results/valuedeck_1852_20261126/DEVELOPMENT.json) · [Reference](../results/valuedeck_1852_20261126/REFERENCE.json) · [Protocol](../results/valuedeck_1852_20261126/PROTOCOL.json)

## Fresh pilot

| Deck law | English flags | Finnish flags | English planted rank 1 | Finnish planted rank 1 |
|---|---:|---:|---:|---:|
| L1249 | 9/10 | 10/10 | 9/10 | 10/10 |
| W4 | 7/10 | 7/10 | 8/10 | 10/10 |
| W6 | 1/10 | 3/10 | 1/10 | 6/10 |
| Random start | 0/20 | 0/20 | — | — |

The rule required at least 8/10 flags and 7/10 planted first places for
both L1249 and W4 in each language, with at most 1/20 random flags each.
W6 was descriptive. W4 often ranked the planted pair first, but its
maximum cleared the random-start cutoff less reliably than L1249's.
The gate kept both the Eye maximum and the opening-omission check closed.

Prose followed the 1774/1775 opening tree with independently sampled
tails, 27 non-adjacent readers in advance units, and no imposed body
copies or closing fields. The four fresh editions had zero hits across
18,534 prior tracked source and research paths. Both Finnish works share
an author. All 1,400 fresh source-fragment hashes were distinct. The
initial filename inventory was broader than the exact-path rule, and
the scoped metadata audit reproduced its source matches.
[Source provenance](../results/valuedeck_1852_20261126/SOURCES.json)

All **676** practice decks round-tripped across **694,252** glyphs. A
direct trie-and-coordinate recount agreed on 826,560 hypothesis scores.
The UTC clock began at **15:23:35**. The retained ignored files hold
public editions and audit manifests for reproduction, all below 1 GiB.
To reproduce the pilot, check out the freeze, restore the four pinned
editions using their recorded URLs, and run
`~/eyeloop/venv/bin/python -B scripts/vd1852_run.py pilot 94dd9b138`.
[Clock](../results/valuedeck_1852_20261126/CLOCK.jsonl) · [Closeout](../results/valuedeck_1852_20261126/CLOSEOUT.json)
