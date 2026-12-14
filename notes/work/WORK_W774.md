# W774 — Is E1/W1's 4–4–4 fork an autokey echo? (Claude Opus agent, claude-opus-5-5, 20:05–20:26 UTC)

## Result
- Tested whether a plaintext autokey (the key at each clock reads one or two earlier plaintext letters, plus any
  per-clock key) explains how the eye pairs fork and rejoin. Under such a cipher a changed letter must come back as a
  second burst of changed glyphs exactly j positions later for each tap j, unless a table coincidence hides it.
- E1/W1's 4–4–4 pattern does fit one tap at lag 8 exactly, but the same lag puts the echo of E4/E5's first change on
  three equal glyphs (c29–31) and needs 4 coincidences. Every tap set with taps up to 21 (231 sets, all that E4/E5's
  window can see) needs at least 3 coincidences; planted autokey texts need at most 1 in 99.5–100% of cases.
- Against random rearrangements of the same changed blocks, the eyes' best echo fit is ordinary (menu-corrected
  p = .64); against uniformly scattered changes it is marginal (p = .07), which reflects the blocks being contiguous,
  not their spacing. That comparison is weak (it finds a planted echo only 30–52% of the time), so the exclusion rests
  on the coincidence count. The deal arm (W721 Next 1: linear plaintext autokey on SD and machine ranks of D/D9) has no cell
  that random decks or shuffled alignments do not share. **Verdict NOTHING.**
- What it does not show: taps longer than 21 (E4/E5 cannot see them; taps 25, 26 and 31–40 fit trivially), three or
  more taps, and tables whose coincidences are structured rather than random. Nothing was decoded.

## Test as fixed before running

Written 20:08–20:12 UTC on 2026-12-14 (file saved 20:12:02), before any echo computation on any window. Disclosure: while loading the
data I printed the pairwise equality masks of all aligned pairs (the queue text itself lists E1/W1's and E4/E5's
cells), and by hand I noted that S = {8} puts the echo of E4/E5's c21–24 edit on the equal cells c29–31. No tap set
was scored by code before this protocol was fixed, and nothing below was chosen to favour or disfavour any S.

**Model.** Plaintext autokey with tap set S: the output at clock t is T_t(x[t], key), where key = (x[t-j] for j in S)
plus any per-clock key, and T_t is injective in x[t] for each key (decodable). Two panels share a clock-aligned
plaintext except at edit positions P. Then output t is forced equal when t is not in P ∪ (P+S). A cell in
P ∪ (P+S) whose output is nevertheless equal is a *cancellation* (a table coincidence; about 1/82 each for a random
table, W735/W744). A cell where only x[t] changes is always unequal (injective).

**Windows (rule fixed now).** For each named pair (E1/W1, E4/E5, E1/E2, W1/E2, E4/W4, W4/E5), aligned by raw c (c0 at
index 0): f = first unequal cell after the shared opening; e = last equal cell before the first run of at least 10
consecutive unequal cells at or after f (if that run starts at f, the window is the single cell f). Cells after e are
censored (the pair has parted; any output allowed). Positions before f are in the shared opening (equal outputs).

**Tap-set menu.** Every S ⊆ {1..40} with |S| = 1 or 2: 40 + 780 = **820 tap sets**. The *testable* subset is
S ⊆ {1..21} (231 sets): every tap of S sends the echo of E4/E5's first edit cell (c21) inside its window (e = 42).
S = ∅ (memory 0) is reported as a baseline only.

**Edit positions.** P is any set of plaintext positions in 1..e (not restricted to contiguous word edits; positions
before f are allowed but each costs a cancellation, because its own output is equal).

**Cancellation count.** c_w(S) = min over P of |{t in 1..e : t in P ∪ (P+S), observed equal}|, subject to every
observed unequal cell in f..e lying in P ∪ (P+S). Computed by exact branch and bound (branch on the covering edit of
the lowest uncovered unequal cell: t, t-j1 or t-j2). Joint c(S) = sum over the six windows.

