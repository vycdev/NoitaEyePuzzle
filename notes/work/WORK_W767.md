# W767 — Which D-started card decks can make the eyes' forks? (Claude Opus agent, claude-opus-5-5, 19:01–19:42 UTC)

## Result
- Tested which card decks started from the deal (D or D9) can produce the eyes' four forks, which come back within 4,
  4, 4 and 1 glyphs and are then followed by 4, 13, 3 and 3 equal glyphs. The menu has 24 laws whose letters move
  slots: W679's 18 card-emission updates, W701's moving deck U0/U1, random single swaps, half-active swaps and the
  near-class swap laws. They were run on Kalevala one- to four-letter edits, 2,000 trials per cell, 104 law cells.
- **Five laws are excluded (corrected p < .001): the whole-deck moves U4, U5 (cuts), U14, U15 (row gathers) and
  M U1 (rotating moving deck).** After a difference they essentially never print equal glyphs again. The other 19
  laws are compatible (p = .36–1), including move-to-front/back (U2/U3) and every sparse swap law. Eight random-deck
  packets give the same verdicts, so the deal itself plays no role. Both controls behave as required.
- The test can only exclude whole-deck laws. Had the forks come from any fast-returning cipher, it would exclude
  exactly those five and never the others. So "compatible" carries no information here.
- Post hoc (a separate card-count check, which reached its threshold only in a 10× precision rerun): E4/E5's 13
  moved cards turn up in 0–6 of 160,000 single-edit plants of RT, RTH, NC50, NC100 and U17, and 24–28 of 160,000
  for U6/U16. With W766's bound, the only slot laws that fit both E4/E5 facts with one edit per fork are
  move-to-front/back (6%); U6/U16 manage about 1 in 1,100. The other way out is several separate text edits inside E4/E5.
- Not shown: any key, any text, or that the eyes use a card deck at all.

## Test as fixed before running
Written 19:04–19:06 UTC, before any simulation was run and before any eye p-value was computed (the power paragraph
below was added at 19:13, after the synthetic runs and before the eye stage). The only eye
information used is the published equality masks of E1/W1 and E4/E5 (batch 47 header, W758F, W766): fork lengths
L = 4, 4, 4, 1 with equal runs Q = 4, 13, 3, 3, and W766's post-hoc remark that E4/E5's partial relabelling over
c25–42 moves at least 13 cards. Tier 1 family test, synthetic plants plus one statistic on four numbers from the eyes.
No decryption, no fitted key, no gate.

**Eye input.** `data/derived/messages.json` (origin/main), natural order, raw c with c0 at index 0, glyphs rebuilt
independently from the base-five digits of `data/derived/trigrams.csv` and compared. The script recomputes the forks
as in W758F (E1/W1 first fork at c25, E4/E5 at c21; each fork = run of unequal cells, then the run of equal cells after
it; two forks per pair; E1/W1 c50 and E4/E5 c32 are the final partings) and stops unless they are (L, Q) =
(4, 4), (4, 13), (4, 3), (1, 3). D and D9 from a replay of the shuffle, checked against `results/work/W671/deck.json`
and `w721lib.decks()`.

**Law menu (fixed).** Each law prints a card and then permutes slots; letters go to slots by a table drawn uniformly
per trial (injective; A = 27 EN or 30 FI letters).
- W679 card emission (`scripts/work/W679/w679.py`, read Rcard, entry E0): print S[r] for the letter's slot r, then
  S ← upd(u, S, r) for u = U0 … U17 (18 laws). Key material as in W679: D for U9/U10/U16/U17, N for U11/U13, ROWS for
  U14/U15, STREAM from cursor 0 (one draw per letter, shared by both panels) for U12.
- W701's moving deck M U0 and M U1 (`scripts/work/W721/w721lib.py` enc_machine), letters to y ∈ 0..81 (slot y+1),
  frames c1 (B untouched) and c3 (card 5 swapped to the top first).
- RT: one random two-slot transposition per letter (uniform distinct pair, drawn per trial), applied after printing
  the card at the letter's slot.
- RTH: as RT, each letter's transposition active with probability .5 (fixed per letter for the trial; inactive
  letters leave the deck unchanged).
