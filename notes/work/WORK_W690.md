# W690 — Trigger seeded deck moves on spaces and frequent letters (Claude Opus agent, claude-opus-5-5, 08:11–09:00 UTC)

## Result
- Tested the queue's trigger cipher with the seeded deck as the whole key: the deck turns one step after every letter,
  and only a space (slot h), or a space and E/A (slots h and j), reshuffles it with the next one or two shuffles U, V
  from the same generator. With the deck known, the slot read at every step follows from the ciphertext, so each of
  661,344 settings (D or D9, start c1 or c3, left or right, six move forms, every h and j, gather or scatter) fixes
  which slots the bodies read, for any plaintext and any letter naming.
- **No setting works.** Every one makes the nine bodies read 82 or 83 of the 83 slots, but a letter alphabet has only
  27-30 slots to read (37 with punctuation). Even the best single body needs 45 distinct slots. 1,284,480 fixed literal readings
  give no complete body; the longest prefix is 10 letters of gibberish ("PNMR EQADR").
- The test works: prose planted the same way reads 20-25 slots at its true setting, decodes exactly, and almost no
  other setting passes. Random decks score the same as D (minimum width 81-82, longest within-27 stretch 47-56 vs 50).
- Does not show: anything about other advances, position emission, triggers that are not fixed slots, or keys that
  are not D, U, V. It adds to the pattern that D-based tables alone spread the bodies over far too many symbols.

