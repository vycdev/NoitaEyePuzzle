# W715 — Restart a keyed feedback stream at each space (Claude Opus agent, claude-opus-5-5, 10:53–11:16 UTC)

## Result
- Tested the queue's word-restart cipher: Park–Miller feedback from the emitted glyph, the previous glyph deleted
  from the dealt deck, and at every space the state and a word-position key k[j] restart, so two messages that differ
  in one word can fall back into step after the next shared space. 16 machine cells (D or D9, frame c1 or c3, add or
  multiply update, glyph or slot feedback), every panel from W679's one common start.
- **Nothing readable, and the family is excluded for these 16 cells.** The five literal keys (160 settings) give no
  complete panel (best 54% legal symbols, longest legal run 10); all 1,440 outputs re-encrypt exactly and read as
  scattered letters. With *any* key k[0..32] (non-periodic, words up to 32 letters) no cell admits a single solution
  for the nine panels in EN27, FI30 or a looser 37-symbol alphabet; two independent searches agree, no caps.
- The restart does make streams fall back into step: on planted pairs with one same-length word swapped, the glyphs
  re-agree from the first shared space in 1,084 of 1,600 pairs (otherwise from a later shared space), and E1/W1's
  c37 and c29 meet the key-free list condition in all 16 cells. But no key decodes even E1 + W1 through c50, so the
  eyes never reach the rejoin: with D the openings fail at the 48/49 split (their list indices are 39 apart; one key
  digit cannot make both letters), and every single panel fails after 33–80 symbols, like head-permuted decks.
- Does not show: anything about other decks, other deletion or reset rules, keys longer than 33 digits per word,
  homophones, or word restarts in other cipher families (W708 tested card moves at spaces separately).

## Test as fixed before running
Written about 10:58–11:02 UTC, before any decoder touched the eye bodies (the first eye decode ran at 11:04). Eye facts used in the design are already
published (deal, shared openings and split points, body lengths, the E1/W1 c29..32 and c37..49 re-agreements, W679's
common start). Queue spec: `notes/work/IDEA_QUEUE.md`, batch 39, W715; builds on W699 (uninterrupted feedback) and
W707 (no uninterrupted Park–Miller feedback law lets E1/W1 carry identical text at c37..49).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions from 0
(c0 = dealt card, kept outside the state), checked value by value against the base-5 digits of
`data/derived/trigrams.csv`. Plants: `data/reference_texts/kalevala_english_pg5186.txt` /
`kalevala_finnish_pg7000.txt`, NFC uppercase, every run outside the alphabet's letters collapsed to one space.
Controls use `random.Random(715)`.

**Known key material.** p = 2^31-1, S = 234899046, each draw first sets s = 16807 s mod p,
R(n) = floor(((n-1)s + floor(p/2))/p). D = identity with i swapped with R(i+1) for i = 82..1 (stop 278659395);
D9 = the same loop after nine swaps (stop 1465118639); slots 74..82 must hold 50 80 36 76 63 34 27 77 33 and D must
equal `results/work/W671/deck.json`.

**Machine (queue text, one event per plaintext symbol).** State s, word clock j, previous wire glyph g. The list L is
B with g deleted in stable order (82 cards). Initially (every panel, W679's single common start) s = B's stop, j = 0,
g = B[0] at frame c1, or c1, c2 copied verbatim and g = 5 at frame c3. Event: u = 16807 s mod p, d = R(82) from u,
emit L[(x + k[j] + d) mod 82] for zero-based symbol x. If x is the space: s = B's stop, j = 0 (the space's glyph
becomes g). Otherwise s = (u + z) mod p ("add") or u·z mod p ("mul") with z = 1 + glyph ("gl") or 1 + B⁻¹[glyph]
("sl"), j += 1, and a zero state is a fault. Words are nonempty (no space at j = 0, hence no leading or double
space), at most 32 letters (a space is forced at j = 32 at the latest), a final space or an unterminated final word
are both allowed. Cells: B ∈ {D, D9} × frame ∈ {c1, c3} × update ∈ {add, mul} × z ∈ {gl, sl} = **16 cells**.
Alphabets: EN27 (A–Z = 0..25, space 26), FI30 (A–ZÅÄÖ = 0..28, space 29). Declared extension for the
arbitrary-key part only: A37 (36 letters 0..35, space 36), a looser alphabet; it changes no verdict on EN27/FI30.
Key fact used by both searches: the state path depends only on the wire glyphs and the word boundaries, so from any
possible word start q the value a_q(j) = (index of c_{q+j} in L(c_{q+j-1}) − d_j) mod 82 is key-free; the symbol is
x = a_q(j) − k[j].

