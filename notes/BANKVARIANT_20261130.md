# Eye opening bank under size and frame variants · Step 2128

**V1 refuted all 8,240 recorded cribs at sizes 4–7 and 17–24 in 102.10 worker
CPU seconds. V2's required positive control was impossible at clock zero.**
The Eye screen ran V1 only. No readable Eye text appeared.

## Synthetic qualification

All 106 archived source hashes, the launcher and backend pins, and the 12 original
toys replayed. The warm worker matched 263/263 archived verdicts, including
refutation reason and proof horizon. V1 matched exhaustive physical enumeration
on 15/15 fresh toys, spanning every allowed size. V2 matched 12/12, including a
clock-zero mismatch and every allowed size. Each fresh full-size known-key sheet
round-tripped 1,027/1,027 with zero adjacent doubles. [Stage 0](../results/bankvariant_2128_20261130/STAGE0.json) · [Parameter diff](../results/bankvariant_2128_20261130/VARIANTS.diff)

| Practice setting | Mover sizes | Exact recorded cribs surviving | Wrong cribs refuted | Worker CPU s |
| --- | --- | --- | --- | --- |
| Base, frame stripped | 8, 12 | 2/2 capped | 400/400 | 136.12 |
| V1, frame stripped | 5, 20 | 2/2 capped | 400/400 | 87.56 |
| V2, frame inside | 8, 12 | 0 eligible | 400/400 | 60.45 |

The six suffix sources were fresh to steps 2124–2126. The draw, source hashes,
exact bank IDs and synthetic sheets are pinned. Both V2 diagnostics preserved
the published fork geometry from clock one and had nine distinct clock-zero
glyphs. The synthetic cribs built from their actual clocks 0–29 survived at the
cap. Both unchanged drawn bank cribs were refuted when aligned at clock zero.
[Stage 1 controls](../results/bankvariant_2128_20261130/STAGE1.json) · [Plant receipts](../results/bankvariant_2128_20261130/PLANTS.json) · [Frozen inputs](../results/bankvariant_2128_20261130/FREEZE.json)

Under a common reset deck with fixed distinct reader sites, the clock-zero glyph
is determined by the first token, before any move. All 8,240 recorded cribs
require the same first token across nine bodies. Step 2105's nine distinct first
glyphs require nine distinct tokens. This proves the incompatibility of the
unchanged bank at clock zero and makes the exact positive control impossible.
The inside-frame model remains open for other openings. [Step 2105](FRAMETEST_20261130.md)

## Eye verdicts

V1 screened every entry in the step 2125 order. The first 500 had zero survivors.
Both bands gave the same reason for each crib. There were 3,378 cyclic reader
offset conflicts, 3,145 boards requiring two glyphs at one slot, 1,710 pairs of
readers forced to one site, one move destination without a source, and six SAT
refutations. Zero calls were consistent or capped. This closes the recorded bank
for V1 and leaves the model's viability unresolved. V2 had zero Eye calls.
[Eye checkpoint](../results/bankvariant_2128_20261130/EYE_V1_CHECKPOINT.json) · [Empty survivor list](../results/bankvariant_2128_20261130/EYE_V1_SURVIVORS.json)

The run used 389.87 worker CPU seconds across replay, practice and Eye calls.
The archived toy and hash audit used another 26.20 controller CPU seconds.
Fact 189 records the full V1 coverage. The variant diff, toys, plant receipts,
checkpoints and empty survivor file are retained. About 1.8 MiB of ignored
books, synthetic sheets and logs stays in the step's generated directory.

Run start was 09:10:03 UTC on November 30. The frozen screen used one guarded
worker, a 30 CPU-second cap per crib, and checkpoints every 250 trials. The
synthetic verifier independently replayed the retained practice sheets and
checked the journals. [Closeout](../results/bankvariant_2128_20261130/CLOSEOUT.json) · [Reproduction](../results/bankvariant_2128_20261130/REPRODUCE.md)
