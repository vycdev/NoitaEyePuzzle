# W684 — Turn the seeded deck and a second shuffle as Chaocipher disks (Claude Opus agent, claude-opus-5-5, 07:25–07:49 UTC)

## Result
- **No readable text.** With the seeded deck D (or the nine-swap deck D9) as the 83-card output disk and CANON82, a
  second seeded shuffle of it, or that shuffle's inverse as the 82-character input disk, all 48 settings (432 message
  decodes) are complete and re-encrypt exactly. I read all 432; every one is noise.
- **The result does not depend on the three right disks tried.** Once the output disk is known, the ciphertext alone
  fixes every move of both disks, so it fixes which original right-disk slot each symbol is read from. Every message
  reads 53 to 71 different slots from c3 on (48 or more from c16), and the nine together read all 82. A text in an
  alphabet of 37 or fewer symbols, one slot per symbol, cannot do that. So no right disk works (any of the 82! orders,
  not only the three tried). This holds for all 77 output disks the generator gives (the shuffle stopped after any of
  9..82 swaps, D^-1, the next shuffle and its inverse), both midpoints and three ways of starting. Across those
  4,158 message checks the minimum is 48 slots.
- **Right disks that repeat letters fail too.** One right disk serves all nine messages, so if letters may repeat and
  the first copy is used, the slot conflicts across the nine messages force at least 80 different letters in every case.
- **D is not special here:** random output disks that deal the same nine cards need 48-61 slots, the same range.
- **What it does not show:** other Chaocipher update rules (different extra rotations or moved positions), output
  disks not made by this generator, homophonic disks where the encoder may pick any copy, or other uses of the deck.
  The 2026-10-16 Chaocipher preflight had closed eight lore-word output disks the same way; this adds the generator's decks.

## Test as fixed before running
Written 07:27-07:28 UTC (file time 07:28:00), before any decoder touched the eye data (only messages.json was copied and hashed). Main run 07:30 UTC.

Inputs: `data/derived/messages.json` (origin/main, SHA-256 b91075cf...7a08), cross-checked against
`data/derived/trigrams.csv`; natural order E1 W1 E2 W2 E3 W3 E4 W4 E5; positions from 0, c0 = the dealt card.

Key material, all known, nothing fitted. p = 2^31-1, S = 234899046, advance s <- 16807 s mod p before each draw,
R(n) = floor(((n-1)s + floor(p/2))/p). Left decks (83 cards): D9 = identity after the nine descending swaps
i = 82..74 with j = R(i+1); D = identity after all 82 swaps (state H = 278659395). Controls: D[74:] = 50 80 36 76 63
34 27 77 33 and H, checked by a second implementation (Schrage arithmetic). Right disks (82 characters):
CANON82 = sorted(INVENTORY82) from `scripts/tier1_game_seeded_keyword_autokey.py`; "shuffled" = CANON82 permuted by a
descending Fisher-Yates of 0..81 with the next 81 draws (i = 81..1, j = R(i+1)) continuing from the state where that
left deck stopped (after 9 draws for D9, H for D), right[k] = CANON82[pi[k]]; "inverse" = right[k] = CANON82[pi^-1[k]].

Machine: the exact 83/82 moves of `scripts/tier1_chaocipher_83_82.py`. Plaintext at right index r (0..81) emits left
card j = r+1. Then left: rotate j to slot 0, move index 1 to final index M. Right: rotate left by r+1, move index 2 to
final index M. M = 41 or M = 42, the same on both disks. Decrypt: j = left.index(c); j = 0 (the slot holding the
previous card) is a reserved event: the message is rejected there, no replacement character is inserted. Both disks
reset per message (common reset).

Start modes (per message): A = rotate left so c0 is at slot 0 (pure rotation), right unchanged, decode c1..end;
B = rotate left so 5 is at slot 0, right unchanged, decode c3..end (66, 5 metadata); C = process c0 as the first
ordinary event from the unrotated left, its plaintext unscored, then c1..end; check c0 = D[74 + message index].
Added for W679 (its common-start finding): Z = c0 external, unrotated left and right, decode c1..end.
B and Z give all nine messages one common state; A and C re-key each message by its dealt card, which W679's argument
predicts will break the shared openings. Menu: 2 left x 3 right x 2 midpoints x 4 starts = 48 nine-message settings,
432 panel decodes. No other settings.

Tests and rules:
1. Opening test (W679): within the shared ciphertext runs (24 for E1/W1/E2, 20 for E4/W4/E5, 9, 5, 2 as in W679),
   decoded plaintext must agree between messages; a failing setting is not a natural encoder (reported, still read).
2. Support certificate. With a known left deck the ciphertext alone fixes j at every event and so every left and right
   move; the right-slot tape (which initial right slot is read at each event) does not depend on the right disk's
   contents. Count distinct initial right slots read from c3 onward per message and over all nine (also from c16 as a
   secondary). Support > 37 in a message excludes, for that left deck, midpoint and start mode, EVERY right disk
   (all 82! orders, not only the three named) that holds one plaintext symbol per slot with at most 37 symbols.
   If any message has support <= 37: report it as a lead (not SIGNAL) and render it with fixed English and Finnish
   frequency-rank naming from the repository Kalevala texts (W679 convention), and read it.
