# W772 — Can one step of history rescue a per-clock key on the deal? (Claude Opus agent, claude-opus-5-5, 20:59–21:45 UTC)

## Result
- Tested whether W765's same-position count also rules out per-clock keys that read one short history: the previous
  letter (H1), permanent bits of the last m letters (Hb(m)), or one of c classes of the previous printed glyph (G(c)).
  Two messages with equal inputs at one position must print the same rank for *every* table, so the number of such
  cells (F) is a floor. 351,000 Kalevala plants, 13 reader/deck/frame cells, nulls of uniform labels with the eyes' openings.
- **Only coarse histories are excluded:** Hb(1) and G(2) on every reader (SD, rotating and plain machines, reader-free).
  H1, Hb(2-4) and G(c >= 3) **cannot be tested by the count**. Two unrelated texts share a letter pair at the same
  position only about 1% of the time (H1 floor median 30-36 of 3,514 cells), below what random labels already give.
  So W769's "count as a general screen" works only for histories with about two classes. None of W725/W748's 3-4-bit
  cells and none of W756's 12 Finnish cells is settled. The G(2) exclusion assumes κ is chosen without regard to the
  text: a κ tuned to each plant halves its floor.
- Fork side: with a random κ, every G(c) on SD and U1 needs its eight exact returns with probability below 10^-3 (U1 decks
  never fall back into step). H1 is already disfavoured by W774's echo count (it is W774's tap {1}).
- **The fixed rule returns LEAD** for reader-free H1 and Hb(3): the eyes' 67 same-position equal glyphs lie in their
  bands, and only 8% / 2% of uniform-label packets do. This is the known excess restated, and it does not hold up.
  Post hoc, these keys would also print adjacent pairs of such coincidences (median 6-10 per packet); the eyes have
  none (p = .004-.014). W771 shows most of the excess fades under a glyph-frequency null. **Verdict UNCLEAR, not
  promoted.** Nothing was decoded or fitted.

