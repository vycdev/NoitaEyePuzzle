# W692 — Deal each letter from its own shuffled pack (Claude Opus agent, claude-opus-5-5, 08:11–08:36 UTC)

## Result
- Tested the queue's idea that every plaintext letter deals cards from its own private pack. Each pack is one more
  shuffle from the same Park-Miller stream after the deal (D9 or D). Each letter keeps its own cursor, cursors reset
  per message, and a card equal to the previous output is skipped. The menu is 96 path-level settings (192 counting
  space first/last), all nine messages, nothing fitted.
- **No message decodes.** No setting gets any message past 5 symbols. 549 of the 864 message-settings fail at the
  very first processed symbol. Matched random wires reach a median of 5 under the same 96 settings (the eyes' plus-one
  upper tail is 0.84), so the eyes behave exactly like random text against these packs.
- The decoder works: 2,353 exhaustive tiny wires, wraps and impossible events, and 288 English/Finnish Kalevala plants
  (three per setting) are all recovered. A second implementation (physical queues) agrees on every eye
  message-setting and every plant count.
- Side finding about the cipher family itself: even with the correct key, a planted text never decodes uniquely
  (median 12,288 complete readings, range 12 to 34.9 million). Two letters whose packs show the same card can trade
  places and the paths merge again. So a real hit in this family would need language scoring to pick the reading;
  uniqueness is the wrong success test for it.