**Part A — literal keys (decryption trial).** k[j] = (NFC uppercase code point of WORD[j mod len]) mod 82 for NOITA,
SAMPO, KIRJOKANSI, KORTITRIIMUJA, EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE; the key restarts at every word because j does.
5 keys × 2 alphabets × 16 cells = **160 settings, 1,440 panel decodes**, each deterministic. A symbol x outside the
alphabet is illegal (rendered '#', decoding continues as a non-space letter); a space at j = 0 is illegal (rendered
'_'). Every panel is rendered and I read all 1,440 renderings (skim of every line for word-like runs; full reading
of any panel that is legal or at least 60% legal, and of every panel with a legal run of 12 or more). Success
(SIGNAL) = sustained English or Finnish in a panel under one fixed setting, all nine panels re-encrypting exactly
including c0 and the copied header, and an independent replay. Otherwise NOTHING for Part A.

**Part B — arbitrary word key (family test).** Any k[0..32] ∈ Z82, independent per clock (not periodic), shared by
every word of every panel, under the word cap 32. Two implementations must agree:
- I1 (queue's segment join): precompute a_q(0..32) for every possible word start q of every panel (key-free); a word
  of m letters from q intersects 82-bit domains: k[j] ∈ a_q(j) − letters for j < m, k[m] = a_q(m) − space (an
  unterminated final word has no separator). DFS over the nine panels' segmentations sharing the 33 domains, with
  per-panel reachability pruning under the current domains and failure memo; cap 2,000,000 segment branches per cell.
- I2 (separate eventwise traversal, own code: Schrage arithmetic, slot arithmetic for the lists): DFS over
  k[0], k[1], … ; with k[0..J−1] fixed every panel decodes event by event until it ends or needs k[J]; each of the
  82 values of k[J] is tried against every pending event. Leaves are key prefixes under which all nine panels decode
  legally to their ends (later digits free).
A cell's count is the number of distinct (segmentation of all nine panels) solutions; I1 and I2 must give the same
set. Zero in a cell, with no cap and agreement, excludes every word key k[0..32] (periodic or not) for that cell and
alphabet. Nonzero is compatibility with a necessary condition only: counts are reported, unknown-key paths are never
rendered, and a lead would additionally need the counts to exceed those of 20 head-permuted decks (slots 0..73
shuffled with Random(715), deal and stop states kept) under the same menu.

**Part C — the E1/W1 rejoin, tested directly.** Under this machine two messages that split can fall back into step
only by both being reset (a space) at the same aligned point: equal (s, j, g) after that point gives equal glyphs for
equal letters. For E1/W1 (c37..c49 equal, c36 and c50 different, c29..32 equal inside the fork) equal states at c38
require both panels to read a space at c37, or both at c36 with equal list index of c37 in L(c36_E1) and L(c36_W1)
(otherwise the 12 agreements c38..49 are chance coincidences of different states, about 82^-12). Fixed tests:
- C1 (key-free): for every cell, whether c37 has the same list index after the two different c36 (the q = 36 route),
  and the same for c29 after c28 (the c29..32 run).
- C2: E1 + W1 alone, arbitrary key, whole panels: number of solutions, and the number in which the two panels have
  equal (s, j) at c38 (merged) — and at c29 for the short run.
- C2' (local): the same with both panels cut after c50 (unterminated final words allowed), to show whether a common
  reset is possible at all locally.
- C3: the same merge count inside every nine-panel solution of Part B.
Rule: a cell explains the 13-symbol rejoin as identical text only if it has a merged solution; solutions without a
merge need 12 chance agreements and do not explain it; no solution at all excludes the cell (for that panel set).
Plants must show the mechanism: a planted pair with a same-length word swapped and a common suffix after the space
must re-agree from the glyph after the common space (except when the deleted-card slots straddle it) and be found
merged by C2.

**Controls (all before the eye run; any failure stops the eye run).**
(a) D, D9, stops and deal as above; D equals W671's deck.json.
(b) Tiny whole-key enumeration: deck of 9 cards (lists of 8, indices mod 8), 3-symbol alphabet (2 letters + space),
word cap 3, all 8^4 keys enumerated by brute decoding; brute set = I1 set = I2 set on planted and random wires.
(c) Bilingual plants: for every cell, EN27 and FI30 Kalevala excerpts at the nine eye body lengths, framed like the
eyes (c0 = deal, frame c3 copies 66, 5), random non-periodic key k[0..32]; E1/W1-like pair (shared opening, one
same-length word swapped, common suffix). Both implementations must find the planted key (on the clocks used) and the
planted segmentation, with identical solution sets and no cap; C2 must report the planted pair merged.
(d) Contradictory forced space: one planted word's terminal space encrypted with a different k[m]: the planted key
must be rejected by both implementations.
(e) Literal-key round trips on plants for all 160 settings, and an independent forward replay (Schrage, slot
arithmetic).
(f) add-update wrap past p and a constructed zero state u = p − z must be handled identically by both.

Deviation from the text above, fixed before the eye run: I2 does not branch on the 82 key values one by one (that
re-explores identical subtrees for every value inside a letter interval); it branches event by event on "space here"
versus "letter here", carrying per-clock sets of allowed key values, which yields the same exact solution sets. It is
still separate code (Schrage arithmetic, slot arithmetic, Python sets instead of bitmasks, a different panel order).
The tiny whole-key enumeration checks both against explicit keys. I1 uses the failure memo but no reachability
pruning (not needed at these sizes).

## What was run
Python 3.12, standard library only; scripts in `scripts/work/W715/` (ran locally from `C:\Users\Vycto\eyeopus\W715\src`
on exact copies of the input files): `w715lib.py` (machine, literal decoder, traces, I1), `replay715.py` (independent
forward encoder, brute decoder, I2), `controls.py` (controls a–f, 22 s), `eyerun.py` (Parts A, B, C; under 2 s each),
then two post-hoc scripts written after seeing Part B: `rejoin_plants.py` (how planted pairs fall back into step,
1,600 pairs) and `prefix.py` (longest decodable prefix, eyes against 20 head-permuted decks per deck, 4.5 min). `probe.py` is a
short diagnostic (single panels and 30 random no-double wires at lengths 10/20/40; printed output only).

## Results
**Key material.** D ends at 278659395, D9 at 1465118639, both hold the nine dealt cards in slots 74..82, D equals
W671's deck. D[0] = 70, D9[0] = 0 (the deleted card at frame c1).

**Controls (all passed before the eye run).**
| Control | Result |
|---|---|
| Tiny whole-key enumeration (9 cards, 3 symbols, cap 3, all 4,096 keys), 240 cases | brute = I1 = I2 in 240/240; planted key found 120/120 |
| Bilingual plants, 16 cells × EN27/FI30 × 2, eye lengths and sharing, random 33-digit keys | 64/64: planted key and segmentation found, I1 = I2, no cap; 1–11 solutions (median 3) |
| Planted E1/W1-like pair (same-length word swap) | 64/64 equal states right after the shared space |
| Contradictory forced space | 64/64 planted key rejected by both |
| Literal keys on plants, both implementations | 1,440/1,440 exact round trips |
| add wrap past p / constructed zero state | 8,000/8,000 agree (1,017 wraps); 8/8 zero faults caught |

**Part A (as fixed): NOTHING.** 160 settings, 1,440 panels, all re-encrypt exactly to the messages including c0 and
the copied header (independent forward replay). No panel is complete; the most legal panel has 53.9% legal symbols
(a wrong key gives 33–37% on average), the longest legal run is 10, no panel reaches 60% legal
or a run of 12. I read renderings 1–218 line by line and, for the other 1,222, every run of three or more legal
symbols (readable text can only sit in such runs): all are letter clumps such as `XRDA`, `HYASN`, `LCOQUUS`; no
English or Finnish word sequence anywhere. Renderings: `results/work/W715/partA_literal_renderings.txt`.

**Part B (as fixed): zero in every cell.** 16 cells × {EN27, FI30, A37} = 48 searches of all nine panels with any key
k[0..32]: 0 solutions in all 48, I1 and I2 agree, no caps (at most 1,253 segment branches and 138 events). So no
word-position key of any kind, periodic or not, decodes the nine messages under these cells, even with 36 letters.

**Part C.** C1 (key-free): in all 16 cells c37 has the same list index after E1's and W1's different c36 (D: 27/27,
D9: 14/14) and c29 the same after the different c28 (41/41, 36/36), so a shared space at c36 and c28 *could* produce
both re-agreements. C2 (E1 + W1 whole), C2' (both cut after c50) and C3: 0 solutions in all 48 cell-alphabet
combinations (I1 = I2, no caps), so 0 merged solutions; under this machine the eyes fail before the rejoin region.

**Post hoc (written after seeing Part B; no verdict change).**
1. *Where the joint search fails.* With D, card 48 (E1, W1, E2) and card 49 (the other six) sit 39 places apart in
   the list after card 5, more than the 36-symbol width of even the A37 letter range, so one key digit cannot make
   both letters at the same state and clock (and a space at one makes the other land outside the range): every D cell
   fails at the first body split (c3). With D9 the two cards are adjacent and the joint failure comes later
   (after 1–5 body symbols). Head-permuted decks fail jointly after 0–16 body symbols, so this early failure is not unusual.
2. *Single panels look like unrelated ciphertext.* Each eye panel alone admits keys for its first 33–76 symbols
   (33–48 symbols in EN27/FI30, up to 80 in A37), then fails; the 20 head-permuted decks give the same lengths (per-cell upper tails 0.05–1.0 for the mean panel prefix and 0.33–1.0 for the joint prefix; one of 48 below 0.1, as expected by chance).
   Random no-double wires behave the same (`probe.py`: 11 of 30 length-40 random wires still decode under
   D/c1/add/gl EN27). As an independent check, one solution at each E1 longest prefix (48 of 48) was re-decoded by
   `replay715.py`'s brute decoder with explicit key values from its domains and gave the same word boundaries (no
   text rendered). Planted texts decode to
   the end (by construction). So the eyes behave as ciphertext unrelated to this machine.
