# W717 — Use a keyword to assign shuffles to emitted cards (Claude Opus agent, claude-opus-5-5, 10:53–11:27 UTC)

## Result
I let a keyword decide which of 83 generator-made shuffles each emitted card triggers on the seeded deck (card moved
to the top, then the rest shuffled), using all 1,176 registry lore words and every columnar keyword pattern of length
2 to 8: 9.6 million fixed programs in all. Nothing readable came out and no program works: every one needs at least 38
different letter slots within E1 alone, so no alphabet of 37 or fewer symbols fits, and no literal panel is complete.
None of them lets E1 and W1 carry the same text where their glyphs rejoin; I show why this family cannot do that except
by a 1-in-10^27 coincidence. This closes keyword-chosen shuffle directories for these fixed rows, move and starts only;
homophones, changing rows, other row sources and arbitrary (non-keyword) directories stay open.

## Test as fixed before running

Written at 10:58 UTC, before any Eye trace under this family was computed. Spec: batch 39 header and the W717 section
of `notes/work/IDEA_QUEUE.md`. Builds on W693 (same rows and moves, numerical/deck/affine directories already run) and
W703 (keyword-built moves, a different family). Known key material only; no fitted Eye key.

**Fixed material.** S = 234899046, p = 2^31-1, s <- 16807 s mod p before each draw, R(n) = floor(((n-1)s + floor(p/2))/p),
identity 0..82, swap i with R(i+1) for i = 82 down. B = D9 (stop after 9 swaps, state 1465118639) or D (82 swaps,
state 278659395); slots 74..82 must be the nine c0. From B's stop, 83 fresh Fisher-Yates permutations of 1..82 in
sequence on the continuing stream (81 draws each, same rounding): row 0..82, slot 0 fixed. Checked against
`results/work/W671/deck.json` and an independent jump-ahead implementation (W693 `scatter.py` arithmetic).

**Program.** Reset per panel to B (W679 common start; c0 outside the state). Start c1 with B untouched, or c3 with card
5 swapped to slot 0 (c1, c2 kept as frame). For each observed card g: r = slot of g; r = 0 (top read) rejects the
program; plaintext rank = r (1..82); move g stably to slot 0 (cards in slots 0..r-1 shift down one); then permute the
tail 1..82 by the row assigned to label g, as a gather (new[i] = old[row[i]]) or a scatter (new[row[i]] = old[i]).
Rows are fixed (never changed).