- NC50 and NC100: the near-class law of `scripts/near_class_hybrid_20261025.cjs` (swap1 family): read slots R
  injective; one common S per trial mapping R injectively into the complement of R, the rest uniform; per letter one
  uniform transposition T_a, active with probability .5 (NC50) or 1 (NC100), redrawn until U_a(R) excludes r_a; print
  S[r_a], then S'[p] = S[U_a(p)] with U_a(p) = Snc(T_a(p)). No doubles by construction.
- Move-to-front of the printed card is W679 U2 under Rcard (identical law); it is counted once, as U2, and is one of
  the two laws reimplemented independently.
- Menu size: 24 tested laws (18 W679 updates, M U0, M U1, RT, RTH, NC50, NC100) plus two controls. Cells per law:
  base deck D or D9 × language EN27 / FI30 (× frame c1 / c3 for M), so 4 cells (8 for M), 104 law cells in all,
  × k = 1..4. Key material stays D for D9-based cells.

**Controls (fixed).**
- SD0, memory-0 (must be compatible, corrected p ≥ .05): a fresh uniform injection of the letters into SD ranks
  y ∈ 0..81 at every clock, shared by both panels, read by stable deletion on the base deck (predecessor B[0] at c1).
- ROT (must be excluded, corrected p < .001): print S[r] for the letter's slot r, then rotate the whole deck left by
  the letter's alphabet index (0..A−1).

**Edit model (W758F's, the header's).** Books `data/reference_texts/kalevala_english_pg5186.txt` and
`kalevala_finnish_pg7000.txt`, normalised as in the batch 46 header (whole file, NFC uppercase, runs outside the
alphabet → one space, trim; space last). Per trial: uniform start st, a = text[st : st+80]; edit at e = 20 (20 letters
of shared burn-in from the base deck at c1): b = a except b[20 : 20+k] = text[r : r+k], r uniform, redrawn until
text[r] ≠ a[20] and text[r+k−1] ≠ a[20+k−1]. k ∈ {1, 2, 3, 4}. Both passages are encoded from the same start state
with the same key. **Doubles:** a trial whose a- or b-glyph string has any adjacent double is redrawn whole (new
passage, key and edit) and counted. Cap: 200,000 attempts per (law, cell, k); if fewer than N trials are accepted the
accepted ones are used (the Clopper–Pearson bound widens; this can only make exclusion harder) and the shortfall is
reported. A cell with no accepted trial makes that law UNKNOWN for the fork test.

**Fork length.** Mask over offsets 0..59 from e. X_Q = smallest r ≥ 1 with offsets r .. r+Q−1 all equal, r ≤ 40;
otherwise censored (counts as > any L).

