# W699 — Feed decoded letters back into Park–Miller (Claude Opus agent, claude-opus-5-5, 09:00–09:27 UTC)

## Result
- Tested the queue's feedback cipher with the deck and seed as the whole key: each letter's rank (or the emitted glyph)
  is fed back into the Park–Miller state, so a letter changes every later draw. 384 fixed settings (D or D9, own stop
  state or S, previous glyph deleted or cyclic list, two draw rules, both signs, letter or glyph feedback, three update
  formulas, start c1 or c3), all nine panels each, every panel starting from one common state as W679 requires.
- **Nothing readable.** Every panel decodes deterministically and re-encrypts exactly (independent replay), but every
  panel needs 49–74 different ranks (at least 45 from c16 on), each packet 81–82; a letter alphabet has at most 37.
  No panel is legal in English 27 or Finnish 30; all 108 queue-named CANON82 panels read as gibberish.
- The pre-set family test on how messages fall back into step after they split did **not** meet its rule (planted
  null maximum above the eyes), because multiplicative feedback really can re-merge states and my null had a flaw.
  Post hoc, though: under every setting the decoder's states never re-merge on the eyes, so the 13-symbol E1/W1
  re-agreement would be 13 chance alignments; planted texts under the same settings never exceed 3.
- Does not show: anything about other decks, other ways to feed text back (e.g. resets at word boundaries), or
  homophonic readings. It closes this 384-setting menu only.

## Test as fixed before running
Written at about 09:05 UTC, before any decoder ran on the eye data. The only eye facts used in the design are already
published ones (the deal, the shared openings and where they split, body lengths, no immediate doubles, W679's common
start). Queue spec: `notes/work/IDEA_QUEUE.md`, batch 36, W699.

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions from 0
(c0 = dealt card), cross-checked value by value against the base-5 digits of `data/derived/trigrams.csv`. Prose
controls: `data/reference_texts/kalevala_english_pg5186.txt` and `kalevala_finnish_pg7000.txt`, uppercased, every run
of characters outside the alphabet collapsed to one space. Control sampling uses Python `random.Random(699)`.

**Known key material (nothing fitted).** p = 2^31-1, S = 234899046, a draw first sets s = 16807 s mod p.
R(n) = floor(((n-1)s + floor(p/2))/p). D = identity shuffled by swapping i with R(i+1) for i = 82..1 (must end at
H = 278659395); D9 = the same loop stopped after nine swaps (i = 82..74, state 1465118639). Both must hold
50 80 36 76 63 34 27 77 33 in slots 74..82; checked against `results/work/W671/deck.json`.

**Encoder (one event per plaintext letter x, 0-based rank).** State s, deck order B (array slot -> card), previous
glyph g. (1) List: B with g deleted, closing the gap ("lin"), or the 82 cards of B read cyclically starting just
after g's slot ("cyc"). The list is restored every event; the deck never moves. (2) u = 16807 s mod p;
d = R(82) computed from u ("R") or u mod 82 ("mod"). (3) Emit L[(x + d) mod 82] (sign +) or L[(x - d) mod 82]
(sign -). Decoding: x = (index - sign*d) mod 82, unique for every glyph other than g. (4) z = x+1 ("zx",
plaintext feedback) or emitted glyph + 1 ("zc", ciphertext feedback). (5) Next state (u+z), (u+16807z) or (u*z)
mod p; a zero state is a fault (rejected setting). Frames: c1 (g = c0, the dealt card) or c3 (c1, c2 copied verbatim
as metadata, g = c2). Every panel starts from the same s0 and B (W679: one common body state, dealt card outside it).
s0 = B's own stop state (H for D, 1465118639 for D9) or S ("stream alone reset to S").
Menu: 2 decks x 2 starts x 2 lists x 2 d x 2 signs x 2 z x 3 feedbacks x 2 frames = **384 settings**, 3,456 panel
decodes. Each decode is deterministic (no branching, no caps).

