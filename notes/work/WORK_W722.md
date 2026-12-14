# W722 — Let each word choose where its space card lands (Claude Opus agent, claude-opus-5-5, 11:36–12:53 UTC)

## Result
- Tested the whole family the queue describes, as a yes/no feasibility check, not a key fit. The deck (D or D9) is
  reset for each message at c1 or c3. Letters sit on fixed slots and the cipher emits the card on the letter's slot. The
  deck then turns left by a fixed step d. At every space (slot h) the emitted card is swapped with **any slot the author
  likes**, chosen again at every space, in every message, even on identical openings. Banks of exactly 27, 30 or 37
  slots; a letter that is not a space can never re-emit the card it just sent. That makes 27,224 deck/start/d/h cells.
- **No cell works, for any partner choices, plaintext or letter naming.** In every cell at least 8 of the 9 messages are
  impossible even on their own. Some message fails within its first 20 body symbols, usually within 4-9. No
  full message run passed anywhere; 27 of 735,048 single-message runs hit the search limit, all in cells
  that other messages already rule out. Even without the no-double rule some message needs more than 37 slots, in every cell
  (Follow-up 1).
- The check works. It agrees exactly with brute force on tiny decks (87,179 decisions). It accepts all 80 English and
  Finnish texts planted with random, repeated-no-op, all-different and double-space partner choices, and rejects all 80
  random ciphertexts within 3-15 symbols. A separate physical-deck program that tries all 83 partners at every space
  confirms every one of the 81,672 exclusion certificates.
- The E1/W1 rejoin: in planted texts this mechanism does re-synchronise after a one-word difference of the same length
  (400 of 400 plants keep ≥13 identical symbols; 0 of 400 when the word length changes). But with D or D9 no cell can
  write E1 even up to c47 (every search dies between c44 and c47), so it cannot be how the eyes rejoin.
- It does not show anything about other reset decks or slot orders, an advance that changes per letter or word, moves
  of several cards at a space, swaps on letters other than space, or position emission.

## Test as fixed before running
Written about 11:44 UTC, before any search touched the eye bodies; Follow-up 1 added at about 12:09 UTC.

