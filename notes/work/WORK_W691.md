# W691 — Try the second random stream initialized alongside Park–Miller (Claude Opus agent, claude-opus-5-5, 08:11–08:25 UTC)

## Result
- **The companion stream does not decode the bodies under any tested rule.** Poro's `SetRandomSeeds` seeds a second
  generator, FastRandom (the MSVC-style `rand` generator), next to the Park–Miller one. The deal's rounded draw does not
  touch it, so it is fully specified: seed S (2012 revision) or S XOR 12 (2013 revision). Used with the deck D or the
  nine-swap deck D9 to build the repository's swap-top and XGAK deck ciphers (128 settings), it gives no legal reading.
  Every body needs at least 50 different ranks. A 27- or 30-letter alphabet can use at most 37 even with punctuation.
- **No text.** No setting keeps all ranks inside 27 or 30. The longest legal stretch anywhere is 13 letters,
  `BAVUPXGTIRTUZ`. Sampled full readings are noise. A follow-up with 88 more settings found the same: the stream as an
  additive key, a per-symbol reshuffle and a per-symbol swap. All 216 eye packets re-encrypt exactly with a separately
  written encoder, and all 432 planted English and Finnish packets decode exactly.
- **The eyes look like random keys here.** With 20 random seeds in place of the companion seed, the same machines give
  47-61 distinct ranks per body (median 55). The companion seed gives 50-59 (median 55).
- **Not shown:** that FastRandom is unused. Only these 216 fixed constructions are closed. Other uses remain open:
  other orders of calls, homophones, a keyword or plaintext-driven table, and every per-letter action model with
  unknown actions.

## Test as fixed before running
Written at about 08:16 UTC, before any decoder ran on the eye bodies. Nothing about the bodies was looked at for this item
beyond what earlier notes publish (W672 B/J: with Park–Miller keys every body needs 40+ distinct ranks; W686: bodies
use 55-68 distinct symbols).

**Source facts (read from the two named poro revisions, fetched as text; sha256 in results).**
- `b18bd501` (2012-03-21) `random.cpp`: `SetRandomSeeds(s)` calls `srand(s)`, `Global_LGMRandom::SetSeed(s)` and
  `set_fastrand_seed(s)`, which stores `g_seed = s`. `fastrand()` is `g_seed = 214013*g_seed + 2531011` on a 32-bit
  `int` (wraps) and returns `(g_seed>>16)&0x7FFF` (bits 16..30). In this revision the default `ceng::Random(lo, hi)` is
  `FastRandom(lo, hi) = fastrand() % (hi-lo+1) + lo` (inclusive modulo). The rounded draw the deal needs is the separate
  `Global_LGMRandom::Random` / free `LGMRandom(lo, hi)`, so a deal written with the rounded LGM call leaves FastRandom
  untouched, sitting at seed S.
- `d8290a6b` (2013): `set_fastrand_seed` stores `g_seed = seed ^ 13 - 1`. In C++ `-` binds tighter than `^`, so this is
  `seed ^ 12`. Here the default `ceng::Random` is the rounded LGM (the deal), and FastRandom is a separate explicit call.
- Alias, stated now: MSVC's C runtime `rand()` after `srand(S)` uses the same LCG and the same bits, so the S-seeded
  stream below is also `std::rand`/`StdRandom` on MSVC. It gets no separate credit.

**Key material.** S = 234899046. D = the posted rounded descending shuffle of the identity (82 swaps), D9 = the identity
after only the first nine of those swaps (i = 82..74). Both must have D[74:] = 50 80 36 76 63 34 27 77 33; check D
against `results/work/W671/deck.json` and the PM state 278659395 after 82 draws. Companion stream F: seed S (2012
revision) or S ^ 12 (2013 revision), zero draws consumed before the body key. No delay, no seed scan. All further draws
come from F alone.

**Permutation generators (4).** On a list L of length n, in place, with R(0,i) = fastrand() % (i+1):
`desc` i = n-1..1, swap L[i], L[R(0,i)] (the deal's own loop shape); `asc` i = 1..n-1, swap L[i], L[R(0,i)] (the shape of
MSVC `std::random_shuffle`, from memory, not verified here); each once (`x1`) or twice in place (`x2`, the second pass
continues the stream on the already shuffled list). Source-backed: the generator, both seeds and the sampling. The loop
shapes `desc x1` follow the deal; `asc` and `x2` are hypothetical.