3. *How restart re-merges streams (plants, `rejoin_plants.json`).* Encrypting 1,600 plant pairs (50 per cell and
   language) that differ only by a same-length word swap: the first letter after the shared space emits the same
   glyph in 1,084 pairs (68%), and then the glyphs agree to the end of the shared text; in the rest the first letter
   lands between the two deleted cards, the glyph differs, the feedback re-splits the streams, and they fall back
   into step at a later shared space (longest runs 44–54). So unlike uninterrupted feedback (W699: plants never
   exceeded 3 agreeing glyphs), a word restart produces E1/W1-like re-agreements naturally; it is the decoding of
   the eye openings, not the rejoin, that rules these cells out.

## Limits
- One machine family as the queue specified it: the dealt deck D or D9 with the previous glyph deleted, R(82)
  offsets, two updates and two feedback codes, reset to B's stop. Other reset states (S, a per-word draw), other
  deletion rules (cyclic lists, no deletion), offsets read with u mod 82, subtraction instead of addition, keys
  depending on more than the word position, longer words, homophones and plaintext-letter feedback are untested.
- Zero here needs both the reset and the deck; a word-restart cipher on a different table is not covered.
- Part A's reading: 218 renderings read in full, the other 1,222 read as their legal runs of three or more symbols.
- The post-hoc analyses (where the search fails, prefix lengths against head-permuted decks, plant rejoin rates)
  were designed after seeing Part B and earn no verdict. All nine texts were already exposed; no holdout.
- Usage stayed at 11% of the weekly allowance throughout.

## Next
1. Same two searches with the other natural reset and list choices (reset to S or to a fresh draw, cyclic list,
   u mod 82, both signs; about 30 min): the machine is strongly identifiable (plants give 1–11 key sets, random wires
   die by 40–60 symbols), so a cheap exact sweep can close the word-restart family much more widely.
2. A deck-free version of the rejoin argument (about 45 min): any cipher whose state returns to a fixed value at
   spaces predicts that re-agreements begin only at word boundaries; count, over all 36 message pairs, whether the
   eyes' re-agreement starts and lengths fit a word-length distribution better than chance alignments.

WORK_SUMMARY id=W715 verdict=NOTHING readable=no gate=none eye_data=yes minutes=23
