# W756 — Separate the letter order from the shuffled row order (Claude Opus agent, claude-opus-5-5, 15:55–16:30 UTC)

## Result
- Tested the queue's cipher: the previous letter picks a generator-shuffle row through a **second, independent
  alphabet** pi, shifted by a common clock digit; the current letter picks the column by its ordinary alphabet index.
  48 table settings (3 deck/stream starts, rows as written or inverted, EN27/FI30, 2 column rules, frame c1/c3).
- **Literal menu (384 keyword settings): nothing readable.** No panel decodes completely; the longest legal prefix is
  5 letters (`SHN C`), every 4+ letter prefix is gibberish.
- **36 of 48 settings are excluded for every second alphabet, every digit stream (supplied or free) and every first
  row.** Panels with identical openings must share letters and therefore one row where their glyphs first differ;
  in these 36 settings no row emits all the differing glyphs (first failures at c3, c6, c10, c21 or c25). This holds
  for any rule that picks rows from the letter history and clock, and covers all 24 EN27 settings.
- **The other 12 (six FI30 table settings x two frames) stay UNKNOWN:** both exact searches hit the 5,000,000-step cap
  in both digit arms. Estimated full search trees are 1e11-3e12 steps (supplied digits) and 1e25-1e29 (free digits).
  The search cannot be completed this way; plants with nothing supplied cap the same way.
- Follow-up: in those 12 settings the identity order, reversed order, the 8 keyword orders and their inverses all fail
  for any first row and any digit stream (432 exact cases, both searches). Does NOT show: anything about other
  arbitrary second alphabets in the 12 FI30 settings, other row tables, decks, traces or alphabets.

## Test as fixed before running
Written at about 16:10 UTC, before any eye trace was built or any decoder, check or search ran. Queue spec:
`### W756` in batch 45 of `notes/work/IDEA_QUEUE.md` plus the batch 45 header. Read first: W731 (shared clock digit,
rows numbered by the same keyed rank as the columns: NOTHING, open question: an independent row order), W720 (rows
chosen by the previous letter, stationary row matching), W744/W755 (forks rejoin after ~4 glyphs).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, every value checked
against the base-5 digits of `data/derived/trigrams.csv`; c0 = dealt card kept outside. Key material per the batch 45
header and W720/W731 (nothing fitted): p = 2147483647, S = 234899046, s <- 16807 s mod p before each draw,
R(n) = floor(((n-1)s + floor(p/2))/p); B = D9 (stop 1465118639) or D (stop 278659395, checked against
`results/work/W671/deck.json`); three continuations: D9 at its stop, D at its stop, D at the singleton stop 1914101305.
Rows: A+1 fresh shuffles Q[0..A] of identity(0..81), 81 draws each (W720 `rows`), all as written or all inverted.
Digit tape k[t] = R(A) drawn from the stream right after all rows, one per payload clock, k[0] consumed (W731 `setup`).
Trace SD: y_t = index of the payload glyph in B with the preceding glyph deleted; first preceding glyph B[0] in frame c1,
5 in frame c3 (earlier fields kept verbatim). Reset per panel.

**Cipher.** Letters by ordinary alphabet index j (A..Z, then ÅÄÖ for FI30, space last; EN27 / FI30). Column C(j) = j or
floor(82 j / A). Emit y_0 = Q[r0][C(j_0)], and for t > 0 y_t = Q[(pi(j_{t-1}) + k[t]) mod A][C(j_t)].
Literal: r0 = A (sentinel), pi(j) = keyed index of letter j (W709/W720 `keyed`: distinct keyword letters in order, then
unused letters in alphabet order, space last), k = supplied tape.

**Cells.** 3 continuations x 2 orientations x 2 alphabets x 2 column rules x 2 frames = 48 cells.

**Part 1, literal menu.** 48 cells x 8 W709 keywords = 384 settings, 3,456 panel decodes. Decode col = Qinv[row][y],
legal iff col = C(j) for some j; stop each panel at its first illegal symbol. Second route: try every letter forward
with physical lists (B minus preceding glyph) and re-encode every legal prefix including the frame. Read every complete
panel and every distinct longest prefix; flag sustained English or Finnish. A solution needs one setting decoding all
nine panels as sustained text with exact independent re-encryption of all nine raw messages. Otherwise NOTHING here.