- What this does not show: it closes only these seeded packs, ends, frames and alphabets. Private packs built some
  other way (another seed offset, a keyword, W683's successor lists) stay open, and any set of packs can produce any
  ciphertext with no immediate repeats.

## Test as fixed before running
Written at about 08:15 UTC, before any decoder ran on the eye data. Spec: `### W692` in batch 35 of
`notes/work/IDEA_QUEUE.md` plus that batch's shared rules. Read first: W671, W672 (incl. follow-up G homophones),
W675, W679, W019. W683 had not reported, so no predecessor lists are used.

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions from 0,
c0 = the dealt card. Every value is cross-checked against `data/derived/trigrams.csv`. Lengths 99 103 118 102 137 124
119 120 114. Prose controls: `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt`, uppercased, every
character outside the alphabet collapsed to one space. Control randomness: Python `random.Random(692)`.

**Key material (known, nothing fitted).** p = 2147483647, S = 234899046. Advance s = 16807 s mod p before each draw;
R(n) = floor(((n-1)s + floor(p/2))/p). On the identity, for i = 82 down to 1, swap i with R(i+1).
D9 = identity after the first nine swaps (i = 82..74); the stream continues from the state after 9 draws.
D = identity after all 82 swaps; the stream continues from 278659395. Both must give c0 in slots 74..82 (checked).
D is also checked against `results/work/W671/deck.json` and by separate Schrage arithmetic. After the chosen deck,
83 further shuffles ("rows" 0..82, 82 draws each, same loop) come from the continuing stream. Materials:
- **I**: each row is a fresh identity list shuffled once (the spec's "one identity list per letter");
- **K**: each row is a fresh copy of the reset deck (D9 or D) shuffled once (the spec's "one copy of the reset deck");
- **KC** (declared extension for the reading "successive shuffles of one pack"): row 0 = the reset deck shuffled once,
  row r = row r-1 shuffled again.

**Letter tapes.** Alphabet EN27 = A-Z + space, FI30 = A-Z Å Ä Ö + space, space first or last; letter index
a = 0..A-1 in that order. Row tapes: letter a's tape is row a (83 distinct labels). Column tapes: letter a's tape is
(row_0[a], row_1[a], ..., row_82[a]) (83 labels, repeats possible). Either end: read the tape from index 0 upward or
from index 82 downward. Space-first and space-last use the same A tapes with rotated names. They are path aliases,
decoded once and named twice. The EN27 tapes are the first 27 of the FI30 tapes.

**Cipher (forward encoder).** Reset all cursors per panel. Prev = the preceding frame label. To emit letter x, take
the next card on x's tape and move the cursor past it. While it equals prev, discard it and take the next. Wrap
cyclically; if a whole lap (83 cards) is discarded, the event is impossible. Output the card; prev = that card.
Frames:
- **c1**: c0 kept outside as the deal; process c1 onward; prev starts as c0.
- **c3**: c0, c1 = 66 and c2 = 5 kept verbatim; process c3 onward; prev starts as c2.

Both frames are common-start models in W679's sense. Every panel starts from the same cursor vector, and the dealt
card only enters as the first exclusion label.

**Decoder.** At each ciphertext symbol, branch on every letter whose next non-excluded card equals it; state = cursor
vector. Merge only equal cursor vectors at the same depth, keeping path counts and back-pointers. Cap 100,000
distinct vectors per panel-setting (cap = UNKNOWN). Record per panel the legal prefix length and first failing
position.

**Menu.** 2 decks x 3 materials x 2 tape constructions x 2 ends x 2 tape banks (A = 27, 30) x 2 frames = **96
path-level settings**, 192 nominal settings with the two space namings, each over all nine panels. Exact aliases
(identical tape banks under one frame) are counted and credited once.

**Controls before the eye run.**
1. Exhaustive tiny check: small hand-made tapes with tied heads, and every word up to length 6 over a 3-letter
   alphabet. Encode, decode, and require the decoded set for each wire to equal exactly the set of words that encode
   to it (with multiplicity).
2. A wrap (a letter used more times than its tape length), and a column tape whose next lap is all the excluded
   label (must be impossible).
3. An impossible event (a symbol no head can produce; an immediate double) must give zero paths at the right
   position.
4. Bilingual plants: for every one of the 96 settings, encode a Kalevala English (A=27) or Finnish (A=30) passage of a
   panel's length. Require the plant among the decoded paths and exact re-encryption.
5. Independent second implementation: physical queues (`collections.deque`, rotating cards to the back) and a plain
   depth-first search without merging. It must agree with the main decoder on legal prefix length and complete-path
   counts for every eye panel-setting and every plant.

**Reading and success rule.** Every complete decode of a panel is re-encrypted by the independent forward encoder
with framing (c0, and c1..c2 in frame c3, copied verbatim) and must reproduce the panel exactly. Unique complete
packets are read in full under both namings; ambiguous settings are read through their first 32 lexical alternatives.
Success needs sustained English or Finnish under one fixed setting. One complete legal panel without readable text
is reported as a legal ambiguous wire, not a decipherment. A setting is closed when every panel dies (failure = no
legal path) and stays UNKNOWN if capped.

**Descriptive null (fixed now, no claim attached).** Statistic: the longest legal prefix (symbols past the frame) over
all 96 settings and 9 panels. Null: 199 matched wires that keep each panel's length, c0, c1 and c2, and draw every
later symbol uniformly from the 82 labels unequal to its predecessor (Random(692)). Report the plus-one upper tail.
It can mark a setting for a second look but cannot make a SIGNAL by itself.

**Changes after the first run (controls only, no eye-rule change).** Control 5 was strengthened for plants: the
unmerged search hits its 400,000-node cap on 259 of 288 heavily ambiguous plants. So a third, top-down memoized
counter over physical queues was added, and its path count must equal the main decoder's for all 288 plants. An
over-strict assertion requiring the capped search to have reached a full path was removed. The eye results were
identical in both runs.

## What was run
Python 3 standard library only, no installs or downloads, one process. Scripts are in `scripts/work/W692/`:
`w692_main.py` (generator, tapes, merged decoder, path enumeration), `w692_indep.py` (Schrage generator with
remainder-comparison rounding, physical swap lists, deque tapes, forward encoder, unmerged DFS, memoized counter), and
`w692_run.py` (input checks, key checks, controls, eye run, null). Run from a folder holding `messages.json`,
`trigrams.csv`, `kal_en.txt`, `kal_fi.txt` (repository copies) and `w671_deck.json`
(= `results/work/W671/deck.json`):

```
python -I scripts/work/W692/w692_run.py <folder>     # writes <folder>/out/summary.json, eye_settings.json
```

Total run time 99 s. Results in `results/work/W692/`:
- `summary.json`: key checks, controls, eye summary, null.
- `eye_settings.json`: every setting and panel, with legal prefix, first failing position and value, path count and
  peak states.
- `eye_prefixes.txt`: the same as one line per setting.

`complete_readings.json` was empty (no complete panel) and is not committed.

Overlap: W672 G used homophones *within one deck* (a fixed position set per letter) and W675 used per-letter *actions*
on one shared deck. Here each letter owns a whole private tape with its own cursor, which neither tested. All 96
(bank, frame) pairs are distinct (no exact aliases). D9 moves only 15 labels, though, so D9/K rows equal D9/I rows
except on those 15 labels, and those settings are near-aliases rather than independent tries.

## Results
**Key material.** Both implementations give identical D9, D and all 6 x 83 rows. D9[74:] and D[74:] are
50 80 36 76 63 34 27 77 33. The states after the deal are 1465118639 (D9, 9 draws) and 278659395 (D, 82 draws).
D equals W671's deck.

**Controls (all passed).**
- 2,353 distinct tiny wires: decoded sets equal the exhaustive encoder groups, and the unmerged DFS gives the same
  counts.
- The wrap emits 1 2 3 1 2 3 from a three-card tape. The all-excluded lap is impossible in both implementations. The
  immediate double and an unreachable label fail at the right position.
- 288 plants (EN in A=27, FI in A=30; E1, E3 and E5 lengths; both namings) are all recovered, and the first 32
  alternatives of each re-encrypt exactly. The memoized physical-queue count equals the merged count in 288/288.
  Peak merged states were 23,580, under the cap.

**Eye run.** No complete panel in any of the 96 settings, so there are no readings and no legal ambiguous wire.
The unmerged physical-queue DFS agrees with the merged decoder on all 864 eye panel-settings (legal prefix and zero
completions). Peak live states on the eyes: 2. No cap.

| Legal prefix (symbols past the frame) | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| frame c1 (432 panel-settings) | 255 | 132 | 45 | 0 | 0 | 0 |
| frame c3 (432 panel-settings) | 294 | 63 | 33 | 30 | 6 | 6 |

- In frame c1, 19 of 48 settings have a tape head 66, so all nine panels pass c1. In 6 more, a panel passes only
  because its own dealt card is a head and is skipped, so the card behind it is 66. The shared 5 at c2 or the first
  split at c3 kills every one.
- The deepest panels (5 symbols) are E1, W1 and E2 under D/I/row/back in frame c3, for both A. That is one event,
  because these panels share c1..c24.
- The descriptive null max over 199 matched random wires is 3 to 10 (median 5). The eyes' maximum 5 has plus-one
  upper tail 0.84, so nothing is marked for a second look.

**Plant ambiguity (the family, not the eyes).** None of the 288 plants decodes uniquely. If letters x and y show the
same card, the decoder cannot tell which one consumed it. When the other letter later shows that card too, the two
cursor vectors become equal again and the paths merge. Each such tie doubles the readings for the rest of the
message. The first lexical alternative of a correct decode is visibly garbled, e.g. `KNEW THE WAYR O  PEOSLE THESE
THE WOPDS` for `KNEW THE WAYS OF PEOPLE THESE THE WORDS` (D9/K/row/fwd/A27). A real key in this family therefore
gives a legal ambiguous wire that still needs language scoring, which matters for any future test of private-pack
ciphers.

**Descriptive look at re-alignment (not part of the fixed test, no claim).** Private cursors do not depend on
position. So if one message inserted text and then continued with the same text, this family would re-align at an
offset, with mismatches only where the inserted letters recur. No within-group pair has a common run of 4 or more
symbols at a nonzero offset after its first divergence (all 36 pairs checked). Random wires would rarely show one
either, so this only limits insertion-type edits under this family; it is not a test of it.

## Limits
- Closes only the 192 nominal (96 path-level) seeded-tape settings above: D9/D, I/K/KC rows, row or column tapes,
  either end, EN27/FI30 with space first or last, frames c1 and c3, cursors reset per panel, and immediate-repeat
  skipping.
- Not covered: tapes from other stream offsets or seeds, keyworded or lore-ordered letter orders, frequency-ordered
  letter-to-row assignment, a frame that starts at c16, continuing (not reset) cursors across messages, and W683's
  successor lists.
- The general family with arbitrary private tapes cannot be refuted by any ciphertext without immediate repeats.
- No statistical claim. The null is descriptive and its menu is the same 96 settings. Literal trials on
  previously exposed input; no recovery gate. Usage stayed at 4-5% of the weekly cap throughout.

## Next
1. A plaintext-free check of the whole private-cursor family (any tapes). After two messages diverge, every later
   mismatch inside re-aligned identical text must be a use of a letter whose count differs. The card one message showed
   there must reappear in the other at that letter's next mismatch, lagged by the count difference. Score the
   within-group splits (E1/W1 c25-c49, E4/E5 c21-c45) against a null of planted edited-prose pairs encrypted with
   random private tapes. About 45 minutes. It separates "plaintext drives a per-letter state" from global-state decks,
   which cannot re-align after a length change.
2. Rerun this decoder on W683's per-glyph successor lists once that item reports. About 15 minutes; the controls and
   both implementations are reusable as they are.

WORK_SUMMARY id=W692 verdict=NOTHING readable=no gate=none eye_data=yes minutes=25