**Part A — literal decryption, the queue's test.** For every setting: decode all nine panels; report distinct x per
panel and per packet (support) from the frame start and from c16, compare with 37; a setting is legal for EN27 / FI30
if every processed x is < 27 / < 30, then render with A–Z (+ÅÄÖ) with space first and with space last and read it.
Render CANON82 (`scripts/tier1_game_seeded_keyword_autokey.py`, sorted 82-character inventory, x -> CANON82[x]) for
the queue's subset cyc / R / sign + / zx / own stop (2 decks x 3 feedbacks x 2 frames = 12 settings, 108 panels) and
read all 108. Every one of the 3,456 outputs is also rendered in CANON82 to a file and screened mechanically: a panel
is flagged for reading if it has at most 37 distinct x or index of coincidence >= 0.045 (text 0.06–0.075, uniform
over 82 about 0.012); I read every flagged panel. W679 opening check: in a setting that respects the common start, the
decoded x must be identical across messages over their shared ciphertext prefixes (24 / 20 / 9 / 5 / 2 symbols); report
pass/fail (cyc at c1 makes the first index depend on c0 and is expected to fail; it is still decoded and read).
Success (SIGNAL) = sustained English or Finnish in at least one panel under one fixed setting that passes the opening
check, exact re-encryption of all nine messages including framing, and an independent replay. Otherwise NOTHING for
this menu.

**Independent replay.** A second implementation re-derives every eye transition by trying all 82 ranks with
Schrage arithmetic for 16807 s and u*z, a different list formula (slot arithmetic instead of list building), and must
find exactly one rank per glyph, the same rank and the same next state as the decoder. Then a from-scratch forward
re-encryption of the decoded ranks must reproduce all nine messages exactly, c0 and copied header included.

**Controls, all before the eye run (any failure stops the eye run).** (a) Bilingual plants: Kalevala English (EN27,
space last) and Finnish (FI30, space last) excerpts at the nine body lengths, encrypted and decoded under all 384
settings with both frames' framing, recovered exactly; plus random ranks 0..81 under all settings. (b) Modular wrap:
states where u+z, u+16807z wrap past p; indices x±d wrapping past 82; cyclic lists wrapping past slot 82 — direct
versus Schrage results agree. (c) Zero-state fault: a constructed state with u = p - z (add) and u = p - 16807z mod p
(addG) must raise the fault in both implementations; mul cannot reach zero (p prime, 1 <= u, z < p). (d) Changed letter
followed by a common suffix: two plaintexts equal except one letter must give identical ciphertext before the change
and diverge after it (counted, see Part B). (e) No-feedback control: the same machine with next state = u must
reproduce the ranks of W672 E's `suppress.py` (`invert`, rules skip = lin and ahead = cyc, chart P, b = 82, round/mod,
both signs, stops 9 and 82) on every eye transition.

**Part B — re-synchronisation certificate for the whole feedback family (fixed now, before the eye run).** In this
family two messages that start from one common state and first differ in ciphertext at position k have different
states from k+1 on (the state absorbs a different z), and the PM draws from different states are effectively
independent, so at later aligned positions their glyphs agree only at about 1/82 per position, whatever the
plaintexts — even when the plaintexts share their whole suffix. Statistic: over all 36 message pairs, T = number of
aligned positions after the first split (j > k, j < shorter length) where the two messages carry the same glyph, and
Lmax = the longest run of such agreements. Matched null: for each of the 384 settings, 10 plant replicates (Kalevala
English and Finnish alternating); for each of the 36 pairs plant two plaintexts sharing an excerpt up to the eye pair's
split point k, then one changed letter, then an IDENTICAL continuation to the eye pair's lengths (the most favourable
case for re-agreement); encrypt from the common start and compute the same T and Lmax (3,840 null packets).
Rule: if the eyes' T and Lmax both exceed the maximum over all 3,840 null packets and the binomial upper tail
P(X >= T | n, 1/82) is below 1e-6, the feedback family started from a common state is excluded for the eyes (except an
author deliberately choosing plaintexts to recreate earlier ciphertext); otherwise UNCLEAR for Part B. Aligned positions
only; shifted re-agreements are reported descriptively, not scored.

