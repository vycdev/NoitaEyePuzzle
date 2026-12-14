# W721 — Can one feedback rule preserve the repeated passages? (Claude Opus agent, claude-opus-5-5, 11:15–11:44 UTC)

## Result
- Tested whether one shared running key plus a linear feedback of earlier deck ranks could make the repeated passages
  exact plaintext copies. The feedback could have any coefficients and any memory length. The key was either constant
  or one digit per clock. The passages were the E1/W1 literal runs and the 18 atlas isomorph pairs, alone and in
  groups. Ranks came from 12 rules: stable deletion, and W701's swap-to-top machine with and without rotation, on D9
  and D. That makes 672 cells, solved exactly over Z/82.
- **No rule survives.** Wherever the copy equations can be solved, they become solvable at the memory length where
  the number of unknown coefficients catches up with the number of equations. Random decks and shuffled alignments
  behave the same way: the eye sits at the null median. The best eye cell has chance 10^-3.8, the best of 89,876 null
  cells 10^-4.1, and the fixed rule needed 10^-6. With no surviving rule, nothing was decoded.
- **Exclusions.** These are conditional on the rank rule, the deck and the premise that the passages are copies.
  - With a constant key or no key, the P01–P05 group and the P06–P17 group cannot be copies at any memory length.
    Neither can either group together with the literal runs, under all 12 rank rules.
  - With a per-clock shared key, the groups need at least 33–63 feedback taps, or 50–80 with the literal runs. That is
    about as long as the passages themselves. Planted copies made with 1–8 taps are recovered at exactly their true
    length.
- The E1/W1 runs alone are automatically consistent with no feedback under stable deletion and the non-rotating
  machine. The rotating machine needs 13–17 taps. W709's cumulative index sums reproduce exactly: 79 on D9, 62 on D.
- **What this does not show:** that the passages are copies. It also says nothing about nonlinear feedback, panel-
  dependent keys, other decks or rank rules, or plaintext-fed autokey. Plaintext-fed autokey is equivalent to
  full-length taps with a per-clock key, so it stays open.

## Test as fixed before running

The protocol was written 11:17–11:24 UTC on 2026-12-14, before any solver call on the eye data. Only data loading,
the deal replay and the published facts below were used. Queue spec: `notes/work/IDEA_QUEUE.md`, batch 40, W721. It
builds on W707 (Park-Miller feedback on the E1/W1 rejoin) and W709 (book-index feedback, with a post-hoc cumulative
index mismatch of 79/62). It also uses W683 H (conditional passage copies) and W679 (common start, with the dealt card
outside the state).

**Inputs.**
- `data/derived/messages.json` in E1 W1 E2 W2 E3 W3 E4 W4 E5 order, cross-checked label by label against the
  `data/derived/trigrams.csv` digits. c0 is the dealt card and stays external.
- The deal: start from S = 234899046 with p = 2^31-1. Advance by 16807 before each draw,
  R(n) = floor(((n-1)s + floor(p/2))/p), and swap i with R(i+1) for i = 82 down.
- B = D9 (9 swaps, state 1465118639) or D (82 swaps, state 278659395). Both deal c0 from slots 74..82. The singleton
  stop changes only the stream, not the deck, so here it is the same as D.
- Passages: `results/eye_passage_context_atlas_20261029/ATLAS.json` (body offset + 1 = c), checked against the note's
  table.

**Rank rules y (12).** The deck is reset per panel, with a common start (W679).
- SD is the stable-deletion index: the position of c in B with the preceding glyph removed. At the first event the
  removed glyph is B[0] at c1, or 5 at c3. Frames c1 and c3.
- M is the W701 machine (`scripts/work/W701/w701lib.py`): r = slot of c and y = r-1. A read of slot 0 is rejected: the
  rule fails for that panel from that clock on, and a cell that touches such an event is REJECTED, not contradicted.
  Then swap slots 0 and r; U1 also rotates slots 1..82 left by r. F2 starts at c3 with 5 swapped into slot 0; F3
  starts at c1 with B untouched.
- That gives 2 decks x (2 SD frames + 2 frames x 2 updates) = 12 rules.

**Feedback family.**
- The rule is x[t] = y[t] + sum_{j=1..L} h[j] y[t-j] + k[t] mod 82. t is the zero-based payload clock, and every y
  before the payload counts as zero.
- h is arbitrary and shared by all panels. k is either constant, which cancels in every comparison, or one arbitrary
  digit per clock shared by all panels.
