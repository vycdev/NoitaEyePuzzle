# W720 — Let the previous plaintext letter choose a shuffled row (Claude Opus agent, claude-opus-5-5, 11:23–11:50 UTC)

## Result
- Tested the queue's cipher: the previous plaintext letter picks a row (a generator shuffle made right after the deal),
  the current letter picks a column, and the entry is an index into the deck with the previous glyph removed. 384
  literal settings (3 deck/stream starts, rows as written or inverted, EN27/FI30, 8 keywords, 2 column rules, frame c1
  or c3), then the same rows with any assignment of letters to rows, tried against every Kalevala word start.
- **Nothing readable, no setting fits.** No literal decode gets past 2 legal symbols in any panel (random decks
  reach 2-10). With a free letter-to-row assignment no excerpt survives 24 symbols of E1 or 20 of E4 (deepest 8 and 9),
  so every join is empty; all 199 random-deck controls also score 0 (p = 1).
- **Direct rejoin test.** This kind of cipher can make E1 and W1 fall back into step: once the letters agree, the
  glyphs agree from the next symbol on, provided the deletion index is unchanged. With D that holds at all five body
  rejoins (E1/W1 c29, c37; E4/E5 c25, c29, c38), but 32 of 199 random decks also pass all five, so it is no evidence
  for D. With D9 two of five fail, which excludes D9 for this whole family under the repeated-plaintext reading.
- **The whole family is excluded anyway, for any table and any deck, unless the table changes with position.** When
  the table does not depend on position, every repeated 4-letter stretch of plaintext repeats in the glyphs. All 500
  Kalevala plants give 75-664 repeated glyph runs of 3+ at different positions; the eyes have none (p = 1/201 per
  language). If the table cycles with a period, periods up to 23 are excluded the same way (up to 35 for English).
- Does not show: anything about tables that change with position through a non-repeating key shared across panels,
  or periods of 24 or more, or about non-Kalevala-like plaintext without repeated 4-letter stretches.

## Test as fixed before running
Written at about 11:30 UTC, before any decoder, deck index or plant ran. Queue spec: `### W720` in batch 40 of
`notes/work/IDEA_QUEUE.md` plus the batch 40 header; orchestrator addition: test directly whether letter-addressed rows
can produce the E1/W1 13-symbol rejoin. Read first: W683 (rows addressed by the preceding *glyph*: NOTHING), W705
(visit-indexed columns: NOTHING, opening conventions), W703 (keyword orders), W679 (one common start per body), W709
(keywords, stable deletion), W699/W715/W717 (rejoin constraints).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions from 0,
c0 = dealt card; every value checked against the base-5 digits of `data/derived/trigrams.csv`. Books
`data/reference_texts/kalevala_english_pg5186.txt` (EN27 = A-Z + space) and `kalevala_finnish_pg7000.txt`
(FI30 = A-Z ÅÄÖ + space): NFC uppercase, every run of characters outside the letters collapsed to one space, stripped.
Control randomness `random.Random(720)`.

**Key material (known, nothing fitted).** p = 2147483647, S = 234899046, s <- 16807 s mod p before each draw,
R(n) = floor(((n-1)s + floor(p/2))/p). Identity(83), swap i with R(i+1) for i = 82..1. B = D9 (after 9 swaps, stop
1465118639) or D (after 82, stop 278659395; checked against `results/work/W671/deck.json`); both deal c0 from slots
74..82. Three stream starts: D9 at its stop, D at its stop, D at the singleton stop 1914101305.
**Rows.** From the start state, shuffle A+1 fresh identity lists of 0..81 one after another, each with 81 draws
(i = 81..1, swap i with R(i+1)): Q[0..A]. Row A is the sentinel. Orientation: all rows as written, or all inverted.

