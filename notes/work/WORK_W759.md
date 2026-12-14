# W759 — Decode with shuffles keyed by vowel and consonant patterns (Claude Opus agent, claude-opus-5-5, 17:05–17:55 UTC)

## Result
- Tested the literal form of W755's only survivor: each vowel/consonant/space pattern of the last 12 letters picks a
  GENERATED Park-Miller shuffle (by its base-4 code, or by order of first use in the panel), under W735's per-clock
  masks, with one keyword alphabet for all nine panels. Instead of trying keywords one by one, an exact search tried
  every assignment of vowel/consonant/space to the alphabet's columns, shared by all nine panels; that covers every
  keyword alphabet at once. Menu: 288 row/mask settings x 7 class-total variants = 2,016 cells, plus 5,184 literal
  keyword decodes.
- **All 2,016 eye cells are empty**: no naming of the columns lets the nine panels decode. Every search tree was
  replayed by an independent forward check. All 199,584 cells of 99 random decks are empty too. The eyes fail in the
  openings, before any fork: in every cell some panel reaches an impossible column by payload clock 11 (in 72% of cells
  at the very first payload symbol). The first-use arm fails inside the first 12 symbols, where its rows do not depend
  on the naming at all.
- Controls work: 576 planted English and Finnish texts encrypted under the same rule keep their true naming in their
  own cell and decode exactly; all 576 die in a wrong cell; 48 cross-panel class conflicts are rejected jointly.
- Literal keyword decodes stop within 8 symbols ("BQHZOVOQ"); nothing readable.
- This closes the generated-row version of W755's rule for this menu. It does not touch secret (free) rows, which W763
  showed are generic, nor W735's cumulative masks, other depths, other stream positions or other row-numbering rules.

## Test as fixed before running
Written at 17:10 UTC (machine clock), before any W759 code ran. Queue spec: `### W759` in batch 46 of
`notes/work/IDEA_QUEUE.md` plus the batch 46 header. Builds on W755 (the surviving rule: row chosen by the
vowel/consonant/space pattern of the last 12 letters, deck D) and W763 (with FREE rows that rule is generic). Here the
rows are GENERATED, so the only unknown is which keyed column carries which letter, and only the class of each column
matters for choosing later rows. That gives an exact necessary condition over every keyword alphabet.

**Model (one cell = one structural setting x one class-total variant).** Payload letters x_t, clock t from 0 at the
payload start (raw c1 or c3), reset per panel; c0 stays outside. Classes coded padding 0, space 1, vowel 2,
consonant 3 (vowels EN AEIOU, FI AEIOUYÅÄÖ, every other non-space symbol is consonant class). Pattern
h_t = sum_{i=0..11} class(x_{t-12+i}) 4^(11-i), padding before t = 0 (h_0 = 0). Row number r_t:
**code arm** r_t = h_t; **first-use arm** r_t = order of first appearance of h_t within the panel (0, 1, 2, ...;
dictionary and cursor reset per panel). Row bank: Q[r] = shuffle number r of a copy of the matched stream starting
at the stop: jump 81r draws (s = 16807^(81r) stop mod p), then shuffle identity 0..81 by swapping i with R(i+1)
(or F(i+1)) for i = 81..1, one draw before each call. Clock masks P[t] = shuffle number t of the same stream copy
(W735's construction; so Q[k] and P[k] are the same permutation, the spec's "independent copy" of the stream).
Encryption of keyed index j (0..A-1): z = Q[r][C(j)] (Q as written) or z = Q[r]^-1[C(j)] (Q inverted);
y = P[t][z] (mask W), P[t]^-1[z] (mask I) or z (mask U, no mask); glyph = entry y of B with the preceding glyph
removed (SD; first predecessor B[0] in frame c1, glyph 5 in frame c3). C(j) = j (id) or floor(82j/A) (spread).
Decoding inverts each step; a symbol whose recovered column is not in C's image is illegal.

**Structural menu (288):** deck/stop (D9, s9 = 1465118639), (D, s82 = 278659395), (D, single = 1914101305) x frame
c1, c3 x draw R(n) = floor(((n-1)s + floor(p/2))/p) or F(n) = floor(ns/p) (both rows and masks) x mask W, I, U x
Q as written or inverted x code or first-use numbering x C id or spread.

**Naming check (exact, all keyword alphabets at once).** The keyed order is replaced by an arbitrary naming of the
A columns; only each column's class affects later rows. Depth-first search over partial class assignments: all nine
panels are advanced together under the current assignment until each panel ends, hits an illegal column (branch
dies) or reads a column whose class is not yet fixed; the search then splits on that column's class (every class
with remaining capacity). Class totals: **EN27** 5 V/21 C/1 S, **FI30** 9/20/1, **A37e** 5/31/1 (EN27 plus ten
non-vowel symbols), **A37f** 9/27/1 (FI30 plus seven), and three relaxations with ANY class per column:
**free27, free30, free37**. Unused columns take the leftover classes (always possible). 288 x 7 = **2,016 cells**.
A complete search with no surviving leaf excludes that row construction for every naming with those totals (so every
keyword alphabet, keyed or not). Caps: 2,000,000 splits per cell and 25 CPU minutes per cell; a capped cell is UNKNOWN.