- Each letter has one fixed x, so a copy hypothesis forces equal x on aligned events.
- L ranges over 0 .. longest payload - 1 (135 at c1, 133 at c3). A tap h[j] reaching back before the first involved
  clock multiplies only zeros.

**Copy hypotheses (28).**
- R13 = E1/W1 c37..49, and R13+R4 = that plus c29..32.
- P01-05, P06-08, P09-17 and P06-17 jointly; each of P01..P18 alone; and each of those four groups plus R13+R4.
- Events are merged into equality classes (union-find), which removes repeated and transitive pairs. Each class gives
  (size-1) spanning-tree comparisons.
- Menu: 12 rank rules x 2 k modes x 28 hypotheses = **672 cells**.

**Closed-path statistic.**
- Each comparison is an edge between payload clocks tA and tB, carrying the equation
  k[tA] - k[tB] + sum_j h[j](yA[tA-j] - yB[tB-j]) = yB[tB] - yA[tA].
- In clock mode the k digits are eliminated with a spanning forest of the clock graph. Every non-tree edge (a closed
  path, including an equal-clock self-loop) then gives one equation in h alone. In constant mode every comparison is
  such an equation.
- The system is solved over GF(2) and GF(41) separately (Z/82 = Z/2 x Z/41).
- Statistic: **L\* = the minimum L with a solution mod 82** (the larger of the two prime minima), or *none* if the
  system is inconsistent at the largest L.
- Also reported: rows, rank, clock nodes and cycle rows, and checks_p = (distinct nonzero rows at L\*) - rank_p. That
  is the number of independent relations the data satisfy without being forced to by the dimension count.

**Matched nulls (descriptive, fixed in advance).**
- (a) 99 random decks: uniform permutations of B[:74] with B[74:] fixed, from Python Random(721). D9 and D have the
  same null distribution, so the same 99 decks serve both.
- (b) 99 shuffled passage alignments on the real deck. All of a body's windows in the hypothesis move by one shift
  chosen for that body: uniform, keeping the windows inside the payload, and not all shifts equal. This keeps the
  overlap structure within each body. Random(7210) was named; the run seeds one Random per cell with the string
  "7210|deck|rule|hypothesis".

**Decision rules.**
1. Exclusion: L\* = none excludes that copy hypothesis for every memory length under that rank rule and k mode. L\* > 0
   excludes memory lengths below L\*. Both are conditional on the rank rule, the deck and the copy hypothesis. There is
   no claim that isomorphic glyphs imply copied text.
2. A surviving rule worth decoding (a lead) needs three things: L\* exists; chance = 41^-checks41 x 2^-checks2 at L\*
   is at most 1e-6; and the eye L\* is strictly below every one of the 198 null L\* values for that cell. A consistent
   cell that misses this is compatible only through the dimension count, not a surviving rule.
3. For a lead: take the solution at L\* and report its dimension. Decode x for all nine panels with constant k; one
   fixed x per letter needs at most 37 distinct x values per body. Then read the output and check exact re-encryption
   with the forward encoder.
4. W709 check, reported as an index comparison only. Use SD with every past coefficient equal to one, so x is the
   cumulative index sum. The E1/W1 decoders then agree on c38..49 only if sum_{c=25..37}(yE - yW) = 0 mod 82. This
   is computed by direct prefix sums.

**Qualification before the eye run.**
- (i) Exhaustive tiny checks: modulus 6 and 10 (composite), L <= 2, up to 3 clocks. Brute force over all h and k is
  compared with the CRT of the two prime solvers, including inconsistent cycles constructed on purpose.
- (ii) Planted EN27 and FI30 encodings from the Kalevala texts (NFC uppercase, other characters collapsed to one
  space, Random(721)):
  - The nine bodies at eye lengths, with the eye's opening equalities and the hypothesis' copies imposed on the
    plaintext.
  - A random injective letter -> x map, random h with L_true in {1, 3, 8}, and k constant or per clock.
  - Encrypted forward with D under each of the 6 rank-rule types.
  - Required: L\* <= L_true in every true-alignment case. This is the soundness check, and any failure stops the run as
    a bug.
  - Reported: how often the true alignment meets the lead's chance rule (power), and how often 5 shuffled alignments
    of the same planted ciphertext reach L\* <= L_true (specificity).
- (iii) Every eye boundary (L\* and L\*-1, or the largest L for none) is re-decided by an independent pure-Python rank
  comparison with explicit clock columns. Every *none* gets a contradiction certificate u (u.A = 0, u.b != 0 mod p),
  verified separately.