**Statistic and menu correction.** Per S, p_S = (1 + #{null replicates with c(S) ≤ c_eye(S)}) / (N + 1). Menu-corrected
p = min-p over all 820 S (Westfall-Young): (1 + #{replicates r with min_S p_S(r) ≤ min_S p_S(eye)}) / (N + 1), where
p_S(r) is computed against the same N replicates. Also reported: the ranker's literal rate, the share of replicates
whose min_S c(S) ≤ the eyes' min_S c(S).

**Nulls.** The statistic counts only equal/unequal cells, so glyph relabelling and random decks cannot change it: the
8 relabelled-glyph and 8 random-deck packets (batch 47 definitions, Random(774)) are run through the same window and
echo code as code checks only (must reproduce the eye numbers exactly).
- N1, uniform masks (the queue's "Null B" sense): per window, same window, cell f unequal, the other unequal cells
  placed uniformly among the remaining cells. 9,999 replicates, windows independent.
- N2, same shapes: per window, keep the multiset of unequal-run lengths and of equal-run lengths, shuffle each order
  independently, interleave starting with an unequal run at f (the last run stays equal where the window ends equal).
  9,999 replicates. This is the sharp null for "the 4–4–4 spacing is structured".
- N3, memory-0 plants: 2,000 bilingual packets (1,000 EN27 + 1,000 FI30 Kalevala, conventions of the batch 46 header).
  Per window, two word-like edits: the first of k1 = 1..4 letters at f (resampled until x[f] changes), the second of
  k2 = 1..4 letters starting uniformly in f+k1+1..e (none if no room); each edit copies a same-length span from a
  random other place in the text, so letters may coincide. Memory-0 output: unequal exactly where letters differ.
  Descriptive (unequal counts differ from the eyes).

**Power (fixed now).** 200 plants with S = {8} and 200 with S = {3, 11} (half EN27, half FI30), same edit model and
window geometry, encrypted through a random per-clock table (a changed key gives an independent output, equal with
probability 1/83). Required: the true S has c ≤ 1 (the LEAD allowance) in at least 95% of plants. The queue asked for
c = 0 in 95%; that rate is reported too, but a 31-cell window with up to 16 echo cells has an expected 1/83 coincidence
per changed-key cell, so c = 0 in 95% is not reachable even for a perfect test; the allowance-matched gate is used.
Also reported: the share of plants whose menu-corrected p ≤ 0.01 against N2 (detection) and whose best S is the true S.
If the power gate fails, the verdict is UNCLEAR whatever the eyes show.

**Deal arm (c), W721 Next 1.** Linear plaintext autokey y = x + Σ_{j∈S} g_j x[t-j] + k_t over Z/82, with y the rank
read by one of W721's 12 rules (SD c1/c3 and the W701 machine F2/F3 × U0/U1, on D9 and D), k constant or per clock,
and W721's 28 copy hypotheses (E1/W1 literal runs and the 18 atlas passages). Inside a copy, at an aligned pair whose
taps all fall inside the copy (copy pairs at c-1..c-m, with E1/W1's shared opening c1–24 counted as copy for the
literal runs), y_A - y_B = k_A - k_B for any g. Constant key: interior ranks must be equal. Per-clock key: every closed
path of interior clock comparisons must sum to zero mod 82 (weighted union-find). Statistic: m* = the smallest maximum
tap m in 0..40 at which the interior equations are consistent (m = 0 is W721's L = 0). Nulls: W721's 99 random head
decks (Random(721)) and 99 shuffled alignments per cell (seed "7210|deck|rule|hypothesis", W721's shuffled_pairs).
A *surviving cell the nulls do not share*: eye consistent at m* with at least 3 independent checks there, and the eye
m* strictly below all 198 null m*. Soundness check: synthetic rank streams built to satisfy a copy at m_true must give
m* ≤ m_true; top reads (rule failure) make a cell REJECTED, as in W721.

**Decision (fixed now).**
- LEAD: some S has joint c_eye(S) ≤ 1, the menu-corrected p ≤ 0.01 against both N1 and N2, the power gate passes, and
  (c) has a surviving cell at m = max(S) that the nulls do not share.
- NOTHING: every testable S needs c_eye(S) ≥ 3, the menu-corrected p against N2 is above 0.05, and (c) has no
  surviving cell that the nulls do not share.
- Otherwise UNCLEAR.
- If some S fits (c ≤ 1): report every optimal P (the forced plaintext-change positions), and whether a same-clock
  count (W765/W769) could then test the per-clock key and the deal. Decode nothing that is not forced. No fitted
  recovery, no gate run.

## What was run

Scripts are in `scripts/work/W774/` (Python 3 with numpy; the branch and bound is C, compiled with the installed
clang; no installation). Run from the repository root; outputs go to `generated/work_W774/` (W774_OUT):

```sh
clang -O2 -o generated/work_W774/echo.exe scripts/work/W774/echo.c     # exact echo accounting (C)
python -I scripts/work/W774/echo_run.py checks    # windows, relabelled packets, C vs Python vs brute force
python -I scripts/work/W774/echo_run.py eyes      # 820 tap sets x 6 windows on the eyes
python -I scripts/work/W774/echo_run.py nulls     # N1, N2 (9,999 each), N3 (2,000), 400 power plants, ~30 s
python -I scripts/work/W774/echo_run.py analyze   # min-p, power gate -> analysis.json
python -I scripts/work/W774/echo_run.py power2    # added control: count-matched nulls per plant
python -I scripts/work/W774/deal_run.py soundness # deal arm: planted copies must give m* <= m_true
python -I scripts/work/W774/deal_run.py eyes      # 672 eye cells
python -I scripts/work/W774/deal_run.py decks     # 99 random head decks (W721 seed 721)
python -I scripts/work/W774/deal_run.py shuffle   # 99 shuffled alignments per cell (W721 seeds)
python -I scripts/work/W774/deal_analyze.py       # survivors vs the 198 nulls per cell
```

- `w774lib.py`: windows, menu, an independent Python branch and bound (top-down instead of bottom-up), an exhaustive
  check for tiny windows, the nulls and the plants. `echo.c`: the fast exact branch and bound used for all counts.
- The deal arm imports `scripts/work/W721/w721lib.py` and `controls.py` unchanged (deal, 12 rank rules, 28
  hypotheses, random head decks, shuffled alignments).
- Inputs were exported from origin/main by exact path; messages.json was cross-checked label by label against
  trigrams.csv (all 1,036 labels agree; W721's deal assertions pass).
- At most two processes ran at once; all were own Python/C processes and all have exited.
- Bulk arrays (joint counts per replicate, 21 MB) stay in `generated/work_W774/` with SHA-256 in
  `results/work/W774/manifest.json`.

## Results

**Windows (rule as fixed).**

| pair | window | unequal cells |
|---|---|---|
| E1/W1 | c25–55 | 25–28, 33–36, 50–54 (13) |
| E4/E5 | c21–42 | 21–24, 28, 32–34, 36–37, 41 (11) |
| E1/E2, W1/E2 | c25 only (parted at once) | 25 |
| E4/W4 | c21–24 | 21–23 |
| W4/E5 | c21–22 | 21 |

The windows match the ranker's E1/W1 c25–55 and E4/E5 c21–42. Any parting run length from 6 to 20 gives the same
windows. E1/E2 and W1/E2 are trivial (0 for every S).

**Code checks (all passed before the eye counts).** Exhaustive enumeration of every edit set agrees with the Python
branch and bound on 300 tiny random windows (0 mismatches). The C solver agrees with the Python route on 4,720
mid-size random cases and on all 4,920 eye window/tap-set values (0 mismatches). The 8 relabelled-glyph packets give
identical windows (8/8); the 8 random-deck packets keep the glyphs, so their windows are identical by construction.
The statistic sees only equal and unequal cells, so neither null can change it.

**Eyes: cancellations per tap set (joint over the six windows).**

| tap set S | E1/W1 | E4/E5 | E4/W4 | W4/E5 | joint |
|---|---:|---:|---:|---:|---:|
| {8} (the ranker's) | **0** | **4** | 0 | 0 | 4 |
| {1} | 0 | 2 | 0 | 1 | 3 |
| {2} | 0 | 2 | 1 | 0 | 3 |
| {1, 2} | 0 | 4 | 0 | 1 | 5 |
| {2, 11} | 3 | 1 | 1 | 0 | 5 |
| {3, 11} | 4 | 2 | 1 | 0 | 7 |
| {13, 21} | 4 | 2 | 0 | 0 | 6 |
| {4}, {12}, {16} | 5, 8, 5 | 4, 2, 3 | 0 | 0 | 9, 10, 8 |
| {25} | 0 | 0 | 0 | 0 | 0 |

- **S = {8}** explains E1/W1 with one forced edit set, P = {25–28, 50–54}: the c33–36 block is exactly the echo of
  c25–28, and the echo of c50–54 falls after the parting. On E4/E5 it needs 4 coincidences in each of its 24 optimal
  edit sets; the usual one cancels the echoes of c21–23 on the equal glyphs c29–31 and the echo of c34 on c42.
- **Testable tap sets (all taps ≤ 21, 231 sets):** minimum joint 3 (S = {1} and {2}); 2 sets need 3, 7 need 4, the
  rest 5–16. So every testable S needs at least 3 coincidences.
- **All 820 sets:** 78 sets need 0, 73 need 1 and 16 need 2. All 167 of them use only taps ≥ 22 (largest tap ≥ 23),
  where E4/E5's echoes fall after its parting; the 0-cancellation sets are {25}, {26}, {31}..{40} and pairs among
  those taps. S = {25} turns E1/W1's c50–53 into an echo of c25–28; this is a post-hoc curiosity, and every null
  replicate also has some 0-cancellation set.

**Nulls and menu correction.**

| null | share with some S at 0 (ranker's literal rate) | share with every testable S ≥ 3 | corrected min-p, all 820 | corrected min-p, testable | eyes' best S there | p_S for {8} |
|---|---:|---:|---:|---:|---|---:|
| N1 uniform positions | 1.000 | .488 | .073 | .063 | {1, 2} (c = 5, p_S = .0011) | .099 |
| N2 same shapes | 1.000 | .510 | **.638** | .578 | {13, 21} (c = 6, p_S = .019) | .125 |
| N3 memory-0 plants | 1.000 | .084 | .532 | .904 | {25, 26} (c = 0, p_S = .020) | .206 |

- The ranker's literal statistic is uninformative: some long tap set fits every null mask with 0 cancellations.
- Against N1 the eyes lean slightly towards short taps {1, 2}: contiguous blocks of changes look like one- or
  two-step smears. N2 keeps the blocks and moves them, and then nothing remains (p = .64). The 4–4–4 spacing at lag 8
  is not special among rearrangements of the same blocks (p_S{8} = .125).
- "Every testable S needs ≥ 3" holds for about half of the random masks, so it is not a property of the eyes; it is
  what an echo cipher would almost never produce (below).

**Power (fixed gate) and detection.**

| planted S | true S c = 0 | true S c ≤ 1 (gate ≥ 95%) | detected vs N1 / N2 (eye-matched) | detected vs own-shape null (added) |
|---|---:|---:|---:|---:|
| {8} | 94.5% | **100%** | 98.5% / 99% | 30% (40% at p ≤ .05) |
| {3, 11} | 83.5% | **99.5%** | 100% / 100% | 52% (55%) |
| memory 0 (N3 sample) | — | — | — | 0% (2%) |

- The power gate passes. The queue's stricter c = 0 in 95% is narrowly missed for {8} (94.5%) and clearly for {3, 11}
  (83.5%), as expected from 1/83 coincidences on up to 16 echo cells.
- The detection rates against N1/N2 are inflated: plants carry fewer changed cells than the eye-matched nulls, so they
  look "significant" partly by count. The added control compares each plant with 499 rearrangements of its own blocks
  (Random(7744); 100 plants per row). Matched for counts, the min-p route detects a true echo only 30–52% of the time
  and raises no false alarm on memory-0 plants (0/100 at .01, 2/100 at .05). So the N2 comparison alone is a weak
  test. The exclusion rests on the cancellation count instead: all 200 echo plants in this sample have a testable S
  with c ≤ 1 (and the true S has c ≤ 1 in 399 of the 400 gate plants), while the eyes need ≥ 3 for every testable S.

**Deal arm (W721 Next 1).**
- Soundness: 400 synthetic copies with a planted maximum tap 0/1/3/8 and constant or per-clock keys give
  m* ≤ m_true in 400/400.
- Eyes: all 672 cells evaluated, no top reads. With a constant key, every atlas passage is consistent only once the
  maximum tap reaches 25 (P01) to over 40 (P09–17, P06–17 groups), i.e. when no interior pair is left (0 checks). With a per-clock key, single passages
  have no closed path (0 checks, uninformative); groups need maximum taps 15 (P01–05), 26 (P06–08) and 33 (P09–17,
  P06–17), again with 0 checks left.
- The literal runs R13 and R13+R4 are consistent at m* = 0 (SD, U0) or 1 (U1) with 12–17 checks, but random decks do
  the same (m* 0–1), so no cell beats its nulls.
- **Survivors that the nulls do not share: 0 of 672.** Random decks match the eye m* within one step in every group
  (median eye percentile .50–.73).
- Conditional exclusion, like W721's: with these readers and decks, the atlas passages cannot be exact copies under a
  linear plaintext autokey with maximum tap below 25 to over 40 (constant key) or 15–33 (per-clock key, groups). Random decks
  fail the same way, so this says nothing distinctive about the eyes.

**Decision.** NOTHING clause 1 (every testable S ≥ 3): yes, minimum 3. Clause 2 (N2 corrected p > .05): yes, .638.
Clause 3 (no deal survivor): yes, 0 of 672. Power gate passed. **Verdict NOTHING.**

**Forced consequences.** No S fits everything, so nothing is forced. For the record, S = {8} on E1/W1 alone forces
plaintext changes at exactly c25–28 and c50–54 (unique optimum), but E4/E5 then needs 4 coincidences. Because no S
fits, the same-clock count was not run for a fitted S. For reference (computed on the Kalevala texts): a one-tap
autokey with a per-clock random table makes two unrelated panels print the same glyph at the same clock whenever
their letter pairs (x[t], x[t−j]) coincide, plus 1/83 otherwise. The pair coincidence is .0063 (EN27) and .0081
(FI30) at lag 8 and .0063/.0101 at lag 25, so the predicted rate is 1.5–1.8 times the uniform rate. This is a
same-clock glyph test that still applies to the long taps the forks cannot see.

## Limits
- Exclusion scope: plaintext autokey with 1 or 2 taps, all taps ≤ 21, any per-clock key, substitution edits (letters
  stay clock-aligned) and a table whose coincidences behave like random (about 1/82 each). Under these premises every
  such S needs ≥ 3 coincidences on the eyes, while planted texts need ≤ 1 in ≥ 99.5%.
- Not tested: taps 22–40 (E4/E5 cannot see them; many fit trivially), three or more taps, insertions or deletions
  (which shift the clock alignment), and structured tables. In a group (linear) autokey y = x + g·x[t−8] + k, any mask
  can be met by choosing the plaintext differences, but E4/E5 would then need plaintext differences at 18 of its 22
  cells that repeat each other at lag 8 (δ[t] = −g·δ[t−8] at every equal cell), a coincidence about 1/27 per cell for
  real text, not a local edit.
- The windows treat each pair separately; consistency across the E1/W1/E2 and E4/W4/E5 triples is not imposed (that
  can only make fits harder).
- The windows' end rule (parting at 10 consecutive unequal cells) is a convention; any value 6–20 gives the same
  windows.
- I saw the pairwise equality masks while loading the data, before fixing the protocol (the queue text lists them
  too), and noted by hand that S = {8} hits c29–31 on E4/E5. No tap set was scored by code before the protocol was
  saved (20:12 UTC); the eye counts ran at 20:17 UTC.
- The power control "detected vs own-shape null" was added after the first analysis showed the count confound. It
  does not change the fixed decision; it only qualifies the detection rates.
- The deal arm uses W721's 12 rank rules, 2 decks and 28 copy hypotheses only, and the copy premise itself.
- Usage stayed at 32–33% of the weekly allowance at every check; the run did not stop at the cap.

## Next
1. Same-clock glyph count for long single taps (22–40), which the forks cannot test: a one-tap autokey with a
   per-clock table predicts 1.5–1.8 times the uniform rate of same-clock glyph equalities between unrelated panels.
   That is close to W758F's post-hoc 75 vs 43 (1.74). Fix the prediction per tap on planted Kalevala text, then compare
   with the eyes using W758F's opening-tree nulls and W771's offset result. Through SD ranks, W765's count (eyes 51–56
   equal ranks vs a random-deck mean of 58) already argues against such an excess, so the open case is a per-clock
   table that prints glyphs directly (about 40 minutes).
2. Joint triple windows (E1/W1/E2 and E4/W4/E5 sharing one plaintext per panel) for three-tap sets up to 21, to close
   |S| = 3 at the same cost per S (about 45 minutes).

WORK_SUMMARY id=W774 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