**Machines (4), all hypothetical compositions taken from `scripts/work/W672/replay.py` (repository GAK/XGAK models).**
The deck is reset to D or D9 for every panel; the key bank is built once from F and shared by all nine panels; c0 is
the dealt card and stays outside the state (W679: one common start state, dealt card outside it).
- M1 `gak`: tail Q = [0] + G(1..82). Event: r = position of the cipher card; swap slots 0 and r; new deck[k] = deck[Q[k]].
  Rank = r.
- M2 `pos` (position XGAK, distinct complement per rank): rows built in order r = 0..82, row r = [r] + G(all but r).
  Event: r = position; new deck[k] = deck[row_r[k]]. Rank = r.
- M3 `site` (distinct-site XGAK): site order O = G(1..82); row 0 = identity; then for each site s in O, q = G(0..82) with
  s swapped to the front. The ordinal of that row (1..82) is the rank; the event reads the position r, finds the row whose
  site is r and gathers by it. Site 0 (ordinal 0) is the identity.
- M4 `gakfresh`: as M1, but a fresh tail [0] + G(1..82) is drawn from F for every character. F is reset to its seed at
  the start of each panel.
Rank 0 means the top card, which after every event is the previous output, so rank 0 is an illegal top repeat.

**Frames (2).** Start at c1 (66, 5 processed) or at c3 (c0..c2 kept verbatim as metadata, deck reset at c3).

**Menu.** 2 decks x 2 seeds x 4 machines x 4 generators x 2 starts = **128 settings**, each one nine-panel packet of ranks.

**Readings and rules (fixed now).**
- Support: count distinct ranks in each processed body. A setting is support-feasible only if no body has rank 0 and
  every body has at most 37 distinct ranks (enough for EN27/FI30 plus up to seven extra marks). More than 37 in any body
  rules out every fixed one-rank-per-character naming with at most 37 symbols for that setting.
- Literal: ranks 1..A read as letters 0..A-1 in four alphabets: EN27 = A-Z then space, space then A-Z; FI30 = A-Z ÅÄÖ then
  space, space then A-Z ÅÄÖ. Legal only if every rank in all nine bodies is in 1..A. Illegal ranks render as `·`.
- Reading: every complete (legal) reading is read in full. For the rest, the 40 longest runs of legal letters across the
  whole menu are read. Readable means sustained English or Finnish.
- Success (SIGNAL): sustained English or Finnish in at least one body under one fixed setting, flagged even if other
  panels fail; full credit needs all nine legal, exact re-encryption by the independent encoder including framing, and an
  independent replay. Otherwise NOTHING for these 128 settings only.
- Descriptive context only (not a test): the same 128-setting machinery with 20 random 31-bit F seeds from Python
  `Random(691)`, to show the usual distinct-rank range.

**Controls (must pass before the eye run).** (1) fastrand fixed vector: seed 1 gives 41, 18467, 6334, 26500, 19169,
15724, 11478, 29358, 26962, 24464 (MSVC `rand` after `srand(1)`). (2) Second stream implementation by affine jumps
(state after k steps computed from the seed directly) must equal the sequential stream at every draw used. (3) Second
machine implementation: a forward encoder using explicit physical list moves (scatter, not gather) and its own
permutations from the jump stream must re-encrypt every decoded eye packet exactly, including c0 and, for c3, 66, 5.
(4) Bilingual plants: Kalevala EN and FI windows at the eye body lengths with the eyes' opening tree, encrypted under all
128 settings, must decode exactly and legally. (5) Wrong-stream: plants made with F(S) decoded with F(S^12) and vice
versa must not come back legal and exact. (6) Illegal top repeat: a planted immediate double must be flagged as rank 0.
(7) Corrupting one symbol must change the decode.