## What was run
Python 3.12, standard library only, scripts in `scripts/work/W699/` (run from the repository root; locally they ran from
`C:\Users\Vycto\eyeopus\W699\src` on exact copies of the input files). Order: `controls.py` (65 s), `eyerun.py`
(34 s), `resync.py` (30 s), then, added after seeing Part B, `merge_check.py`, `coinc_null.py` and `deckfree_zc.py`
(under 40 s each). The whole pipeline was run twice with identical numbers.

- `w699lib.py`: primary encoder/decoder (lists built per previous glyph, direct `16807*s % p`).
- `replay2.py`: independent implementation (Schrage arithmetic for 16807 s and u*z, slot arithmetic for the lists,
  tries all 82 ranks per event, its own deck builder). It shares no code with `w699lib.py`.
- `controls.py`: deck and state checks (D, D9, H, 1465118639, W671's `deck.json`), controls (a)–(e).
- `eyerun.py`: Part A on all 384 settings with per-panel independent replay and full re-encryption.
- `resync.py`: Part B as fixed (eyes' post-split agreement vs 3,840 planted packets), plus a labelled post-hoc split.
- `merge_check.py`, `coinc_null.py`, `deckfree_zc.py`: post hoc, see Results.

## Results
**Key material.** D ends at 278659395, D9 at 1465118639; both hold 50 80 36 76 63 34 27 77 33 in slots 74..82; D
equals W671's `deck.json` and the independent builder. Card 66 sits at slot 54 of D and 66 of D9 (before the dealt
slots), so deleting the dealt card at c1 never moves it.

**Controls (all passed before the eye run).**
| Control | Result |
|---|---|
| Bilingual plants, 384 settings x 2 languages x 9 body lengths, both implementations | 6,912 / 6,912 exact |
| Random ranks 0..81, every setting | 384 / 384 exact |
| Modular wraps (direct vs Schrage) | 5,048 add and 15,002 addG states wrapping past p, 3,321 index wraps, 6,806 cyclic-list wraps: all agree |
| Zero-state fault (constructed states) | 4 / 4 caught by both implementations (add, addG x zx, zc); mul cannot reach 0 |
| Changed letter, then common suffix (55 settings) | identical before the change, different at it; later positions agree 61 / 4,895 (1.2%, about 1/82) |
| No-feedback machine vs W672 E `suppress.py` (`invert`, skip/ahead, chart P, b=82, round/mod, both signs, stops 9/82, c1/c3) | 32,576 / 32,576 eye transitions give the same rank |

**Part A (as fixed).** 384 settings, 3,456 panels, no zero-state fault. Every glyph had exactly one rank in the
independent replay, with the same rank and next state; all 3,456 panels re-encrypt to the exact messages including
c0 and the copied header.
| Measure | Value |
|---|---|
| W679 opening check | 288 pass; 96 fail, exactly the cyclic-list settings at c1 (the dealt card moves the first index) |
| Distinct ranks per panel (frame start) | 49–74 (a text alphabet needs at most 37) |
| Distinct ranks per panel from c16 | at least 45 |
| Distinct ranks per packet | 81–82 |
| Highest index of coincidence of any panel | 0.0179 (text 0.06–0.075; uniform over 82 about 0.012) |
| Panels with at most 37 ranks / legal EN27 / legal FI30 / flagged | 0 / 0 / 0 / 0 |

All 108 CANON82 panels of the queue's subset (cyclic, R, sign +, letter feedback, own stop; D and D9; add, addG,
mul; c1, c3) were read in full (`results/work/W699/canon82_queue_subset.txt`). All are uniform gibberish, e.g. D/add/c3
E1 `x07v:0IoYh9zM!XGJLE4Y5hOMlZNkbNlf2...`, D9/mul/c1 E1 `F!ömJNztROtM/2G8)'W:?dbgi14 SfIÄUmh...`. No word-like run
in either language. With at least 49 forced ranks per panel, no renaming of the ranks with at most 37 symbols can make
any panel text, for any of the 384 settings.

