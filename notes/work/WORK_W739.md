# W739 — Test both verse openings with a word key and a scattered alphabet (Claude Opus agent, claude-opus-5-5, 12:35–13:02 UTC)

## Result
- Tested W715's word-restart cipher (Park–Miller feedback, previous glyph deleted from the dealt deck, state and a
  word-position key k[0..32] restart at every space, one common start for all panels) with the letters now allowed on
  ANY scattered set of ranks (any injective alphabet, holes, any order) and ANY word key, in all 16 W715 cells. The
  question per pair of supplied Kalevala excerpts is an exact yes/no: is there one alphabet and one key that turn the
  English (or Finnish) excerpts into E1's first 24 and E4's first 20 body symbols, then 40 and 64?
- **NOTHING.** No pair of word-start excerpts from either book fits E1 and E4 together even at 24/20, in any cell:
  0 of 4,656,576 complete joins (after an exact prefilter) over all 145,983 English and 71,536 Finnish word starts,
  no caps. No single excerpt fits E1 or E4 alone beyond 33 characters, so none even reaches the E1/W1 rejoin region.
  The restricted 512-start menu scores 0 on the eyes and on all 199 shuffled-deck controls (p = 1.0).
- The checker works: planted English/Finnish encodings with random scattered alphabets and keys are found at 64/64 in
  32/32 cells (only the planted pair; exact re-encryption 32/32), a brute-force oracle agrees on 1,200 tiny cases,
  and two independent implementations agree on every one of 577,813 checked decisions.
- Does not show: anything about other source texts, excerpts not starting at a word, other machines, resets, deletion
  rules, keys longer than 33 digits per word, homophones or alphabets of more than one rank per letter.