## What was run

Scripts are in `scripts/work/W721/`. They use Python 3 with numpy and need no installation. Run them from the
repository root; outputs go to `generated/work_W721/` (override with `W721_ROOT`/`W721_OUT`):

```sh
python -I scripts/work/W721/controls.py        # tiny exhaustive + 360 planted cases, ~25 s
python -I scripts/work/W721/null.py decks      # 99 random head decks, ~200 s
python -I scripts/work/W721/null.py shuffle    # 99 shuffled alignments per cell, ~350 s
python -I scripts/work/W721/eye.py             # 672 eye cells + W709 cumulative check, ~80 s
python -I scripts/work/W721/analyze.py         # decision rules, analysis.json
```

- `w721lib.py` holds the deal, both rank rules with forward encoders, the hypotheses, the union-find classes, the
  clock spanning forest, the incremental solver (the first L where the right-hand side falls in the span), the full
  rank, the certificates and the explicit-column route.
- At most two processes ran at a time.
- The whole pipeline was replayed from a fresh export of the origin/main inputs with the final, repository-relative
  scripts. The JSON/CSV cross-check and the deal checks are asserted at the start of the eye run: all 1,036 labels
  agree, there are no doubles, and the states are 1465118639 and 278659395.
- Compact outputs are in `results/work/W721/`: `eye.json`, `analysis.json`, `controls.json` and
  the two null files.

## Results

**Qualification passed before the eye run.**
- Tiny exhaustive checks: 400/400 cases agree between brute force over Z/6 and Z/10 and the prime solvers (197
  consistent, 203 not). The explicit-clock-column route agrees at every L in 400/400. The constructed inconsistent
  cycle is detected over both primes.
- Planted: 360 cases (6 rank-rule types x EN/FI x L_true 1/3/8 x 2 k modes x 5 hypotheses), with 0 soundness failures.
  On every multi-pair hypothesis L\* equals L_true exactly (288/288).

| planted hypothesis | k mode | true alignment meets chance <= 1e-6 | shuffled alignments with L\* <= L_true |
|---|---|---:|---:|
| R13+R4 | const / clock | 33/36, 33/36 | 0/180, 180/180 |
| P01-05 | const / clock | 36/36, 36/36 | 0/180, 5/180 |
| P09-17 | const / clock | 35/36, 36/36 | 0/180, 91/180 |
| P06-17+R | const / clock | 36/36, 36/36 | 0/180, 2/180 |
| P11 (single pair) | const / clock | 32/36, 0/36 | 0/180, 177/180 |

The test therefore has power: a true copy under a short feedback rule gives L\* = L_true with chance values of
10^-12 to 10^-165.

There are two blind spots. In clock mode, a single shifted pair has no closed path at all, so it is uninformative (L\*
= 0). Shuffling bodies independently also breaks the equal-clock self-loops of the literal runs, so those shuffles are
trivially consistent. The chance rule is what guards those cases.

**Eye: 672 cells, all verified.**
- No top read occurs anywhere, so no cell is REJECTED.
- Every boundary was re-decided by the independent explicit-column route.
- All 60 *none* cells carry verified certificates, involving 25–98 rows: 52 are inconsistent over both primes, 6 over
  GF(2) only and 2 over GF(41) only.
- **Leads: 0.** One cell, D / M-F3U1 / constant k / P17 alone, has L\* = 26 for 28 rows, below all 198 nulls. Its
  chance is only 10^-3.83, against the required 10^-6. Post hoc, it does not extend: P16 overlaps it in 27 of its 28
  aligned pairs and needs L\* = 28 under the same rule.
- In the null cells, 6 of 89,876 reach chance <= 10^-3.8 and none reach 10^-6 (best 10^-4.13).

Per hypothesis, the table gives the range over the 12 rank rules. "rows" counts comparisons in constant mode and
cycle rows in clock mode. The null columns give the range of L\*, with the fraction *none* in brackets.