**Part 2, decision over every row order.** Same 48 cells; pi any bijection of the A letters onto rows 0..A-1 (a second,
independent alphabet), first row r0 any common value in 0..A. Two arms, reported separately:
- **S (supplied digits):** k = the tape above.
- **F (free digits):** k[t] any common value per clock, k[1] = 0 fixed by translating pi (exact gauge).
Necessary universal pre-check (queue: "each split among identical SD prefixes can be emitted from one row"): panels
with identical SD prefixes from reset have identical letters, hence one common row at the first clock where their
glyphs differ, so all their differing y values there must decode to legal columns from one row. Splits: all nine
panels at c3 (frame c1: row any of 0..A-1; frame c3: that row is r0, any of 0..A), E1/W1/E2 at c25, E4/W4/E5 at c21
(rows 0..A-1). A cell failing a split check is excluded in both arms for every pi, digit stream and first row.
Remaining cells: exact search (C++ DFS, all nine panels; state = partial pi, digits, letters; a panel advances when its
previous letter's row and the clock digit are known; legality and injectivity of pi checked at every step; branch on
the most constrained unknown with forward-checked domains). Exhaustion = no pi/r0/digits decode all nine panels.
Second implementation for every exhausted cell: a separately written clock-synchronous layered search (all nine
panels advanced together, branch on the clock digit then on unbound previous letters, merge identical
(partial pi, letter tuple) states), which must also empty; split pre-checks are replayed by direct enumeration of
every row and column in Python. **Caps:** 5,000,000 supported extensions per cell per traversal and 25 CPU minutes
per traversal; a capped cell is UNKNOWN. A cell that survives (all nine panels decoded under some pi) gets its
witness re-encoded forward independently; then report only what all witnesses are forced to share (no text reading
beyond forced letters), and run the same search on 20 glyph-relabelled eye packets (Python `Random(756)`) to see
whether survival is generic.

**Controls (before any eye search).** (a) Tiny exhaustive: random A = 3/4 instances over 7-9 columns, 2-4 panels with
shared prefixes, all pi, all first rows, all digit paths, both arms, against both searches. (b) Plants: Kalevala EN/FI
excerpts (Random(756) offsets) with eye lengths, the eyes' shared-prefix structure (first triple identical through 24
letters then different, last triple through 20; all nine identical through payload c2 in frame c1), random
non-identity pi, supplied tape and a random free tape; every plant must be found feasible by both searches and its
witness must re-encode. (c) Negative: panels planted under two different pi (each panel alone feasible) jointly.
(d) Cap handling at zero budget.

**Amendment before any eye trace (16:12 UTC), from controls only.** Full-size plants with no labels supplied hit the
5,000,000-extension cap in every one of the first 16 tried [correction after the run: in that first run 15 of 16 capped
and plant2S was found at 4,354,262 extensions; the plant file was then regenerated, and the rerun of the first 16 on
the final file caps 16 of 16; the conclusion below is unchanged] (deepest common clock 7-9 in arm S, 17-22 in arm F). A
counting argument explains it: with d letters bound after n events about 27!/(27-d)! x (27/82)^n partial row orders
stay consistent, peaking near 1e9 at d ~ 15 (arm S); arm F adds a factor A per clock and stays near 1e8-1e10 until the
forks at c21/c25. So the exact search can only decide cells that die early; any cell passing the split pre-check is
expected to be UNKNOWN at the fixed cap (cap and verdict rule unchanged). Added control: the same plants with the true
row order supplied for all but 8 random letters (the k[1] = 0 gauge is then switched off because fixed labels break
the translation symmetry; tiny checks validate the gauge without presets), and two-key negatives whose orders differ
only on those 8 letters (first five panels under one, last four under the other).

**Follow-up fixed after the main run (16:27 UTC), before running it.** On the cells that pass the split pre-check,
decide exactly the sub-family where the row alphabet is a named order: identity, reversed (j -> A-1-j), each of the
8 W709 keyword orders pi_w (as in Part 1) and each inverse pi_w^-1 (columns keyed, rows plain): 18 orders, any common
first row 0..A, arm S (tape) and arm F (any digit at every clock, no gauge since pi is fixed). Same two searches with
pi supplied in full, same caps; witnesses checked by forward letter trials. The identity order with free digits is a
superset of W731's row mode with keyed ranks on both axes (W731 rejected every such cell), so it must come out
empty: a cross-check. Any survivor: report forced digits/letters only, then the same 20-packet relabelled null.

**Verdict rule.** NOTHING if no literal setting reads and every cell in both arms is excluded by verified pre-check or
two agreeing exhaustive searches. UNCLEAR if any cell is capped or survives without a null comparison showing it is
specific. SIGNAL only for a survivor in arm S (or rare against nulls in arm F) plus readable forced text. No fitted
eye key beyond the stated exhaustive decision, no gate.