## Test as fixed before running
Written 21:04–21:08 UTC on 2026-12-14 (file saved before any plant, null or eye computation; only a timing probe of
W721's machine encoder on random data ran before it). Queue spec: `### W772` in
batch 48 of `notes/work/IDEA_QUEUE.md` plus the batch 48/47/46 headers. Read first: W765, W769 (Next 1), W774, W770,
W725 (`model.py`), W756 (`w756lib.py`), W758F (`supp2.py`, N3). **Disclosure:** the eye counts this test is compared
with are already published and I have read them: K_glyph = 67 (W765 "other" cells), SD K_rank 51 (D9) / 56 (D), M
U0 69 (every deck), M U1 38/44 (F2, D9/D) and 40/46 (F3). The eyes' opening tree and lengths (needed for the plants)
are also published. Nothing else about the eyes was looked at; the eye counts are recomputed by W765/W769 code and
must equal these published values.

**Family.** Plaintext letters x_t (EN27 or FI30, Kalevala), payload clock t reset per panel, one common clock stream
(W679). The cipher rank is y_t = T_t(x_t, h_t), with T_t any table that is injective in x_t for each history value
h (decodable). Arms (the history h_t):
- **d0** (control): no history (W765's h = 1 plants, W765 code unchanged; must reproduce W765's 212–317 band range).
- **H1**: h_t = x_{t-1} (a common sentinel at the first payload clock).
- **Hb(m)**, m = 1..4: one permanent bit b(letter) per letter (random per packet, each letter a fair coin), h_t = the
  bits of the last m letters, history reset to empty per panel (W725's convention, shorter at the start).
- **G(c, κ)**: h_t = κ(g_{t-1}), the class of the previous printed glyph (the reader's predecessor: SD B[0] at c1 or
  5 at c3; M the card on top; reader-free c2 = 5), c ∈ {2, 3, 4, 6, 8, 12, 16, 24, 41, 83}. κ is (i) a random balanced
  class function of the 83 glyphs (fresh per packet; class sizes differ by at most one); (ii) κ = slot of the glyph
  in the reader's deck B mod c; (iii) κ = floor(c·slot/83) (block). (ii) and (iii) run on the SD and reader-free
  readers only (a check that classes defined by the deck behave like random ones). c = 83 means κ = identity.
- **W756 named check** (an H1 instance): y_t = Q[(π(x_{t-1}) + k[t]) mod A][C(x_t)], y_0 = Q[A][C(x_0)], W756's rows Q
  (A+1 generator shuffles from the D9 stop, D stop or singleton stop, as written or inverted), its R(A) clock-digit
  tape, column rule id or spread, π a random bijection per packet; all 48 W756 cells (both languages), SD reader on
  the cell's deck and frame. 200 plants per cell.
- **W725 named check** (an Hb instance): W725's row machine (`model.py`: SD list B minus predecessor, then for each
  of the last m bits, oldest first, gather by that bit's row), its 12 cells per m (stops D9/D/D1 x gather/scatter x
  c1/c3; rows from the two fresh 81-draw shuffles after each stop), a random fixed injective rank per letter (W725's
  own family has no clock) and random permanent bits. 200 plants per cell and m. Its output's SD rank equals
  rows[b1][rows[b2][...rows[bm][r]]] (checked in code), a function of (letter, bits) only, so the equal-input floor
  below applies to it exactly; K_glyph is reported as the spec's literal statistic.

**Why a floor exists.** Two panels at one clock with equal (x_t, h_t) get equal y_t for every table. Under the SD
reader y_t is the SD rank of the printed glyph, under the M readers it is the trace rank, under the reader-free case
it is the glyph. So the equal-rank count of a packet is at least **F = the number of eligible cells whose two panels
have equal table inputs**, whatever the table, mask, row order or clock source. For H1/Hb/d0, F depends only on the
letters (and the bit assignment), not on the table, deck or reader. For G it depends on the printed predecessors.

**Cells.** W765's cells unchanged (`w765lib.cells` on the eyes: panel pair, raw c with both panels present, after
the pair's first difference); primary = the 3,514 "other" cells outside the near-copy windows (E1/W1 c25–55; E4/E5,
E4/W4, W4/E5 c21–42). Plants reproduce the eyes' first-difference matrix (W765's `plant_letters`, copy runs
included); every plant packet is checked to have the eyes' cell list (equal first differences), else it is rejected
and counted.

**Statistics per plant** (on the other cells): F (forced floor), K = equal trace ranks under a fresh random table
(T_t random per clock and history value: a random injection of the A letters into 82 ranks), and for the
reader-free and W725 checks K_glyph = equal glyphs. For SD/M the random table is pushed through the actual reader
(glyphs encoded physically, ranks re-read with W721's `y_sd`/`y_machine` on a subset of 50 plants per band as an
encoder check).

**Readers and eye counts.** SD on D9 and D, frames c1 and c3 (four cells; c1 = c3 on the eyes, W765); M U1 (F2/F3
on D9/D, four cells); M U0 (F2/F3 on D9/D; deck-independent count 69, reported separately, not a deck test);
reader-free (one cell, frame c3, K_glyph = 67). Eye counts recomputed with W765's `stats_one` / W769's `krank` +
W721's `y_machine` and must equal the published values above.

**Plants.** Per arm x language x reader cell: N = 1,000 plants (d0, H1, Hb: F and K do not depend on the reader, so
one set per language and frame start, scored against every reader with that start; G: per reader cell). W756 and
W725 named checks: 200 per cell. Report the 0.1, 5, 50 and 95 percentiles (numpy linear) of F and of K.
Seeds: Python `random.Random("W772/<arm>/<lang>/<cell>")`.