**Part B (as fixed): rule not met, UNCLEAR.** Eyes: over the 36 message pairs, 3,575 aligned positions after each
pair's first split, 98 carry the same glyph (2.7%, against 43.6 expected at 1/82; binomial upper tail 6.7e-13); longest
run 13 (E1/W1, c37–c49). Descriptive only: over shifts -3..3, the only runs of 3 or more are E1/W1's 13 and E4/E5's 3,
both unshifted. Planted null (384 settings x 10,
identical suffix after one changed letter): T up to 158 (mean 47.8), longest run up to 113. The eyes exceed neither
maximum, so the fixed exclusion rule fails.

**Post hoc (after seeing Part B; no verdict change).** Three causes of the null's extremes, found by listing the
settings:
1. In plants at c1 with deleted-glyph lists and letter feedback, the dealt card can split the ciphertext at c1 while the
   states stay equal, so the shared prefix was counted as "after the split" (runs of 4, 8, 19, 23 = shared prefix
   lengths minus 1). This is a flaw in my null, not re-synchronisation.
2. Multiplicative feedback makes the state 16807^t · s0 · Π(z+1) mod p, which does not depend on the order of the
   letters (or glyphs). States re-merge exactly when two differing blocks have equal products (anagram blocks for letter
   feedback); 3 glyph-feedback packets re-merged and ran 98–113 symbols.
3. Additive feedback leaves a state difference δ·16807^t, so the draw just after a change agrees about 95% of the time
   and agrees again wherever 16807^t is close to 0 mod p; with identical suffixes this about doubles the agreement count
   (lin/R/add settings reach 106).

The question that matters for the eyes is whether the decoder's states re-merge where the eyes re-agree. They never do:
under all 384 settings, 0 of the aligned post-split positions have equal states, so all 98 agreements, including the
13-symbol E1/W1 run, are agreements of different draws (`merge_check.json`). The same count on the plants, keeping only
positions with different states: mean 47.1, maximum 106 (the eyes' 98 exceeds all ten plants in 380 of 384 settings),
and the longest different-state run in 3,840 packets is 3 (2,163 x 1, 1,662 x 2, 15 x 3) against the eyes' 13
(`coinc_null.json`). Deck-free: with glyph feedback the state path depends only on s0 and the glyphs, and the merge
condition (difference for add/addG, ratio for mul) does not depend on s0; checked from the ciphertext alone, no pair's
states ever re-merge after its split (10,725 positions for each of add, addG, mul at c1 and c3; `deckfree_zc.json`).
So for any deck, list rule or draw rule, glyph feedback by these three formulas would need the E1/W1 13-run to arise
from 13 chance alignments. This is post hoc and not part of the fixed rule.

## Limits
- One menu: the queue's 384 settings with D/D9 and the seed's own stream. Other feedback formulas (xor, hashing, word or
  line resets, feedback only on some letters), other decks, homophones and position emission are untested.
- The statement that different states give effectively independent draws is checked only on plants under these
  settings (different-state runs at most 3 in 3,840 packets), not proved; additive feedback shows it fails briefly
  right after a change.
- Part B's fixed rule used the maximum over all 3,840 packets and my null had the c1 flaw; the post-hoc diagnosis and the
  merge checks were designed after seeing the result and earn no verdict.
- I read the 108 queue-named CANON82 panels in full; the other 3,348 renderings (hash in `manifest.json`) were screened
  mechanically (none has at most 37 ranks or an index of coincidence of 0.045 or more) and not read line by line.
- All nine texts were already exposed; no holdout. Usage stayed at 7% of the weekly allowance throughout.

## Next
1. Word-reset feedback (about 60 min): the same machines, but the state (and previous glyph) return to the body start
   state after the rank chosen as space; space rank in 0..81 is a finite menu. It is the simplest feedback rule that can
   fall back into step after a differing word, as the eyes do. Read and replay as here.
2. Merge screen for every deterministic decoder already run (about 30 min): replay W672–W699's complete decoders on the
   eyes and check whether their states re-merge at E1/W1 c37–c49 and E4/E5's re-agreements; any family whose states stay
   apart there needs 13 chance alignments and can be deprioritised before reading.

WORK_SUMMARY id=W699 verdict=NOTHING readable=no gate=none eye_data=yes minutes=27
