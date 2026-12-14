# W705 — Trace the first two opening letters through later visits (Claude Opus agent, claude-opus-5-5, 09:24–10:52 UTC)

## Result
- Tested the idea that each letter owns one fixed column of a stack of seeded packs: its first use shows the card in
  that column of the dealt deck (D or D9), its later uses show the same column of each further generator shuffle. The
  letter-to-column table is arbitrary, so nothing about letter names was assumed. 12 pack sets (3 deck/stream starts,
  fresh or chained reshuffles, 82 or 83 draws) x 2 frames (body from c1 or c3), cursors reset per message.
- **Part A (the queued crib test): nothing.** Every Kalevala passage (EN 804,362 and FI 539,740 start offsets) was
  tried at the start of E1 and E4. No passage survives even 24 symbols of E1 or 20 of E4 in any of the 48 cells, so no
  joint pair reaches tier 1 (score 0); all 199 random-deck controls also score 0 (p = 1). The longest E1 survival is
  11 symbols, which only needs 11 different letters in a row.
- **Part B (added, crib-free): the whole law is excluded for these 12 pack sets, any plaintext, any table.** Each of
  the 216 eye panel decisions (12 pack sets x 2 frames x 9 messages) proves that no walk with 37 or fewer letters
  explains the panel; no panel gets past 22 body symbols (E1 fails at c12, where 66 returns). Random wires die just as
  early. Both independent deciders agree on all 216; no case was capped.
- In frame c1 the first two plaintext letters are forced to differ (the 66-column's second card is 77, 13 or 24, never
  5), and their columns are 54/68 in D and 66/5 in D9, as the queue predicted.
- What this does not show: it says nothing about packs made any other way (other seeds, keyworded or hand-made
  packs, packs not reset per message). The law with arbitrary packs cannot be refuted by any ciphertext.

## Test as fixed before running
Written at about 09:31 UTC, before any code touched the eye data. Spec: `### W705` in batch 37 of
`notes/work/IDEA_QUEUE.md` plus that batch's shared rules. Read first: W671, W676 (66 and 5 sit at slots 54 and 68 of
D), W679 (one common start state per body, dealt card outside it), W692 (same skip rule, but only the first A column
tapes; NOTHING), W685/W696 (crib-joining design).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions from 0,
c0 = the dealt card; every value cross-checked against `data/derived/trigrams.csv`. Only E1 and E4 are used (W1/E2 equal
E1 on c1..c24, W4/E5 equal E4 on c1..c20). Books: `data/reference_texts/kalevala_english_pg5186.txt` (EN, letters A-Z)
and `kalevala_finnish_pg7000.txt` (FI, A-Z Å Ä Ö), whole files, uppercased, every run of other characters collapsed to
one space (W692's `clean`). Space is a letter. Control randomness: `random.Random(705)`.

**Key material (known, nothing fitted).** p = 2147483647, S = 234899046, s ← 16807 s mod p before each draw,
R(n) = floor(((n−1)s + floor(p/2))/p). On the identity swap i with R(i+1) for i = 82 down to 1. D9 = after nine swaps
(stop 1465118639), D = after 82 (stop 278659395); both must deal c0 from slots 74..82; D checked against
`results/work/W671/deck.json`. Three deck/stream starts: D9 at its stop, D at its stop, D at the singleton stop
1914101305 (one extra draw, D unchanged).

**Packs.** Row 0 = B (the deck). Each later row k = 1..199 is made from the continuing stream by the same descending
loop, either on a fresh copy of B ("fresh") or on row k−1 ("chain"), with 82 draws (i = 82..1) or 83 draws
(i = 82..0, the last a no-op swap that advances the stream) throughout. 3 × 2 × 2 = 12 pack sets.

**Cipher law (forward encoder).** A second table gives each letter its own column c (distinct letters, distinct
columns, any of 0..82). Column tape c = (row0[c], row1[c], row2[c], ...). Cursors reset per panel. To emit letter x:
take the next entry on x's tape, discarding entries equal to the preceding wire glyph (at most 256 skips; tape end =
UNKNOWN), output it, advance past it. So a letter's first visit reads B, later visits read the same column of the
successive packs. Frames: **c1** (process c1 onward, no exclusion on the first event, c0 external) and **c3** (c0..c2
kept verbatim, process c3 onward, first exclusion 5). In frame c1 this forces: if c1 and c2 encode different letters,
their columns are B⁻¹[66] and B⁻¹[5] (54 and 68 in D); if the same letter, 5 must be that column's second entry.

