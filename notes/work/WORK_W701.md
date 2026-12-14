# W701 — Can an autokey hide the letters in the dealt deck? (Claude Opus agent, claude-opus-5-5, 09:24–09:50 UTC)

## Result
- **Tested:** the seeded deck (D after 82 swaps, or D9 after nine) used as a GAK-style deck: each glyph's current slot r gives a
  rank y = r - 1, the glyph is swapped to the top (optionally the rest rotated by r), and the letters hide behind an autokey
  y = x +/- k, where k is a shared primer for the first L letters and then the earlier letter, the earlier rank, or their sum.
  72 machine settings, every primer length from 1 to the longest body, alphabets of 27, 30 and 37 letters: 29,232 cells.
- **Result: NOTHING.** Not one cell admits a shared primer: no primer of any length, under any naming of the letters onto
  0..A-1 (and, in an extension, onto any block of A consecutive ranks), keeps all nine bodies inside even 37 letters. The
  bodies need at least 65 letters. All 9,744 failure proofs were checked by direct decoding. The six literal primers (NOITA
  ... TAIVAANNUPPI; 1,728 settings) give no complete panel, at most 4 legal symbols from the start and at most 11 in-alphabet
  symbols anywhere (letter salad); every decode re-encrypts exactly.
- **Why it fails:** with a long primer this is "one secret shift per position, shared by all nine messages". At 103-108 of
  the 134-136 positions the nine messages' deck ranks are spread over more than 37 of the 82 values, so no shift fits; with
  a short primer the feedback chains wander over 78-82 of the ranks.
- **Null:** decks with the first 74 cards reshuffled (99 per deck) need the same 64-69 letters and also never admit a primer.
  D without rotation needs 65, lower than 96 of 99 controls (p = 0.04 one-sided, about 0.08 for the two decks): not a lead.
- **Not shown:** keyed (non-consecutive) letter sets inside the arithmetic, homophones, feedback that moves cards instead of
  shifting the rank, and other deck updates; this closes only the stated autokey-on-slot-rank family.