**Directory (the keyword's job).** A keyword gives a permutation P of 0..82. Row i is assigned to card P[i] ("label")
or to card B[P[i]] ("deck"). Constructions as in `scripts/tier1_keyword_deck.py`: columnar = sort 0..82 by
(keyword[i mod len], i); numericmix = deduplicated ord(char) mod 83 in keyword order, then the unused 0..82 ascending.

**Menu A (literal keywords, fixed source).** Every `word` and `seed_spelling` in
`results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl` (a registry fixed on 2026-10-15), normalized by NFC
uppercase NFC and whitespace collapsed to one space; distinct normalized strings only. Cells per keyword:
2 constructions x 2 assignments x 2 stops x 2 orientations x 2 starts = 32. Every panel traced to its end unless a top
read. Literal books: ranks 1..27 (EN27) and 1..30 (FI30), A-Z(+ÅÄÖ) then space or space first (4 books). Directories
identical to an earlier cell (same P after assignment) are counted once as aliases; directories whose card-to-row map
is affine mod 83 in the label or in the B slot are W693 Follow-up 2 aliases and are reported separately.

**Menu B (all columnar keywords of length 2..8).** Every ordered partition of the key positions 0..L-1 (ties allowed),
L = 2..8 (598,443 patterns); P = sort 0..82 by (block index of i mod L, i). Deduplicate P across lengths; separate
affine aliases. Same 16 program cells per P (2 assignments x 2 stops x 2 orientations x 2 starts). Feasibility test
for an arbitrary gapped bank of at most 37 ranks: trace E1, W1, ..., E5 in order, stop at the first top read or at the
38th distinct rank over the packet; a packet that finishes all nine panels with <= 37 distinct ranks and no top read
is a survivor (feasible for some injective naming, not a reading).

**Rejoin test (W679 / W699: E1 and W1 agree at c1..c24, c29..c32 and c37..c49).** In this family the deck depends only
on the ciphertext and the key. If E1 and W1 carry the same plaintext in a shared window, their ranks must be equal
there; with equal ranks both decks receive the same slot moves, so the card-to-card map tau = (W1 deck) o (E1 deck)^-1
is constant through the window and equal ranks hold iff every glyph of the window is a fixed point of tau. For every
program I compute tau at c29 and c37 and count the window glyphs it fixes (17 positions). Full agreement is a necessary
condition for "same text in the rejoin"; otherwise the 17 shared glyphs would have to come from different text.

**Success / failure rule.** Readable = one program with all nine panels complete in one literal book, sustained English
or Finnish, exact re-encryption of all nine including frame, independent replay, and E1/W1 ranks equal on the 17 rejoin
positions. Every complete panel and every in-range span of at least 20 symbols is rendered and read. Menu B survivors
(<= 37 ranks) are feasibility only and get no reading. Zero survivors excludes these keyword directories for these fixed
rows, move, stops and starts. Caps, failed checks or disagreements leave the affected cases UNKNOWN.

**Controls first (planted English and Finnish).** Python Random(717). Kalevala windows
(`data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt`, NFC uppercase, runs outside the letters -> one
space) encrypted with sampled directories in every cell: decode must recover the text exactly, re-encrypt exactly, and
the two engines must agree on ranks and final decks. A planted nine-panel packet with a shared opening, a 4-symbol
fork and a same-text rejoin checks the tau test (planted rejoin glyphs differ after a fork, as predicted). Gapped
37-rank plants must survive Menu B; 38-rank and top-read plants must fail at the right index. The ordered-partition
directory set must equal the set from brute-force words over an L-letter alphabet for L <= 5. Every Menu B rejection
is re-derived by the independent engine (same kind and index).

## What was run

Windows, Python 3 with numpy 2.5.5, clang++ 21 (`-O2 -std=c++17`). Scripts in `scripts/work/W717/`; they read the
repository's `data/derived/messages.json`, `data/derived/trigrams.csv`, the two Kalevala texts,
`results/work/W671/deck.json` and `results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl` (work-folder copies
under `src/` when present, otherwise the repository root) and write bulk output to `out/` (not committed).

```
python -I controls.py                    # generator, enumeration, planted EN/FI round trips, top reads, planted rejoin
python -I menu_a.py                      # Menu A, two Python decoders, full traces (245 s)
python -I menu_b.py build                # 598,347 distinct columnar directories (15 s)
python -I plant.py                       # four planted nine-panel packets for the Menu B engines
python -I menu_b.py run out/plant_EN.json plant_EN 20000   # (and FI, gap37, gap38)
clang++ -O2 -std=c++17 -o w717.exe w717.cpp
./w717.exe out/dirs.bin out/plant_EN.txt out/cpp_plant_EN.bin 20000                   # (and the other plants)
python -I menu_b.py run - eyes           # Menu B, numpy slot-by-card engine
./w717.exe out/dirs.bin out/eyes_packet.txt out/cpp_eyes.bin                          # Menu B, C++ physical-deck engine
python -I summarize_b.py                 # compares the two Menu B engines field by field
python -I rejoin_random.py               # context only: 100,000 random directories, rejoin test
```

The three implementations are independent where it matters: Menu A's `physical()` moves a Python list and gathers by
rows built with the sequential generator; `positions()` keeps the slot of every card and updates it with
`bytes.translate`, using rows derived by jump-ahead arithmetic (s_t = S·16807^t mod p) in destination form. Menu B's
numpy engine uses the jump-ahead rows and slot-by-card arrays; the C++ engine regenerates the deck and rows from the
seed itself, moves cards with `memmove` and tests the rejoin by comparing ranks directly instead of tau.

## Results

**Controls (all before any Eye trace, all passed).** Both stops reproduce W671's 82 draws, deck D and the nine c0
(states 1465118639 and 278659395); the 166 rows agree between the sequential and jump-ahead generators. Ordered
partitions equal brute-force words over an L-letter alphabet for L = 2..5 (3, 13, 75, 541 directories), and literal
columnar keywords equal their block assembly. 832 planted Kalevala windows (13 sampled directories x 16 cells x EN/FI x
two books, 120 letters each) decrypted to the exact text, re-encrypted to the exact glyphs, with no adjacent repeat,
and the two decoders agreed on ranks and final decks; 64 planted top reads were rejected at the right index. Planted
same-text E1/W1-style pairs (shared 24, fork 4, same 4, fork 4, same 13) under all 16 cells and 13 directories: in
208 pairs the 17 rejoin glyphs were never all equal (at most 2), confirming the family's prediction that text rejoins
do not give glyph rejoins. Menu B engines on four planted nine-panel packets over 20,000 directories x 16 cells each:
for planted English (24 ranks), Finnish (20 ranks) and a scattered 37-rank bank exactly the planted program survived
(1 of 320,000); for a 38-rank bank nothing survived and the planted program failed exactly at the predicted 38th rank
(W1 c53); numpy and C++ agreed on every field of all 1,280,000 planted results.

**Menu A (literal registry keywords).** 1,176 distinct normalized keywords (the `word` and `seed_spelling` fields
normalize to the same 1,176 strings). 37,632 programs; 3,024 repeat an earlier directory and cell exactly, leaving
34,608 distinct programs and 34,608 distinct rank traces; 208 of them (all columnar) have affine directories already
covered by W693 Follow-up 2. Results:
- no top read; every one of the 311,472 panel traces re-encrypted exactly including its frame, and the two decoders
  agreed on every rank and final deck;
- packet width 82 in 34,576 programs and 81 in 32, so no alphabet of 37 or fewer symbols fits any of them; the
  narrowest single panels need 45, 46, 51, 46, 55, 52, 51, 51, 49 ranks (E1 ... E5);
- no complete panel in any of the four books; longest legal prefix from the payload start 11 letters (EN27 and FI30);
  longest uninterrupted in-range run 14 (ranks <= 27) and 18 (<= 30), so no span reached the 20-letter reading
  threshold. I read the eight longest runs in both books anyway (`menu_a_longest.tsv`), e.g. `LKGXBXO MSGO B`
  (BIG_MAGIC_SHIELD, W1 c73-c86) and `MQMYÄVNN OLKZVÖPJÄ` (BUSH_SEED, W2 c34-c51): none is English or Finnish;
- rejoin: the leading run of tau-fixed glyphs is at most 2 of 4 at c29 and at most 2 of 13 at c37; at most 5 of the 13
  c37 glyphs are tau-fixed at all. No program gives E1 and W1 equal ranks on the 17 shared positions.

**Menu B (every columnar keyword pattern of length 2..8).** 598,443 ordered partitions give 598,347 distinct
directories (the 96 duplicates are repeated patterns such as 0101 = 01); 36 are affine (W693 aliases). With 16 cells
that is 9,573,552 programs. **None survives**: no top read, and every program reaches its 38th distinct rank inside E1
itself, between c38 and c86 (median c51), so E1 alone already needs more than 37 symbols under every directory. The
402 literal keywords of length 2..8 lie inside this set. The numpy and C++ engines agree on fault kind, panel, c and
rank count for all 9,573,552 programs, and on both rejoin leading runs. Rejoin, C++ direct ranks: the leading run of equal
E1/W1 ranks is at most 3 at c29 and at most 3 at c37 (9,456,621 programs have 0 at c37), at most 7 of the 13 c37..c49
ranks are equal anywhere, and no program has all 17. For context, 100,000 uniformly random directories per cell give
the same picture (leading run at least 1 in about 1 of 83 programs, at most 3; `rejoin_random.json`): keyword
directories behave like random ones. Equal ranks after the first mismatch are somewhat more common than 1 in 82
(a card sitting at the same slot in both decks stays aligned unless it lies between the two read ranks), which is why
up to 7 of 13 can match scattered through the window, but never as an unbroken run.

**Why the rejoin cannot be rescued by any keyword (lemma, no computation needed).** In this family the deck after
each symbol depends only on the glyphs so far and the key. If E1 and W1 read the same rank at a step, both decks get
the same slot permutation (stable extraction from that rank, then the row of the same glyph), so the card-to-card map
tau = (W1 deck) o (E1 deck)^-1 is unchanged; and equal rank for glyph g means g sits in the same slot in both decks,
i.e. tau(g) = g. Hence E1 and W1 can share text across c37..c49 only if the deck relabelling left by the two forks
(c25..c28: 80 82 40 63 vs 29 11 30 52; c33..c36: 40 51 65 26 vs 25 26 54 20) fixes all 10 distinct glyphs of the
window (14 21 70 47 44 48 42 19 13 49), and c29..c32 needs 81 21 19 0 fixed. After a fork the two decks receive
different rows, so tau behaves like a random permutation: as observed, each further window glyph stays aligned with chance about
1 in 83, so all 14 conditions together have chance of order 83^-14 = 1e-27 per program; a family of 9.6 million
keyword programs should contain no example, and none does.

## Limits

These are deterministic width and rejoin obstructions for the stated program only: B = D9 or D, 83 fresh generator
rows from B's stop used unchanged, stable extraction to slot 0, gather or scatter, start c1 untouched or c3 with 5 on
top, and keyword directories built by the two named constructions (Menu A) or by any columnar pattern of length 2..8
(Menu B). A width of 38 or more rules out every injective naming with at most 37 symbols; it says nothing about
homophones (several ranks per letter), rows that change after use, other moves (swap, cut), other row sources,
directories not of columnar form (longer patterns, arbitrary permutations) or per-message keys. The rejoin lemma holds
for any wire-driven deck of this kind, but it cannot close all 83! (about 1e124) card-to-row assignments: against a
condition of probability about 1e-27, arbitrary assignments almost surely include many that pass it. It is decisive
only for small structured families like these keyword directories. No Eye key was fitted, no statistical claim is
made, the nine-card deal is used only as a control, and no gate applies.

## Next

1. Use the rejoin lemma as a cheap first filter for every wire-driven deck model still on the queue (any model where
   the move depends only on the emitted glyph and its slot): one pass computing tau at c29 and c37 shows whether a
   model can give E1 and W1 the same text in their 17 shared positions at all, before any width or reading work.
   About 45 minutes for the open families of W675, W683, W693, W703 and W714.
2. The lemma is not specific to stable extraction: with swap-to-top, cyclic cut, or rows chosen by the letter instead
   of the glyph, equal ranks again apply one common slot permutation to both decks, so tau is again frozen through a
   shared window. So rerunning these keyword menus with other moves is predictable and not worth it. A model that
   reproduces the E1/W1 forks and rejoins needs a state that forgets the fork within about four symbols (W715's
   restart at each space is one such state; it resyncs planted texts but fails on the eyes). Build the smallest deck
   model of this kind whose forgetting does not depend on spaces, check on planted English and Finnish pairs that it
   gives 4-symbol forks followed by exact glyph rejoins, and only then test it on the eyes. About 60-90 minutes.

WORK_SUMMARY id=W717 verdict=NOTHING readable=no gate=none eye_data=yes minutes=34