**Cipher (forward).** Keyed alphabet: the language's letters in order of first appearance in the keyword (NFC uppercase,
characters outside the alphabet dropped), then the unused letters in alphabet order (A-Z, ÅÄÖ, space last). Keyed rank
x. Column C(x) = x or floor(82x/A). Stable deletion list L_t = B with the preceding glyph removed (82 cards); the first
preceding glyph is B[0] in frame c1 (c0 stays outside) and 5 in frame c3 (c1, c2 kept verbatim). Payload clock t = 0,1,..
Emit L_t[Q[prev][C(x_t)]], prev = A at t = 0, else the keyed rank of x_{t-1}. Reset per panel (W679's common start).
Keywords: the eight KEYWORDS of `scripts/work/W709/w709lib.py` (NOITA, SAMPO, LUMIKKI, SALAKIELI, KIRJOKANSI,
TAIVAANNUPPI, KORTITRIIMUJA, EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE).

**Part A, literal menu.** 3 starts x 2 orientations x 2 languages x 8 keywords x 2 column rules x 2 frames = 384
settings, 3,456 panel decodes. Decode: i = index of the glyph in L_t, col = Qinv[prev][i], legal iff col is C of some
letter. Stop each panel at its first illegal symbol. Read every complete panel; flag sustained English or Finnish
anywhere. SIGNAL only if one setting decodes all nine panels, reads as sustained text and an independent forward
encoder reproduces all nine raw messages including frames. Otherwise NOTHING for these 384 settings. Second
implementation: forward trial of every letter with physical lists, compared on every first-failure position.
Descriptive only: longest legal prefix, against the same menu on the 199 control decks below.

**Part B, any bijection from preceding letters to rows (queue's crib join).** Keep Q, the sentinel row A and C (so the
keyword still sets the columns), but let an unknown bijection send each preceding letter to one of rows 0..A-1. At E1
and E4 separately, every word start (offset 0 or preceded by a space, not a space itself) with 64 characters available
in each book, excerpt placed at the frame start. t = 0 needs Q[A][C(x_0)] = i_0; each later transition (p, x, i)
restricts p's rows to {r < A : Q[r][C(x)] = i}; an empty domain (this includes repeated-pair conflicts) kills the
excerpt; survival at length L also needs a matching of the occurring predecessors to distinct rows. Join E1 survivors
at 24 with E4 survivors at 20 within one book and setting by intersecting domains then matching (equal offsets
allowed): tier 1. Extend both at those offsets to 40 (tier 2) and 64 (tier 3). Cap 2,000,000 joins per setting
(cap = UNKNOWN). Same 384 settings. Counts only, no extension into uncribbed text.
Specificity menu: the first 512 eligible offsets per book, the same 384 settings, on the eyes and on 199 control decks:
per replicate one Random(720) priority order over slot indices 0..73; in each of D9 and D the head cards other than 66
and 5 are moved to the unpinned head slots taken in that priority order (66, 5 and the tail stay; the same priorities
serve both decks); rows Q and stream stops unchanged. Score = highest joint tier anywhere (0 if none).
p = (1 + #controls with score >= eye score)/200. **Source lead** iff the eyes reach tier 3 in this restricted menu and
p <= .01. Hits in the full menu are exploratory. Empty joins close only the stated excerpts.
Controls before eye data: (1) tiny exhaustive tables (3-4 letters, 6-9 card decks, every bijection, every word to
length 6): decider = brute-force existence of a bijection; (2) bilingual plants per setting with a random bijection,
EN and FI excerpts at E1/E4 shape: planted pair must reach tier 3 and re-encrypt exactly; (3) conflicting cross-panel
binding (E4 encrypted with one predecessor moved to another row): each excerpt alone passes, join fails; (4) second
decider with explicit inverse rows, physical deletion lists and recursive matching, compared on eye and plant offsets.

**Part C, direct rejoin tests (orchestrator's addition).** General family F, which contains Parts A and B: glyph_t =
L_t[T_t(x_{t-1}, x_t)] with stable deletion of the preceding glyph from a fixed B and ANY table T (each row
injective; T may even depend on the clock t). Structure already seen before this section (public, no deck used):
aligned body rejoins (equal glyphs at equal positions >= 3, run >= 2, preceded by unequal glyphs) are exactly E1/W1
c29 (4 long, after 63/52), E1/W1 c37 (13 long, after 26/20), E4/E5 c25, c29, c38 (3 long each, after 1/44, 4/59,
75/49); and no two panels (or one panel with itself) share an identical run of 3 or more at unequal positions after
c0 except inside these aligned runs.
- **C1 (rejoin index).** Under F, inside a run of equal glyphs both panels' letters must agree after its first symbol
  (otherwise each further symbol is a separate ~1/82 coincidence). If the letters also agree at the symbol before the
  run, the row and column are the same, so the deletion index of the first run glyph h must be equal:
  [pos_B(g1) < pos_B(h)] = [pos_B(g2) < pos_B(h)] for the two preceding glyphs g1, g2. If that fails, the plaintext
  can only merge exactly at the run start through a coincidence of about 1/82 (two different rows giving the observed
  pair of indices). Count passes among the 5 rejoins for D and D9 (no table, keyword or plaintext involved), and the
  same count on the 199 control decks (head random, tail fixed; a random position triple passes about 2/3 of the time).
  Rule fixed now: 0 failures = consistent (weak support, the null passes all five about 13% of the time); exactly 1
  failure = strained (needs one ~2/82 coincidence); 2 or more = that deck excluded for F at these rejoins under the
  repeated-plaintext reading (probability under F <= 10 x (2/82)^2 < .006).
- **C2 (shifted repeats, clock-free F).** If T does not depend on the clock (true for Parts A and B), a repeated
  plaintext letter n-gram reproduces the same deletion indices, so its glyphs repeat (the first may slide to the
  neighbouring card of B, later ones almost never). Statistic: number of maximal identical glyph runs of length >= 3 at
  unequal positions (different panels at different positions, or one panel with itself), payload positions >= 1,
  excluding the aligned shared runs. Eyes: 0 (seen above). Plants: 200 EN27 and 200 FI30 nine-panel packets, panel
  lengths = eye lengths, each panel a Kalevala segment at a Random(720) offset, encrypted under F with a fresh random
  table per packet (each preceding letter or the sentinel gets an independent random injection of the letters into
  0..81), B = D, frame c1, c0 = the dealt cards; plus 50 per language under Part A literal tables (D stop, written
  rows, NOITA, C = x), which test the same law with the generator rows. Rule fixed now: clock-free F is **excluded for
  Kalevala-like plaintext, any table and any B** iff (1 + #plants with statistic <= 0)/(1 + #plants) <= .01 in each
  language. Otherwise report the plant distribution only. This makes no claim about tables that change with the clock.

No fitted Eye key, no plaintext search beyond the supplied excerpts, no gate credit. Caps and failed checks leave the
affected cases UNKNOWN. At most two CPU processes.

**Part D, added at about 11:37 UTC after Parts A-C had run and before any Part D code existed.** C2 can only speak to
clock-free tables. Periodic clock extension F_m: glyph_t = L_t[T_{t mod m}(x_{t-1}, x_t)] with m independent tables
(one per phase, each as in C2), payload clock t = 0 at c1, reset per panel, B = D, frame c1. Statistic S_m = number of
maximal identical glyph runs of length >= 3 at unequal positions whose payload clocks are congruent mod m (different
panels or one panel with itself). Eyes: S_m = 0 for every m (their C2 total is 0). Plants: for m in 2..40 and 45, 50,
..., 140 (steps of 5), 200 EN27 and 200 FI30 nine-panel Kalevala packets per m (Random(7201)), eye panel lengths, fresh
random tables. Rule: F_m is excluded for Kalevala-like plaintext iff (1 + #plants with S_m = 0)/201 <= .01 in both
languages. Report the largest M with every tested m <= M excluded, and the plant medians. Periods beyond the panel
lengths only share a phase at equal positions, i.e. a running key indexed by position; Part D cannot test those.

## What was run
Python 3.12 with numpy, no installs or downloads, at most two processes. Scripts in `scripts/work/W720/`:
`w720lib.py` (generator, decks, rows, keyed alphabets, list-based encoder and two decoders, control decks),
`w720_partA.py` (literal menu), `w720_partB.py` (vectorized domain decider, perfect matching, joins, tiny exhaustive
check, plants and conflicts, independent decider), `w720_partC.py` (C1 rejoin index, C2 shifted repeats, Part D
periodic clocks). Run from a folder whose `in/` holds copies of `messages.json`, `trigrams.csv`,
`kalevala_english_pg5186.txt`, `kalevala_finnish_pg7000.txt` and `results/work/W671/deck.json` (or set `W720_IN`):

```
python -I w720_partA.py checks out; python -I w720_partA.py eyes out; python -I w720_partA.py null out
python -I w720_partB.py tiny out; python -I w720_partB.py plants out
python -I w720_partB.py eyes out; python -I w720_partB.py restricted out; python -I w720_partB.py null out
python -I w720_partB.py indep out
python -I w720_partC.py c1 out; python -I w720_partC.py c2 out; python -I w720_partC.py d out
```

Order: Part A checks, Part B tiny and plants (all passed) before any eye decode; then the eye runs; C1/C2 after the
rule above was written; Part D rule appended, then run. Run times: Part B eyes 36 s (83,527,296 excerpt tests),
Part B null 128 s, Part A null 24 s, Part D 458 s, everything else under 10 s. Compact results in
`results/work/W720/` (`partA_*`, `partB_*`, `partC_c1.json`, `partC_c2.json`, `partC_d.json`).

Overlap: W683 addressed rows by the preceding glyph (a glyph-feedback law; NOTHING); here rows are addressed by the
preceding plaintext letter, so different glyphs can lead to the same row. W709 rotated a homophone book by keyword and
feedback; W705 used visit-indexed columns. The shifted-repeat argument in C2 is the standard repeat (Kasiski-type)
argument; the eyes' lack of shifted repeats is known, and here it is applied to this family with matched plants.

## Results
**Inputs and key material.** messages.json matches trigrams.csv; c0 = 50 80 36 76 63 34 27 77 33. D9 and D rebuilt,
stops 1465118639 / 278659395, singleton 1914101305, D equal to W671's deck. Rows for EN27 and FI30 come from the same
stream (the first 28 rows agree; the sentinel is row 27 or row 30).

**Controls (all passed).** Part A: 768 plant round trips (98- and 64-letter Kalevala excerpts, every setting) decode
exactly with both decoders; on random wires both decoders agree on every first failure; a nine-panel framed packet
replays. Part B: tiny exhaustive analogue, 483,240 word/wire decisions (63,714 feasible), domain-plus-matching decider
equal to brute force over every bijection; 384 bilingual plants (one per setting, each with a repeated letter pair, a
letter with two predecessors and a letter shared between the excerpts) all found at tier 3 and confirmed by the
independent decider; 384 conflicts (E4 re-encrypted with its most frequent shared predecessor swapped to another row):
E4 alone passes in 384, the join fails in 384. Independent decider (physical deletion lists, inverse rows, recursive
matching) vs the vectorized one on the 3,840 deepest eye offsets: 3,840 agree on domain depth (matching shortens 74 of
them, never the maxima). C2/D statistics: hashed counter equals the brute-force run scan on the eyes and test plants.

**Part A on the eyes (384 settings, 3,456 panel decodes).** 0 complete panels. Longest legal prefix 2 (40 settings,
32 in frame c3, 8 in c1), most panels fail at the first or second symbol (2,568 at 0, 672 at 1, 216 at
2). The longest prefixes read as two letters ("LS", "KT", "CT", ...); nothing to read. Control decks (199, same menu):
longest legal prefix 2-10 (median 4), so the eyes sit at the bottom of the null. Both decoders agree on all 3,456.

**Part B on the eyes.** Full menu: 384 settings x all word starts (145,983 EN and 71,536 FI word starts, each at E1 and
E4): no E1 excerpt survives 24 symbols and no E4 excerpt survives 20, so score 0, no joins, no caps. Deepest survival
(domain and matching): E1 8 symbols ("LÄHETKÄ " under D9/c3/FI30/TAIVAANNUPPI), E4 9 ("MOURNS TH" under
D singleton/c1/EN27/LUMIKKI); only 3 cells reach 8 in E1. Restricted menu (first 512 word starts): score 0, deepest
6/8. Null: 199/199 control decks score 0, so p = (1 + 199)/200 = 1; their deepest restricted survivals are E1 4-9,
E4 5-10. No source lead.

**C1, rejoin index (any table, any alphabet).**

| rejoin | preceding glyphs | first run glyph | D: slots (g1, g2, h) -> indices | D9: indices |
|---|---|---|---|---|
| E1/W1 c29 (4 long) | 63 / 52 | 81 | 78, 63, 41 -> 41 / 41 pass | 36 / 36 pass |
| E1/W1 c37 (13 long) | 26 / 20 | 14 | 31, 71, 27 -> 27 / 27 pass | 14 / 14 pass |
| E4/E5 c25 (3 long) | 1 / 44 | 18 | 34, 23, 44 -> 43 / 43 pass | 17 / 18 **fail** |
| E4/E5 c29 (3 long) | 4 / 59 | 34 | 70, 51, 79 -> 78 / 78 pass | 78 / 78 pass |
| E4/E5 c38 (3 long) | 75 / 49 | 48 | 47, 6, 49 -> 48 / 48 pass | 47 / 48 **fail** |

D passes 5/5: consistent with the plaintext merging one symbol before each glyph rejoin (the mechanism the queue
item proposes). But random-head control decks pass 5/5 in 32 of 199 (D9-type controls 26), so p = .165: no evidence
for D. D9 fails 2, which by the fixed rule excludes D9 as the deletion deck for F at these rejoins (it would need two
separate ~1/41 coincidences).

**C2, shifted repeats (clock-free F).** Eyes: 0 maximal identical glyph runs of length >= 3 at unequal positions
(76 runs of length 2, about what uniform random glyphs give: ~78). Plants:

| plants | n | runs >= 3, min / median / max | plants with 0 | p | runs of 2, median | repeated letter 4-gram pairs, median |
|---|---:|---|---:|---:|---:|---:|
| EN27, random tables | 200 | 138 / 330 / 585 | 0 | 1/201 | 844 | 695 |
| EN27, literal NOITA rows | 50 | 188 / 335 / 664 | 0 | 1/51 | 875 | 752 |
| FI30, random tables | 200 | 80 / 143 / 214 | 0 | 1/201 | 626 | 287 |
| FI30, literal NOITA rows | 50 | 75 / 131 / 197 | 0 | 1/51 | 595 | 288 |

By the fixed rule, clock-free F is excluded for Kalevala-like plaintext in both languages, for any table T (literal,
keyworded or arbitrary), any deletion deck B and any letter-to-row assignment; this covers all of Parts A and B. The
margin is not close: the fewest repeats in any plant is 75 against 0.

**Part D, periodic tables F_m.** Eyes S_m = 0 for every m. Plant medians (EN/FI): m = 2: 163/68; 5: 67/26; 10: 30/13;
23: 12/6; 24: 12/5; 30: 8/3; 40: 5/2; 60: 3/1; 100 and 140: 0/0. Both languages excluded for every m = 2..23 (largest
M = 23); m = 24 fails in Finnish (3 of 200 plants with no in-phase repeat, p = .020). English alone is excluded for
every m <= 35 (and 37-39, 45). From about m = 60 the plants often have no in-phase repeat, and m >= 140 (longer than
any panel) tests nothing, since only equal positions share a phase.

What it means: letter-addressed rows are a natural way to get the E1/W1 rejoin, and with D the rejoin indices fit.
But a table that ignores position would leave many repeated glyph runs at shifted positions, and the eyes have none.
Any surviving member of this family needs a position-dependent key that is the same in all nine panels and does not
repeat with a short period (24 or more for Finnish, 36 or more for English), which is what the aligned rejoins and the
absence of shifted repeats together point to.

## Limits
- Parts A and B close only their stated menus: the generator rows from the three named starts, the eight keywords,
  the two column rules, both frames, stable deletion from D9/D; Part B only for Kalevala word-start excerpts placed at
  the frame start of E1 and E4. Empty joins close only those excerpts.
- C1 assumes the glyph rejoins are repeated plaintext and that the table is a fixed function of (previous letter,
  letter), possibly varying with position; it is a consistency check, not a statistic for D (p = .165).
- C2 and D are conditional on plaintext with natural-language repetition like the Kalevala (both languages); a
  plaintext with almost no repeated 4-letter stretches (random letters, a tailored text) is not covered. Part D uses
  random tables per phase and frame c1 with B = D; the deletion deck barely matters for the statistic. Part D was added
  after Parts A-C had run (rule written before its code). Non-periodic position keys are untested.
- Literal known-key trials and necessary-condition tests on previously exposed input; no fitting, no gate credit.
  Usage stayed at 11% of the weekly cap.

## Next
1. Position-keyed version on the aligned structure: glyph = L_t[Q[(row of previous letter + k[t]) mod A][C(x)]] (or
   index + k[t] mod 82) with an unknown k[t] shared across panels, tested exactly on the E1/W1/E2 and E4/W4/E5 forks
   and rejoins (equal positions share k[t]); with D it already passes C1. About 60-90 minutes, close to W721's setup.
2. Apply the C2/Part D shifted-repeat screen as a quick filter to other queued short-memory families (any law where
   the output depends only on the last few letters and the last glyph): about 20 minutes per family, reusing
   `w720_partC.py`.

WORK_SUMMARY id=W720 verdict=NOTHING readable=no gate=none eye_data=yes minutes=27