### Follow-up 1 — the companion stream used without a GAK bank (fixed at 08:22 UTC, after the main result, before running it)
Not part of the item's prediction; added because the main menu only covers GAK/XGAK banks. Same seeds, decks, frames,
reset per panel (deck to D or D9, F to its seed), c0 external, same four alphabets, same reading and success rules,
except that a plaintext letter is x in 0..A-1 (no top card here). u = FastRandom(0, 82) = fastrand() % 83, one per symbol.
- F1 additive: x = (coord(c) - s*u) mod 83, coord = raw c, position of c in the deck, or D[c]; s = +1 or -1.
  (raw c does not use the deck, so its D9 rows are aliases.) 2 decks x 2 seeds x 3 coords x 2 signs x 2 starts = 48.
- F2 reshuffle: before each symbol the current deck is shuffled in place by one of the four generators; x = position of
  c. 2 x 2 x 4 x 2 = 32.
- F3 swap: before each symbol swap slot t mod 83 (t counts symbols from 0 in the panel) with slot u; x = position of c
  (W672's "swap" machine with F instead of PM). 2 x 2 x 2 = 8.
88 settings. Same plants (EN and FI, both starts), wrong-stream and corruption controls; independent re-encryption by a
forward encoder with the jump stream. Known a-priori weakness, stated now: F1 cannot prevent immediate repeats, and
the eyes have none in 1,027 symbols, so F1 has a low prior whatever its key.

## What was run
Python 3 standard library, no installs, one process. The poro files were fetched as text from raw.githubusercontent.com
(`source/utils/random/random.{h,cpp}` at `b18bd50168b9` and `d8290a6b95ff`). The 2012 pair is byte-identical to the
copies W686 hashed. Scripts are in `scripts/work/W691/`. Put copies of `data/derived/messages.json`,
`data/derived/trigrams.csv`, `results/work/W671/deck.json` and the two `data/reference_texts/kalevala_*.txt` files in
one folder. The scripts write to `results/` and `gen/` folders next to their own folder (make both), then:

```
W691_DATA=<folder> python -I w691_run.py       # controls, 128-setting eye menu, re-encryption       ~45 s
W691_DATA=<folder> python -I w691_context.py   # 20 random companion seeds, descriptive              ~20 s
W691_DATA=<folder> python -I w691_follow1.py   # follow-up 1, 88 settings with its own controls      ~45 s
```

- `w691lib.py` (implementation A) holds the sequential FastRandom, the four generators, the bank builders and the
  gather-based decoders.
- `w691_encoder.py` (implementation B) was written separately and imports nothing from A. It computes each draw by
  affine jump from the seed, records the swap lists and applies them as scatter maps. It encrypts forward from plaintext
  ranks on a physical deck. It also has its own PM deal (Schrage steps, remainder-comparison rounding).
- Results (`results/work/W691/`): `w691_main.json` (key material, controls, per-setting distinct ranks, zero ranks,
  illegal counts and longest runs for all four alphabets, 80 longest runs), `w691_follow1.json`,
  `w691_context.json`, `w691_sources.json` (poro and input hashes; sha256 and size of the three uncommitted bulk files,
  2.0 MB of renders and rank packets).

## Results
**Key material.** D matches `results/work/W671/deck.json`. The PM state is 278659395 after 82 draws and 1465118639
after nine. D9's top card is 0; D's is 70. The first FastRandom outputs are 15370 23339 25272 15157 19075 (seed S) and
15383 797 31193 13106 27565 (seed S ^ 12).

**Controls, all passed before the eye run.**
- Seed 1 reproduces MSVC's `rand` vector, 41 18467 6334 ... 24464.
- Affine jumps equal the sequential stream at 25,000 checked positions up to draw 200,000 (five seeds, including
  0x7FFFFFFF and 0xFFFFFFFF). Every draw the encoder uses is also exercised by the exact re-encryptions.
- Both implementations build identical banks for all 24 fixed-bank seed/machine/generator combinations. The
  per-character tails of `gakfresh` are checked through the plants.
- 256 planted packets (EN27 and FI30 Kalevala windows at the eye body lengths, with the eyes' opening tree) all decode
  exactly and legally, under every setting and both starts, and keep the full opening tree.
- Wrong-stream decodes: 0 of 256 legal or exact. Planted immediate doubles: 256 of 256 flagged as rank 0. Single-symbol
  corruptions: 256 of 256 change the decode.

**Eye menu, 128 settings.** There are 128 distinct packets (no aliases), and all re-encrypt exactly, including c0 and,
for c3, the verbatim 66, 5. No rank 0 occurs.

| Machine | Distinct ranks per body (min-max over all settings and panels) |
|---|---|
| gak (fixed tail) | 51-71 |
| pos (position XGAK) | 50-71 |
| site (distinct-site XGAK) | 51-73 |
| gakfresh (fresh tail per character) | 51-71 |

- Every setting has at least one body with 62 or more distinct ranks. No setting is support-feasible (needed: at most
  37 in every body), so no fixed one-rank-per-character naming of at most 37 symbols works for any of the 128.
- Literal readings: 0 of 128 are legal in any of the four alphabets. Every packet has at least 602 (FI30) or 631 (EN27)
  of its 1,009 (c3) or 1,027 (c1) ranks outside 1..A.
- I read the 80 longest legal runs. Nine are listed below in the space-last naming.
  - 13 letters: `BAVUPXGTIRTUZ` (D, S, gak, desc2, c1, E5).
  - 11: `ÄSGBSSWFEQÄ`. 9: `VENQUFIKY`, `RKLFVZÖEJ`, `SGBSSWFEQ`. 8: `DSUOÄR W`, `I BQFHKS`, `UQIABFH `,
    `DKECU LA`.

  None is a word sequence. I also read six complete nine-panel renders (D/D9, both seeds, all four machines, EN and
  FI). They are about two-thirds `·` with random letters between.

**Context (not a test).** The same 64 machine/deck/generator/start combinations with 20 random seeds (1,280 decodes)
give per-setting minimum distinct ranks of 47-61 (median 55) and longest legal runs up to 13 (median 4). The eye values
(50-59, median 55; longest run 13) fall inside that range.

**Follow-up 1, 88 settings.** There are 80 distinct packets. The 8 aliases are the declared raw-coordinate rows, where
D9 equals D. All re-encrypt exactly, and all 176 plants, 176 wrong-stream checks and 176 corruptions pass.

| Family | Distinct values per body |
|---|---|
| F1 additive | 52-73 |
| F2 per-symbol reshuffle | 51-73 |
| F3 per-symbol swap | 52-71 |

No setting is support-feasible or legal. The longest legal runs have 10 letters, at three distinct places. The main one
is `MB UQLUOXI` (F1 raw, seed S ^ 12), identical in E1, W1 and E2 because it lies in their shared opening. The others
read `FÖZPÖR FOK` and `DSNÅZVGVDH` (space-first naming). None is text. I read the 40 longest runs.

## Limits
- This is a fixed known-key trial on already exposed data: no fitting, no gate and no statistical claim. The
  random-seed comparison is descriptive.
- Only the stated 216 settings are closed: two decks, two companion seeds, four loop shapes and seven machines, with
  c1/c3 starts, panel resets and c0 external.
- Still open:
  - FastRandom consumed by other calls before the key (no delay scan was allowed);
  - FastRandomf/Randomf sampling and non-MSVC `rand()`;
  - one deal-then-key program that interleaves both generators per symbol;
  - homophones, keyword-mixed or plaintext-driven tables;
  - per-letter actions with unknown rows.
- The ascending loop is my recollection of MSVC `std::random_shuffle`, not checked against its source here.
- `x2` and all seven machines are hypothetical compositions. Only the generator, both seeds and the sampling come from
  the poro source.

## Next
1. A decision test on 1-2 sample bodies (about 60 min), with no new seed menus. Every fixed key tried so far (PM in W672,
   both companion streams here, D and D9) leaves each eye body at 40 or more distinct ranks. Here it is 50 or more,
   the same as with random seeds. Measure what per-body
   distinct-rank count a keyword- or plaintext-driven deck cipher would give on planted text, and compare. If the eye
   counts sit at the random-key level under every fixed-key machine, the key is not the generator alone.
2. If the owner wants the companion stream closed more widely (about 45 min): a W672-H-style reachability bound for
   FastRandom additive and retry rules, allowing any delay 0..4095 draws before the key. This covers FastRandom
   consumed by unknown earlier calls without choosing an alignment.

WORK_SUMMARY id=W691 verdict=NOTHING readable=no gate=none eye_data=yes minutes=14