## Test as fixed before running
Written 2026-12-14 about 12:38-12:42 UTC, before any code touched the eye bodies (one addition at about 12:47, still before any eye decision, marked below). Spec: `### W739` in
`notes/work/IDEA_QUEUE.md` (first batch 41's W727, renumbered; shared batch-41 header in commit ba88bf738). Builds on
W715 (same machine with consecutive ranks; excluded for any word key in all 16 cells; with D the openings fail at the
48/49 split because the two cards are 39 list places apart), W716 (scattered-rank alphabet machinery), W696/W714
(paired verse-excerpt screens, restricted 512-start menu, pinned-head deck null), W679 (one common start for all
panels). Eye facts used in the design are all already published (deal, shared openings 66,5 and the 48/49 split,
E1/W1 re-agreements c29..32 and c37..49, body lengths). No fitted key recovery: the alphabet and word key are left
completely free and the test only asks whether a supplied excerpt is consistent with SOME alphabet and key.

**Inputs.** `data/derived/messages.json` (origin/main 1677e84fa), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, checked
value by value against the base-5 digits of `data/derived/trigrams.csv` (W715 `load()`). D and D9 rebuilt from
S = 234899046 (s <- 16807 s mod p before each draw, R(n) = floor(((n-1)s + floor(p/2))/p), swap i with R(i+1) for
i = 82 down), stops 278659395 / 1465118639, deal in slots 74..82, D equal to `results/work/W671/deck.json`.
Books: `data/reference_texts/kalevala_english_pg5186.txt` (EN27: A-Z, space) and `kalevala_finnish_pg7000.txt`
(FI30: A-Z, A-ring, A-umlaut, O-umlaut, space), NFC uppercase, every run outside the letters collapsed to one space
(W715 `norm_text`). Controls use Python `random.Random(739)`.

**Machine (W715's 16 cells, unchanged except for the alphabet).** Cells: B in {D, D9} x frame in {c1, c3} x update
in {add, mul} x z in {gl = 1 + glyph, sl = 1 + B^-1[glyph]}. Every panel starts from one common state (W679): s =
B's stop, word clock j = 0, previous glyph g = B[0] (frame c1, body from c1) or g = 5 (frame c3, c1 c2 = 66 5
copied verbatim, body from c3); c0 is the dealt card, outside the state. Event for plaintext symbol x:
u = 16807 s mod p, d = R(82) from u, emit L_g[(X(x) + k[j] + d) mod 82], L_g = B without g in stable order. Space:
s = stop, j = 0 (the emitted glyph becomes g). Letter: s = (u + z) mod p (add) or u z mod p (mul), j += 1, a zero
state is a fault. Words nonempty, at most 32 letters (k[0..32]); a trailing space or an unfinished final word is
allowed. **New here:** X is ANY injective map from the alphabet (letters and space) into Z82 (scattered ranks,
holes, any order), and k[0..32] is ANY word-position key shared by all panels.

**Consistency law.** With the excerpt supplying every character, word boundaries and hence the whole state path are
known, so each body symbol gives one equation X(x) + k[j] = a (mod 82), a = (index of the glyph in L_g) - d. Letters
and negated key digits are vertices of a graph with edge labels a. The excerpt is consistent iff (i) every cycle sums
to zero, (ii) no two distinct symbols are forced to the same value inside a connected component, and (iii) the
components that contain symbols can be translated independently (one translation fixed globally) so that their
symbol sets are disjoint. Unseen letters and unused key digits are free (82 > 30). Letters at j = 32 (33-letter
words) and zero-state faults fail the excerpt at that symbol.

**Menu (full book, primary consistency check).** Every word start in each book with 64 characters available
(EN 145,983 starts, FI 71,536). For each cell and book: E1 body of 24 characters and E4 body of 20 characters, each
alone (local survivors). Join every E1 survivor with every E4 survivor in the same cell and book (equal offsets
allowed), requiring one X and one k for both; extend joined pairs at the same offsets to 40 and then 64 characters on
both panels. Joint tier: 0 none, 1 base (24/20), 2 = 40/40, 3 = 64/64. Caps: 2,000,000 joins and 2,000,000
translation branches per cell (book x cell); a capped negative is UNKNOWN.

**Two implementations.** I1: incremental union-find with offsets and 82-bit symbol-value masks per component
(cycle check, in-component collision check by rotated-mask AND), giving the first failing symbol; translation search
over component masks by depth-first search, largest component fixed. I2 (separate code): builds the full equation
list for a given length, assigns values by breadth-first propagation from a root, re-checks every edge, checks
in-component distinctness with Python sets, and runs its own translation search with sets in a different component
order. I1 and I2 must agree on every decision in the restricted eye menu (all cells, both panels, base lengths), on
every local and joint survivor at every tier, and on a fixed random sample of 20,000 full-book (cell, panel, start)
decisions; any disagreement stops the eye run.

**Controls (all before the eye run; any failure stops it).**
(a) Deck/stop/deal checks above.
(b) Exhaustive tiny alphabets: list sizes M = 4..6 (decks of M+1 cards), 3-4 symbols including space, word cap 3,
short texts; brute force over every injective X and every key; brute = I1 = I2 on planted, perturbed and random wires.
(c) Bilingual plants: for every cell and both books, two excerpts at random restricted-menu starts encrypted with one
random scattered X (values anywhere in Z82, holes) and one random k[0..32], framed like the eyes (c0 dealt card, frame
c3 copies 66,5), full panel lengths 99/119. The planted pair must reach tier 3 in the restricted search and be found
again (local survivors at both offsets, joint tier 3) by the full-book scan of that cell; exact forward re-encryption
of both plants with an assignment read off I1's components must reproduce the wires.
(d) Cross-panel contradictions: the same plants with E4 encrypted under a changed X (two symbols swapped) or a changed
key digit; each panel alone must still pass, and the join must fail unless I2 shows the change is unobservable.
(e) Wraps, resets and holes are exercised by (b)-(c); add-update wrap past p and zero faults by W715's control (f),
rerun here on the trace code.

**Null (specificity, restricted menu).** 512 evenly spaced eligible starts per book: indices floor(i(N-1)/511),
i = 0..511, among the N starts in the central 80% of the normalized text (start position in [0.1 T, 0.9 T)); this
avoids the front matter. Score = highest joint tier over all 16 cells x 2 books, with E1 and E4 both taken from the
512 starts. 199 comparison decks: one Random(739) priority order of indices 0..73 per deck, filtered to B's free
slots (all of 0..73 except the slots of 66 and 5 in that B) and assigning those cards to the free slots in increasing
order, shared by D and D9; deal slots 74..82 and stop states unchanged. Inclusive upper p = (1 + #controls with
score >= eye score) / 200.

**Success / failure rule.** A source lead needs a verified tier-3 (64/64) pair inside the restricted menu, p <= .01,
and (respecting the E1/W1 rejoin, fixed here as a necessary condition) an E1 excerpt with a space at c36 or c37 and at
c28 or c29 (under this machine the E1/W1 re-agreements are identical text only if both panels reset there). Full-book
hits outside the restricted menu are exploratory. Empty joins close only this excerpt law (these two books, word
starts, these 16 cells, any scattered alphabet and any word key); they say nothing about other sources. Survivors are
counts, never readings: no key, alphabet or text beyond the supplied excerpt is output. Any surviving pair is
re-encrypted exactly from a read-off assignment and its excerpt text is shown only as the supplied crib.

**Addition fixed at about 12:47 UTC, before any eye decision (after the plant controls showed about 1% of E1 and 4% of
E4 starts survive locally, so full-book joins would be millions of pairs).** Before the full join, an exact necessary
prefilter: in each local system every symbol x connected to key digit 0 has a fixed value X(x) + k[0]; a pair can
only be consistent if the two systems give shared symbols the same value and never give one value to two different
symbols. E4 survivors are bucketed by first symbol (its value relative to k[0] is the same for every E4 excerpt).
Pairs passing the prefilter get the full join; the 2,000,000 cap counts full joins (prefilter probes reported
separately). Check: prefilter and unfiltered joins must give identical pair sets on every restricted plant.

## What was run
Python 3.12, standard library only; scripts in `scripts/work/W739/` (they import W715's `w715lib.py` and
`replay715.py` from `scripts/work/W715/`; ran locally from `C:\Users\Vycto\eyeopus\W739\src` on exact copies of the
inputs from origin/main 1677e84fa):
- `w739lib.py` (I1: union-find with offsets and 82-bit symbol masks, translation search, equation builder,
  assignment read-off), `indep739.py` (I2: Schrage/slot arithmetic walk along each excerpt, breadth-first propagation,
  set-based distinctness and translation search; scattered forward encoder; brute-force tiny oracle),
  `run739.py` (local scans, prefiltered joins, extensions, null decks), `controls739.py` (controls a–e, 152 s),
  `eyerun739.py restricted` (2.8 s), `eyerun739.py starts` (full books, 522 s), `eyerun739.py null` (199 decks, 158 s).
- Order: controls (all passed) → restricted eye menu → full-book eye scan and null in parallel (two processes).
- Timestamp correction: the frozen copy of the test text (saved 12:49, before the restricted eye run) carried wrong
  wall-clock estimates ("12:45-12:55", "12:50"); only the times were corrected afterwards, no rule changed.

## Results
**Key material.** D ends at 278659395, D9 at 1465118639, deal in slots 74..82, D equals W671's deck; an independent
rebuild (replay715 Schrage arithmetic) agrees. Book sizes after normalization: EN 804,425 characters, 145,983 word
starts with 64 available (117,038 in the central 80%); FI 539,803, 71,536 (56,761).

**Controls (all before the eye run).**
| Control | Result |
|---|---|
| Tiny exhaustive (lists of 4-6, 3-4 symbols, word cap 3; every injective X and every key) | 1,200/1,200 brute = I1 = I2 (584 consistent, 616 not; plants 400/400 consistent, perturbed 123/400, random 61/400) |
| Bilingual plants, restricted menu, 16 cells x EN/FI, random scattered X and random k[0..32] | 32/32 planted pair at 64/64; exactly one 64/64 pair each (the planted one); 0 other pairs even at 24/20 |
| Exact re-encryption of both planted 64-symbol excerpts from an (X, k) read off I1 | 32/32 |
| Prefiltered joins = unfiltered joins (pair sets) | 32/32 |
| I1 vs I2 on every restricted local decision of the plants (32 x 1,024) | 0 disagreements |
| Full-book scans of 8 plant cells (4 EN, 4 FI) | 8/8 planted pair at 64/64 and the only one; one chance 40/40-only pair (D9/c3/add/sl FI); local survivors 275-492 (E1), 2,899-6,675 (E4); no caps |
| Two plant symbols swapped in E4's alphabet | 32/32: each panel alone consistent, join rejected (I1 = I2) |
| One shared key digit changed for E4 | 31/32 rejected; 1 accepted by both I1 and I2 (the changed clock 8 is in a component that a translation absorbs: unobservable) |
| Constructed add-update zero state | 8/8 flagged by both |

**Restricted menu (primary, as fixed).** Eye score 0: in all 16 cells x 2 books no E1 start and E4 start (512 each)
are jointly consistent even at 24/20. Local survivors: E1 0-5 per cell-book (76 in all), E4 15-30 (756); null medians
83 and 768 (descriptive upper tails .865 and .73), so the eyes look like the shuffled decks. 235 complete joins after
the prefilter, none consistent. The 199 comparison decks all score 0 too: inclusive p = (1 + 199)/200 = 1.0. No
64-pair, so no source lead and the rejoin condition never comes into play.

**Full books (exploratory scope, all word starts).** In every one of the 32 cell-books, 0 pairs at 24/20, hence 0 at
40/40 and 64/64. Local survivors: E1 365-541 per cell-book (14,604 in all), E4 3,329-6,561 (159,579), about the rate
seen on random starts against planted wires; the first local failure is never later than character 33 for either
panel (5,745,404 cycle contradictions, 1,041,021 forced collisions, no translation failures), so no excerpt
fits E1 or E4 even alone to 40. 4,656,576 complete joins were run after the prefilter (18,786-325,759 per cell-book,
under the 2,000,000 cap), none consistent. I2 re-checked 20,000 random full-book local decisions and all 522,549
survivor decisions (every local survivor at 24/20, 40 and 64): 0 disagreements. Receipts: `results/work/W739/`
(`controls.json`, `eye_restricted.json`, `eye_starts.json` with per-cell first-failure histograms, `null.json`).

**Reading.** Nothing to read: no excerpt pair survives, so no alphabet, key or text was produced.

## Limits
- One exact excerpt law: W715's machine (D or D9, previous glyph deleted, R(82) offsets, add/mul update, glyph/slot
  feedback, reset to B's stop at every space, one common start) with an arbitrary injective alphabet and word key. A
  Kalevala passage starting at a word start is the only source tested; other books, mid-word starts, edited or
  spliced passages, different spacing conventions, and plaintexts that are not verse are untouched.
- The base lengths 24/20 follow W696/W714; at frame c3 they run two symbols past the shared openings (still E1/E4's own
  glyphs). The rejoin condition was fixed but never applied because nothing reached 40.
- The prefilter is an exact necessary condition, checked against unfiltered joins on 32 plant sets; all negatives are
  complete (no cap reached anywhere).
- All nine texts were already exposed; no holdout. Usage stayed at 15-17% of the weekly allowance.

## Next
1. Same exact checker with excerpts starting anywhere (inside words, with a running word clock offset) and with the
   other reset/list choices from W715's follow-up 1 (reset to S or a fresh draw, cyclic list, subtraction): about 40
   minutes, since the checker and controls carry over unchanged.
2. A source-free version: the single-panel failure at 28-33 symbols is as early as on unrelated wires; test whether
   ANY plaintext with natural word lengths fits E1 alone to its end under a scattered alphabet (a word-boundary search
   with the same union-find), which would close the family for all texts, not just Kalevala: about 60 minutes.

WORK_SUMMARY id=W739 verdict=NOTHING readable=no gate=none eye_data=yes minutes=27