**Nulls.** (a) N3: 99 packets of uniform glyphs (no adjacent doubles) with the eyes' opening tree and copy runs
(built with the plant tree code on glyphs), c0 and c1–c2 = 66, 5 kept; their count on every reader (SD K_rank on
D9/D, M U0/U1 ranks, K_glyph). (b) The header's 8 relabelled-glyph packets (one random bijection of the 83 values on
every body glyph from c1, c0 kept) and 8 random-deck packets (D[0:74] and D9[0:74] uniformly permuted, [74:83]
fixed), `random.Random(772)`, through the same code: K_glyph must stay 67 (code check); their K_rank / M ranks are
reported against the eyes.

**Power check (fixed).** An arm is *testable* on a reader only if its F 5th percentile (in every cell and both
languages) lies above the 99th percentile of the 99 N3 packets on that reader. Untestable arms are reported and
never excluded.

**Exclusion (fixed; a deliberate tightening of the queue's rule).** An arm is excluded on a reader, for every
table, mask, row order and clock source, iff it is testable there and the eye count lies below the 0.1 percentile
of **F** in both languages and every deck/frame cell of that reader. The queue's literal statistic (K through a
random table) is also reported; an arm whose K band excludes but whose F band does not is "excluded for random
tables only" and does not count toward the verdict (the queue's rule claims "every table", which only F supports).

**Unfair κ (validity check).** For each c at which G(c) is excluded on SD, 20 plants (10 EN27, 10 FI30) on SD D
c1: local search over κ (moves of one glyph to another class, random order, up to 1,500 re-encodings per plant, the
table fixed) minimising the plant's F. Report the drop in F and K from the starting balanced κ.

**Fork side (G only).** For each c with G(c) not excluded by count on some reader: header edit model (20 shared
Kalevala letters of burn-in, k = 1..4 random different letters at offset 20, 60 shared letters after), 2,000
trials per language and k, readers SD D c1, M D F3U1, M D F3U0 and reader-free c3, random balanced κ and random
tables. Measure p1 = P(exact glyph return at the first re-agreed letter, offset 20+k) and h = P(return at a later
offset | still unequal at the previous offset, letters equal); p_ret = max(p1, h) over language and k. Fork bound =
p_ret^8 for the eight returns (E1/W1 c29, c37, c55; E4/E5 c25, c29, c35, c38, c42), a likelihood bound under a
random κ, not a discovery p. Also median X_4 and share X_4 <= 4.

**Decision (fixed now).**
- NOTHING if on SD, M U1 and reader-free, H1 and every Hb(m) are excluded, and every testable G(c) (random κ) is
  excluded by count or has fork bound < 10^-3. Then name the W725/W748/W756 UNKNOWN cells settled (for
  Kalevala-like text) and state what stays open on U0.
- LEAD if some arm (random tables) has a K 5–95% band containing the eye count in every cell of some reader (SD,
  U1 or reader-free), its fork bound is at least .05 (H1/Hb/d0: no fork bound, condition treated as met), and at
  most 10% of the 99 N3 packets fall inside that band.
- Otherwise UNCLEAR.

**Rules.** No fitted Eye recovery, no inferred text, no gate. At most two heavy processes; my own child processes
are killed before finishing. Exact paths only; the private Finnish fixture is never touched. Menu size reported.