| hypothesis | mode | rows | eye L\* | random-deck null | shuffled-alignment null | eye percentile (median cell) |
|---|---|---:|---|---|---|---:|
| R13 | const | 13 | 0 (SD, U0) / 13–14 (U1) | 0–22 | 12–26 | 0.50 |
| R13+R4 | const | 17 | 0 / 17 | 0–22 (1% none) | 15–25 | 0.50 |
| P01-05 | const | 105 | none x12 | none 100% | 104–112 (84% none) | – |
| P06-08 | const | 84 | 84–88 | 83–92 | 83–92 (20% none) | 0.59 |
| P09-17 | const | 86 | 86–88 | 85–95 | 85–95 (23% none) | 0.70 |
| P06-17 | const | 114 | none x12 | none 100% | 113–119 (80% none) | – |
| single pairs P01–P18 | const | 25–34 | 25–40, about equal to rows | rows-1 to rows+14 | same | 0.65–0.90 |
| P01-05+R | const | 122 | none x12 | none 100% | none 100% | – |
| P06-08+R | const | 101 | none x9, 101 x3 | 77% none | 52% none | 0.39 |
| P09-17+R | const | 103 | 103–108, none x1 | 6% none | 60% none | 0.44 |
| P06-17+R | const | 131 | none x12 | none 100% | 99% none | – |
| R13 / R13+R4 | clock | 13 / 17 | same as const | same | 0 (loops broken) | 0.89 |
| P01-05 | clock | 38 (68 clocks) | 38–44 | 37–45 | 0–49 | 0.71 |
| P06-08 | clock | 45 (40 clocks) | 45–46 | 44–52 | 0–52 | 0.81 |
| P09-17 | clock | 33 (54 clocks) | 33–35 | 31–42 | 0–46 | 0.77 |
| P06-17 | clock | 61 (54 clocks) | 61–63 | 60–68 | 0–66 | 0.87 |
| single pairs | clock | 0 | 0 | 0 | 0–42 | – |
| P01-05+R | clock | 55 | 55–58 | 54–61 | 12–67 | 0.72 |
| P06-08+R | clock | 62 | 62–63 | 61–73 | 0–56 | 0.78 |
| P09-17+R | clock | 50 | 50–52 | 49–65 | 0–56 | 0.84 |
| P06-17+R | clock | 78 | 78–80, none x2 (D, SD c1/c3) | 77–80 (20% none) | 2–79 | 0.79 |

The pattern is uniform: eye L\* is at or just above the number of independent equations. The data satisfy no linear
relation beyond what the dimension count forces, exactly like random decks.

The constant-key exclusions (P01-05, P06-17 and all four groups with the literal runs) are real exclusions of the copy
premise under that family. Planted true copies pass them 72/72. The random-deck nulls fail them too, though, so they
are not evidence of anything distinctive about the eyes.

**W709 cumulative index check (index comparison only).**
- With SD and every coefficient one, the E1/W1 prefix sum of yE - yW from c25 is fixed at 79 (D9) and 62 (D) from c36
  through c49, in both frames. It passes through 22 over c28..32.
- yE = yW at all of c38..49. The run therefore cannot share a cumulative state, reproducing W709. Different indices
  could still spell one letter.

## Limits
- Each conclusion is conditional on the rank rule (12 named rules), the two decks, the zero prehistory, one key
  shared by all panels per clock (or constant), and the copy premise itself. A key digit that depends on the panel, or
  nonlinear feedback, is untested.
- A clock-mode result excludes only feedback shorter than L\*. Plaintext-fed linear autokey corresponds to taps as long
  as the history plus a per-clock key, so it is compatible with every clock-mode result here.
- Single shifted pairs are uninformative in clock mode (no closed path). Shuffled alignments of the literal runs break
  their equal-clock loops, so that null is trivially consistent in clock mode.
- The chance figure is a dimension heuristic, 41^-checks x 2^-checks2, which assumes a random right-hand side. The
  empirical nulls are the calibration: 89,876 null cells, best 10^-4.13.
- No fitted key was decoded, because nothing survived the fixed rule. No gate credit is claimed.
- Usage stayed at 11% of the weekly allowance at every check; the run did not stop at the cap.

## Next
1. Plaintext-fed linear autokey with a short filter, y = x + sum_{j<=Lg} g[j] x[t-j] + k[t]. Inside a copy, once Lg
   positions are covered, rank differences must equal key differences. Every closed path of clock comparisons must
   then have a zero rank-difference sum; with a constant key, aligned ranks must simply be equal. This is an exact,
   cheap test of the case left open above (about 30 minutes).
2. Add one free key digit per panel, k[panel] + k[t], to this solver and rerun the group hypotheses. That costs one
   unknown per panel and closes the panel-offset loophole (about 20 minutes).

WORK_SUMMARY id=W721 verdict=NOTHING readable=no gate=none eye_data=yes minutes=29