**Literal arm.** 288 settings x EN27, FI30 x 9 orders (plain alphabet and the eight KEYWORDS of W709/W720, keyed
order: distinct in-alphabet letters of the word in encounter order, then the unused letters in alphabet order) =
**5,184 settings**; decode all nine panels, record each legal prefix; read every panel with a legal prefix of 30 or
more and every complete panel. Re-encrypt each legal prefix with an independent implementation. (Logically the naming
check already covers these orders; the literal arm gives readable output to look at.)

**Decision rule.** Per cell: EMPTY (complete, certificate verified) = excluded; SURVIVORS = the classes of all decoded
letters are forced on each survivor; CAPPED = UNKNOWN. A cell with eye survivors is a lead only if the same cell is
empty for at least 95 of 99 random decks; then report the forced class sequences and try the literal orders.
SIGNAL needs readable sustained English/Finnish in all nine panels under one literal setting with exact independent
re-encryption. Verdict NOTHING if every eye cell is verified EMPTY, controls pass and no literal output is readable;
UNCLEAR if any eye cell is capped or has survivors at null rates.

**Checks and controls (must pass before the eye cells count).**
1. Generator: jump-ahead shuffles equal W735's sequential `shuffles` (R) and a sequential F version for rows 0..149 at
   all three stops; an independent per-draw `pow` implementation agrees; SD ranks equal W735's `sd_trace` and a
   physical deletion list.
2. Tiny exhaustive: 600 random tiny instances (A = 3..6 columns among n = 6..12 positions, depth 2-3, random
   permutation rows, code and first-use numbering, random masks, 2-3 panels of length 5-14, half generated from a
   random naming): the search's survivor set (after completing unused columns) equals brute force over every class
   assignment, with exact and free totals.
3. Positive plants (288 x 2 = 576): in every structural setting one English-based and one Finnish-based plant
   (Kalevala EN/FI as in W720: NFC uppercase, runs outside the alphabet -> one space; nine excerpts at
   `random.Random(759)` offsets with the eye payload lengths of the frame; copies W1 c1..c49 := E1, E2 c1..c24 := E1,
   E5 c1..c31 := E4, W4 c1..c20 := E4; class-preserving edits at W1 c25-28, c33-36 and E5 c21-24, c28 (a letter is
   replaced by another of its class, spaces kept); a uniformly random naming (permutation) of the alphabet; settings
   with even index use EN27/FI30, odd index A37e (EN text, ten unused symbols)/A37f (FI text, seven unused)).
   Pass: the true assignment is among the survivors of its generating cell; the true order decodes the text exactly;
   the independent forward encoder reproduces the planted glyphs; in the code arm the copy partners have equal SD
   ranks at every aligned clock except the edited ones. 48 plants are also run in their free-total cell (must survive).
4. Negative plants: every positive plant decoded in the cell with Q orientation flipped (report how many survive;
   expected none); 24 cross-panel conflict plants (E3 encrypted with a naming that exchanges a vowel letter and a
   consonant letter): every panel alone must keep a survivor, the joint search must exclude the main naming.
5. Null: random decks `w720lib.control_decks(99, seed=759)` (head shuffled, 66, 5 and the dealt tail pinned): all
   2,016 cells on the first 20 decks (empty rate, deepest joint decode), all 99 on any cell where the eye survives.
6. Every EMPTY eye cell is re-verified by an independent replay of its split tree: each split covers every class with
   remaining capacity, and at each dead leaf an independent forward lookup (separately computed shuffles, forward
   encoding of every legal column under the replayed history and first-use dictionary) confirms that no legal column
   produces the observed glyph rank.
Descriptive statistic: per cell the deepest joint decode (most payload symbols decoded at one search node, summed
over the nine panels) for the eye vs the 20 null decks.

## What was run
Python 3.12 with numpy, no installs or downloads, at most two processes. Scripts in `scripts/work/W759/`:
`w759lib.py` (generator with jump-ahead, masks, row bank, the naming search, fully named decoder, forward encoder,
plant texts; imports W735's `w735lib.py` and W720's `w720lib.py` from the sibling folders), `verify759.py`
(independent replay: one `pow` per draw, physical deletion lists, class tuples, forward lookup of every legal column),
`cells.py`, `qual.py` (checks 1-2), `plants.py` (checks 3-4), `plants_full.py` (extra first-use plants, below),
`null.py` (check 5), `eye.py` (eye cells with check 6, literal arm), `merge.py`. Inputs: a folder holding copies of
`data/derived/messages.json`, `data/derived/trigrams.csv`, both Kalevala files and `results/work/W671/deck.json`,
given as `W720_IN`:

```
python -I qual.py out
python -I plants.py out & python -I null.py out 0 99
python -I eye.py out & python -I plants_full.py out
python -I merge.py out
```
Order (machine clock, UTC): note section above written 17:10; `qual.py` passed 17:15; a timing run of 168 null
cells; a first `plants.py` run stopped with an error while replaying one early plant's search tree (most likely a
first-use tree truncated by the split cap; see change 1); `plants.py` 17:29-17:33 (all passed) and
`null.py` 17:29-17:31; `eye.py` 17:33 (2.3 s; rerun once at 17:34 only to write its text file as UTF-8,
identical results); merge 17:33; `plants_full.py` 17:33-17:53.

**Changes made before any eye run (disclosed).**
1. *First-use arm search.* The first plant run showed the first-use arm's search exploding on true texts (765,385
   splits for one English plant): there the rows do not depend on the classes until a 12-class window repeats, so the
   eager search branched on every new column. It was rewritten to branch lazily: r_t = t for t < 12 (padded patterns
   are always new), and from t = 12 the window is compared with the earlier first-use representatives (equal positions
   by same column or known equal classes, different by known different classes); the search splits on a column only
   when such a comparison is undecided. Soundness: a decided comparison stays decided in every completion, and two
   representatives are always decided different, so an equal one fixes the row. The verifier was given the same
   three-valued rule independently, and the 600 tiny brute-force cases (which include first-use numbering at depth
   2-3) were rerun and agree with every completion. The same plant then needed 138,529 splits.
2. *First-use plants.* Even lazily, full first-use plants cost 1-3 CPU minutes each, so in the 288 first-use plants
   of `plants.py` the true classes are supplied for all but 10 random columns (same search code otherwise); the
   wrong-cell, free-total and conflict checks of those plants use the same supplied classes. Four first-use plants
   with nothing supplied were run separately (`plants_full.py`, cap 2,000,000 splits / 300 CPU s each). Code-arm
   plants (288) supply nothing.
3. *Null size.* All 99 random decks were run on all 2,016 cells (the note said the first 20), because a deck costs
   under a second. Deck 0's 2,016 trees were also replayed independently.
4. Free-total and conflict plants: 96 and 48 were run (both languages at every sixth / twelfth setting), not the 48
   and 24 written above.
Classes use W755's vowel sets with the spec's numeric code (padding 0, space 1, vowel 2, consonant 3), which fixes the
code-arm row numbers; W755's own internal numbering differs but is not used for rows.
Menu: 288 structural settings x 7 class-total variants = 2,016 naming cells; literal 288 x 2 languages x 9 orders =
5,184 settings (46,656 panel decodes).
Compact results in `results/work/W759/` (`qual.json`, `plants.json`, `plants_full.json`, `eye_summary.json`,
`eye_cells.json` with all 2,016 eye cells, `eye_literal.json`, `null_cells.json` with the per-cell null comparison,
`summary.json`); the 2.4 MB raw null file `null_0_99.json` is not committed (regenerate with `null.py`).

## Results
**Checks (all passed before the eye run).**
- Generator: jump-ahead shuffles equal W735's `shuffles` (R) and a sequential F version for rows 0..149 at all three
  stops; the independent one-`pow`-per-draw shuffles agree at rows 0, 1, 7, 149, 123456, 9999999 and 4^12-1. SD ranks
  equal a physical deletion list for all 4,072 payload symbols (2 decks x 2 frames).
- Tiny exhaustive (600 instances, 303 planted, 326 nonempty, 8,193 brute-force survivors): the search's survivors,
  completed over unused columns, equal brute force over every class assignment in every instance, exact and free
  totals, code and first-use numbering (eager and, after change 1, lazy).
- Plants (576 positive, one English- and one Finnish-based in each of the 288 settings; half with 37-symbol alphabets
  and 7-10 unused columns): **576/576** keep their true assignment among the survivors (557 have exactly one survivor,
  19 have 2-7 partial ones), the true order decodes every panel exactly, the independent forward encoder reproduces
  every planted glyph, and all 576 trees replay independently (largest 570 splits, under 0.8 CPU s). Copy partners have
  equal SD ranks exactly off the edited clocks (69,120 comparisons). **Wrong cell (Q orientation flipped): 576/576
  empty.** Free totals: 96/96 keep the truth. **Conflict plants: 48/48** have a survivor for every panel alone and
  exclude the main naming jointly. A class-changing edit at W1 c25 (code arm, 116 English plants) leaves 5-8 further
  unequal ranks in c26..c37, as the rule predicts.