**Decision (the queue's, unchanged).** N = 2,000 accepted trials per (law, cell, k), Python `random.Random`, seed
767000 + cell index for the main run. For each fork f: F_f = max over k ≤ L_f of the one-sided 99.5% Clopper–Pearson
upper bound of P(X_{Q_f} ≤ L_f | law, cell, k). T = Π_f F_f, p = T·Σ_{i=0..3}(−ln T)^i/i!. A law's corrected p is the
maximum over its cells. **Excluded iff corrected p < .001; compatible iff p ≥ .05; poorly supported in between.**
Point values (no bound) are reported too. Each fork is modelled as one fresh edit from a common state (the queue's
model). For card decks the second fork of each pair actually starts from decks already related by σ; this is not
modelled (it would make returns harder, so the single-edit model is generous to the laws; noted as a limit).

**Checks that must pass before the eye decision counts.**
1. Independent reimplementation of two laws, RT and W679 U2 (move-to-front), plus U17, with explicit card lists
   (card-to-slot bookkeeping by `list.index`/`insert`/`pop`, no shared code): identical masks on 300 trials each.
2. Every accepted output has no adjacent doubles, and slot-lookup decoding with a tracked deck returns the plaintext
   (100 trials per law).
3. SD0 is compatible and ROT is excluded (control 4 above).
4. Calibration: per law and cell, 200 planted four-fork packets from a separate seed (767500 + cell index): fork f
   gets k uniform in 1..4 and its own fresh trial, its X_{Q_f} replaces L_f (F = 1 if censored; the k-maximum runs
   over k ≤ min(X, 4)). Share with decision p < .001 must be ≤ 1% per (law, cell) and ≤ 0.2% overall.
If any check fails, the eye decisions do not count (UNKNOWN).

**Power (reported before the eye p-values are computed).** (a) The exclusion threshold: p < .001 needs T < 2.1e-6,
a geometric-mean per-fork F below .038. (b) Truth = memory-0 (SD0) packets, k uniform 1..4 per fork, 1,000 packets
per language: share in which each law gets corrected p < .001 (how often each law would be excluded if the eyes'
forks came from a fast-returning cipher). (c) The same with truth = RT (sparse card deck). (d) Each law's own false
exclusion rate (check 4).

**Separate pre-declared card-count check (not part of the queue's rule; post hoc in origin).** W766 found, after
seeing the data, that E4/E5's relabelling over c25–42 moves at least 13 cards. For the single-transposition laws
U6, U16, U17, RT, RTH, NC50, NC100: statistic M18 = number of distinct cards in the unequal aligned pairs of the 18
cells starting at offset X_3 (the first run of 3 equal glyphs), defined when X_3 ≤ 4. The eye value is recomputed from
E4/E5 c25–42 (expected 13). Event: X_3 ≤ 4 and M18 ≥ eye value. G = max over k ≤ 4 of the 99.5% CP upper bound of
P(event); a law is "strained by the card count" iff its maximum G over cells < .001. Reported descriptively for all
laws. Because the 13 was found post hoc by W766, a strain here is a lead, not an exclusion.

**Null packets (header).** 8 relabelled-glyph packets (one Random(767)-seeded bijection of 0..82 on every body
glyph from c1, c0 kept): the forks and M18 must be identical to the eyes' (masks are relabelling-invariant), so every
p is identical; this is a code check. 8 random-deck packets (D[0:74] uniformly permuted, Random(7670), D[74:83] fixed):
every law's D-based cells are re-simulated with the random deck as start deck and as D key material (N, ROWS, STREAM
unchanged), N = 2,000 per k if time allows, else 500 (reported), and the eyes' p is reported against each. Laws whose
slot actions do not use D are relabelling-invariant, so these differ only by simulation noise.

**Descriptive reports per law.** Median X_4 and share X_4 ≤ 4 at k = 1 and k = 4, share censored, mean number of
cards σ moves (slots where the two final decks differ), share of trials with an equal run ≥ 13 after the fork, share
of exact merges (final decks equal), redraws for doubles.

**Assumptions.** Aligned same-length substitutions of 1–4 consecutive letters drawn from Kalevala, the most
favourable k per fork; forks independent fresh edits from a common state; letter tables uniform; Kalevala statistics
stand in for the plaintext; start at c1 from D or D9 with 20 shared letters. A negative closes only this menu, these
cells and this edit model.

**Power, recorded 19:13 UTC before any eye p-value was computed** (from `pre.json`; synthetic only).
- Threshold: exclusion needs T < 2.12e-6, a geometric-mean per-fork F below 0.038.
- Calibration: 0 of 22,400 planted packets (200 per law cell, 112 cells including controls) reach p < .001 in their
  own cell or corrected; check 4 passes.
- If the forks came from a memory-0 cipher (truth SD0, k uniform 1..4, 1,000 packets per language), the rule excludes
  U4, U5, U14, U15, M U1 and ROT in 100% of packets and every other law in 0%. With truth RT (sparse deck) it excludes
  U4 89–90%, U5 81%, U14 and U15 100%, M U1 83–84%, ROT 81%, and every other law 0%.
- So the test can only separate whole-deck laws (cuts, rotations, row gathers) from the rest. It has no power at all
  against the sparse slot laws (single swaps, swap-to-top, near-class) or against move-to-front/back (U2, U3), whatever
  fast-returning truth produced the forks. A "compatible" verdict for those laws is guaranteed in advance and carries no
  information.

## What was run
Windows 11, Python 3.12 (standard library; `w721lib.py` imports numpy). At most two of my processes at a time; none
left running at the end. Inputs exported from origin/main at 19:02 into a folder `src/`: `data/derived/messages.json`,
`data/derived/trigrams.csv`, `results/work/W671/deck.json`, `scripts/work/W679/w679.py`,
`scripts/work/W721/w721lib.py`, `scripts/work/W766/w766lib.py` and the two Kalevala texts (as `kal_en.txt`,
`kal_fi.txt`). Scripts in `scripts/work/W767/`:

```
python -I run.py src 0 2000 main0.json          # laws part 1 + SD0: 2,000 trials per (law, cell, k) + 300 calibration, 164 s
python -I run.py src 1 2000 main1.json          # laws part 2 + ROT, 189 s
python -I checks.py src checks.json             # checks 1-2
python -I eyes.py src eyes.json                 # eye forks, E4/E5 card count, 8 relabelled packets
python -I decide.py pre pre.json main0.json main1.json            # calibration, power, descriptive (no eye p)
for i in 0..7: python -I run.py src all 2000 rand$i.json random$i # random-deck packets, 142-153 s each
python -I decide.py eye eye_all.json main0.json main1.json eyes.json rand0.json ... rand7.json
python -I ext.py src RT,RTH,W679:U6 20000 ext_a.json              # post hoc: card-count precision run
python -I ext.py src W679:U16,W679:U17,NC50,NC100 20000 ext_b.json
python -I twoedit.py src <laws> 1000 two_a.json / two_b.json      # post hoc: second fork carried over
python -I twosum.py two_a.json two_b.json; python -X utf8 -I table.py
```

* `w767lib.py`: encoders for the 24 laws and two controls, the edit model, X_Q, M18, the Clopper–Pearson bound and the
  Fisher-type bound (both copied from W758F).
* 896,000 accepted main trials (3,363,849 attempts: 2,467,849 redrawn for adjacent doubles), 134,400 calibration trials,
  3,584,000 random-deck trials, 1,120,000 card-count precision trials, 108,000 two-edit trials.
* Results in `results/work/W767/`: `main_compact.json` (main and calibration counts without per-trial tuples),
  `pre.json`, `eye_all.json` (includes the eight random-deck p-values), `eyes.json`, `checks.json`, `ext_a.json`,
  `ext_b.json`, `two_a.json`, `two_b.json`. Per-trial tuples and the eight random-deck runs (0.7 MB each) are
  regenerated by the commands above.
* Seeds as run: main trials 767000 + 10·cell + k, calibration trials 7675000 + 10·cell + k, calibration packets
  Random(767900 + cell), power packets Random(767950..767961); the fixed text's shorter seed formulas were not used
  (no seed was chosen after seeing a result). Check 1 compared 300 plant pairs (600 strings) per law; check 2 decoded
  50 pairs (100 strings) per law, 200 for M.
* Changes after the note was fixed: an import-path fix in `decide.py`, and a cached cumulative count for speed. The
  card-count precision run and the two-edit sensitivity were added after the eye stage; both are labelled post hoc
  below and do not touch the queue's decision.

## Results
**Checks (all passed before the eye stage).** Trigram rebuild matches `messages.json`; the deck replay matches
`deck.json` and `w721lib.decks()`. Eye forks recomputed: (L, Q) = (4, 4), (4, 13), (4, 3), (1, 3); E4/E5 c25–42 has
M18 = 13 and one consistent relabelling from c25 for 23 cells (as W766). Check 1: the card-to-slot reimplementations of RT,
U2 (move-to-front) and U17 match the main encoder on 600/600 strings each. Check 2: every law and control decodes
100–200 of 100–200 outputs back to the plaintext by slot lookup, and no accepted output has an adjacent double. Check 3:
SD0 compatible (corrected p = .999), ROT excluded (p = 9.7e-5). Check 4: calibration 0 of 22,400 planted packets reach
p < .001 (own cell or corrected). All 8 relabelled packets give identical forks, M18 and σ extent (code check).

**Power** (fixed before the eye stage; see above): exclusion needs T < 2.1e-6. With memory-0 forks the rule excludes
U4, U5, U14, U15, M U1 and ROT every time and the other 19 laws never; with sparse-deck (RT) forks it excludes those
five 81–100% of the time and the rest never.

**Fork test (the queue's decision).** Per law, ranges over its cells (D/D9 × EN/FI, × c1/c3 for M). Column "≤4" = share
with X_4 ≤ 4; "σ moves" = cards in different slots of the two final decks; card count G = the separate check's
maximum 99.5% bound at N = 2,000 (point estimate in brackets), shown for the single-swap laws and U2/U3.

| law | ≤4 k=1 | ≤4 k=4 | median X4 k=1 / k=4 | run≥13 k=1 / k=4 | σ moves k=1 / k=4 | exact merge k=4 | redrawn for doubles | corrected p | verdict | card count G (point) |
|---|---|---|---|---|---|---|---|---|---|---|
| U0 static | 1.00 | 1.00 | 1 / 4 | 1.00 / 1.00 | 0.0 / 0.0 | 1.000 | 0.82–0.98 | 1 | compatible | – |
| U1 swap 0,r | 0.67–0.69 | 0.07–0.10 | 1/2 / 15/18 | 0.51–0.66 / 0.05–0.06 | 3.0 / 7.1–7.4 | 0.000 | 0.21–0.24 | 0.65 | compatible | – |
| U2 move to front | 0.39–0.43 | 0.05–0.08 | 6/7/8 / cens | 0.30–0.33 / 0.04–0.06 | 28.3–29.1 / 47.5–49.7 | 0.000 | 0.20–0.24 | 0.36 | compatible | 0.078 (0.062) |
| U3 move to back | 0.41–0.42 | 0.05–0.06 | 7 / cens | 0.32–0.34 / 0.03–0.05 | 28.3–29.0 / 47.4–49.2 | 0.000 | 0.21–0.23 | 0.38 | compatible | 0.073 (0.058) |
| U4 cut at r | 0.00 | 0.01–0.02 | cens / cens | 0.00 / 0.01–0.02 | 83.0 / 81.7–82.0 | 0.012–0.016 | 0.20–0.24 | 5.3e-05 | excluded | – |
| U5 cut after r | 0.00 | 0.01 | cens / cens | 0.00 / 0.01 | 83.0 / 81.8–82.1 | 0.011–0.014 | 0.21–0.24 | 6.5e-05 | excluded | – |
| U6 swap r,r+1 | 0.71–0.77 | 0.16–0.18 | 1 / 11/12 | 0.52–0.56 / 0.10–0.12 | 4.0 / 10.2–10.7 | 0.001–0.004 | 0.49–0.52 | 0.77 | compatible | 0.0063 (0.002) |
| U7 swap r,82 | 0.66–0.69 | 0.07–0.10 | 1/2 / 15/17/18 | 0.53–0.66 / 0.04–0.06 | 3.0 / 7.1–7.5 | 0.000–0.001 | 0.20–0.23 | 0.66 | compatible | – |
| U8 rotate 1 | 1.00 | 1.00 | 1 / 4 | 1.00 / 1.00 | 0.0 / 0.0 | 1.000 | 0.49–0.52 | 1 | compatible | – |
| U9 gather D | 1.00 | 1.00 | 1 / 4 | 1.00 / 1.00 | 0.0 / 0.0 | 1.000 | 0.49–0.51 | 1 | compatible | – |
| U10 swap 0,r + gather D | 0.95–0.96 | 0.56–0.57 | 1 / 4 | 0.99–1.00 / 0.75–0.76 | 3.0 / 11.0–11.1 | 0.000 | 0.20–0.24 | 1 | compatible | – |
| U11 swap 0,r + gather N | 0.95–0.96 | 0.55–0.58 | 1 / 4 | 1.00 / 0.72–0.76 | 3.0 / 11.0 | 0.000 | 0.21–0.24 | 1 | compatible | – |
| U12 swap r,stream | 0.77–0.82 | 0.08–0.10 | 1 / 10/11 | 1.00 / 0.69–0.72 | 3.0 / 9.9–10.1 | 0.000 | 0.63 | 0.88 | compatible | – |
| U13 gather N | 1.00 | 1.00 | 1 / 4 | 1.00 / 1.00 | 0.0 / 0.0 | 1.000 | 0.50–0.52 | 1 | compatible | – |
| U14 row r gather | 0.00 | 0.00 | cens / cens | 0.00 / 0.00 | 82.0 / 82.0 | 0.000 | 0.49–0.51 | 1.2e-07 | excluded | – |
| U15 swap 0,r + row r | 0.00 | 0.00 | cens / cens | 0.00 / 0.00 | 82.0 / 82.0 | 0.000 | 0.49–0.51 | 1.2e-07 | excluded | – |
| U16 swap r,D[r] | 0.71–0.75 | 0.16–0.19 | 1 / 11/11.5/12 | 0.51–0.57 / 0.11–0.13 | 4.0 / 10.1–10.6 | 0.000–0.002 | 0.49–0.52 | 0.78 | compatible | 0.0037 (0.0005) |
| U17 rotate 1 + swap r,D[r] | 0.94–0.95 | 0.43–0.46 | 1 / 5 | 0.99–1.00 / 0.58–0.61 | 4.0 / 14.4 | 0.000 | 0.50–0.52 | 0.99 | compatible | 0.0037 (0.0005) |
| M U0 | 0.65–0.70 | 0.07–0.11 | 1/1.5/2 / 15/16/17/18 | 0.51–0.68 / 0.04–0.07 | 3.0 / 7.1–7.4 | 0.000–0.001 | 0.00 | 0.64 | compatible | – |
| M U1 | 0.00 | 0.01 | cens / cens | 0.00 / 0.01–0.02 | 82.0 / 81.7–82.2 | 0.000 | 0.00 | 5.3e-05 | excluded | – |
| RT | 0.93 | 0.58–0.60 | 1 / 4 | 0.93–0.94 / 0.69–0.70 | 3.9–4.0 / 10.4–10.6 | 0.001–0.002 | 0.82–0.97 | 1 | compatible | 0.0026 (0) |
| RTH | 0.96–0.97 | 0.75–0.78 | 1 / 4 | 0.96–0.97 / 0.85–0.89 | 1.9–2.0 / 5.3–5.5 | 0.030–0.043 | 0.82–0.97 | 1 | compatible | 0.0026 (0) |
| NC50 | 0.96–0.97 | 0.68–0.72 | 1 / 4 | 1.00 / 0.90–0.91 | 2.0 / 7.4–7.5 | 0.011–0.019 | 0.00 | 1 | compatible | 0.0026 (0) |
| NC100 | 0.94 | 0.47–0.49 | 1 / 5 | 0.99–1.00 / 0.58–0.59 | 3.9–4.0 / 14.2–14.3 | 0.000 | 0.00 | 1 | compatible | 0.0026 (0) |
| SD0 (control) | 1.00 | 0.63–0.67 | 1 / 4 | 1.00 / 1.00 | n/a / n/a | n/a | 0.00 | 1 | compatible | – |
| ROT (control) | 0.00 | 0.02 | cens / cens | 0.00 / 0.02 | 83.0 / 81.0–81.7 | 0.015–0.025 | 0.48–0.59 | 9.7e-05 | excluded | – |

Excluded: U4, U5, U14, U15, M U1 (p = 1.2e-7 to 6.5e-5). Their per-fork bounds are 0.0026–0.031. A return only comes
from an exact merge, when two cut sums happen to agree (1–2% at k = 4), and the one-glyph fork (k = 1) never returns.
Compatible: all other 19 laws. The lowest are move-to-front/back (U2 .36, U3 .38), where the 13-glyph run is hardest
(F = .12–.13). Letter-independent updates (U0, U8, U9, U13) are memory-0 and return exactly after k letters.
**Random-deck packets:** for every law the 8 random decks give p in the same range as D (e.g. U2 .35–.39, U1 .59–.67,
U4 4.7e-5–6.5e-5) and identical verdicts; D-only cells give the same as D plus D9. The laws do not depend on which deck
starts them, as expected (most slot actions never look at card values).

**Separate card-count check (pre-declared, post hoc in origin).** At the fixed N = 2,000 the check could not reach its
threshold: 0 events still give a 99.5% bound of .00265 > .001, a design flaw found after the eye stage. All seven
single-swap laws are therefore "not strained" by the rule as fixed (G = .0026–.0063). **Post-hoc precision rerun**
(same statistic and event, base D, EN/FI, k = 1..4, 20,000 trials per cell, 160,000 per law):

| law | events (X_3 ≤ 4 and M18 ≥ 13) | max point per cell | max 99.5% bound | all events at |
|---|---|---|---|---|
| RT | 0 / 160,000 | 0 | .00027 | – |
| RTH | 0 / 160,000 | 0 | .00027 | – |
| NC50 | 0 / 160,000 | 0 | .00027 | – |
| NC100 | 6 / 160,000 | .0002 | .00063 | k = 4 |
| U17 | 6 / 160,000 | .00015 | .00055 | k = 4 |
| U6 | 28 / 160,000 | .00085 | .0015 | k = 4 |
| U16 | 24 / 160,000 | .0009 | .0016 | k = 4 |

So if E4/E5's first fork is a single edit of at most 4 letters and every later unequal cell up to c42 is a card moved
by that edit, the single-swap laws make E4/E5 at most once in ~1,100 tries (U6, U16), and RT, RTH, NC50, NC100, U17 at
most once in ~1,600 (99.5% bound; these five fall below the fixed .001, U6 and U16 do not). With W766's support bound
(U1, U7, M U0 ≤ 9 cards; U10–U12 ≤ 12), memory-0 laws (σ = identity, no unequal cell after a return) and the excluded
whole-deck laws, every law on the menu fits this reading at most about once in 1,000, except
move-to-front/back. U2/U3 move ~28 cards at k = 1 and pass easily (point .06). The alternative is that the later E4/E5 unequal cells (c28, c32–34, c36–37, c41)
are further text differences. Then the card count says nothing, and every fast law, memory-0 included, is fine.

**Post-hoc sensitivity: the second fork carried over (descriptive).** Plants with the E1/W1 shape (edits at offsets
20 and 28) and the E4/E5 shape (edits at 20 and 27), the decks not reset between forks, 1,000 trials per edit-size
pair, point estimates, maximum over edit sizes. The product over both pairs falls 1.1–27× below the fresh-fork value
(most for U1, U7, M U0). The lowest E1/W1 joint values are U1, U7, M U0 (0.004–0.010) and U2/U3 (0.013–0.017). A
two-statistic Fisher combination gives p = .008–.02 for those five, .09–.12 for U6/U16 and ≥ .18 for the rest.
None reaches .001, so modelling the second fork faithfully would not change any verdict, though it brings U1, U7, M U0, U2 and U3 close to "poorly supported".

**Predicted fork length.** As the item predicted, sparse laws almost never merge exactly (exact merges at k = 4: 0–0.4%,
RTH 3–4% and NC50 1–2% when both edited letters are inactive). Their equal runs are long when σ moves few cards
(run ≥ 13 after a one-letter fork in 51–100%).

## Limits
- Power: the fork test separates only whole-deck laws (cuts, rotations, row gathers) from the rest; "compatible" for
  the other 19 laws was guaranteed by the power analysis and is not support.
- The card-count check as fixed could not reach .001 at N = 2,000 (design flaw). The 160,000-trial rerun is post hoc,
  and the value 13 itself was found post hoc by W766. Its strain holds only under "one edit of ≤ 4 letters per fork, and
  later unequal cells are moved cards", not if E4/E5 hold several text differences.
- Edit model: aligned substitutions of 1–4 consecutive Kalevala letters, k set to its most favourable value; forks
  modelled as fresh edits from a common state (the queue's model; the carried-over sensitivity is post hoc and point
  only). Letter tables uniform and injective; the doubles redraw conditions plants on no adjacent doubles. That is up
  to 98% of attempts for laws that double on repeated letters (U0, RT, RTH): those laws need text without doubled
  letters to match the eyes at all.
- Menu: 24 slot-action laws from W679/W701/near-class plus RT/RTH. Position emission, card-value-dependent updates,
  homophones, generator-driven tapes (W758F) and per-panel keys are outside it. Random decks only replace D[0:74].
- No decryption, no keys, no fitted recovery, no gate. Usage 30–31% of the weekly allowance.

## Next
1. A finer full-mask test for the laws the fork test cannot touch: the likelihood of the exact E1/W1 c25–55 and E4/E5
   c21–42 equality masks with the second fork carried over and edits of ≤ 4 letters, against Null-B-style masks. The
   two-edit point p is already .008–.02 for U1, U7, M U0, U2 and U3. About 60 minutes.
2. Move-to-front/back is the only slot law left by this fork test plus the one-edit E4/E5 card count. Pre-register its
   prediction on the other near-copy pairs (E4/W4, W4/E5, E1/E2: σ consistency and moved-card counts, which nobody
   has used as a statistic yet) against single-swap laws and Null B. About 45 minutes.

WORK_SUMMARY id=W767 verdict=NOTHING readable=no gate=none eye_data=yes minutes=41