## What was run
Work folder `C:\Users\Vycto\eyeopus\W756\` (Windows, Python 3.12, clang++ -O2, single-threaded, at most two
solver processes at once, none left running). Published scripts `scripts/work/W756/`: `w756lib.py` (cells, rows, tape,
SD traces, forward/inverse decoders; imports W720's `w720lib.py` and W721's `w721lib.py`), `tiny.py`, `plants.py`,
`eyes.py`, `followup.py`, `verify.py`, `dfs.cpp` (implementation 1: depth-first, most constrained unknown first,
forward-checked domains, Hall matching check on pending row labels), `layer.cpp` (implementation 2, written separately:
clock-synchronous layers with merged (partial pi, letter tuple) states, branch on the digit then on unbound previous
letters), `probe.cpp` (Knuth random-probe size estimate of implementation 1's tree, informational). W731's `fork.cpp`
and `replay.py` were read but not reused: the split pre-check and the two searches above replace them.
Reproduce from the repository root (repository layout writes to `generated/work_W756/`):

```sh
w=scripts/work/W756; g=generated/work_W756; mkdir -p $g
for p in dfs layer probe; do clang++ -O2 -std=c++17 $w/$p.cpp -o $g/$p.exe; done
python $w/tiny.py 4000                                    # tiny oracle (both searches)
python $w/plants.py                                       # plant.in, pre.in, negpre.in (Random(756))
for f in pre negpre; do $g/dfs.exe 5000000 60 < $g/$f.in > $g/${f}_dfs.txt; $g/layer.exe 5000000 120 < $g/$f.in > $g/${f}_layer.txt; done
python $w/verify.py $g/pre.in $g/pre_dfs.txt
python $w/eyes.py                                         # literal menu + split pre-check, writes eyeS.in/eyeF.in
for a in S F; do $g/dfs.exe 5000000 1500 < $g/eye$a.in > $g/eye_dfs_$a.txt; $g/layer.exe 5000000 1500 < $g/eye$a.in > $g/eye_layer_$a.txt; $g/probe.exe 0 0 3000 < $g/eye$a.in > $g/eye_probe_$a.txt; done
python $w/followup.py
for a in S F; do $g/dfs.exe 5000000 1500 < $g/fu$a.in > $g/fu_dfs_$a.txt; $g/layer.exe 5000000 1500 < $g/fu$a.in > $g/fu_layer_$a.txt; done
```
(The full-order plant control `fullpre.in` and the 16-plant rerun `plant16.in` were cut from `plant.in` inline; their
outputs are in `results/work/W756/controls.json`.) Compact receipts in `results/work/W756/`: `split.json` (48 cells,
first failing clock, rows allowed at each split), `forced.json` (rows and letters at the splits of the 12 survivors),
`literal.json` (all 3,456 literal decodes), `search.json` (eye search and probe lines), `followup.json`, `controls.json`.

## Results
**Inputs.** All 1,036 raw glyphs agree between `messages.json` and the base-5 digits of `trigrams.csv`; c0 is the
deal tail, c1,c2 = 66,5 in all nine. In all 48 cells the A+1 rows were rebuilt independently (swap-pop removal), the
tape state matches the modular jump 81(A+1) draws past the stop, and every SD trace re-encodes its raw message.

**Part 1, literal menu.** 384 settings, 3,456 panel decodes; legal prefix lengths 0/1/2/3/4/5 letters: 2,568 / 591 /
189 / 73 / 34 / 1. No complete panel. Inverse decoding and forward letter trials on physical lists agree on every
letter and first failure; every legal prefix re-encodes with its frame. All prefixes of 4+ letters, read: `SHN C`
(D9 stop, rows as written, EN27, identity columns, c3, LUMIKKI, W2), `SHNT`, `SSAN`, `SSAE`, `CWWX`, `PCQF`, `VGCU`,
`VGCÖ`, `YSJH`, `YSJJ`, `ÖEHE`, `ÖEJF`. No English or Finnish.

**Split structure of the traces.** From reset all nine panels have identical SD indices through c2, the opening
splits at c3 (E1/W1/E2 against the other six), c6 (W2 | W3 | E3,E4,W4,E5), c10 (E3 against E4/W4/E5), c21 (E4/W4/E5)
and c25 (E1/W1/E2). At each split the differing indices (2, 3, 2, 3, 3 of them) must all decode to legal columns from
one row (rows 0..A-1; at payload clock 0, i.e. c3 in frame c3, rows 0..A). The fixed protocol listed the splits I
expected (five groups at c3, then c21 and c25); the code applies the stated general rule at every clock, so the real
splits above (two groups at c3, plus c6 and c10) were all checked. No other change.

**Part 2, pre-check (decides every second alphabet, both digit arms, every first row).** 36 of 48 cells fail, the two
implementations agree on all 48. First failing raw clock: c3 in 2 cells, c6 in 14, c10 in 4, c21 in 14, c25 in 2; the
two frames of each table setting fail at the same clock. All 24 EN27 cells fail; 12 of 24 FI30 cells pass. For random
tables the chance of passing all five splits is about 0.22 (EN27) and 0.46 (FI30) per table setting; 0 of 12 and 6
of 12 distinct settings pass, so the pattern is ordinary and says nothing about the eyes beyond the exclusion itself.
The exclusion needs only that panels with identical letter histories use the same row, so it covers **any** row rule
driven by the letter history and the clock on these tables (rows 0..A-1 after the first clock, columns from the same
fixed column set, any letter naming), not just pi plus a digit.

**Survivors.** D9/s9/row/FI30/spread, D9/s9/inv/FI30/id, D/s82/row/FI30/id, D/s82/row/FI30/spread,
D/single/row/FI30/spread, D/single/inv/FI30/spread, each in frames c1 and c3. In each, 1-8 rows pass each split;
where only one row passes the split letters are forced (e.g. D/s82/row/FI30/id at c21: row 27 gives E4/W4/E5 = F, T, Ö),
listed in `forced.json`. These are isolated letters conditional on a cell nobody has shown to fit; nothing to read.

| Arm, survivors (12 each) | Implementation 1 (DFS) | Implementation 2 (layers) | Probe estimate of DFS tree |
|---|---|---|---|
| S, supplied tape | 12 CAP at 5,000,000; deepest common payload clock 7-13 | 12 CAP; layers up to 3,122,400 states | 7.8e10 - 2.9e12 steps |
| F, free digits | 12 CAP; deepest 19-22 | 12 CAP | 6.8e24 - 7.0e28 steps |

No witness was found; no cell is excluded by search. The estimator is unbiased on exhausted trees (43 tiny trees:
303.8 estimated vs 304 actual; 36 two-key negative F trees: 1,226,110 vs 1,233,827), but on the eye trees its spread is
6-50 times its mean, so treat the eye estimates as order-of-magnitude only.

**Follow-up (named orders).** 12 cells x 18 orders (identity, reversed, 8 keyword orders, 8 inverses; all distinct)
x 2 arms = 432 exact decisions: all EMPTY in both implementations, at most 26 (S) and 40,335 (F) steps. First empty
raw clock c3-c6 (supplied digits) and c7-c13 (free digits). The identity order fails in every cell, as W731 requires.

**Controls.** Tiny oracle: 4,000 random A = 3/4 instances over 6-9 columns (1,333 with some labels supplied), brute force over every
pi, first row and digit path with k[1] free: 1,887 feasible, both searches agree on all 4,000 (this also validates
the k[1] = 0 gauge, used only when no label is supplied); zero budget gives CAP. Plants: 96 nine-panel Kalevala plants
(48 cells x 2 arms, eye-like shared openings and simultaneous forks, non-identity pi, random first row, supplied tape
or random free tape) round-trip physically. With nothing supplied, 16 of 16 rerun plants cap (capacity finding above).
With the true order supplied for all but 8 letters: 96/96 found by both searches, 96/96 witnesses verified by forward
letter trials; with the full true order: 96/96 found by both, 96/96 verified. Two-key negatives (orders differing only
on those 8 letters, first five panels under one, last four under the other): jointly 96/96 EMPTY in both searches;
separately, arm S finds 48/48 first-five and 48/48 last-four subsets in both searches; arm F subsets mostly cap
(DFS 21 found / 75 capped, layers 2 found / 94 capped), as fewer panels constrain a free digit less.

## Limits
- Main question unresolved: for the 12 FI30 cells, an arbitrary second alphabet with supplied or free digits is
  neither found nor excluded (caps). The pre-check excludes only the other 36 cells; it is a necessary condition.
- Everything is conditional on the stated rows (A+1 fresh shuffles from the three matched continuations, as written or
  inverted), the SD trace, the two column sets, one previous letter of memory, a common first row and common digits
  per payload clock, reset per panel, 27 or 30 letters. Other decks, traces, alphabets, row tables or asynchronous
  clocks are untested. Literal menu: only 8 keywords. No fitted eye key, no gate, no statistical claim.

## Next
1. Settle arm S (supplied digits) on the 6 surviving FI30 table settings with a clause-learning SAT encoding
   (letter, label and first-row variables; about 1e6 clauses per setting) plus an independently checked DRUP/DRAT
   proof. Plain branching needs about 1e11+ steps; clause learning should cut that, but proof checking is required.
   About 2-3 hours including the encoder, checker, plants and negatives above.
2. Any new previous-letter row model on these generator rows should run the split pre-check first: it is free,
   exact, and kills about 3/4 of EN27 and 1/2 of FI30 table settings regardless of how rows are chosen. 5 minutes.

WORK_SUMMARY id=W756 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=35