- Full first-use plants with nothing supplied (4, random settings and naming, `random.Random(7592)`): the true
  naming survives in all 4; two searches complete (FI30, 271,726 and 52,179 splits, 2 and 4 survivors, trees replayed
  independently), two hit the 300 CPU s cap after finding the truth (EN27, 336,896 and 235,520 splits). So full
  first-use searches on true texts are expensive, but nothing true is pruned.

**Eye cells (2,016, all independently replayed).**

| arm | frame | cells | EMPTY | dead at the root (no split needed) | latest death (payload clock) | most splits |
|---|---|---:|---:|---:|---:|---:|
| code | c1 | 504 | 504 | 324 | 11 | 54 |
| code | c3 | 504 | 504 | 444 | 8 | 113 |
| first-use | c1 | 504 | 504 | 504 | 4 | 0 |
| first-use | c3 | 504 | 504 | 504 | 6 | 0 |

In 1,443 cells every branch dies at payload clock 0 (the first payload glyph, shared by all panels in frame c1, or
48/49 in frame c3, is not a legal column of row Q[0]); the rest die by clock 11. No cell is capped and none has a
survivor, in every class-total variant including the three free ones. So for this menu no assignment of classes to
columns, hence no keyword alphabet of 27, 30 or 37 symbols, and in the free variants no vowel set at all, decodes the
nine panels.

**Null (99 random decks x 2,016 cells = 199,584 searches):** all EMPTY, none capped, none with survivors. Descriptive
deepest joint decode (most payload symbols decoded at one search node over nine panels): eye median 0, max 64; nulls
median 0, max 102. The eye is at or above all 99 decks in 5 cells (two structural settings, correlated variants:
D9/s9/c1/F/W/row/code/id A37e and A37f, 62 vs null max 59; D/s82/c3/F/W/row/code/spread A37e, A37f, free37, 39-62 vs
31-49), within 5% in 17; with 2,016 cells and heavy ties at zero this is not unusual.

**Literal arm (5,184 settings, 46,656 panel decodes, each re-encrypted by the independent replay):** no complete panel;
legal-prefix lengths 0: 30,456, 1: 10,749, 2: 3,939, 3: 807, 4: 572, 5: 114, 6: 3, 7: 12, 8: 4. The four 8-symbol
runs are one FI30 setting (D9/s9/c1/F/U/inv/code/id, keyword EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE) on the four panels sharing
the E4 opening: "BQHZOVOQ". The 7-symbol runs ("XLQYVOJ", "CNOUBXL", "CNOABXS") are equally meaningless. No panel
reached 30 symbols, so none needed reading beyond these.

**Verdict by the fixed rule: NOTHING.** Every eye cell is verified EMPTY, controls pass, no literal output is readable.

## Limits
- Closes only this menu: rows Q[r] = shuffle r of a stream copy starting at the three matched stops (so the row bank
  and the masks are the same sequence of shuffles), rounding or truncating draws, masks W, I or none (W735's
  cumulative C/CI masks and the other stops' masks are not used), depth 12 with the four-class code of the spec, code
  or first-use row numbers, keyed columns j or floor(82j/A), A = 27, 30, 37, stable deletion from D9/D, frames c1/c3,
  c0 outside. Other depths, class sets (e.g. separate punctuation classes), row offsets into the stream, a row bank
  continuing after the masks, or rows shared across panels in the first-use arm are untested.
- The eyes die in the openings (by payload clock 11), so the test says nothing about the forks and rejoins that made
  W755's rule interesting; it says that generated rows with any class naming do not even produce the shared openings.
  Random decks die just as fast, so the deck plays no special role here.
- First-use plants in `plants.py` were searched with true classes supplied for all but 10 columns (change 2); of the
  four full first-use plants two completed and two were capped (truth found in all four). The lazy first-use search
  is checked by brute force only on tiny cases and by the full-size plants; the eye's first-use cells never reach a
  class decision at all (they die before clock 12).
- The tiny exhaustive cases use random unmasked values directly (a mask only relabels them), not generated masks.
- Known-key and finite-menu trial on previously exposed glyphs; no fitting, no gate credit. Usage stayed at 24-26% of
  the weekly cap.

## Next
1. Same exact naming search with the row bank offset from the masks (rows continuing after the masks, or starting at
   the other stops) and W735's cumulative masks: a menu change in `cells.py` only, about 20 minutes.
2. Since generated rows die in the openings while W763 showed free rows are generic, test the middle ground: rows
   generated from a keyword-seeded stream (seed = a hash or code of the keyword) with the same exact naming search,
   reusing W681's lore-word conversions for the seeds; about 40 minutes.

WORK_SUMMARY id=W759 verdict=NOTHING readable=no gate=none eye_data=yes minutes=50