## Test as fixed before running
Written 2026-12-14 about 09:28 UTC, before any decoder or count ran on the eye data. Spec: the W701 section of
`notes/work/IDEA_QUEUE.md` (batch 37). Built on W671 (deal), W672 D/E, W676 follow-up 8, W678 (deck-autokey on raw
labels), W088 (primer-free shape bound), W679 (one common start state, dealt card outside it).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions from c0;
values re-derived independently from the base-5 digits in `data/derived/trigrams.csv` and compared cell by cell.
Key material, regenerated here and compared with `results/work/W671/deck.json`: S = 234899046, s <- 16807 s mod p
before each draw, p = 2^31-1, j = floor(((i)s + floor(p/2))/p) for i = 82..1 (the batch's R(i+1)), swap i, j.
D9 = deck after nine swaps (state 1465118639), D = after 82 (state 278659395); both must hold c0 in slots 74..82.
No other key material; nothing is fitted on the eyes.

**Machine (card emission, GAK-style top hold).** Deck B (slot -> card). Frames, reset per panel:
- F1: payload c1..end; at reset swap the preceding glyph c0 into slot 0.
- F2: payload c3..end (c1 = 66, c2 = 5 kept verbatim); at reset swap the preceding glyph 5 into slot 0.
- F3: payload c1..end; B untouched, its slot-0 card is a common held top.
At each payload symbol c: r = current slot of c; r = 0 is a rejected top read (setting fails there). y = r - 1
(0..81). Swap slots r and 0. Update U0: nothing more; U1: rotate slots 1..82 left by r.
F1 gives each panel a different start deck; by W679 that is outside the common-start class. It is run because the spec
names it, and its opening agreement is reported; F2 and F3 are common-start frames.

**Autokey.** y[t] = x[t] + k[t] (sign +) or y[t] = x[t] - k[t] (sign -), mod 82; x in 0..A-1, A = 27, 30, 37.
For t < L, k[t] = p[t], a primer common to all nine panels (restarted per panel). For t >= L, k[t] = x[t-L] (KX),
y[t-L] (KY) or x[t-L] + y[t-L] mod 82 (KXY). L = 1 .. longest payload (136 for F1/F3, 134 for F2).
Menu: 2 decks x 3 frames x 2 updates x 2 signs x 3 keys = 72 machine settings; x 134/136 lengths = 9,744
(setting, L) pairs; x 3 alphabets = 29,232 count cells (corrected count; the draft said 9,756 / 29,268).

**Count (the necessary condition).** The chains t = j, j+L, j+2L, ... are independent and each depends only on p[j].
For each residue j try all 82 values of p[j] in every panel, intersect the legal sets across panels; the number of
legal shared primers is the product over j. Zero closes that cell for every letter naming onto 0..A-1. For each zero
cell keep a failure certificate (one empty residue and a small set of chain cells whose excluded values cover all 82
primer values). Also record, as a margin statistic, W = the smallest alphabet width (offset 0) with a nonzero count.
Second, independent count: propagate each chain cell as a + s*p[j] mod 82 (s in {+1, -1, 0}) and intersect 82-bit
interval masks; it must equal the first count in every cell.

**Literal primers.** NOITA, LUMIKKI, SAMPO, SALAKIELI, KIRJOKANSI, TAIVAANNUPPI at their own lengths L, as ranks in
EN27 (A=27) and FI30 (A=30, A-Z Å Ä Ö), each with space first (rank 0) and space last: 6 x 4 = 24 key/alphabet pairs
x 72 settings = 1,728 literal settings. A panel is complete if every x < A. Every complete panel is rendered and read
by me; the longest legal prefixes are rendered and read too. Every literal decode is re-encrypted by an independent
forward encoder (inverse-position deck) and must reproduce the payload exactly, framing included.

**Success / failure rule.** Readable = sustained English or Finnish in at least one complete panel under one fixed
setting, with exact independent re-encryption of all nine panels; then stop widening and verify. A nonzero count is a
necessary-condition pass only: if any cell at A <= 30 has 1-100 legal primers, decode all of them, render with the
four fixed literal alphabets (no naming fit) and read them; a primer forced uniquely by the range constraint is
reported as a necessary-condition result, not a key recovery. Zero in every cell closes this machine family (all
shared primers, all lengths, all namings onto 0..A-1). Context null for W: 99 control decks that permute B[0..73]
uniformly (Python Random(701)), keep slots 74..82, same 72 settings; report where the eyes' menu-minimum W falls.

**Controls, all before the eye run.** (1) deck and data checks above; (2) two independent y-stream implementations
(slot array vs card-position map) agree on every panel; (3) both count methods agree on every cell; (4) tiny decks
(5-7 cards, modulus n-1, A = 2-3, L = 1-3, 2-3 panels) where full enumeration of whole primers equals the product
count; (5) planted English (EN27) and Finnish (FI30) Kalevala packets with the eye payload lengths, encrypted under
all 72 settings with random primers of several lengths: the true primer must be legal, decoding must return the text
and re-encryption must be exact; (6) delayed-wrap plants (primer values 80-81, so y wraps mod 82 only later);
(7) conflicting panels (each panel its own primer): per-panel counts must be >= 1, and the joint count should
usually drop to 0.

**Added after the main run (does not change its rule).** Any-offset extension: letters may sit on any block [o, o+A-1] of
the 82 ranks. Algebra: primer cells absorb o; KX-/KXY- are offset-free; KX+/KXY+ shift every post-primer cell by 2o (41
shifts); KY shifts its fixed cells by o (82 shifts). Checked against direct per-offset decoding (150 random + 12 eye cases).

## What was run
Python 3 with numpy, no installs or downloads; scripts in `scripts/work/W701/`, run from a folder holding `messages.json`,
`trigrams.csv` (both `git show origin/main:data/derived/...`), `deck_w671.json` (= `results/work/W671/deck.json`) and the two
Kalevala texts as `kal_en.txt`, `kal_fi.txt`:

```
python controls.py      # deck/data checks, 600 tiny enumerations, 864 planted packets        (18 s)
python eyes.py          # y streams, opening test, counts (3 methods), certificates, literal primers (51 s)
python null.py D9 ; python null.py D   # 99 control decks each (about 8 min each, two processes)
python offsets.py       # any-offset extension (6.5 min)
python summarize.py     # null comparison, literal_top.txt, summary.json
```

Compact results in `results/work/W701/`: `summary.json`, `controls.json`, `eye_counts.json` (every setting: width by
primer length, nonzero cells, opening test), `certificates.json` (one verified failure proof per (setting, L) at A = 37,
which also covers 27 and 30), `literal.json` (all 1,728 literal settings: legal prefixes per panel), `literal_top.txt`
(the 24 longest-prefix literal settings in full and the 60 longest in-alphabet runs), `null_D9.json`, `null_D.json`,
`offsets.json`. The 3.2 MB file of all literal renderings is left out; `eyes.py` rebuilds it.

Overlap: W088 tested plaintext autokey on raw labels mod 83 (no deck); W678 tested x = D[c_k] - c_(k-m) on raw labels;
W672 D read differences on a circular permutation; W676 follow-up 8 bounded arbitrary synchronized turns (65-68 needed).
None used the swap-to-top deck with a shared primer and feedback on slot ranks. W695, W696, W698 (finished during this
run) do not overlap.

## Results

### Controls (all passed, before the eye run)
| Check | Result |
|---|---|
| messages.json vs base-5 digits in trigrams.csv | 1,036 / 1,036 cells equal |
| D vs W671 deck.json; states | equal; D 278659395, D9 1465118639; both deal c0 into slots 74..82 |
| Tiny decks (5-7 cards), whole-primer enumeration vs product count, both count methods | 600 / 600 equal (300 planted, all nonzero) |
| Planted EN27/FI30 Kalevala packets, 72 settings x 4 primer lengths (1, 7, 24, 136) + delayed wrap (primer 80/81) | 720 / 720 true primers legal; 6,480 panels decoded exactly and re-encrypted exactly; two y implementations agree |
| Conflicting panels (each panel its own primer, L = 7) | 144 / 144 joint counts zero while every single panel stays legal |
| Fast vectorised count vs brute force | 3,000 random cases + every eye cell equal |

### Opening test (W679)
The common-start frames F2 (c3, 5 on top) and F3 (c1, deck untouched) agree on every shared opening by construction. F1
(c0 swapped to the top, so each panel starts from a different deck) disagrees under D at c11 between E1 and W1, because the
swap displaces card 70, which the E1/W1/E2 opening reads there (exactly W679's argument); under D9 the displaced card is 0,
which no shared opening reads, so F1/D9 passes. All 72 settings decode every body without a forbidden top read.

### Shared-primer counts on the eyes
| | Cells | Nonzero at A = 27 / 30 / 37 | Smallest width needed (offset 0) | Any offset |
|---|---:|---:|---:|---:|
| D9, both updates (36 settings) | 14,616 | 0 / 0 / 0 | 68 | 67-68 |
| D, no rotation (18 settings) | 7,308 | 0 / 0 / 0 | 65-66 | 65-66 |
| D, rotate by r (18 settings) | 7,308 | 0 / 0 / 0 | 68 | 68 |
| **All** | **29,232** | **0 / 0 / 0** | **65** | **65** |

Width needed by primer length (smallest over all 72 settings): L = 1: 82, 5: 80, 10: 79, 20: 76, 40: 73, 60: 71, 80: 69,
L >= 98: 65. Short primers fail because the feedback chains (x[t] built from x[t-L] and y[t-L]) spread over almost all ranks;
long primers fail at single positions: 103-108 of the 134-136 positions, the first already at c3-c6 just after the first
fork, each alone need more than 37 letters for one shared shift. Every zero cell has a certificate (one to three chain cells, mean 1.8,
whose excluded primer values cover all 82), each re-verified by decoding the chain directly for all 82 values.

### Null (context for the width only)
| Deck | Eye smallest width | 99 controls (first 74 cards reshuffled, tail kept) | Lower tail (inclusive +1) |
|---|---:|---|---:|
| D9 | 68 | 65: 5, 66: 22, 67: 39, 68: 27, 69: 6 | 0.94 |
| D | 65 | 64: 1, 65: 2, 66: 19, 67: 52, 68: 21, 69: 4 | 0.04 |

No control admits a primer either (0 nonzero cells at any A). The D value is the minimum over 36 settings compared with the
controls' minimum over the same 36; across the two decks the corrected tail is about 0.08. It is not a lead.

### Literal primers
1,728 settings (6 words x EN27/FI30 x space first/last x 72 machines), 15,552 panels, all re-encrypted exactly by an
independent forward encoder. Complete panels: 0. Longest legal prefix: 4 (the SALAKIELI rows reading the shared opening
as "ÄLTL" / " NVN"). Longest in-alphabet stretch anywhere: 11 symbols, e.g. "GHOWRTTFBJ" (D9/F1/U0/-/KX/SALAKIELI, E1)
and "TWMWQDS ALF" (D/F2/U0/-/KX/SALAKIELI, E4); on average 34.8% of cells fall in range (chance 33-37%), at most 42.1% in one setting. I read the 24
longest-prefix settings in full and the 60 longest runs: no English or Finnish word longer than chance fragments.

## Limits
- Tier 1 on exposed data; no fitted key, no gate. The count is a necessary condition: zero closes a cell for every naming of
  the letters onto 0..A-1 (and, by the extension, onto any A consecutive ranks), nothing more.
- Only this machine: rank = slot - 1 after a swap-to-top hold, optional tail rotation by r, arithmetic mod 82. A keyed
  alphabet that places the letters on a non-consecutive set of ranks, homophones, mod-83 arithmetic on slots, and feedback
  that changes the deck itself are not covered.
- Frames are those of the spec: c1 with c0 on top, c3 with 5 on top, c1 untouched. F1 breaks W679's common start under D.
- The null is descriptive context for the width, not part of the decision rule.

## Next
1. **Keyed letter set inside the arithmetic (about 40 min).** Replace the interval 0..A-1 by an unknown set of A ranks shared
   by all positions; for long primers this asks whether the nine ranks at each position, up to one shift, fit in one common
   37-set (a difference-set covering test, as in W088's translate test). It would close the last obvious escape of this
   family.
2. None other from this family: every D-keyed shift rule tested so far needs 64-69 letters at single positions, so the next
   tests should change what drives the cards (plaintext-dependent deck moves), not the shift.

WORK_SUMMARY id=W701 verdict=NOTHING readable=no gate=none eye_data=yes minutes=26