**Crib menu.** For each language, every book offset o with at least 64 characters available. E1 excerpt = book[o:o+L]
placed at the frame start of E1, E4 excerpt = book[o':o'+L'] at the frame start of E4. Per excerpt the exact
feasibility question: is there an injective letter→column map under which the forward encoder reproduces the wire on
those L positions? Decided exactly by branching on every column whose first emission matches at a letter's first visit
(normally one, occasionally two through a skip) and checking all later visits deterministically, over a prefix trie of
all windows. Joint tiers at identical offsets: **tier 1** = E1 length 24 and E4 length 20; **tier 2** = 40 and 40;
**tier 3** = 64 and 64. A pair (o, o') reaches a tier if one common injective map makes both excerpts feasible (the
same offset is allowed). Join cap 2,000,000 row pairs per setting (cap = UNKNOWN). Counts only; no extension into
uncribbed text, no letter naming (the map is arbitrary, so space-first/last naming is irrelevant).
Menu: 12 pack sets × 2 frames × 2 languages = **48 setting-languages**, all offsets, three tiers.

**Score, null and success rule.** Score = the highest joint tier reached anywhere in the 48-cell menu (0 if none).
Null: 199 control replicates; each permutes the 74 undealt cards of D9 and of D uniformly (independent draws from
Random(705), D9 then D per replicate) while pinning 66 and 5 to their slots, regenerates every pack with the same
stream, and reruns the whole menu. p = (1 + #controls with score ≥ eye score)/200. **Source lead** iff the eyes reach
tier 3 (a 64-character pair) and p ≤ 0.01; then read the pair, re-encrypt exactly with an independent encoder and stop
widening. Otherwise NOTHING; an empty join closes only this excerpt law (Kalevala excerpts at the frame start).
Descriptive only (no claim): deepest single-excerpt survival per panel and the number of offsets surviving 24/20 alone,
eyes vs the same controls; in frame c1, survivors split by equal/different first two letters.

**Controls before the eye run.** (1) Exhaustive tiny injections: small packs, every injective map and every short word;
the checker must call (word, wire) feasible exactly when some map encodes word to wire. (2) A forced skip and a tape
whose next entries all equal the excluded glyph. (3) Bilingual plants for every pack set and frame: random injective
maps using columns over the whole 0..82 range (including > 30), one EN and one FI pair of excerpts encrypted into
E1/E4-shaped panels; the planted pair must reach tier 3 and re-encrypt exactly. (4) Cross-panel conflict: the same
plant with E4 encrypted under a map that differs on a shared letter must fail the join while each excerpt passes alone.
(5) Independent second implementation: per-letter column sets by direct physical tape simulation plus bipartite
matching, compared with the trie decider on random and deepest offsets of eye and control runs.

**Part B, added at about 09:40 UTC after the Part A eye result (score 0) and before any Part B code ran.** Part A only asks
about Kalevala excerpts. The same law can be tested for *any* plaintext and *any* column table: decode each panel as a
walk in which every position either opens a new column (its first emission must be the glyph) or advances an already
open column (its next non-excluded entry must be the glyph); the number of open columns is the number of distinct
letters used. Decision, exact, per panel: is there a walk that explains the whole panel from the frame start with at
most 37 open columns (37 covers EN27/FI30 and any alphabet of up to 37 symbols)? States = cursor vectors over the 83
columns, merged when equal; cap 2,000,000 states at a position (cap = UNKNOWN). Menu: 12 pack sets x 2 frames x 9
panels = 216 panel decisions on the eyes. A pack set and frame is **excluded** for every plaintext and every table if
any panel has no such walk (a common table must explain all nine, so one failing panel suffices). Calibration before
the eye run: planted EN27/FI30 Kalevala texts at all nine panel lengths with random injective tables over 0..82 must be
found feasible in every pack set and frame (the decision is exact, so any miss is a bug); matched random wires
(uniform, no immediate repeats, same lengths and frame heads, Random(705)) give the descriptive infeasibility rate and
death positions. Independent check: a separate pure-Python set-of-sorted-pairs implementation must give the same
death position (or feasibility) on every eye panel decision and every plant. If some pack set and frame were feasible
on all nine panels, its walks would be enumerated and read; otherwise only counts are reported.

## What was run
Python 3 with numpy, no installs or downloads, at most two processes at a time. Scripts in `scripts/work/W705/`:
`w705lib.py` (generator, packs, book trie, exact per-excerpt decider, join, forward encoder), `w705_indep.py` (second
decider: physical column simulation plus bipartite matching; physical forward encoder), `w705_partb.py` (Part B:
numpy cursor-matrix decision and an independent set-of-pairs decision), `w705_run.py` (input and key checks, all
modes). Run from a folder whose `in/` holds `messages.json`, `trigrams.csv`, `kal_en.txt`, `kal_fi.txt` (repository
copies) and `w671_deck.json` (= `results/work/W671/deck.json`):

```
python -I w705_run.py <dir> checks          # tiny exhaustive, forced skip, tape end, 48 plants + 48 conflicts
python -I w705_run.py <dir> eyes            # Part A on the eyes (about 14 s)
python -I w705_run.py <dir> null 0 100      # Part A null, replicates 0..99 (second process: null 100 199)
python -I w705_run.py <dir> indep eyes      # second decider vs trie decider (also: indep 0 for control 0)
python -I w705_run.py <dir> partb_checks    # Part B plants and matched random wires
python -I w705_run.py <dir> partb_eyes      # Part B on the eyes
```

**Change after the first Part B calibration attempt (before the Part B eye run, no rule change).** Planted true-law
texts are massively ambiguous: one E1-length plant reached 2.36 million merged states and the full-panel decision
capped. That cannot produce a false rejection (the decision is exact; a cap is UNKNOWN), but it made full-length plant
decisions impractical. The plant calibration was therefore replaced by: (a) an exhaustive tiny check in which the
numpy decision, the set-of-pairs decision and an exact depth-first witness search must all equal brute-force
encoding (every 3-letter injective table, every word up to length 6, plus random wires) on small packs; (b) for every
full-size plant, the planted cursor state after 24 symbols must be among the decision's states; (c) a depth-first
witness search (failure memo, 200,000-node cap) on the whole plant must never prove infeasibility, and any walk it finds
must re-encrypt exactly with at most 37 columns. The Part B eye run started after (a) had passed and while (b)-(c) were
still running; the eye decision has no free parameter, so the order cannot have influenced it.

Compact results in `results/work/W705/`: `checks.json` (Part A controls, plants, conflicts, opening columns),
`eyes.json` (all 48 Part A cells), `null.json` (199 control replicates), `indep_eyes.json`, `indep_0.json`
(second-decider comparisons), `partb_checks.json` (Part B tiny, plants, random wires), `partb_eyes.json` (216 eye
decisions). Run times: Part A eyes 14 s, null about 22 min in two processes, Part B eyes 1 s, Part B checks 32 min.

Overlap: W692 used column tapes too, but only for letters fixed to columns 0..A−1 and with row 0 already a reshuffle
(B itself was never read); here the first visit reads B and the letter-to-column table is arbitrary. W696 joins the
same two opening excerpts against W675's cut tables, a different law.

## Results
**Inputs and key material.** messages.json matches trigrams.csv; c0 = 50 80 36 76 63 34 27 77 33, c1..c2 = 66 5 in
all nine. D (Schrage replay and W671's file agree), stop 278659395; D9 stop 1465118639; singleton stop 1914101305.
66 and 5 sit at slots 54/68 in D and 66/5 in D9. The 66-column's tape starts 66, 77 (D9), 66, 13 (D at its stop) and
66, 24 (D singleton), so in frame c1 the first two letters can never be the same letter in any pack set; their columns
are forced to B⁻¹[66] and B⁻¹[5]. Rows 0-1 are identical across fresh/chain and 82/83 draws (they differ from row 2
on), so within each deck/stream start those four pack sets are near-aliases.

**Controls (all passed).**
- Part A tiny exhaustive: 90 small cases, 3,681,207 word/wire checks; the trie decider and the independent matching
  decider both equal brute-force encoding exactly (265,377 feasible pairs). Forced skip and tape-end cases behave.
- 48 bilingual plants (every pack set x frame, EN and FI, random tables with columns up to 82, 60 skip events in all,
  37 plants with at least one skip): each planted pair is found at tier 3 (exactly 1 tier-3 pair each) and confirmed
  by the independent joint decider. 48 cross-panel conflicts (E4 re-encrypted with one shared letter moved): E4 alone
  still passes in 48/48, the join rejects 48/48, independent decider agrees.
- Second decider vs trie decider: 13,962 eye offsets and 14,288 control-0 offsets (random samples plus all deepest
  offsets in all 96 panel-cells each), 0 disagreements in survival depth.
- Part B tiny exhaustive: 65,727 wires (56,778 feasible); numpy decision, set-of-pairs decision and depth-first
  witness all equal brute force. Full-size plants (432: 12 pack sets x 2 frames x EN/FI x 9 panel lengths): the
  planted state is among the decision's states after 24 symbols in 432/432 (at most 6,480 states); the witness search
  finds an exactly re-encrypting walk with at most 37 columns in 214 and caps in 218; it never proves a plant
  infeasible.

**Part A on the eyes.** Score 0: in all 48 cells no E1 excerpt survives 24 symbols and no E4 excerpt survives 20, so
every join is empty (no pair at any tier, no caps, no tape-end unknowns). Deepest single-excerpt survival: E1 11 (frame
c1) / 10 (c3) in every cell; E4 9/7 for D9 and the D singleton stop, 16-18 / 15-16 for D at its stop. Null: all 199
control replicates also score 0, so p = (1+199)/200 = 1.0. Descriptive depths over the controls: E1 maximum 11-19
(the eyes' 11 is the minimum), E4 maximum 9-19 (11.5% of controls reach 18 or more). Nothing marks a cell for a second
look.

**Part B on the eyes.** 216/216 panel decisions are infeasible with at most 37 letters, no cap (peak 12 states), the
independent decision agrees on all 216, so all 24 pack-set x frame combinations are excluded for every plaintext and
every letter-to-column table. Every panel dies early (symbols past the frame start):

| deck/stream start, frame | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D9 stop, c1 | 11 | 11 | 11 | 15 | 11 | 18 | 9 | 9 | 9 |
| D9 stop, c3 | 10 | 10 | 10 | 13 | 9 | 16 | 7 | 7 | 7 |
| D stop, c1 | 11 | 11 | 11 | 15 | 11 | 19 | 18 | 18 | 18 |
| D stop, c3 | 10 | 10 | 10 | 13 | 9 | 17 | 22 | 18 | 22 |
| D singleton, c1 | 11 | 11 | 11 | 22 | 11 | 18 | 9 | 9 | 9 |
| D singleton, c3 | 10 | 10 | 10 | 20 | 9 | 16 | 7 | 7 | 7 |

(The four fresh/chain x 82/83 variants of each start give identical rows.) E1/W1/E2 die at c12, where 66 returns: its
column is already open and no open column's next card is 66. Matched random wires (216, same heads and lengths) are
also all infeasible, dying at a median of 12 symbols (range 2-30); the eyes' median is 11 (maximum 22). So under this
law the eyes look like random wires, not like text: a real plant always survives the whole panel.

No output was read as text because nothing reached tier 1 and no panel had a complete walk.

## Limits
- Closes only this law: one fixed column per letter, first use reads the dealt deck, later uses read the same column of
  successive generator reshuffles (fresh or chained, 82 or 83 draws) from the three named stream starts, discard of a
  card equal to the previous output, cursors reset per message, body from c1 or c3. Part B covers any plaintext and any
  table with at most 37 letters; Part A covers only Kalevala excerpts placed exactly at the frame start.
- Not covered: packs from other seeds or offsets, keyworded/hand-made packs, columns that move between packs,
  cursors carried across messages, homophonic tables (several columns per letter), and a frame starting elsewhere.
  With arbitrary packs the law fits any ciphertext without immediate repeats.
- Part B was added after Part A's eye result; it is an exact certificate per panel, not a statistic. The Part B eye
  run started after the tiny exhaustive calibration had passed but before the full-size plant checks had finished
  (they then passed). 218 full-size plants capped the witness search (UNKNOWN, never a rejection).
- Literal known-key trials on previously exposed input; no fitting, no recovery gate. Usage 7-10% of the weekly cap.

## Next
1. Homophonic version of Part B: let each letter own up to h columns (h = 2, 3) and ask whether any walk with at most
   37 letters explains each panel. That is exactly Part B with the open-column cap raised to 37h (any such walk can be
   grouped into 37 letters); random wires and plants calibrate it. About 40 minutes. It tells whether D-driven column tapes fail only because each
   letter has one column.
2. Arbitrary tables for W692's other pack materials: run the Part B decision (letters choose any column) on W692's
   identity-reshuffle and reshuffled-deck column tapes, where row 0 is already a reshuffle; W692 only tried columns
   0..A-1. About 20 minutes, reusing `w705_partb.py` unchanged.

WORK_SUMMARY id=W705 verdict=NOTHING readable=no gate=none eye_data=yes minutes=88