Inputs: data/derived/messages.json (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, every value cross-checked
against the base-5 digits in data/derived/trigrams.csv; lengths 99..137. Key material: D (82 rounding draws from
234899046, ends at 278659395) and D9 (first nine swaps, ends at 1465118639), both checked to deal 50 80 36 76 63 34 27 77 33
from slots 74..82; D checked equal to results/work/W671/deck.json. Frames: reset to the same B at c1 (66, 5 encrypted)
or at c3 (c0..c2 verbatim); c0 external (W679). Payload clock t = 0 at the frame start.

Family (W722 queue text): letters have fixed reader slots; the cipher emits the card at the reader slot r; then the deck
rotates left by d (new[i] = old[i+d mod 83]); only if r = h (the space slot) the emitted card, now at h-d, is swapped
with ANY slot q of the rotated deck (q = h-d is the no-op). The partner may differ at every space and between panels,
even on identical prefixes. d = 1..82, h = 0..82, both decks, both frames: 4 x 6,806 cells. One common bank of exactly
A = 27, 30 or 37 slots across all nine panels contains h and every reader. Ordinary safety: for every bank slot r != h,
r-d is not in the bank. Relaxed version: space landings unrestricted. Stricter version (only on survivors): every chosen
landing is also outside the bank.

Coordinates: v = (r-h)/d mod 83 and U(card) = (slot-h)/d + t. Without swaps U is constant, the reader at clock t is
U(c)-t, a space is U(c) = t, and the safety rule is exactly "the bank is an independent set of the path 0-1-...-82
containing 0". A swap at a space at clock s exchanges U(c_s) = s with the U value of any card X.

Primary decision (a sound relaxation, so a zero excludes the exact family): R-lazy. A card emitted at a space becomes
FREE: at its next read it may take ANY reader (0 = a space again). Each space s creates one token; any later card that
has not been read since s may use it once at its first read after s and then reads s-t on that diagonal (the displaced
partner). This drops the coupling "emitted card takes the partner's old value" and permutation consistency, so every
real partner history maps into it. Search: depth-first over clocks, branching only on FREE reads and token use, a
failed-state memo (128-bit key of panel, clock, bank, future cards' states, open tokens), prune when |bank| > A, two
adjacent bank sites, or the maximum independent extension on the path < A. Order: each panel alone first (a single-panel
zero is a certificate); joint search with the bank carried across resets only for cells where every panel passes alone.
Cap: 20,000,000 states per deck/frame; capped cells stay UNKNOWN.

Independent check: a separate Python implementation on a physical list deck (real rotation, real swap, explicit
enumeration of all 83 partner slots at every space, merged only when the future-read cards end up at identical slots,
exact family, no relaxation) recomputes every single-panel verdict used as a certificate, with its own bank/safety logic.

Controls (before the eye run): exhaustive tiny decks (n = 5, 7) with forward enumeration of every bank and partner
string versus both searches; full-size bilingual plants from data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt
(NFC uppercase, runs outside the alphabet collapsed to one space; EN27 A-Z+space, FI30 +ÅÄÖ), random legal banks and
random partners at every space, Python Random(722): every plant must pass both searches at its true A; plants with
consecutive spaces, no-op partners (skips) and a plant whose successive spaces need different partners included.

Success/failure rule: a cell passes only if the relaxed search finds a path for the joint bank; zero passes in a cell
excludes every word-dependent partner choice with ordinary safety for that cell (any plaintext, any letter naming, any
alphabet of the stated size). If a cell survives: run the stricter landing rule and the exact physical search; report
what is forced, decode only forced letters, read them and check exact re-encryption. No p-values, no fitting.

Rejoin (E1/W1 c37..c49, 13 symbols, plus c29..c32): (a) direct necessary test: E1+W1 jointly through c49 under the same
relaxed search, reported separately per cell; (b) descriptive plant check: under this family two Kalevala texts that
differ in one word (same length and different length) are encrypted with word-chosen partners; report how often the
ciphertexts rejoin for >= 13 symbols after the differing word. This shows whether the mechanism can produce such a
rejoin; it is not a statistical test on the eyes.

**Follow-up 1 — width only (fixed ~12:09 UTC, after the A = 37 safety result and before any width-only run)**
Drop the ordinary-safety rule and the extension test; keep only one common set of at most 37 slots containing h and
every reader (any partner at every space, same relaxed R-lazy model, binary built from the same source with
-DWIDTH_ONLY). Each panel alone first, cap 2,000,000 states per panel run. Width <= 37 contains widths 27 and 30, so a
zero closes all three sizes even if letters could double. Nonzero cells go to the joint search; a survivor would only
be compatible with the width condition (UNCLEAR), a cap is UNKNOWN. Certificates are replayed by phys.Exact with the
safety rule switched off.

*Change made during the run, disclosed.* The all-panels width run with the 2,000,000 cap had not finished
its first deck/start after 13 minutes. I timed 12 sample cells (D9 c1: 11 failed, 1 capped, and the next message
then failed). After that sample I restarted with the same decision rule but stopping at the first failing message per
cell, longest messages first, capped at 200,000 states per message run, and the replay capped at 100,000. This changes
only how much is computed, not what counts as an exclusion. A cell with no failing message would have gone to the
joint search.

## What was run
Everything is in `scripts/work/W722/` (run from that folder; data are read from the repository paths, local copies take
precedence). Compact results are in `results/work/W722/`. At most two processes at a time, no installs (Python 3.12 + clang 21).

```sh
clang++ -O2 -std=c++17 -Xlinker /STACK:536870912 -o lazy.exe lazy.cpp            # primary relaxed search
clang++ -O2 -std=c++17 -DWIDTH_ONLY -Xlinker /STACK:536870912 -o lazy_width.exe lazy.cpp
python load.py                 # data cross-check with trigrams.csv, D/D9 rebuild, D == W671 deck.json
python tiny.py                 # exhaustive tiny decks: forward image vs phys.Exact vs relaxed search
python plants.py               # 80 bilingual plants + 80 random ciphertexts
python eyes.py 37 2000000      # eye single-panel runs, all cells (then 30,27)
python certs.py 37; python replay.py 37            # compact certificates, independent exact replay (also 30, 27)
python rejoin.py a; python rejoin.py b; python rejoin.py c
python width.py 37 200000 D9; python width.py 37 200000 D        # Follow-up 1, first failing message per cell
python width_replay.py 37 width_certs_A37_D9.json; python width_replay.py 37 width_certs_A37_D.json
```

How the decision works. In the coordinate v = (slot − h)/d (mod 83) a card that no space has touched keeps
U = v + t constant, so the reader at clock t is forced: U(card) − t. A space is v = 0. The no-double rule is exactly "the
bank is an independent set on the path 0–1–…–82 containing 0" (v and v+1 never both in the bank). The relaxed search
lets the card emitted at a space take **any** reader at its next appearance (this covers every partner and the no-op).
Each space also hands out one token: a single later card that has not been read since may read on the space's diagonal
s − t. This covers every displaced partner, and it is looser than the real rule, so a "no" is a real "no". Branching
happens only on those free reads and token uses. A failed-state memo and the path's maximum independent extension
(must reach A) prune the rest.

## Results
### Main test: relaxed partners, ordinary letters cannot double
All 27,224 cells are excluded at every bank size. Each row covers 6,806 (d, h) cells, so 61,254 single-message runs.
"States" counts every search state over those runs and is under the 20,000,000 cap in every row (each run was also
capped at 2,000,000). No cell passed every message alone, so no joint search was needed. A certificate is the
shortest failing prefix: the message and the number of body symbols after which no partner choices can continue.

| Deck / start | A | Cells excluded | Message runs fail / capped / pass | States | Certificate length median / max | Exact replay confirms |
|---|---:|---:|---:|---:|---:|---:|
| D9 c1 | 37 | 6,806 | 61,251 / 3 / 0 | 10,429,497 | 6 / 19 | 6,806 |
| D9 c3 | 37 | 6,806 | 61,251 / 3 / 0 | 12,042,216 | 5 / 16 | 6,806 |
| D c1 | 37 | 6,806 | 61,253 / 1 / 0 | 8,758,900 | 6 / 19 | 6,806 |
| D c3 | 37 | 6,806 | 61,252 / 2 / 0 | 14,820,520 | 5 / 17 | 6,806 |
| D9 c1 | 30 | 6,806 | 61,251 / 3 / 0 | 11,717,045 | 6 / 19 | 6,806 |
| D9 c3 | 30 | 6,806 | 61,251 / 3 / 0 | 12,391,368 | 5 / 16 | 6,806 |
| D c1 | 30 | 6,806 | 61,253 / 1 / 0 | 9,100,636 | 6 / 20 | 6,806 |
| D c3 | 30 | 6,806 | 61,252 / 2 / 0 | 15,097,543 | 5 / 17 | 6,806 |
| D9 c1 | 27 | 6,806 | 61,251 / 3 / 0 | 11,542,516 | 6 / 19 | 6,806 |
| D9 c3 | 27 | 6,806 | 61,251 / 3 / 0 | 12,382,764 | 5 / 16 | 6,806 |
| D c1 | 27 | 6,806 | 61,253 / 1 / 0 | 9,073,983 | 6 / 20 | 6,806 |
| D c3 | 27 | 6,806 | 61,252 / 2 / 0 | 15,096,820 | 5 / 17 | 6,806 |

- In every cell at least 8 of the 9 messages fail alone. The 9 capped runs per bank size are in cells D9 c1 (2,80),
  (11,77), (72,12); D9 c3 (2,1), (11,16), (72,73); D c1 (47,21); D c3 (15,32), (78,29). Each of those cells is excluded
  by the other eight messages. Certificates come from E1 (ties go to E1 because E1/W1/E2 share c1..c24), W2, E3, W3
  and E4.
- The independent exact physical-deck replay (`replay.py`, real swaps, all 83 partners at every space) confirms all
  81,672 certificates (27,224 cells x 3 sizes): no cap, no disagreement. The published source reproduces the D c1
  A = 37 raw output byte for byte.
- Example certificate, D, c1, d = 1, h = 8: E3 begins 66 5 49 75 54 2. Their path positions are 46, 59, 79, 36, 57, 1.
  None of the first five is the space position 0, so no swap can happen and every reader is forced. The sixth needs
  position 1. A letter there hands its card straight to the space slot, so a following space would repeat the card,
  which the no-double rule forbids.
- The stricter landing rule was not needed, because nothing survived the looser test.

### Follow-up 1: width only (no safety rule, no extension test)
Every cell is still excluded. Some single message needs more than 37 slots even when letters may double. The run
stops at the first message that fails, taking the longest messages first and capping each run at 200,000 states.
Every capped run fell through to another message, and every cell got a certificate.

| Deck / start | Cells excluded | Message runs | States | Certificate length median / min / max | Exact replay confirms / capped / contradicted |
|---|---:|---:|---:|---:|---:|
| D9 c1 | 6,806 | 7,375 | 139,749,423 | 50 / 40 / 80 | 6,761 / 45 / 0 |
| D9 c3 | 6,806 | 7,409 | 147,483,244 | 50 / 40 / 79 | 6,768 / 38 / 0 |
| D c1 | 6,806 | 7,408 | 146,921,844 | 50 / 39 / 76 | 6,754 / 52 / 0 |
| D c3 | 6,806 | 7,430 | 151,058,169 | 50 / 38 / 76 | 6,746 / 60 / 0 |

The width certificates are mostly E3 (about 92%). The replay caps at 100,000 exact states per cell. In all, 27,029 of 27,224 are confirmed and 195 capped. The capped cells
rest on the primary search alone, so they stay UNKNOWN for independent confirmation, though no replay contradicted the
primary. Width ≤ 37 contains 27 and 30.

### Rejoin (E1/W1 c29..c32 and c37..c49)
- Direct test: E1 and W1 jointly, from the reset through c49, under the main relaxed search. It fails in all 81,672
  cell/size combinations, with no caps. No setting gets E1 past body symbol c44-c47 (the deepest clock depends on deck
  and start), so W1 never even enters.
- Plants, descriptive only: two Kalevala passages differ in their fifth word, and at each space the partner is the
  CRC32 of the finished word mod 83. With the same word length they rejoin for ≥ 13 symbols in 200/200 English and
  200/200 Finnish plants (median longest identical run 44 and 42). With a different word length they rejoin in 0/400,
  because the turn clock shifts. The mechanism does make clock-aligned rejoins like E1/W1's after an equal-length
  difference. With D or D9 it cannot write the eyes at all.

### Controls (run before the eye search)
- Tiny decks, exhaustive (`tiny.py`): forward images of every bank, letter string and partner string compared with
  both searches on n = 5 (two packet shapes, all 625 ciphertext pairs) and n = 7 (sampled plus every image member).
  Across 87,179 decisions the exact physical search equals the forward image with 0 mismatches. The relaxed search
  never rejects an image member and accepts 71 non-members (expected, since it is looser). No caps.
- Full-size plants (`plants.py`): 80 bilingual nine-message plants at the eye lengths. They come from EN27 and FI30
  Kalevala text, random legal banks of 27/30/37, both decks and both starts, with 125-218 spaces per plant. Partners
  were uniform random, always the no-op ("skip"), all different at successive spaces, or included double spaces. All
  80 pass the joint search at their true setting when the true readers are used only as move ordering (at most 1,027
  states). Without that ordering 705/720 single-message runs pass, 15 hit a 2,000,000 cap, and 0 fail. 80 random
  no-double ciphertexts of the same lengths all fail at the plant's (d, h), within 3-15 symbols. The exact physical
  search accepts 72/72 planted 30-symbol prefixes (`rejoin.py c`).

## Limits
- Closed: one fixed advance d, one space slot h, an arbitrary single swap of the emitted card at every space, both
  decks, both starts, banks of 27/30/37 with ordinary letters unable to double (and, per Follow-up 1, with letters allowed to double, at any width up to 37).
  The stricter landing rule was not needed: nothing survived the looser one.
- Open: other reset decks or affine slot charts, advances that change with the word or letter, several cards moved per
  space, moves on letters other than space, position emission, homophones (several slots per letter).
- Process note: my first background launch of the A = 30/27 run did not exit as I expected, and a second copy ran
  alongside it. With the width run that made three processes, above the two-process rule, for about 15 minutes. I
  stopped the duplicate. Both copies wrote identical deterministic files, and every certificate was replayed against
  the original data by the separate exact program, so a race could not have produced a false exclusion.
- The exclusion comes from the forced readers between spaces. Under a constant advance spaces are rare (only reads whose
  card happens to sit on h), so the free partner can rescue only one or two cards per space. No statistics, no eye
  plaintext, no gate. The plant rejoin numbers are descriptive only.

## Next
- Let the word set the advance as well as the partner (each word picks d for its letters); the same forced-reader
  bank test applies between spaces with one d per word as the branching variable. About 90 minutes.
- Allow every space to apply an arbitrary permutation to at most k slots chosen per space (unrestricted support, unlike
  W708's common support), checking with the same token relaxation generalised to k displaced cards. Start at k = 2.
  About 75 minutes.

WORK_SUMMARY id=W722 verdict=NOTHING readable=no gate=none eye_data=yes minutes=77
