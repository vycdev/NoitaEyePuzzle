# W758F — Do first-hit generator ciphers fall back into step as fast as the eyes? (Claude Opus agent, claude-opus-5-5, 17:55–18:49 UTC)

## Result
Tested whether ciphers where each letter uses up generator draws until one lands in its pool can return to identical
glyphs as fast as the eyes do. The eyes' forks last 4, 4, 4 and 1 glyphs. The menu has seven such rules from the
repository's work and one control that always uses one draw per letter. It used random decks, seeds and pools
(27/30/37 letters, frequency-weighted and even) and real Kalevala one- to four-letter edits: 6.4 million simulated
forks. **No rule is excluded by fork length, so the class cannot be ruled out this way.**
Fixed-tape rules (W727's two laws and a deck cursor) come back within 4 glyphs 70–96% of the time after a one-letter
change. The eyes' quick returns are ordinary for them. W727's swap-pop pack, refilled only when empty, is itself a fixed tape.
Even the slowest member, W758's restored pack (back within 4 only 13–21% of the time), gets p = 0.03–0.09, because
four forks carry little power: exclusion would need under ~4% per fork.
A pre-registered supplement counts same-clock glyph coincidences between unrelated panels. It excludes the control
(a shared one-draw-per-letter keystream predicts 253–281 against the eyes' 123), while all seven first-hit rules
remain compatible. A post-hoc rerun with the panels' observed shared openings removed finds 75 coincidences against
43 for random labels (p ≈ 0.004). That level matches first-hit tapes with frequency-weighted pools. It is a lead for
a proper test, not a finding.
This decodes nothing. It does not show that the eyes use such a rule, and it closes nothing beyond the control's
shared keystream.

## Test as fixed before running
Written 18:01 UTC, before any simulation was run. The only Eye look so far is the aligned equality masks of the
panel pairs (already published in W735/W744), read at 17:58 to get the four fork lengths and the equal runs after
them. Assigned by the orchestrator from W758's Next item 1 (not in the queue). Tier 1, synthetic simulation plus one
statistic on four numbers from the eyes. No decryption, no fitted key, no gate.

**Eye input (fixed now).** From `data/derived/messages.json` (natural order), aligned glyph equality of E1/W1:
c1–c24 equal, c25–c28 differ, c29–c32 equal, c33–c36 differ, c37–c49 equal, c50 differs (then the texts part for
good). E4/E5: c1–c20 equal, c21–c24 differ, c25–c27 equal, c28 differs, c29–c31 equal, c32 differs. So four forks,
each followed by an exact equal run of Q glyphs: fork lengths L = 4, 4, 4, 1 with Q = 4, 13, 3, 3. The final
partings (E1/W1 c50, E4/E5 c32) are treated as the ends of the shared plaintext, not as forks. The script recomputes
these numbers from the data and stops if they differ.

**Common model.** Deck B = uniformly random order of the 83 cards. The A letters' pools are disjoint and cover all
83 cards (sizes from the allocation below, card-to-pool assignment uniformly random). A pool's list order is its
cards' order in B. Generator: Park–Miller s ← 16807·s mod p, p = 2^31−1, start s uniform in 1..p−1;
index R(m) = floor(((m−1)s + floor(p/2))/p). Every rule never emits the previous glyph (the bar), as the eyes have
no adjacent doubles. A request that cannot be met (pool(x) contains only the bar) discards the trial and draws a new
one (counted).

**Rule menu (fixed).** Core first-hit members (a letter's consumption is the waiting time until its pool is hit):
- **T1 tape, with replacement** (W727): every proposal advances s and reads B[R(83)]; a request for letter x takes the
  first proposal in pool(x) other than the bar. State: s.
- **T2 tape, swap-pop pack** (W727, refilled only when empty): a persistent pack starts as B; every proposal advances
  s, takes j = R(m), card = pack[j], pack[j] ← pack[m−1], m ← m−1, refills to B at m = 0; first proposal in pool(x)
  other than the bar. State: (s, pack).
- **T3 restored pack** (W758): each request swap-pops a fresh copy of B until the first card in pool(x) other than
  the bar; only s carries over. State: s.
- **T4 deck cursor** (no generator): a pointer walks cyclically through B; a request moves it forward to the next card
  (strictly after the pointer) in pool(x) other than the bar and emits it. State: pointer.
Partial members (consumption depends on the letter only through redraws or pauses):
- **T5 private streams** (W734): each letter has its own Park–Miller stream (independent random starts); a request
  advances that stream and emits pool(x)[R(|pool(x)|)], redrawing on the same stream while the card is the bar.
- **T6 pause cursor** (W711/W743): one stream; candidates = pool(x) minus the bar; one candidate is emitted without a
  draw, otherwise advance s and emit candidates[R(len)].
- **T7 bins with redraw** (W732-style bins): one stream; advance s, card = pool(x)[R(|pool(x)|)]; redraw while it is
  the bar.
Positive control, NOT in the class (consumption never depends on the letter):
- **N1 fixed bins** (W732/W737 stable deletion): candidates = pool(x) minus the bar; exactly one draw per letter,
  emit candidates[R(len)].

**Alphabets and allocations (10 cells per rule).** Text alphabets EN27 (A–Z, space) and FI30 (A–Z, ÅÄÖ, space);
A ∈ {27, 30, 37} pools for EN and {30, 37} for FI; extra A−K pools are not used by the text. Natural allocation:
unused pools get 1 card; the text letters share the rest in proportion to their book frequency, at least 1 each,
largest remainder (ties by alphabet order). Uniform allocation: sizes floor(83/A) or one more, the larger sizes on a
uniformly random set of pools.

**Edit model (fixed).** Books `data/reference_texts/kalevala_english_pg5186.txt` and `..._finnish_pg7000.txt`,
text between the Gutenberg START/END lines, NFC uppercase, runs outside the alphabet → one space, ends trimmed. Per
trial: uniform start st, passage a = book[st : st+60]; edit at e = 20 (20 letters of burn-in): b equals a except
b[e : e+k] = book[r : r+k] for a uniform r, redrawn until book[r] ≠ a[e] and book[r+k−1] ≠ a[e+k−1] (so the edit
spans exactly k letters, interior letters may agree). k ∈ {1, 2, 3, 4}. The burn-in is encoded once and both
passages continue from that identical state (the eyes' panels share their openings, W679). Each trial draws its own
deck, pools and seed. Python `random.Random`, seed 758006 for the main run, 758007 for the calibration plants.

**Fork length.** Mask over the 40 offsets from e (glyphs differ or not). X_Q = smallest r ≥ 1 such that offsets
r .. r+Q−1 are all equal, i.e. one plus the last differing offset before the first run of Q equal glyphs; censored
(= ∞) if no such r fits in the window. With disjoint pools offset 0 always differs. Each eye fork has X_{Q_f} = L_f.

**Statistic and decision (fixed).** For each rule, cell and fork f: F_f = max over k ≤ L_f of
P(X_{Q_f} ≤ L_f | rule, cell, k), estimated from N = 2000 trials per (rule, cell, k) (the unknown number of changed
letters is set to the value most favourable to the rule). "Probability of the eyes' pattern" = T = Π_f F_f
(independent forks). Proper tail bound: p = T · Σ_{i=0..3} (−ln T)^i / i! (Fisher-type product of four independent
CDF-transformed values; valid as an upper bound for discrete values because P(F(X) ≤ u) ≤ u). Decision values use the
one-sided 99.5% Clopper–Pearson upper bound of each estimated probability (before the max over k); point values are
reported too. **Menu correction:** a rule's corrected p is the maximum of p over its 10 cells (and the k-maximum
inside F); taking maxima only raises p, so an exclusion stays valid whichever cell and edit sizes are true; nothing is
claimed in the other direction (a high p is compatibility, not support), so no correction for the eight rules is
needed. **Rule excluded iff corrected p < 0.001.** The whole menu class is excluded iff all of T1–T7 are excluded; the
core class iff T1–T4 are. p ≥ 0.05: compatible; in between: poorly supported.
Also reported per rule: median X_4 and the share X_4 ≤ 4 at k = 1 and k = 4 (range over cells), and the share of
forks not back within the window.

**Checks that must pass before the eye decision counts.**
1. A second, separately written encoder for all eight rules (explicit pre-generated tapes and list scans) matches the
   main encoder glyph for glyph on 300 random cases per rule.
2. Every encoding has no adjacent doubles and decodes back to its plaintext by pool lookup.
3. The early stop (both full states equal after the edit) gives the same masks as full encoding on 200 trials per rule.
4. Calibration: per rule and cell, 200 planted four-fork packets from seed 758007 (fork f gets k uniform in 1..4 and
   the eyes' Q_f; censored X counts as F = 1) go through the same procedure with their own X in place of L; the share
   with decision p < 0.001 must be ≤ 1% in every (rule, cell) and ≤ 0.2% overall. 
5. N1 must not be excluded (corrected p ≥ 0.05 expected).
If any check fails, the eye decisions do not count.

**Amendment 18:04 UTC (precision only, before any decision value was computed).** A timing smoke run (200 trials
per rule, EN27 uniform, k = 1; no p, F or eye statistic computed) took 0.02–0.11 s per 200 trials, so N is raised
from 2,000 to 20,000 trials per (rule, cell, k). Nothing else changes.

**Supplement S — crosstalk between unrelated panels (fixed 18:13 UTC, before the main results were read and
before the Eye count below was computed; a 10-packet speed smoke run computed no Eye number).** Reason: a rule that
falls back into step quickly after a difference should, under W679's common start, also pull unrelated panels into
step whenever their letters coincide, so equal glyphs at the same clock would be more common than chance. I have
already seen the first 80 clocks of the equality masks of 9 of the 36 panel pairs (E1/W1, E1/E2, W1/E2, E4/E5, E4/W4,
W4/E5, E2/W2, E3/W3, W2/E3), not the total.
- Statistic: E = number of (panel pair, clock) with equal glyphs, over all 36 pairs, clocks c from S+1 to the shorter
  panel's end, S = the pair's shared span (E1/W1 49, E1/E2 and W1/E2 24, E4/E5 31, E4/W4 and W4/E5 20, all other
  pairs 2, i.e. after the common 66, 5).
- Model per rule and cell (same 8 rules, 10 cells): one deck, pools and seed; all nine panels start from the same
  state at c1 (frame c1, c0 external); plaintexts are independent Kalevala excerpts of the eye payload lengths except:
  all nine share their first two letters; E2 = E1 to c24; W1 = E1 to c49 with 4-letter edits at c25 and c33; W4 = E4
  to c20; E5 = E4 to c31 with a 4-letter edit at c21 and a 1-letter edit at c28 (edit law as above). Seed 758008,
  2,000 packets per (rule, cell); packets with a doubled singleton letter are redrawn.
- p = (1 + #packets with E ≤ E_eye) / (n + 1) (too few coincidences for the rule). Corrected p = max over the 10
  cells. **Rule excluded by crosstalk iff corrected p < 0.001.** Descriptive scale: 2,000 uniform no-double label
  packets of the eye lengths (seed 758009).
- Extra assumptions: one common state for all nine bodies (W679), and plaintexts outside the copied spans unrelated
  at aligned clocks. If the groups used different states or keys, or the texts were related at aligned clocks, this
  supplement says nothing.

**Assumptions the conclusion depends on (stated now).** Pools are disjoint and fixed for the whole text and shared by
both panels; the forks are aligned same-length substitutions of k ≤ L letters (k unknown, maximised); the four forks
are independent (E1/W1 and E4/E5 are different pairs; within a pair the second fork starts after an exact return,
which under these rules means a merged state, so by the Markov property it starts fresh — this fails if a return
were a chance agreement); Kalevala letter statistics stand in for the plaintext; a random deck and seed stand in for
the real ones. A negative closes only this menu, these allocations and this edit model.

## What was run
Windows 11, Python 3.12.10 (standard library only), at most two worker processes at a time. Data and both Kalevala
books exported from origin/main at 17:59 UTC. Scripts in `scripts/work/W758F/` (they read the repository paths
when placed there):

```sh
python -I scripts/work/W758F/look.py        # the 17:58 pre-note glance at nine equality masks
python -I scripts/work/W758F/checks.py      # checks 1-3 (implementation 2, doubles/decoding, early stop), 123 s
python -I scripts/work/W758F/run.py 20000   # 320 (rule, cell, k) x 20,000 forks + 16,000 calibration packets, 1,280 s
python -I scripts/work/W758F/decide.py      # fixed decision, calibration, summaries, 32 s
python -I scripts/work/W758F/supp.py 2000   # supplement S as fixed, 373 s
python -I scripts/work/W758F/supp2.py 2000  # post-hoc sensitivity with observed opening spans, 400 s
```

* `w758flib.py`: the eight encoders (main implementation), random deck/pool/seed contexts, natural and uniform
  allocations, the edit model, X_Q, the one-sided Clopper–Pearson bound, the Fisher-type bound and the eye fork reader.
* `indep.py`: implementation 2 (closed-form generator powers, float rounding index, set membership, `list.pop` packs,
  rotated-list cursor search), used only by `checks.py`.
* Changes after the note was fixed, none affecting a decision: natural pool sizes are cached; the old code recounted
  the whole book on every trial, so the first run was stopped after 4 minutes, unread, and restarted. The doubled-singleton discard
  is decided on the whole passage, so early stopping cannot change which trials are discarded. Check 3 found the
  first version disagreeing on discards only. The binomial tail sum stops once its terms are negligible; it matches
  the direct sum within 2e-12 on 300 random cases.

## Results
**Checks (all passed before the decision was read).** The eye forks recomputed from the data are (L, Q) = (4, 4),
(4, 13), (4, 3), (1, 3). Implementation 2 matches the main encoders on 2,400/2,400 cases (138,744 glyphs, including
173 impossible-request cases at the same position). Every output has no adjacent doubles and decodes back by pool
lookup. Early stop equals full encoding on 1,600/1,600 trials. Calibration: 0 of 16,000 planted four-fork packets
reach decision p < 0.001, and none even reaches p < 0.05. The smallest 10th percentile of planted p is 0.30, so the
test is very conservative. The control N1 is compatible (p = 1). Discards (doubled one-card letters, mostly in
frequency-weighted pools): 544,478 against 6,400,000 kept, 7.8%.

**Fork-length test (decision as fixed).** Per rule: share of forks back within 4 glyphs (X_4 ≤ 4) after a one-letter
and a four-letter edit, median X_4 after a one-letter edit, share not back within the 40-glyph window (one-letter),
the point "probability of the eyes' pattern" T = Π F_f, and the decision p (minimum–maximum over the 10 cells; the
corrected p is the maximum). Every F_f was maximised at k = 1.

| Rule | ≤4 (k=1) | ≤4 (k=4) | median X_4 (k=1) | not back (k=1) | T (eyes' pattern) | p, min–max | Verdict |
|---|---|---|---|---|---|---|---|
| T1 tape, replacement (W727) | 0.70–0.74 | 0.22–0.34 | 1–2 | 4–8% | 0.15–0.23 | 0.89–0.94 | compatible |
| T2 tape, swap-pop pack (W727) | 0.71–0.75 | 0.24–0.35 | 1–2 | 4–10% | 0.16–0.23 | 0.89–0.95 | compatible |
| T3 restored pack (W758) | 0.13–0.21 | 0.03–0.08 | 16 to >36 | 24–55% | 1.6e-4–9.1e-4 | 0.030–0.090 | compatible (8/10 cells < 0.05) |
| T4 deck cursor | 0.84–0.96 | 0.38–0.59 | 1–2 | 0% | 0.29–0.56 | 0.97–1.00 | compatible |
| T5 private streams (W734) | 0.79–0.90 | 0.25–0.43 | 1 | 0% | 0.15–0.28 | 0.88–0.97 | compatible |
| T6 pause cursor (W711/W743) | 0.71–1.00 | 0.38–0.95 | 1 | 0–21% | 0.25–0.95 | 0.95–1 | compatible |
| T7 bins with redraw (W732-style) | 0.90–0.97 | 0.79–0.94 | 1 | 2–4% | 0.66–0.89 | 1 | compatible |
| N1 fixed bins (control) | 1.00 | 0.94–0.96 | 1 | 0% | 0.94–0.96 | 1 | compatible |

Whole class: not excluded. Core class (T1–T4): not excluded. Per-fork values for T3 (point): F = 0.13–0.21, 0.09–0.12,
0.17–0.34, 0.06–0.14 for the four forks. Its most favourable cells are the even 37-pool ones (p 0.082 / 0.090). For
T5 the fork followed by 13 equal glyphs is the hard one (F = 0.28–0.43): the two changed letters' private streams stay
offset, so the return only lasts until one of those letters recurs. Exclusion at 0.001 needs T < 2.1e-6, i.e. a
geometric-mean per-fork return probability below 0.038. Only a rule that almost never comes back within the eyes'
lengths can be excluded by four forks.
Why the fixed tapes are fast: in T1, T2 and T4 the sequence of drawn cards is fixed by the deck and seed. In W727's
swap-pop pack the pack size at each draw depends only on the draw count, so the letters cannot change it. The letters
only decide where each request stops. Two readers on one tape merge as soon as no card of the next requested pool lies
between them (the Kruskal count), which after a one-letter change usually happens within one or two letters. W758's
restored pack restarts the pack at every request, so the card read at a given generator value depends on how many
draws the request has made, and merging is rare.
Comparison with W758's side note (1 in 25,000): that figure needed agreement to the end of an 80-letter window and was a
point probability. Here only the eyes' own equal runs (3–13 glyphs) must hold, and p is a proper tail bound. T3's point
probability of the eyes' pattern is 1 in 1,100 to 1 in 6,200.

**Supplement S, crosstalk (as fixed).** E_eye = 123 equal (pair, clock) cells out of 3,623 compared. Uniform
no-double labels: mean 43.7, 1st–99th percentile 28–59, P(≥ 123) ≤ 0.0005. Model means (range over the 10 cells) and
corrected lower-tail p: T1 58–147 (1.0), T2 56–142 (1.0), T3 51–132 (1.0), T4 82–184 (0.985), T5 101–170 (0.908),
T6 89–278 (0.967), T7 143–199 (0.336), **N1 253–281 (0.0005 in every cell: excluded)**. Frequency-weighted pools give
far less crosstalk than even pools (T1 58–69 against 115–147).
**Correction (found after the S result).** The fixed span table missed observed shared openings: W2, E3, W3, E4, W4,
E5 share c3–c5, and E3 shares c3–c9 with E4, W4 and E5. 48 of the 123 cells are these openings, which the model
treated as unrelated text. This only inflates E_eye, so it cannot produce a false exclusion. N1's exclusion stands,
since its packets would gain the same 48.
**Post-hoc sensitivity (supp2.py, written after seeing 123).** Every pair's observed common opening is used as its
shared span, and the simulated plaintexts get the same opening tree (all share 2 letters; W2/E3/W3/E4/W4/E5 share 5;
E3/E4/W4/E5 share 9; E4/W4/E5 20; E1/W1/E2 24; plus the E1/W1 and E4/E5 copies with their edits). E_eye = 75 of 3,575
cells. Random labels with the same opening tree: mean 42.9, 1st–99th percentile 26–69, P(≥ 75) = 0.004. Model means:
with frequency-weighted pools T1 55–65, T2 53–63, T3 48–57, T4 78–88, T5 97–111, T6 85–89, T7 138–193; with even pools
92–272; N1 246–274. Even-pool cells predict too many coincidences (lower-tail p ≤ 0.021 for T1/T2, ≤ 0.096 for T3,
≤ 0.0005 for T4–T7). N1 is excluded in every cell. Frequency-weighted T1–T4 and T6 fit (lower-tail p 0.23–0.99,
upper-tail p 0.009–0.79), while T5 (0.018–0.086) and T7 (0.001–0.015) are low. Many of the 75 cells are a few clocks
counted once per panel pair (for example c10, c20, c24, c35, c46/c49, and E4/E5 c38–c40), so the excess rests on
fewer independent events than 75 suggests.

## Limits
- Power: four forks can only exclude rules that come back within the eyes' lengths in under ~4% of forks. The
  calibration found the procedure very conservative. A "compatible" verdict here is weak evidence for nothing; it
  only removes fork length as an argument against these rules.
- Edit model: aligned same-length substitutions of 1–4 consecutive letters taken from Kalevala, with the edit size set
  to its most favourable value per fork. Word-level edits, separated multi-letter edits and non-Kalevala text are not
  modelled. Pools are disjoint, fixed and shared by both panels. Burn-in is 20 letters and the window 40.
- Independence: the four forks are treated as independent. For T5 a return is not a merge (the private streams stay
  offset), so its second E1/W1 fork could be a recurrence of the first rather than a new edit.
- Reading of the eyes: forks of 4 and 1 at E4/E5. Two other readings are not tested: c25–c27 as a chance agreement
  inside one 8-glyph fork, and the later equalities at c35, c38–c40 and c42 as further short forks. The extra forks
  would add power only against slow rules like T3.
- Random decks and Park–Miller seeds, not the dealt deck. W727 already excludes T1/T2 with the dealt deck for every
  start state. Eight rules only; other first-hit variants (per-panel offsets, other refill rules, other generators)
  are not run, though the fixed-tape argument applies to any fixed tape.
- Supplement: assumes one common state for all nine bodies (W679) and unrelated plaintexts outside the shared spans.
  The fixed span table was incomplete (corrected above). The sensitivity and the 75 versus 43 excess are post hoc,
  one comparison chosen after seeing the first count, and the count includes cluster multiplicities. Treat it as a
  lead only.
- No decryption, no fitted key, no gate. Usage stayed at 26–29% of the weekly allowance.

## Next
1. Pre-register a test of the same-clock coincidence excess between unrelated panels (post hoc here: 75 against 43
   for random labels with the same opening tree, p ≈ 0.004). Count distinct coincidence events per clock rather than
   pairs. Use structure-matched nulls (within-panel glyph shuffles that keep the opening tree and no doubles, plus
   random-deck packets), and planted first-hit tapes with frequency-weighted pools as the alternative. If it holds,
   unrelated panels share a quickly re-merging state, which is evidence against independent per-panel keys. About 45 minutes.
2. Add the further E4/E5 and E4/W4 short returns (c24, c35, c38–c40, c42) as a fixed extended reading of the fork
   test. It can at most exclude slow rules like W758's restored pack, not fixed tapes. About 20 minutes.

WORK_SUMMARY id=W758F verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