## Test as fixed before running
Written at about 08:15 UTC, before any decoder ran on the eye data. The only eye facts used in the design are the ones
already published (deal, shared openings, body lengths, no immediate doubles, W679's common start).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions numbered
from 0 (c0 = dealt card). Independent reconstruction of every value from `data/derived/trigrams.csv` (base-5 digits).
Lengths must be 99,103,118,102,137,124,119,120,114. Prose controls: `data/reference_texts/kalevala_english_pg5186.txt`
and `kalevala_finnish_pg7000.txt`, uppercased, characters outside the alphabet collapsed to one space. Control draws
use Python `random.Random(690)`.

**Key material (known, nothing fitted).** p = 2^31-1, S = 234899046. A draw sets s = 16807 s mod p, then
j = floor((i s + floor(p/2))/p); a shuffle of a list runs i = 82 down to 1 and swaps entries i and j.
D = the full shuffle of identity (82 draws, must end at state 278659395); D9 = identity after only the first nine swaps
(i = 82..74). Both must have slots 74..82 = 50 80 36 76 63 34 27 77 33. For each deck X its own continuation (the
state after X's last draw) shuffles a fresh identity list into U, then continues and shuffles another fresh identity
list into V. Deck arrays map slot -> card.

**Machine (card emission, the W679 survivor convention).** Letter x has a fixed reader slot b(x); the ciphertext is the
card at that slot. After every symbol: rotate the deck left by one (new[i] = old[i+1 mod 83]) or right by one
(new[i] = old[i-1 mod 83]); then, if the read slot r equals h, gather by P_U (new[i] = old[P_U[i]]); if r equals j,
gather by P_V; otherwise leave it rotated. P_U is either U itself ("whole") or the k-cycle through U's first k listed
entries, U[0] -> U[1] -> ... -> U[k-1] -> U[0] as a slot map sigma with gather new[x] = old[sigma(x)], identity
elsewhere, k = 2, 4, 8, 12, 16; P_V likewise from V with the same form. h and j are common to all nine panels.

**Frame.** W679: one common start, dealt card outside it. Every panel resets to X with c0 ignored as the dealt label.
Two declared body starts: c1 (66, 5 encrypted as text) and c3 (c0..c2 kept verbatim, deck reset at c3).

**Menu (primary, gather).** X in {D9, D} x start in {c1, c3} x direction {left, right} x form {whole, 2, 4, 8, 12, 16}
x h in 0..82 x j in {none} or 0..82 with j != h = 2 x 2 x 2 x 6 x 83 x 83 = 330,672 settings. Aliases (settings that
give the same forced reader sequence, e.g. a trigger slot never read) are counted, not removed.
Secondary slice, reported separately, same size: scatter instead of gather (new[P[i]] = old[i]).

**Forced trace.** With the deck known, r_t = the current slot of the observed card c_t is forced, so each setting fixes
one reader sequence per panel; no plaintext or letter naming enters. F = union of all readers of all nine bodies plus h
plus j (when present). W = |F|.

**Family feasibility, for A = 27 and A = 30 separately.** The read card lands at g(a): a-1 (left) or a+1 (right), then
through P_U^-1 if a = h or P_V^-1 if a = j. g depends only on slots, not on the state. An ordered reader pair (a, b),
a = b included, can emit the same card twice in a row iff b = g(a). A setting passes iff (1) W <= A, (2) no pair in F
(both orders, a = b included) is illegal, and (3) F extends to an independent set of size A in the conflict graph
{a, g(a)} on all 83 slots (exact maximum independent set on the sites outside F and its neighbours; counts only).
A setting passing (1)-(3) is only UNKNOWN for decoding (a necessary test); zero passes for both A closes this family
with these key materials for every plaintext, every letter naming and every alphabet of size <= A, under the stated
frame and conventions.

**Fixed literal readings.** For each setting and EN27 (A-Z, space) and FI30 (A-Z, Å, Ä, Ö, space): space -> h; E (EN)
or A (FI) -> j when j is present; the remaining letters in alphabet order take sites by scanning the whole U in listed
order, accepting a site only if unused and if the bank stays pair-legal. If {h, j} is illegal or the scan runs out
the bank is incomplete and skipped (counted). Decode each panel letter by letter from the forced readers; a reader
outside the bank is the panel's first failure. Record per panel the decoded prefix and first failure, count aliases
(identical decoded nine-panel outputs). Complete panels must re-encrypt exactly with an independent forward encoder
(physical deck) including c0 and the verbatim fields; every complete panel and the longest prefixes (top 30 by single
panel, top 30 by total) are read by me. Success: sustained English or Finnish (at least 40 consecutive coherent
characters) under one fixed setting, exact re-encryption and independent replay. Failure: none.

**Controls (before eye data are decoded).**
1. Key material: D, H = 278659395, D9 tail, U and V regenerated by a second scalar implementation.
2. Forced traces: the primary (vectorised, inverse card positions with an offset clock) is compared reader-for-reader
   with a separate physical-deck implementation (list rotation, list gather, `index`) on 3,000 random settings plus
   every setting reported in the results.
3. Extension decisions: the exact independent-set routine is compared with brute force over all subsets on 2,000
   random small decks (n = 7..12, same rotation-plus-two-gathers structure, random F and A).
4. Plants: Kalevala slices with the eyes' nine body lengths, encrypted forward under random menu settings in both
   trigger regimes (space only, j = none; space plus E/A) for both decks and both languages with the fixed-bank rule.
   Required: no immediate doubles, the true setting passes (1)-(3) with its true alphabet size, and the literal rule
   at the true setting returns the plaintext exactly. The number of other menu settings passing on each plant is
   reported (false-pass rate of the width test).
5. Context only (no claim): the same minimum-width and longest-prefix statistics on 200 null replicas with random
   X, U, V in place of the seeded ones (seeded Random(690)), to show whether D is any closer than chance.

## What was run
Python 3.12 with numpy, no downloads or installs, at most two processes. Scripts (in `scripts/work/W690/`) run from a
folder holding `messages.json` and `trigrams.csv` (= `git show origin/main:data/derived/...`) and the two Kalevala texts
as `kal_en.txt` / `kal_fi.txt`:

```
python -I controls.py .            # key material, trace cross-check, extension vs brute force, 8 prose plants (25 s)
python -I run.py .                 # eye menu: 661,344 settings, feasibility, 1,284,480 literal readings (83 s)
python -I null.py . 200 0 100      # context null, replicas 0-99   (two processes, about 35 min each)
python -I null.py . 200 100 200    # context null, replicas 100-199
python -I verify.py .              # independent replay of every reported setting, per-panel minimum widths
```

`w690lib.py` holds the shared code. The primary trace keeps each card's position with an offset clock and applies the
trigger moves to positions (inverse card positions); `physical_run` is a separate list-deck implementation (rotate by
slicing, gather or scatter by list, `index` to read), used for all cross-checks and for forward encryption. Compact
results are in `results/work/W690/`: `summary.json` (menu, width histogram, one row per deck/start/direction/form/mode
with its minimum width and longest within-A prefix, feasibility passes, literal counts), `top_literal.json` (the 360
longest distinct literal readings with their first failures), `controls.json`, `null.json`, `verify.json`.

Overlap: W672 (414 literal deck/stream readings, including free-slot "rotate left one" rules after an exchange), W675
(generator-made per-letter actions), W676 (ten developer encoders) and W679 (entry rules) were read first; none has a
rotating deck whose only extra moves are seeded gathers fired by one or two reader slots. The repository's older
space-move models (`scripts/dr2012_model.py`, step 2012/2068 practice) used fitted or practice keys, not D, U and V.

## Results
### 1. Controls (all passed before the eye run)
- Key material: D ends at state 278659395 with slots 74..82 = the deal; D9 has the same tail; U and V for both decks
  match a second scalar implementation (the R(n) formula plus affine jumps 16807^82 and 16807^164 for the states).
  U(D) starts 11 34 57 48 10 82, V(D) 21 80 44 0 27 38, U(D9) 13 72 40 78 18 0 (heads in `controls.json`).
- Forced traces: the vectorised inverse-position code and the physical list deck agree reader-for-reader on 3,000
  random settings x 3 random ciphertexts (9,000 panels), and on 3,072 random eye settings (27,648 panels): 0 mismatches.
- Extension decisions: the exact independent-set routine agrees with brute force over all subsets in 2,000 of 2,000
  random small decks (n = 7..12; 1,097 feasible, 903 not).
- Plants (Kalevala slices with the eyes' nine body lengths, fixed-bank rule, gather): 8 of 8 encrypt with no immediate
  double, the true setting gives width 24-25 (English) or 20 (Finnish) and is extendable (maximum legal sets 36-38),
  and the literal rule at the true setting returns the plaintext exactly. Over the full 82,668-setting menu of that
  deck, at most 33 settings pass on a plant (1 in both space-plus-letter plants; 21-33 in the space-only plants,
  where any never-read slot can be added as j). So the width test fires on the true setting and almost nowhere else.

### 2. Family feasibility on the eyes: no setting passes, for any alphabet under 82 letters
| Slice | Settings | Union width W = 82 | W = 83 | Pass A = 27 | Pass A = 30 |
|---|---:|---:|---:|---:|---:|
| gather (primary) | 330,672 | 109 | 330,563 | 0 | 0 |
| scatter (secondary) | 330,672 | 124 | 330,548 | 0 | 0 |

Every setting forces the nine bodies to read from 82 or 83 of the 83 slots (distinct forced reader sequences: 330,665
gather, 330,667 scatter, so almost no aliases). A fixed reader slot per letter then needs at least 82 letters. The
pair test and the independent-set extension were never reached, because no setting got within 30. This holds for
every letter naming, alphabet order and plaintext, for both decks, both starts, both directions, all six forms and
both conventions. Even single bodies are wide: the minimum
over all 661,344 settings of the distinct slots one body reads is E1 45, W1 46, E2 51, W2 46, E3 55, W3 51, E4 50,
W4 48, E5 49, so no body fits even with its own private letter naming.

The longest stretch of one body that stays within 27 slots (counting h and j from the start) is 50 symbols
(D9, c3, right, whole, panel E3); within 30 slots, 56. With D itself the maxima are 47-48 and 55. Context
null (200 replicas, each with two random decks and random U, V in place of the seeded ones, same gather menu of
330,672 settings, Random(690)): minimum union width 81-82 (median 82), longest within-27 stretch 47-56 (median 50),
within-30 54-64 (median 57). The seeded decks sit in the middle of these ranges; D is no closer to a letter cipher
under this family than a random deck. (No claim is made from this; it only shows the eye numbers are ordinary.)

Why: between triggers the reader is r_t = X^-1[c_t] -/+ t, a progressive (running-key) offset of the deck lookup, and
the eye symbols do not line up with the turning deck. A trigger only reshuffles at the slots h or j; it cannot undo
the drift. Without the rotation (deck static except at triggers) every non-trigger slot lands on itself, so any
doubled letter would emit the same card twice; the eyes have no doubles, so that variant would need 1,027 characters
of plaintext with no doubled letter at all, which Finnish essentially never gives and English rarely does.

### 3. Fixed literal readings: nothing readable
Settings x alphabets: 1,322,688; 38,208 skipped as incomplete banks ({h, j} an illegal pair or U ran out of legal
sites), 1,284,480 read. No panel decodes completely (0 complete panels). Distinct nine-panel outputs: 1,103 (gather
EN), 1,420 (gather FI), 1,052 (scatter EN), 1,354 (scatter FI); most settings fail at the first or second symbol.
The longest prefix is 10 letters, and the longest ones sit inside the shared openings, so E1/W1/E2 repeat the same
letters. I read all 360 retained readings (`top_literal.json`); none contains a word beyond chance two-letter
fragments. The longest:

```
gather EN  D c1 right whole h=9  j=23   E1/W1/E2 "PNMR EQADR"   others "PN"
gather FI  same setting                  E1/W1/E2 "PNMR AQBER"
gather EN  D9 c3 right whole h=38 j=63  E1/W1/E2 "JEX XWSU"
gather EN  D c1 right whole h=42 j=8    "PNMRU" x3, "PNENR", "PNENRY U" x4, "PNENRN"
scatter EN D9 c1 left whole h=66 j=49   E1/W1/E2 " FHTALOE"
scatter EN D9 c3 right whole h=33 j=49  "EM QXBWI " (W4/E5 share it)
scatter FI D c1 right whole h=35 j=9    E1/W1/E2 "OMLQAZXÅ"
```

Independent replay (`verify.py`): a separately written bank builder (legality by moving a marked physical deck) and
the physical deck reproduce all 3,240 retained panel readings exactly; every decoded prefix re-encrypts exactly to the
ciphertext including c0 and, for c3 starts, the verbatim 66, 5; the 96 minimum-width settings replay to the same
widths. No reading was flagged as text, so there was nothing to stop on.

## Limits
- Closes only the stated family: card emission, rotation by exactly one step left or right after every symbol, one
  or two trigger slots common to all nine panels, the trigger move being U or V (whole, or the k-cycle of its first k
  entries) from the deck's own continuation, gather (primary) or scatter, D or D9, body from c1 or c3 with a reset per
  panel and the dealt card outside the state. Other advances, position emission, triggers tied to a card value
  instead of a slot, plaintext-dependent tables, other generator streams or further shuffles are not tested.
- The width result is a counting fact about the forced readers; it does not need a letter naming, so no plaintext,
  alphabet order or naming under 82 symbols can rescue any setting of this menu. It says nothing about a cipher in
  which the reader of a letter is not a fixed slot.
- The literal stage uses one fixed bank rule per setting (space at h, E or A at j, the rest by U order). It is a
  reading of the queue's rule, not of all namings; the width result already covers all namings.
- The null replicas are context only; no statistical claim is made from them.

## Next
- Make the trigger a card instead of a slot: reshuffle by U whenever the emitted card is a fixed value (any of 83,
  plus a second card for V), same forced-trace width test and plants. A visible trigger can line up with word
  boundaries even if the slot model cannot. About 30 minutes with this code.
- Advance by every step a = 2..82 (not just one) with the same triggers, full-body width test; complements W687's
  early-clock concentration score. About 25 minutes.

WORK_SUMMARY id=W690 verdict=NOTHING readable=no gate=none eye_data=yes minutes=49