3. Null for the support counts: 200 random left decks (Python random, seed 684) that keep the nine dealt cards in slots
   74..82 and shuffle slots 0..73, same midpoints and starts. Plants give the text-side reference.
4. Reading: every complete panel under the three literal right disks is printed in full and read by me. Success =
   sustained English or Finnish in at least one body under one fixed setting, with exact re-encryption and an
   independent replay. Isolated words or fragments do not count.
5. Controls before eye decoding: English and Finnish plants with repeated letters, a plant using all 82 characters,
   for every left/right/midpoint: exact round trip, no adjacent doubles, slot tape maps to the planted characters;
   an illegal double must be rejected as a reserved event; a separate index-only implementation of both moves
   (direct index formulas, no list rotation) must agree at every event; forward replay of every eye decode by both
   implementations must reproduce the ciphertext including c0 handling.
6. Aliases: right disks rename slots (no new support coverage). A and Z reach the same left state after c1 and their
   right states differ by one rotation-plus-move, so for the any-right certificate they are one family up to the
   first token; they are counted separately only as literal readings. Distinct literal packets are deduplicated.
A negative result closes only this menu (two left decks, midpoints 41/42, these starts, one symbol per right slot).

Menu extension fixed at 07:32 UTC, after the main run and reading, before running the extension (same rules):
- X1 (other left decks from the same generator, any right disk): the support certificate (rule 2, unchanged threshold
  37, counted from c3) for left decks D_n = identity after the first n descending swaps for every stop n = 9..82
  (D_9 = D9, D_82 = D), P = D^-1, N = the next full 83-card shuffle continuing from H, and N^-1; M = 41/42; start
  families Z (A is Z with a per-message right rotation, so it is not repeated), B and C. No literal readings (the
  certificate covers every right disk); any message with support <= 37 is reported as a lead.
- X2 (homophonic right disk, first match): a letter may sit on several right slots; encryption uses its first
  occurrence from index 0; slots never read may hold dummies. With the tape known, the slot read at event t must
  carry a letter different from every read slot then ahead of it (positions 0..r_t-1). Conflict graph on read slots;
  a clique of size >= 38 (found greedily, so a certificate) excludes every such disk with <= 37 letters for that
  message. For the 12 main tape families and every X1 family. If no clique of 38 is found, that message stays UNKNOWN.
  (Free choice among copies is not testable from the ciphertext alone and is outside this menu.)

## What was run
Python 3 standard library only, no downloads or installs. Scripts are in `scripts/work/W684/`; run them from a folder
holding `messages.json` and `trigrams.csv` (= `git show origin/main:data/derived/...`) and the two Kalevala texts
from `data/reference_texts/`:

```
python -I w684.py messages.json trigrams.csv kal_en.txt kal_fi.txt out   # controls, 48 settings, readings, null (40 s)
python -I equiv.py                                                       # A versus Z rotation equivalence
python -I x.py messages.json out                                         # X1: 462 families, support certificate
python -I x2u.py messages.json out                                       # X2: homophonic first-match cliques (8 min)
```

Compact results are in `results/work/W684/`: `summary.json` (key material, controls, per-setting opening test and
aliases, support counts, null), `readings.txt` (all 432 literal panels), `extension.json` (X1 support and per-message
cliques) and `extension_x2.json` (X2 per-family and nine-message union cliques with the clique vertices).

Overlap: W672 D used CANON82 as a difference (autokey) alphabet, not as a Chaocipher disk; no earlier item ran the
generator's decks as Chaocipher disks. The 2026-10-16 arbitrary-right preflight
(`notes/ARBITRARY_RIGHT_CHAOCIPHER_PREFLIGHT_20261016.md`) used the same "any right disk" argument for eight lore-word
left books under the reserved-card 83-card variant; its left disks and right-disk rule differ. W679 and W686 were read;
they do not overlap.

## Results

### Key material and controls (all before the eye data were decoded)
- D[74:] = 50 80 36 76 63 34 27 77 33 and state H = 278659395 after 82 draws; D9 has the same tail. A second
  implementation (Schrage arithmetic, rounding by remainder comparison, swaps applied in a separate pass) agrees on D,
  D9, both states and both 82-character right shuffles.
- Plants (English and Finnish sentences with repeated letters, a mixed-case sentence with punctuation, all 82
  characters forwards and backwards, runs of repeats) for every left deck, right disk and midpoint: 60/60 exact round
  trips, 60/60 without adjacent doubles, 5,328/5,328 events where the list implementation and the index-formula
  implementation hold identical disks, 60/60 index-implementation encryptions, and in 60/60 plants the slot tape
  names exactly the planted characters (support = plant alphabet size). An inserted double was rejected as a
  reserved event at the right position in 12/12 cases, in both implementations.