## What was run
Python (numpy), at most two of my processes at a time, none left running (checked). Scripts in
[scripts/work/W772](../../scripts/work/W772/), receipts in [results/work/W772](../../results/work/W772/). Order:
`run_letters.py 1000`, `run_nulls.py`, `run_G.py 1000 200`, `fork.py 2000`, `decide.py`, `unfair.py 2`, `named.py 200`,
then the post-hoc `posthoc.py`. Layout: `w772lib.py` imports W765's `w765lib.py` and W721's `w721lib.py` (copied next
to the scripts) and reads `messages.json`, `trigrams.csv`, `deck.json` (W671) and the Kalevala texts as `kal_en.txt` /
`kal_fi.txt` from `./data` (or `W765_DATA`). `named.py` imports W756's `w756lib.py` from `../w756` in its work-folder
layout (`lib/` = W720's `w720lib.py` + `w721lib.py`, `in/` = the data files under their repository names).
Seeds: string seeds `W772/<arm>/<lang>/<cell>`; N3 7720; header packets 772; post hoc 77201.

**Checks.** Eye counts recomputed two ways (W765 `stats_one` with explicit list deletion for SD in both frames; W721
`y_machine` for M) equal the published values (51, 56, 69, 38/44, 40/46, 67). Every plant reproduces the eyes'
first-difference matrix (0 rejected trees). The first 50 plants of every SD and M band were re-read with W721's
`y_sd` / `y_machine`: the trace equals the planted ranks and no adjacent doubles (all passed). W725's row machine:
`physical()` (ported verbatim) gives the same glyph as the composed slot map, and its SD rank equals that slot, on the
first plant of every cell. W756: `encode_wire` -> `trace` and `decode_literal` round-trip on the first plant of all 48
cells. d0 reproduces W765's h = 1 band (5th percentile 210-233, 95th 292-313; W765: 212-317). All 16 header
packets keep K_glyph = 67 (code check).

**Deviations from the fixed text (none touch a decision).** d0 was drawn with this item's letter code (the same law
as W765's `per_clock_tables` with h = 1, on W765's unchanged `plant_letters`) and matched W765's published band rather
than calling `plant_packet`. For d0/H1/Hb, K was counted on the planted ranks directly: by construction they equal
the SD and M trace ranks, so no glyph encoding is needed; the G arms were encoded and re-read. The fork side ran for
every c, a superset of the c not excluded by count.

**Menu.** Decision: 4 readers (SD, U1, U0, reader-free) x 16 arms (d0, H1, Hb1-4, G at 10 values of c) = 64
assessments, plus 36 slot-κ variants on SD and reader-free (2 x 2 x 9). Bands: 24 letter-arm bands x 1,000 plants;
260 random-κ G bands x 1,000; 180 slot-κ bands x 200; 48 W756 cells x 200; 96 W725 bands (12 cells x 4 m x 2 languages)
x 200. Total about 351,000 plants. Nulls: 99 N3 packets, 8 relabelled + 8 random-deck packets. Fork: 4 readers x 10 c
x 2 languages x k = 1..4 x 2,000 = 640,000 trials. Unfair κ: 20 plants x 1,500 re-encodings. Post hoc: 999 N3 + 2,000
plants.

