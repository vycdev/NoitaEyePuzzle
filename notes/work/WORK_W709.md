# W709 — Use a keyword to turn a homophone alphabet on D (Claude Opus agent, claude-opus-5-5, 09:49–10:13 UTC)

## Result
- Tested the queue's keyword-turned homophone alphabet on the seeded deck: the 82-entry W672 books (each letter owns
  several card slots), rotated at every symbol by a lore keyword plus the previous letter, paired with the deck minus
  the previous glyph, the copy chosen by the generator's next draw (or by the keyword). Eight lore keywords from W023,
  W494 and batch 37, D9 and D (plus D's singleton stop), start at c1 or c3, English and Finnish, three books, two
  feedback rules, two selectors: 960 fixed settings, every panel from one common state (W679).
- **Nothing readable, and no setting works.** No setting decodes even one whole panel; the longest legal run is 8
  symbols, which is what random decks give too (97 of 199 random-head decks reach 8 or more).
- **The letter readings are unreadable for every way of choosing copies.** In this cipher the letter is fixed by the
  card's slot, the keyword and the feedback alone; the copy choice only decides legality. So the 384 slot readings
  are the only possible texts of this menu under any selector at all, drawn or not. I read 288 panel strings of them
  (the 72 the queue names plus all nine panels of the 24 best-scoring readings): all gibberish, scoring like random
  letters.
- Post hoc but exact: with the "book index" feedback, E1 and W1 can never be in the same state during their 13 shared
  symbols (c38..c49), for any keyword and any book, on either deck, so their rejoin would be 12 coincidences.
- Does not show: anything about other books, other keyword sources, fitted keywords, other list rules or feedback.

## Test as fixed before running
Written at about 09:55-09:58 UTC, before any decoder ran on the eye data. Queue spec: `notes/work/IDEA_QUEUE.md`, batch 38,
W709 (and the batch 38 header). Only already published eye facts are used in the design (the deal, the shared header
66, 5, where E1/W1 split and rejoin, no immediate doubles, W679's common start).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions from 0
(c0 = the dealt card, kept outside the cipher), cross-checked value by value against the base-5 digits of
`data/derived/trigrams.csv`. Prose for plants and scoring: `data/reference_texts/kalevala_english_pg5186.txt` and
`kalevala_finnish_pg7000.txt`, uppercased NFC, every run of characters outside the alphabet collapsed to one space.

**Key material (no fitting).** S = 234899046, p = 2^31-1, G = 16807; s <- G s mod p before each draw,
R(n) = floor(((n-1)s + floor(p/2))/p). Shuffle identity(83) swapping i and R(i+1) for i = 82 down to 1.
B = D9 (after the first nine swaps, cursor state 1465118639) or D (after all 82, cursor 278659395); a third cursor
stop for D is the singleton draw state 1914101305. Both decks deal slots 74..82 = c0 of the nine panels; D is checked
against `results/work/W671/deck.json`.

**Books.** The 82-entry `group`, `layers` and `cycle` books built exactly by `allocation(lang, 82, chart)` of
`scripts/work/W672/homophones.py` (Kalevala raw character counts, largest remainder); EN27 = A-Z + space,
FI30 = A-Z ÅÄÖ + space. The 74/83 versions are checked against W672's published books.

**Keywords (fixed list, from the queue, which takes them from W023, W494 and batch 37; none chosen from output).**
NOITA, SAMPO, LUMIKKI, SALAKIELI, KIRJOKANSI, TAIVAANNUPPI, KORTITRIIMUJA, EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE.
k[t] = (NFC uppercase code point of character t mod length) mod 82, cyclic. The two "notebook keys" are
KORTITRIIMUJA and EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE (W494).

**Cipher (one event per payload symbol, payload clock t = 0, 1, ...).**
- shift_t = (k[t] + v) mod 82; v = 0 at t = 0; afterwards v = the preceding decoded letter's zero-based alphabet rank
  (feedback `rank`) or the preceding copy's unshifted book index (feedback `book`).
- Rotated book rb[i] = book[(i + shift_t) mod 82].
- List L_t = B with the previous glyph removed, stable order (82 cards). At the first event: remove B[0] when starting
  at c1 (c0 stays outside), remove 5 (= c2) when starting at c3 (c1, c2 = 66, 5 kept verbatim as framing).
- Pair L_t[i] with rb[i]. The copies of letter x are the indices i with rb[i] = x, in increasing i.
- Selector `draw`: q = R(count) from B's own cursor (one draw per event, even when count = 1); cursor reset per
  panel to B's stop (D9: 1465118639; D: 278659395 or the singleton stop 1914101305). Selector `key`: q = k[t] mod count,
  no draws (B's cursor stop is then irrelevant; D and D-singleton are aliases).
- Emit L_t[copies[q]]. B is restored every event; every panel restarts from this one common state (W679).
- Decrypt: observed glyph c_t -> its index i in L_t -> letter rb[i]; legal only if c_t is in L_t and i is the copy the
  selector picks. First failure is recorded.
- W699: the model's whole state is (t, v, previous glyph, cursor); the cursor moves one draw per event in every panel,
  so two panels that emit the same letters re-merge after one shared glyph. The model therefore admits E1/W1's
  13-symbol rejoin; as a descriptive check I report, per rendering, where the E1 and W1 decoder states merge in c37..c49.

**Menu (deterministic, counted).** B in {D9, D, D-singleton} x start {c1, c3} x language {EN27, FI30} x book
{group, layers, cycle} x 8 keys x feedback {rank, book} x selector {draw, key}: 576 draw settings + 384 key settings
(D9 and D; +192 aliases, D-singleton under `key`, not run) = 960 distinct settings, 8,640 panel decodes.
(Correction made after the planted controls and before any eye decoding: the first draft of this line said
"192 key settings ... 768 distinct", a counting slip; the menu itself is unchanged.)

**Success rule.** SIGNAL only if one setting decodes all nine panels legally (every selector check passes),
the bodies read as sustained English or Finnish, and an independent forward encryption reproduces all nine raw
messages exactly including framing. A partial legal prefix gets no credit. Otherwise NOTHING for this menu.

**Renderings (diagnostic, no deterministic credit).** The letters decoded by slot alone, ignoring the selector,
retaining copy ordinals so they can be replayed. Read all of: D, c1, layers book, the two notebook keys, both
feedbacks, both languages (8 renderings x 9 panels = 72 panel strings). All 384 distinct renderings of the menu
(D9/D x c1/c3 x 2 languages x 3 books x 8 keys x 2 feedbacks) are also scored by a Kalevala letter-trigram model and
the top-scoring panels read. A rendering counts as readable only if it shows sustained words in one language; the
frequency-weighted books produce natural letter frequencies by construction, so isolated words do not count.

**Controls before the eye data.** For every setting: English and Finnish plants encoded forward and decoded back
(exact round trip, all selector checks pass); circular wrap of the rotation (shift + index crossing 82); a singleton
letter (one copy, one draw still consumed); a wrong-copy fault (replace a glyph by another copy of the same letter:
the selector check must fail there); and an independent forward replay that enumerates every letter's emitted card at
each event and checks that the observed glyph belongs to exactly one letter and is its selected copy.

**Null (descriptive only, no p-value claim).** 199 random head permutations of B (Python Random seeded 709): permute
the cards in slots 0..73 except the slots holding 66 and 5, keep slots 74..82. For each, rerun the whole deterministic
menu and record the longest legal prefix over settings and panels; compare with the eyes. Same for the best rendering
trigram score.

## What was run
Python 3.12 (standard library only) on Windows, in `C:\Users\Vycto\eyeopus\W709`; scripts now in
`scripts/work/W709/` (`w709lib.py` list-based decoder/encoder, books, keys; `indep.py` independent replay with
Schrage arithmetic, positional list indexing and per-event enumeration of every letter's emitted card; `fastdec.py`
table-driven decoder and trigram scorer; `controls.py`; `eyerun.py`; `null.py`; `recheck.py`). Inputs are read from
`W709_WORK/data` copies if present, else from the repository paths. Order: controls (214 s), eye menu and renderings
(40 s), null in two processes (about 30 s each), re-encryption and invariant checks (38 s).
Bulk renderings (384 x 9 panel strings) stay out of Git: `generated/renderings_all.txt`, 444,909 bytes with LF line
endings, SHA-256 65b1975c5bfdf1208bc1a2e1e729f3091cd5e785f9fd271897b09b7033839d35 (manifest hashes are over LF bytes), regenerated by
`W709_WORK=<out> python -I scripts/work/W709/eyerun.py`.

**Controls (all passed, before the eye data).** The 12 published W672 books (74/83 entries) are reproduced exactly by
the copied allocation; D, D9 and the three cursor stops match `results/work/W671/deck.json`. For all 960 settings,
nine planted panels each (English settings: English Kalevala excerpts; Finnish settings: Finnish and English, 12,960
panels, 2,021,760 events, each excerpt with rare letters appended) round-trip exactly in both the list decoder and the
independent replay; 865,922 events wrap the rotation past slot 81 and 119,040 use a one-copy letter; 12,778 of 12,778
wrong-copy faults (another copy of the same letter) are caught exactly at the fault by both implementations; in all
384 drawn group/layers settings, skipping the draw for one-copy letters changes the encryption (so the one-draw rule
is really exercised).

## Results
**Deterministic menu (960 settings, 8,640 panel decodes; list decoder, table decoder and independent replay agree on
every letter and every first failure).**

| | value |
|---|---|
| settings decoding all nine panels | 0 (no setting decodes even one panel) |
| longest legal run, any panel (symbols) | 8: D9, cursor 1465118639, c3, FI30, cycle book, SAMPO, rank feedback, drawn copy (W3) |
| longest under the keyword selector | 6: D9, c3, EN27, layers, SAMPO, book feedback |
| settings by longest run 0/1/2/3/4/5/6/7/8 | 536/240/99/34/31/5/13/1/1 |
| c1 settings passing the 66 event / 66 and 5 | 144 / 63 of 480 |
| random head decks (199) reaching >= 8 | 97 (null runs 5-12, median 8) |

Exact re-encryption: for all 8,640 panel decodes the forward encoder reproduces the eye glyphs exactly up to the first
failure and differs exactly there; using the observed copy numbers instead of the selector, all nine raw messages
including c0 and the 66, 5 framing re-encrypt exactly (a reversibility witness only, no credit).

**Readings (selector-free).** 384 distinct readings x 9 panels. Kalevala letter-trigram score, mean log2 per letter
from c16 on: real Kalevala text -2.59 (English) / -2.89 (Finnish); random letters drawn from the books -6.20 to -6.77;
eyes' best reading -6.01 (nine-panel mean) and -5.49 (best single panel), D9/c1/FI30/cycle/SALAKIELI/book and
D/c3/FI30/layers/KORTITRIIMUJA/book. Random head decks give maxima -6.02 and -5.50 (medians); 69 and 91 of 199 reach
the eyes' values. Read in full: all 72 queue-named strings (`required72.txt`, D, c1, layers, both notebook keys, both
feedbacks, both languages) and all panels of the 12 best readings by mean and 12 by best panel (`top_renderings.txt`,
216 strings). No sustained
English or Finnish anywhere; only isolated word-like fragments inside random letters (the longest I noticed are
`KIROTTAA` in E5 under D9/c3/FI30/group/NOITA/book and `MÄTÄNEÄ` in E4 under
D/c1/FI30/layers/EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE/rank; frequency-weighted Finnish books make such pieces common by
chance). Example, E1 under
D/c1/EN27/layers/KORTITRIIMUJA/rank: `PEONRONKR TTCBX|EEJPESUBLEMJEYEQBYNJSKDHBBV BEREXXCOTS EHDNP ZHUGHDIN BM BK`.

**E1/W1 rejoin (W699), descriptive as fixed; one exact post-hoc finding.** With the book-index feedback,
v(t+1) = i(t) + k(t) + v(t) mod 82, so two panels' v differ by a constant wherever they read the same glyph after the
same previous glyph. E1 and W1 split at c25 and share c37..c49 (and c29..c32); their decoders share a state in
c38..c49 only if the sum of i_E - i_W over c25..c37 is 0 mod 82. That sum is 79 on D9 and 62 on D, whatever the
keyword (indeed any shift that depends only on the clock), the book or the selector (confirmed on 200 random
keywords and books per deck). Under that feedback the 12 shared glyphs c38..c49 would come from different states, i.e.
12 coincidences. With the rank feedback the decoders merge inside the run in 66 of 192 readings (key-dependent; no
inference). This was not a pre-set decision rule.

## Limits
- A literal, finite menu on previously exposed input: 8 keywords, 3 W672 books, the list rule "deck minus previous
  glyph", two feedback rules, two selectors. The selector-free point closes every copy-selection rule only for these
  keyword/book/feedback/deck/start combinations.
- Books other than W672's frequency or cycle books, a different pairing of book and list, feedback by other
  quantities, or a keyword fitted to the eyes are untested. No fitted recovery, no gate claim.
- The trigram scores and the random-deck comparison are descriptive; the menu has many aliases (no independent
  chances). The rejoin argument is post hoc and assumes this cipher's state.
- Not stopped at the usage cap (10% at the last check).

## Next
1. Turn the rejoin invariant into a family test: for any homophone or deck cipher whose shift is updated additively
   by the read slot, the E1/W1 (and E4/W4/E5) rejoins require a zero slot-difference sum after each split. Compute
   that sum for D, D9, P and the other candidate lists and read rules in one pass (about 20 minutes).
2. For rank-type feedback the rejoin instead forces equal letters at fixed positions of an unknown book; count the
   82-entry books (any letter counts) that satisfy all split/rejoin constraints in the shared openings without any
   language guess (about 60 minutes).

WORK_SUMMARY id=W709 verdict=NOTHING readable=no gate=none eye_data=yes minutes=24