- Framing control (8 planted nine-message packets in the eyes' exact shared-prefix tree, 4 English and 4 Finnish
  Kalevala windows, x both decks x both midpoints): starts B and Z keep 100% of the planted shared cipher cells, A keeps
  0%, C keeps 44-92%. As W679 predicts, only the common-state starts reproduce shared openings.

### The 48 literal settings
- All 432 message decodes are complete: no reserved event anywhere (the eyes have no doubles, so after the first
  event the reserved slot always holds the previous symbol). All 432 re-encrypt exactly with both implementations,
  c0 included for start C, whose dealt value matched D[74 + index] in every message. The 48 nine-message packets are
  pairwise distinct.
- Opening test: B and Z pass by construction (24 settings). A fails at c1 in all 12 (E1/W1). C fails at c8 (D) or c9
  (D9) in all 12, between E3 and E5 or W4. C gets that far because both disks rotate by the same j, so the dealt card's
  first rotation almost cancels.
- Reading: every panel is printed in `readings.txt`. All are character noise over the 82-symbol inventory: mixed case,
  digits and punctuation throughout. I found no English or Finnish word sequence, only chance fragments of a few letters
  (for example "ello" inside one E3 panel), and nothing continues. The longest runs of letters and spaces (up to 28
  characters, for example `YvfdelmXqG` followed by more of the same) are mixed-case gibberish. 58 of the 82 symbols
  are letters or space, so such runs are expected. The A starts show the
  same artefact W672 saw: their first characters step through consecutive CANON82 symbols across messages, because the
  nine dealt cards sit in consecutive deck slots.

### Support certificate (any right disk, one symbol per slot)
Distinct initial right slots read from c3 on, minimum and maximum over the nine messages; union over all nine:

| Left deck | M | A (= Z) | B | C | union |
|---|---:|---:|---:|---:|---:|
| D9 | 41 | 53-66 | 53-68 | 57-66 | 82 |
| D9 | 42 | 58-69 | 55-67 | 53-67 | 82 |
| D | 41 | 57-71 | 59-67 | 53-64 | 82 |
| D | 42 | 54-69 | 56-69 | 55-68 | 82 |

From c16 the minima are 48-54. Null (200 random decks keeping the dealt tail): per-family minimum over messages
48-50, mean 54.7-55.0, maximum 59-61; D and D9 sit inside it. Equivalence: start A equals start Z with the right
disk's slot labels rotated by 9 - m for message m = 0..8 (checked on all 36 D/D9 message tapes), so A adds literal
readings but no certificate coverage. That is stronger than the "up to the first token" I wrote in the plan.

### Extension X1 (fixed 07:32 UTC, before running)
77 left decks (D_9..D_82, D^-1, N, N^-1) x 2 midpoints x starts Z/B/C = 462 families, 4,158 message tapes, all
complete. Every message needs at least 48 distinct right slots (minimum: D_23, M = 42, start C); the largest is 74.
No message comes near 37, so no lead to render. D^-1, N and N^-1 have family minima 50-57.

### Extension X2 (homophonic right disk, first match)
Per message, the greedy clique lower bound on the letters needed is 26-53. As fixed, a message whose clique is below
38 stays UNKNOWN on its own. In every one of the 462 families, though, at least one message needs 38 or more (the
smallest family maximum is 38), so every family is excluded under the rule as written. A stronger certificate, added
after seeing the per-message numbers: all nine messages start from the same right disk, so their constraints share
one letter assignment. The union conflict graph has cliques of 80-82 slots in all 462 families (439 of them 82).
So a first-match homophonic right disk for any of these output disks needs at least 80 different letters. Every
reported clique was re-verified edge by edge.

## Limits
- Tier 1 known-key trials on previously exposed data; no fitting, no gate, no SIGNAL.
- The model is exactly `scripts/tier1_chaocipher_83_82.py`'s 83/82 rule (emit left j = r+1, reserved j = 0, both disks
  rotate by j, move index 1 / index 2 to the midpoint 41 or 42), reset per message. Other Chaocipher conventions
  (classic 26-letter extra steps, other moved indices, the reserved-card variant of the October preflight, disks not
  reset per message) are not covered by these certificates.
- The certificate needs the output disk to be known: these 77 generator decks only. Free choice among homophone copies
  is outside the menu because the ciphertext alone cannot constrain it. Counts include aliases (A versus Z; the three
  right disks share one tape per family).

## Next
1. **The same any-right certificate for other moving-output-disk rules (about 30 minutes).** Any rule where the
   ciphertext and the known left disk fix the right disk's moves allows the same slot count. Examples: reserved-card
   Chaocipher with D, a right disk that only rotates, or Chaocipher with the disks swapped and 83 plaintext slots.
   This closes whole families at once without reading.
2. Nothing further on Chaocipher with D is worth running without a new clue about the update rule.

WORK_SUMMARY id=W684 verdict=NOTHING readable=no gate=none eye_data=yes minutes=24