## Results
**Eyes and N3 (99 uniform-label packets with the eyes' opening tree).**

| reader | eye count | N3 mean | N3 99th pct |
|---|---:|---:|---:|
| SD D9 / SD D (c1 = c3) | 51 / 56 | 42.6 / 42.9 | 70.0 / 58.0 |
| M U1: F2 D9, F2 D, F3 D9, F3 D | 38, 44, 40, 46 | 41.5-42.3 | 64.0-65.0 |
| M U0 (any deck) | 69 | 44.3 | 69.0 |
| reader-free (K_glyph) | 67 | 41.9 | 69.0 |

Header packets (K_rank / M ranks): relabelled SD D9 54-69, SD D 44-64; random decks SD D9 45-68, SD D 50-66; U1 27-53.
The eyes are inside these ranges (as in W765/W769); U0 is 69 in every header packet.

**Letter arms (F = equal-input floor, valid for every table; K = equal ranks under a random table). Percentiles over
1,000 plants, ranges over EN27/FI30 and frame starts c1/c3.**

| arm | F 0.1 / 5 / 50 / 95 | K 5 / 50 / 95 | testable (F 5th > N3 99th) | eye below F 0.1? |
|---|---|---|---|---|
| d0 (control) | 183-206 / 210-233 / 249-270 / 292-313 | = F | yes, all readers | yes: excluded everywhere |
| H1 | 10-13 / 19-22 / 30-36 / 46-59 | 53-56 / 69-76 / 91-104 | **no** | no |
| Hb1 | 92-104 / 109-121 / 138-152 / 179-195 | 128-139 / 158-171 / 200-213 | yes | **yes: excluded on SD, U1, U0, RF** |
| Hb2 | 38-46 / 52-59 / 74-84 / 116-126 | 80-88 / 105-114 / 143-154 | no | no (SD, U1: eye below K 0.1 only) |
| Hb3 | 14-21 / 24-29 / 41-48 / 72-80 | 57-62 / 77-84 / 108-117 | no | no |
| Hb4 | 4-6 / 11-14 / 23-26 / 51-56 | 44-47 / 61-66 / 90-95 | no | no |

**G(c) (random balanced κ; F min over cells and languages).**

| c | SD: F 0.1 / F 5 | SD verdict | U1 verdict | U0 | reader-free (eye 67) | fork bound SD / U1 / U0 / RF |
|---|---|---|---|---|---|---|
| 2 | 79 / 104 | excluded | excluded | excluded | excluded | 4.7e-4 / 2.6e-14 / 5.2e-3 / 4.9e-3 |
| 3 | 50 / 66 | untestable (K only) | untestable | untestable | untestable* | 1.2e-5 / 5.5e-14 / 1.6e-4 / 2.4e-4 |
| 4 | 33 / 49 | untestable | untestable | untestable | untestable | 2.1e-6 / 1.5e-13 / 1.8e-5 / 2.3e-5 |
| 6-83 | <= 20 / <= 30 | untestable | untestable | untestable | untestable | <= 1.7e-6 everywhere |

*Reader-free G(3) with slot κ (mod / block) passes the power check but is not excluded (F 0.1 = 59.6 / 59.4 < 67).
Slot κ (slot in D9/D mod c, or block) gives the same bands as random κ within sampling error (G2: F 0.1 = 90.6 / 90.2
vs 79). Fork returns at the first re-agreed letter (p1) are about 1/c x 2/3 on SD and about 1/c on U0 and reader-free.
On U1 they are 0.01-0.03 for every c: the rotating deck never falls back into step (X_4 <= 4 in 2-4% of k = 1 forks).
Share X_4 <= 4 at k = 1 on SD: c = 2 83%, c = 3 66%, c = 8 31%, c = 83 5%.

**Unfair κ (G(2), SD D c1, 20 plants).** Starting from balanced κ, F = 116-196 (mean 151 EN, 132 FI); after local
search on each plant's own text, F = 54-107 (means 84 / 67), K = 75-138. Two of 20 plants reach F <= 58 (one 54). The
G(2) exclusion therefore rests on κ being chosen without regard to the text. A text-tuned κ halves the floor and can
reach the eyes' level. Class sizes stayed near balanced (42-48 / 35-41).

**Named checks (200 plants per cell).**
- W756 (all 48 cells, an H1 instance): F equals H1's floor (5th percentile 17-25, median 28-37), so the cells are
  untestable; K 5th 50-58, 95th 86-105. **W756's 12 FI30 UNKNOWN cells are not settled.**
- W725 row machine (12 cells x m, fixed random rank per letter, random bits): m = 1 floor 0.1 pct >= 81, so it is
  excluded on SD for both decks. W725 itself already excluded m <= 2 at <= 37 letters. m = 2 / 3 / 4: floor 0.1 pct
  37.6 / 14 / 3, not excluded. K_glyph, the queue's literal statistic, has a 0.1 pct of 67.6 / 45.8 / 33.8 / 27.4 for
  m = 1-4. **W725/W748's 3- and 4-bit cells are not settled.**

**Decision by the fixed rule: LEAD** (`decision.json`). NOTHING fails because H1 and Hb(2-4) are untestable on every
reader. LEAD fires for reader-free **H1** (K band 52-100 contains 67; 8 of 99 N3 packets fit the same band) and
reader-free **Hb(3)** (band 56-117; 2 of 99). No SD or U1 arm qualifies: SD D9's 51 is below every H1/Hb3 band, and the
SD/U1 bands that do contain the eyes (Hb4, G >= 12) fit 14-86% of N3. G arms fail on the fork bound.

**Post-hoc check of the LEAD (written after the decision; descriptive, no rule).** Under a key that reads (clock,
letter, previous letters), two panels that share three letters at the same position print equal glyphs at two
positions in a row. R2 counts such adjacent pairs of same-position coincidences in the 3,514 cells.

| | K_glyph | R2 | coincidence events |
|---|---:|---:|---:|
| eyes | 67 | **0** | 46 |
| N3, 999 packets: median [5, 95] | 41 [29, 58] | 0 [0, 2] | 34 [25, 43] |
| reader-free H1 plants, EN / FI: median | 76 / 69 | **10 / 6** | 57 / 53 |
| reader-free Hb(3) plants, EN / FI: median | 82 / 78 | **9 / 6** | 62 / 59 |

P(R2 <= 0) is .004 / .014 under H1 and .004 / .012 under Hb(3) (500 plants each, add-one). The eyes' extra
coincidences are isolated, like chance hits, not the clustered hits a letter-history key gives. W771 (finished during
this run) also finds that a within-panel glyph-shuffle null, which keeps the eyes' glyph frequencies, leaves only about
10 extra events at the same position (p = .06). N3's uniform labels, the LEAD rule's genericity control, overstate how
rare 67 is. So the LEAD restates a known, mostly frequency-driven excess and fails its own mechanism post hoc. It is
reported as UNCLEAR, not SIGNAL.

## Limits
- The floor F is valid for every table and clock source, but its *bands* come from Kalevala text (EN27/FI30) with the
  eyes' opening tree and copy runs. Plaintext with rarer letter coincidences lowers F. The 37-symbol cells of
  W725/W748 are covered only for text like these (extra symbols unused).
- Hb(m) bits are random fair coins per letter. A bit split balanced by letter mass would lower F slightly. G's floor
  assumes a κ chosen without regard to the text; the unfair-κ check shows how much tuning lowers it.
- 0.1 percentiles come from 1,000 plants (200 for slot-κ and named cells), so they sit near the 1st-2nd smallest
  value. N3 has 99 packets, as specified; its 99th percentile is noisy (58 vs 70 for SD D vs D9).
- Fork bounds are likelihoods under a random κ and random tables, not discovery p-values. A κ built to keep the eight
  observed predecessor pairs in one class is not excluded by them.
- U0 counts are the same for every deck: U0 exclusions (d0, Hb1, G2) concern U0-read ciphers only, not D.
- The reader-free arms print glyphs from 83 values without a no-double rule; this changes chance coincidences only.
- Mapping: the queue's decision vocabulary has LEAD; the WORK_SUMMARY has none. A LEAD that fails its post-hoc
  mechanism check and rests on a uniform-label null is recorded as UNCLEAR.
- No fitted recovery, no gate, no decoding (nothing is forced: an unequal glyph only forbids equal inputs).

## Next
1. Pre-register R2 (adjacent same-position coincidences, eyes = 0) as a screen for any rule whose glyph is a function
   of (clock, letter, short history) on any reader. It is cheap (about 30 minutes with `posthoc.py`). On plants it
   separated reader-free H1/Hb3 at p ~ .01 post hoc. Fix its null (W771's within-panel shuffle) and its power on SD/U0
   plants first.
2. Hb(2)-Hb(4), the only arms the count and forks leave open, through W774's echo count with coarsened taps: a changed
   letter's echo is hidden whenever its bit equals the original's (about 1/2). Count the required coincidences on the
   eyes' forks against planted texts (about 45 minutes).

WORK_SUMMARY id=W772 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=46
