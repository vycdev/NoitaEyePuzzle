# Gather 2236 — how many swaps make a deck uniform: the published mixing times at n = 83

Lane 3, step 2236. Clock: start `2026-12-01 23:04:40 UTC` (`date -u`), task limit 3 h of measured wall
clock with a 120-minute reading floor. This is a **reading** step: no test was run, no shuffle was
simulated, no statistic was computed on the eyes, nothing was fitted or rendered. The only computation
below is arithmetic on a source's own formula or elementary combinatorics (ball counts, coupon means),
labelled "arithmetic" wherever it appears; the single exact evaluation of a published formula — the
riffle TV at n = 83 from LPW Remark 8.14 — is flagged and validated in §2.

Scope. The question is: at n = 83, how many random transpositions, top-to-random moves,
random-to-random moves or riffle shuffles does the published literature say are needed before the deck
is indistinguishable from uniform; what does each result say about specific observables after k moves;
and how do the two community deck statements recorded in [GATHER_2233](GATHER_2233.md) sit against those
thresholds. Every number keeps its source's own n, its walk and its notion of distance beside it.

**Answer in brief.** At n = 83 the published total-variation thresholds are ≈183 random transpositions
(Diaconis–Shahshahani 1981), ≈367 top-to-random moves, ≈244 random-to-random moves, and 9.56 riffle
shuffles (Bayer–Diaconis 1992; 12.75 in separation). Five transpositions leave 73.6 of 83 cards fixed on
average and a parity bias of 0.44, so a deck "within about 5 swaps" of another is a near-class deck, not a
mixed one; the community's "strongly mixing (not near-identity)" base is a hundreds-of-moves claim and the
"about 5 swaps" prior is a relative-distance claim about the letters, so they price different objects.
The export's ~45-swap "random start" is far from the identity and still not mixed, and its own 1e-100
basin fraction fits a radius-8/9 ball, which favours reading 45 as a distance rather than a step count.

## 0. Bookkeeping

Tree at start: `git status --porcelain` showed one untracked ignored directory, `generated/oa1347/`,
belonging to another step; it was not opened, moved or cleaned. `git log -3` head was `de38b2a5b`.
Nothing in the lane-2 clone was read or written.

**Already covered in the record** (so not re-read for credit, and not counted again):

- `notes/EYE_FACTS.md` and `notes/IDEAS.md` mention "mixing" only as a *model dial* in synthetic
  screens (m2/m4/m8/m16/full-mixing arms, the step 2026/2027 mixing-dial confirmation, the sparse-action
  and full-mixing control families). No entry states a mixing time, a cutoff, a spectral gap for a card
  walk, or cites Diaconis, Bayer, Shahshahani, Aldous, Levin–Peres–Wilmer or Saloff-Coste.
- `notes/gather/*.md` contain no shuffle-mixing citation. The nearest items are the community's own
  deck-prior statements, already transcribed: at [GATHER_2231](GATHER_2231.md) F2231-11 (2025-10-08,
  Lymm: "after about 5 swaps it drops below what we observe", "permutations with 3 or 4 swaps"), at
  [GATHER_2233](GATHER_2233.md) †1 (Lymm's 2025-12-28 summary: "all plaintext shuffles tentatively have
  to be within about 5 swaps of one another") and F2233-33 (the final report's "strongly mixing (not
  near-identity)" base), plus the export's handoff line "random starts are about 45 transpositions away"
  ([GATHER_2233](GATHER_2233.md) §4f, quoting `Cluster plan — 2026-10-14.md`).
- The "~45 swaps" figure is therefore the export's, not a measured quantity of ours: the handoff says
  "local recovery needs a start within about 6–8 transpositions of the true `B`. Random starts are about
  45 transpositions away." It does not name the metric (Cayley distance, TV distance, or an empirical
  basin radius), which matters below.
- No note anywhere in the record gives a threshold for any shuffle walk.

Accidental exposure, recorded so it is not credited: a `grep` for `closeness` in `notes/gather/` matched
lines of `notes/gather/GATHER_2234.md`, which this task forbids reading. The match showed that 2234 is
the sample-complexity/distribution-testing step. Nothing from it is used or counted here; the
closeness-testing route is treated as covered by 2234 and excluded from stage 5.

## 1. The random-transposition walk

The walk (all three sources use the same one). Two labels L, R are drawn independently and uniformly
from 1..n; the cards in those positions are transposed, and nothing happens when L = R. On S_n this is
the measure T with T(e) = 1/n, T(τ) = 2/n² for each transposition τ (Diaconis–Shahshahani 1981, (1.1);
Levin–Peres–Wilmer §8.2, (8.3)). The distance is total variation throughout unless stated.

**Source 1 — Diaconis and Shahshahani (1981), the original sharp result.** With
c = c(k, n) = (k − ½ n log n)/n (their (1.4); the proof writes k = ½ n log n + c n) and n > 10:

- upper: for c > 0, ‖T^{*k} − U‖ < b e^{−2c} for a positive constant b (Theorem 1);
- lower: for all k, as n → ∞, ‖T^{*k} − U‖ ≥ 2(1 − e^{−e^{−2c}}) + o(1) (Theorem 2).

Both use variation distance (1.3). The paper states the conclusion in words: "Theorems 1 and 2 imply
that k must be larger than 1/2 n log n." The lower bound is Stein's device applied to the single set
A = {permutations with one or more fixed points}, for which U(A) = 1 − 1/e + O(1/n!); the argument is
a coupon-collector count on the 2k drawn labels (if some label is never drawn, that card never moves).

**Source 2 — Saloff-Coste's survey (2004), an independent restatement with two-sided constants.**
Theorem 9.2, for k = ½ n (log n + c) an integer: 2‖p^{(k)} − u‖_TV ≤ d₂(p^{(k)}, u) ≤ A e^{−c}; and for
k = ½ n (log n − c): ‖p^{(k)} − u‖_TV ≥ 1 − 12(e^{−c} + n^{−1} log n). The survey's definition of the
mixing time is T(G,p) = inf{k : ‖p^{(k)} − u‖_TV ≤ 1/(2e)} (Definition 3.4), and it records in Table 2
that the total-variation cutoff for random transposition is at (n/2) log n.

**Source 3 — Levin–Peres–Wilmer (2nd ed.), the textbook statement.** "the random transpositions
shuffle satisfies, for all ε > 0, t_mix(ε) = (½ + o(1)) n log n as n → ∞" (§8.2, citing Diaconis and
Shahshahani). Their lower bound is Proposition 8.4: t_mix(ε) ≥ ((n−1)/2) log(n(1−ε)/6), proved by
noting that every card that was never touched is a fixed point, so F(σ) ≥ R_{2t}, the number of
uncollected coupons, with E[R_{2t}] = n(1−1/n)^{2t} and Var ≤ μ, giving TV ≥ 1 − 6μ. Their upper bound
is Corollary 8.10, t_mix ≤ (2 + o(1)) n log n, from Broder's strong stationary time with
E[τ] = 2n(log n + O(1)) and Var(τ) = O(n²) (Lemma 8.9). LPW's notes say this Broder bound "is off by a
factor of 4" and that Matthews (1988) gives an improved strong stationary time whose bound matches the
lower bound; they call the true ½ "an example of the cutoff phenomenon" (§8.2, §18).

**The spectrum and eigenfunctions.** DS1981 Corollary 4: for each irreducible representation ρ,
λ_ρ = 1/n + ((n−1)/n) r(ρ), where r(ρ) = χ_ρ(τ)/d_ρ, with multiplicity d_ρ²; the second largest
eigenvalue is 1 − 2/n (attained at ρ = (n−1,1)) and the lowest is −1 + 2/n at the sign representation
(both also stated by Saloff-Coste §9.2).
Saloff-Coste gives the same eigenvalue in Frobenius form,
1/n + (1/n²) Σ_j (λ_j² − (2j−1)λ_j), multiplicity d_λ². The ratio r(ρ) has the explicit form
(1/(n(n−1))) Σ_j [(λ_j−j)(λ_j−j+1) − j(j−1)] (DS1981 Lemma 7), it is monotone in the dominance order
(Lemma 10) and flips sign under conjugation (Lemma 8); that monotonicity is what reduces the whole
character sum to five zones in the proof. LPW Example 12.8 names the eigenfunction:
f(σ) = 1{σ(1)=1} − 1/n has eigenvalue 1 − 2/n, hence the relaxation time obeys t_rel ≥ n/2 (and ≤ n).

The mechanism is the upper-bound lemma (DS1981 Lemma 14): the variation distance to uniform is at most
the square root of Σ_ρ d_ρ² λ_ρ^{2k} over non-trivial irreducible ρ — a sum over the whole spectrum, which
is why the second-largest eigenvalue alone gives only the n² log n bound of their Remark 1, and why the
five-zone estimate is needed to reach ½ n log n.

**At n = 83** (arithmetic on the quoted forms only):

| quantity | value |
| --- | ---: |
| ½ n log n (natural log) | 183.38 |
| DS1981 window: ½ n log n + c·n | 183.4 + 83c |
| LPW lower-bound form ((n−1)/2)·log(n(1−ε)/6) at ε = ½ | 79.3 |
| SST bound 2 n log n | 733.5 |
| relaxation time n/2 (eigenvalue 1 − 2/n) | 41.5 |
| P(a named card is untouched after k) = (1−1/n)^{2k} at k = 5 | 0.886 |

## 2. The other natural walks

| walk | step | threshold (source's own form) | distance | at n = 83 (arithmetic) |
| --- | --- | --- | --- | ---: |
| top-to-random | top card to a uniform position | n log n + α n: d ≤ e^{−α}; cutoff at n log n, window n (LPW §6.5.3, §7.4.1, Ch. 18; Saloff-Coste Thm 3.2) | TV | 366.8 |
| top m-to-random | top m cards cut off and reinserted one at a time | (n/m) log n (Saloff-Coste Table 2; Thm 3.2) | TV | 366.8/m |
| random-to-random (insertion) | card at a uniform position moved to a uniform position | ¾ n log n − ¼ n log log n + c n, c ≥ 2, d ≤ e^{−c} (Bernstein–Nestoridi Thm 1) | TV | 244.2 |
| riffle (GSR) | binomial cut, riffle | (3/2) log₂ n + c: d = 1 − 2Φ(−2^{−c}/(4√3)) + O(n^{−1/4}) (Bayer–Diaconis Thm 2; Saloff-Coste Thm 3.1) | TV | 9.56 |
| adjacent transposition | swap neighbours | upper 2n³⌈log₂ n⌉ by coupling, lower n²(n−1)/16 by one card's position (LPW §16.1.2–.3; SC Table 3 lists n³ log n as the precutoff) | TV | 3.5 × 10⁴ – 8.0 × 10⁶ |

Notes that belong to the table:

- Top-to-random (Diaconis–Fill–Pitman, via LPW §6.5.3 and Saloff-Coste §4.2): the strong stationary time
  is one shuffle after the card initially at the bottom reaches the top (LPW Example 6.5: τ_top = τ_A + 1,
  so it is inserted at random at that step); its law is the coupon collector's, a sum of independent
  geometrics with means n/i, and the
  cutoff is at n log n with a window of order n. Saloff-Coste Theorem 3.2 gives the
  two-sided shape at k = (n/m) log n + c: f(c) ≤ ½ e^{−2c} for c > 0 and f(c) = 1 − exp(−e^{−c+o(1)})
  for c < 0 — the deck is still far from uniform at −c and already close at +c, with the transition
  occupying O(n) steps.
- Riffle exactness. Bayer–Diaconis Theorem 3: after one a-shuffle,
  P(σ) = a^{−n} · C(n + a − r, n) where r is the number of rising sequences of σ. Because an m-riffle
  followed by an ℓ-riffle is exactly an mℓ-riffle (Saloff-Coste, (3.1)), k riffle shuffles are exactly
  one 2^k-shuffle, so P_k(σ) = 2^{−kn} C(n + 2^k − r, n) and r(σ) ≤ 2^k for every output. The exact TV is
  therefore computable, and is tabulated: 52 cards, k = 5..10 → .924, .614, .334, .167, .085, .043
  (Saloff-Coste Table 1; LPW quotes .3341 at k = 7); Bayer–Diaconis Table 3 gives n = 78 → .571, .307,
  .153, .078 at k = 7..10 and n = 104 → .772, .454, .237, .119. n = 83 lies between those two rows, so
  the published exact values bracket it at roughly .31–.45 (k = 8) and .15–.24 (k = 9). Bayer–Diaconis
  Table 4 also tabulates the mixing point itself, (3/2)log₂ n: 9.43 at n = 78 and 10.05 at n = 104, so
  the published interpolant for n = 83 is about 9.6, not my arithmetic. **The exact n = 83 column** was
  evaluated once from LPW's Remark 8.14 formula (with the ½ normalisation of TV), not simulated: it is
  0.612883 at k = 7, 0.331306 at 8, 0.170928 at 9, 0.085663 at 10, 0.042640 at 11, 0.021242 at 12 and
  0.010598 at 13. The same code reproduces the published rows exactly (n = 52: .9237/.6135/.3341/.1672/
  .0854/.0429; n = 78: .8926/.5713/.3065/.1532/.0780; n = 104: .9877/.7718/.4538/.2373/.1187), so the
  n = 83 numbers are trustworthy to six digits; TV ≤ 0.01 needs 13 riffles at 83 cards, against 11–12 at
  52. The worst-case metric is starker still: because r(σ) ≤ 2^k, at n = 83 any deck with more than 2^k
  rising sequences has probability zero, and the reverse deck (r = 83) is impossible while 2^k < 83, i.e.
  for k ≤ 6 — so separation is exactly 1 through six riffles where TV is already 0.923. One shuffle is far from uniform in the most direct way: LPW's (8.5) gives P(identity) = (n+1)/2^n, which at n = 83 is 8.7 × 10⁻²⁴ against
  1/83! = 2.5 × 10⁻¹²⁵, a factor 3.4 × 10¹⁰¹ (arithmetic on the quoted formula).
- Random-to-random constants moved a long way inside the literature: lower bound ½ n log n
  (Uyemura-Reyes), raised to ¾ n log n (Subag); upper bound 4 n log n (Uyemura-Reyes), then 2 n log n
  (Saloff-Coste–Zúñiga), then 1.5324 n log n (Morris–Qin), then the matching ¾ n log n − ¼ n log log n
  (Bernstein–Nestoridi). The gap between the first and last upper constant is a factor 2.6; the
  O(n log n) upper bounds came from comparison with the random-transposition walk
  (Diaconis–Saloff-Coste 1993, Theorems 2.1–2.2).
- The 2019 cutoff proof still leans on 1981: Bernstein–Nestoridi's Proposition 11 is the
  Diaconis–Shahshahani dimension bound d_λ ≤ C(n, n−λ1)·d_{λ̄}, and their Proposition 10 bounds each
  random-to-random eigenvalue by 1 − l/n − (k²+k)/(ln²) with l = n − λ1 and |μ| = l + k. So the same
  representation-theoretic estimates that gave ½ n log n for transpositions give the random-to-random
  spectrum its shape.
- Why the ¼ n log log n term exists (Bernstein–Nestoridi §1 and Prop. 18): for random-to-random the
  largest non-trivial eigenvalue and its multiplicity do not determine the mixing time; if only that
  eigenvalue mattered the mixing time would be ½ n log n, if the spectrum were fully bunched around it
  it would be n log n, and the actual spread gives the ¾ coefficient with a −¼ n log log n correction.
  The spectral gap alone is not a shortcut here.
- Random-to-random spectrum (Dieker–Saliola): eigenvalues are indexed by pairs of partitions (λ, μ) with
  λ/μ a horizontal strip, eig = (1/n²)(C(n+1,2) − C(\|μ\|+1,2) + diag λ − diag μ), with multiplicity
  d_λ d_μ; all are integers scaled by 1/n². The second largest, for words of evaluation ν, is
  (1 − 2/n)(1 + 1/n) with multiplicity ℓ(ν) − 1 (their Corollary 6).
- A one-handed variant exists: semi-random transpositions (one hand uniform, the other arbitrary) also
  mix in Θ(n log n) (LPW notes, citing Mironov 2002 and Mossel–Peres–Sinclair 2004, and the
  cyclic-to-random shuffle of Thorp 1965). This matters if the cipher's step is "advance the clock, then
  swap or insert one card" rather than "swap two random cards". The sharpest published bound for that
  shape is Bernstein–Nestoridi's Corollary 19: for card-cyclic-to-random (label t mod n removed and
  reinserted at a uniform position), 4‖Q^t_x − U‖²_TV ≤ e^{−c} at t = (3/2) n log n + cn, i.e. 275.1 steps
  at n = 83 in the L² sense — 1.5 times the random-to-random figure and 1.5 times the fully random
  transposition figure.
- Projections of the same walk mix much earlier, and the constant changes. LPW Exercise 18.2: the
  exclusion process on the complete graph at density ½ has cutoff at (¼) n log n; Exercise 18.3: the
  Bernoulli–Laplace two-urn diffusion (swap one random ball between the urns each step) has cutoff at
  (⅛) n log n; Exercise 18.5: the "top card with a random card" shuffle at n log n. Arithmetic at n = 83:
  91.7 and 45.8 steps, and 91.7 = 2 × 45.8 exactly — the hint in 18.3 says the complete-graph exclusion
  is a lazy version of the Bernoulli–Laplace chain, so the factor 2 is the laziness factor. The k-exclusion
  process is a projection of the interchange process, observing only the first k labels and not
  distinguishing them (LPW §23.1.2), so a coarse functional of the deck can be uniform while the deck is
  not; on the n-path the k-exclusion mixes in n³ log k (Prop. 23.2), so the logarithm tracks the number
  of distinguishable labels rather than the deck size.
- The cutoffs sit *below* the covering times, which is why "all cards touched" is not the threshold. The
  coupon-collector law (LPW Prop. 2.3) gives E[τ] = n H_n: at n = 83 that is 415.2 for the top-to-random
  SST and 207.6 for the 2k label-draws of the transposition walk (arithmetic), against cutoffs of 366.8
  and 183.4. LPW's Prop. 2.4 (P(τ > n log n + cn) ≤ e^{−c}) is what turns the covering time into the
  n log n cutoff.
- **Limits of these numbers.** All *published* thresholds above are asymptotic in n. DS1981's constant b
  and Saloff-Coste's A are not evaluated, and the riffle closed form carries an O(n^{−1/4}) error that is
  0.33 at n = 83, so the closed form is a scale, not a certified distance. The riffle column at n = 83 is
  the exception: it is the exact finite-n value of LPW Remark 8.14's formula (validated on the three
  published rows), not the asymptotic approximation. Nothing read here gives a finite-n TV for random
  transpositions at 83 beyond the order of ½ n log n, and the arithmetic column is otherwise a scale
  column, not a set of measurements.
- Cutoffs need a spectral gap that grows with the mixing time: LPW Proposition 18.4, if a family has a
  pre-cutoff then t_mix/(t_rel − 1) → ∞ (equivalently gap × t_mix → ∞). For random transpositions at
  n = 83 the ratio is 183.4/41.5 = 4.4 = log 83; a deck at 5 steps has ratio 0.12, i.e. 36 times smaller
  than its own family's ratio, which places it deep inside the pre-cutoff region rather than at the
  threshold. The proposition is asymptotic in n and is used here only as a scale comparison.

## 3. What survives k moves, as the literature states it

Quoted statements only; each keeps its walk, its n, and its distance.

1. **Parity is exactly conserved, with a computable bias.** DS1981, final remarks (p. 178): the
   permutation after k random transpositions is even iff the number of steps with L ≠ R is even, and
   "the chance of this is easily seen to be ½(1 + (−1)^k (1 − 2/n)^k)". Hence T^{*k} is never exactly
   uniform for n > 2. Arithmetic: at n = 83 the bias ½(1−2/n)^k is 0.443 at k = 5, 0.167 at k = 45,
   0.0058 at k = 183 (≈ ½ n log n), and first falls below 0.01 at k ≈ 160. **Sign alone already forces TV ≥ 0.44
   at five moves and still forces TV ≥ 0.006 at the cutoff, so a random transposition deck is never exactly
   uniform and is measurably biased by sign throughout the pre-cutoff region.**
2. **A named card's position.** DS1981 quotes Bell: "the chance that card 1 is in position 1 after k
   transpositions equals 1/n + [(n−1)/n](1 − 2/n)^k". Arithmetic at n = 83: 0.887 at k = 5, 0.342 at
   k = 45, 0.023 at k = 183 (uniform 0.012); summing the quoted formula over the n cards gives
   E[fixed points] = 1 + (n−1)(1−2/n)^k = 73.6 at k = 5, 28.4 at k = 45, 1.95 at k = 183.
3. **A coupon-collector floor on untouched cards.** LPW Proposition 8.4: if σ is obtained from the
   identity by t random transpositions, then F(σ), the number of fixed points, is at least the number of
   cards touched by none of the transpositions, and that number has mean n(1−1/n)^{2t} and variance at
   most the mean. Arithmetic at n = 83: 73.5 at t = 5, 27.9 at t = 45, 0.98 at t = 183. The same
   quantity is the whole lower-bound mechanism: below ½ n log n some card is very likely untouched.
4. **Support counting alone.** Saloff-Coste (5.12): if one step's support has size at most r, then
   TV(p^{(k)}, u) ≥ 1 − r^k/|G|. At n = 83, r = 3404 gives TV ≥ 1 − 10^{−106.9} at k = 5, and the bound
   alone forces only T ≥ log(|G|/2)/log r = 35.2 steps; it is already vacuous at k = 45, because
   3404^45 = 10^{158.9} exceeds 83! = 10^{124.6}. The sharp 183 must come from the fixed-point set, not
   from support counting.
5. **A set of cards fixed.** The DS1981 lower bound uses the set A = "one or more fixed points", with
   U(A) = 1 − 1/e; the event "at least one of the n cards is untouched" has probability
   ≈ 1 − exp(−e^{−2c}) at k = ½ n log n + cn. For a *named set* S of m cards, the probability that none
   of them is ever touched is ((n−m)/n)^{2k} by the step definition (each step draws L and R
   independently); arithmetic at n = 83, m = 5, k = 5 gives 0.537, a lower bound on "all five fixed".
   LPW's distinguishing-statistic proposition (Prop. 7.9) turns the untouched count into a TV bound:
   with mean 73.5 under the walk and 1 under uniform, and variance at most the mean, r = 72.5/√73.5 = 8.46
   and TV ≥ 1 − 8/r² = 0.888 at k = 5 (arithmetic on the quoted formula and bound). **Negative:** none of
   the bodies read states the joint law of an arbitrary *named* set S being fixed under random
   transpositions; the published objects here are the marginal (Bell), the expectation (Bell summed, and
   Fulman's Cor. 2 for riffles), and the event of at least one fixed point (DS1981). The joint law for
   riffles is available through the cycle-type formula (Fulman Thm 3), not through a fixed-set formula.
6. **Which k produced the deck is testable before TV mixes.** Bayer–Diaconis §5.1 reports a guessing
   game on 52 cards: the expected number of correct guesses is 4.54 for a uniform deck, and 6.56, 5.51,
   5.01, 4.76, 4.60 after 5, 6, 7, 8, 10 riffles. So at k = 7, where TV is still 0.334, this observable
   already separates k from k+1 by about half a card, and by k = 10 it is within 0.06 of uniform. The
   same section notes the uniform value is asymptotically normal with mean and variance log n. A sharper
   example is Jordan's "Premo" trick in the same section: with 26 guesses out of 52 the moved card is
   found with probability 0.548 after 8 shuffles and 0.513 after 10, against 0.500 by chance (Table 2,
   10⁶ trials), i.e. a 9.6% betting edge at 8 shuffles where TV is 0.167 and still 2.6% at 10 where TV is
   0.043; the authors note the edge halves each shuffle in the limit.
7. **Rising sequences, and a separation threshold above the TV one.** After k riffles no output can have
   more than 2^k rising sequences (Bayer–Diaconis Thm 3 and the mℓ semigroup), so the support is a strict
   subset of S_n for every finite k and the probability of any particular deck depends only on r(σ).
   Saloff-Coste §4.2 records the riffle strong stationary time — the first k for which the n rows of the
   k-column binary matrix are distinct — with P(T > k) = 1 − Π_{i=1}^{n−1}(1 − i·2^{−k}) (a birthday
   problem), giving a **separation** cutoff at 2 log₂ n while the TV cutoff is 3/2 log₂ n. At n = 83 that
   is 12.75 versus 9.56 riffles: a worst-case ("is this one deck close to uniform?") statement needs
   about a third more shuffles than an average-case one. The separation distance dominates TV and is
   controlled by a strong stationary time: s_x(t) ≤ P_x{τ > t} and TV ≤ P_x{τ > t} (LPW Prop. 6.11,
   Lemma 6.12), which is why the two cutoffs differ. Assaf–Diaconis–Soundararajan Proposition 4.1
   locates the worst case: after an a-shuffle the *most* likely deck is the initial one and the *least*
   likely is the reverse; for 52 cards their Table 5 keeps separation at 1.00 through 7 riffles while TV
   is already 0.334, so at k = 7 a specific deck is still impossible-or-nearly-so for the shuffler's law.
   The two metrics are linked quantitatively: for a transitive chain, d(2l) ≤ s(2l) ≤ φ(d(l)) with
   φ(x) = (1−(1−2√x)(1−√x)²) → 4√x (ADS's note on metrics, quoting Saloff-Coste Prop. 5.13), so
   TV-small at l gives separation-small only at 2l. ADS add that they "do not think that there is 'one
   right metric'", which is the reason any mixing claim has to name its distance.
8. **Cards near their start.** Subag (2013) proves the ¾ n log n lower bound for random-to-random by
   counting "the number of cards within a certain distance from their initial position": it is
   f(n) = Θ(√(n log n)) plus a lower-order term that, under the shuffle measure, is "strongly influenced
   by the number of cards yet-to-be-removed" and is of higher order than under stationarity. That
   difference is the observable that keeps the deck distinguishable at time t.
9. **Cycle structure mixes earlier than the deck.** Diaconis (2003), reporting Diaconis–McGrath–Pitman
   (1995): the chance of a cycle type after an a-shuffle has a closed form, and "features of a
   permutation that only depend on cycle structure become random before 2 log₂ n shuffles; the length of
   the longest cycle is close to its uniform distribution after one shuffle." Bayer–Diaconis quote the
   fixed-point special case: expected fixed points after an a-shuffle is 1 + 1/a + … + 1/a^{n−1}.
10. **Which feature is watched changes the threshold.** Assaf–Diaconis–Soundararajan: if only a coarse
   feature of the deck matters (repeated labels, e.g. red/black), the number of riffles drops from
   3/2 log₂ n to log₂ n; with a single distinguished card it is log₂ n + c in every metric (their §2,
   Table 3: for a 52-card deck with the ace at the bottom, TV is .367, .200, .103 after 4, 5, 6
   shuffles). Their Corollary 2.4 gives the exact one-card position law
   Q_a(j) = a^{−n} Σ_{k=1}^{a} (k−1)^{n−j} k^{j−1}. Remark 2.10 adds that if the card starts away from
   both ends, ½ log₂ n shuffles suffice.
11. **The start matters.** Assaf–Diaconis–Soundararajan §5: for a red/black deck, an alternating start
    is nearly mixed after one 2-shuffle (TV → ½ exponentially), while the sorted start still has TV → 1;
    they call this the explanation of the Gilbreath principle. A "not near-identity" base and a
    "near-identity" base are therefore not interchangeable assumptions about mixing speed.
12. **Laziness costs a factor.** Saloff-Coste §9.3: the lazy transposition walk (stay with probability ½)
    obeys the same theorem with k = n(log n ± c) instead of ½ n (log n ± c). A step that often does
    nothing needs proportionally more steps; it cannot make a 5-step deck look mixed.
13. **Caution on "all cards touched".** LPW Exercise 8.9: marking both cards of every transposition until
    every card is marked does *not* give a strong stationary time for random transpositions, and neither
    does marking only the right-hand card. The coupon-collector time has the right order but is not a
    certificate of uniformity.

## 4. The record, as a judgement

Six bullets, each tied to a source and to the recorded quote. No Eye number, script, test or fit.

- **The two community statements describe different objects, and the literature bears on only one of
  them.** The final report's sentence is about the base deck: "a 'swap-to-top plus a few hidden swaps per
  letter' GAK whose starting deck is '**strongly mixing** (not near-identity)'" (F2233-33). Lymm's is
  about the relation between two per-letter permutations: "all plaintext shuffles tentatively have to be
  within about 5 swaps of one another" (GATHER_2233 †1, Lymm's 2025-12-28 summary; the same prior as
  F2231-11's "after about 5 swaps it drops below what we observe"). Published thresholds are
  statements about the law of a deck after k steps (DS1981 Thm 1/2; Saloff-Coste Thm 9.2; Bayer–Diaconis
  Thm 2), so they can price "the base is close to uniform" but they cannot directly price "two letters'
  actions are close to each other".
- **"Strongly mixing" at n = 83 is a step count in the hundreds, not in the single digits.** On the
  published constants, a deck that deserves the phrase has had of order ½·83·log 83 ≈ 183 random
  transpositions, or ≈ 367 top-to-random moves, or ≈ 244 random-to-random moves, or ≈ 9.6 (say 9–10)
  riffles (DS1981; LPW §6.5.3/§8.2; Bernstein–Nestoridi Thm 1; Bayer–Diaconis Thm 2). Five moves — the
  community's own unit — is 2.7% of the way there in step count.
- **A "within about 5 swaps" family is a near-class family by construction, and the published
  fixed-point observable sees it immediately.** If σ and π each differ from a common start by at most
  five transpositions, then π σ^{−1} is a product of at most ten transpositions and moves at most 20
  cards, so at least 63 of the 83 cards are in identical positions in the two decks (elementary support
  count). The published formula for a named card, 1/n + ((n−1)/n)(1−2/n)^k (DS1981, quoting Bell),
  gives 73.6 expected fixed cards after five transpositions at n = 83 — the same order as the untouched
  count n(1−1/n)^{2t} = 73.5 in LPW Prop 8.4. Five moves is not a small perturbation of uniform; it is a
  large, structured one. The observable to keep straight is the **base deck's** fixed-point count, not the
  effective letter actions': if a letter's action is S∘T_a with T_a a product of k position swaps, then
  U_a agrees with the base S on at least 83 − 2k labels while having no fixed points of its own — so the
  journal's report of "zero fixed points" among its recovered partial permutations (F2233-33) is not
  evidence against the 5-swap prior, and the support bound has to be stated relative to the base.
- **Lymm's number is consistent with the literature only as a relative-distance statement, and it is
  then a strong claim.** The ball of radius 5 around a deck in the transposition Cayley graph has
  2.303 × 10¹⁵ elements (elementary count: Σ_{j≤5} C(83,2j)(2j−1)!!), i.e. about 10^{−109.2} of S₈₃.
  The literature's thresholds say nothing against a true deck living in such a ball, but they do say
  that a deck in it is nowhere near uniform, so the phrase "within about 5 swaps" cannot be read as
  "mixing has already happened".
- **The ~45-swap "random start" sits between the two community statements, and its metric is unstated.**
  The export's handoff says "local recovery needs a start within about 6–8 transpositions of the true B.
  Random starts are about 45 transpositions away" and adds that "the fraction of S83 inside that basin
  is roughly 1e-100" (F2233 §4f, quoting `Cluster plan — 2026-10-14`). The basin figure is checkable
  arithmetic: the ball of radius 8 in the transposition metric holds 1.05×10²³ elements, 10^−101.6 of
  S₈₃, while radius 9 is 10^−99.2 (6.6×10^−100), the closest fit to "roughly 1e-100". So the basin figure
  is a *ball* fraction, which supports reading the 45 as a **distance** (a permutation with 83 − 45 = 38
  cycles) rather than as 45 random steps. On the step reading the published formulas would give 28.4 expected fixed cards and a parity bias of 0.167 at
  k = 45 (DS1981 Bell formula and parity remark); on the distance reading the conditional is a
  permutation with 38 cycles and those step formulas do not apply. The source does not name the metric,
  so the number is recorded as a claim. Either way it is far from the identity: the transposition Cayley
  graph has diameter n − 1 = 82 (LPW Exercise 8.2), so a distance of 45 is 55% of the way across the whole
  graph, i.e. "far" in the only metric the phrase can mean — though only 25% of the 183-step mixing
  threshold. Numerically 45 also sits on the (⅛) n log n = 45.8 cutoff that LPW's
  Bernoulli–Laplace exercise assigns to the two-urn projection of the deck — the scale at which a *coarse*
  functional, not the deck, becomes uniform. That coincidence is my reading, not a claim of the export.
- **A single permutation is never "mixed"; only its generating law is.** Every threshold above is a
  statement about a distribution over S_n (TV to uniform). The community's "strongly mixing (not
  near-identity)" base is a claim about the law that produced B, and the "within about 5 swaps" prior is
  a claim about the support of that law. They can both be true of different laws (a uniform base with
  near-class letter actions), which is what the final report seems to mean, and they can both be false of
  the same law. Neither is measurable from the 1,027 published glyphs without a reader model, so this
  reading changes the price of the two statements, not their truth.

## 5. The rest of the readable list

Lane 2's "Not yet visited" list in `~/eyeloop/RESEARCH_STATE.md` was continued where this note does not
already cover it, and the famous-puzzle history closed at 2223 was left alone:

- **Closeness-testing follow-ups**: excluded, covered by `GATHER_2234.md` (see the exposure note in §0).
- **2020s cipher-identification papers stating an explicit minimum**: the one body named by 2230 as
  unread, IACR eprint 2015/865 (the minimal-card paper), still returns HTTP 403 for the PDF
  (`eprint.iacr.org/2015/865.pdf`, 2026-12-01 23:17 UTC); only the abstract page (HTTP 200, 16,510 B) is
  reachable, and 2230 already read it as an abstract-only source. Dated negative, no new credit.
- **2230's Mizuki–Shizuya / APKC '16 bodies**: no login-free body was located from the eprint index in
  this sitting; the published route 2230 used was the author's page, which hosts no copy of the 2009
  paper. Dated negative, no credit, no attempt to bypass.
- **Followed references met in this sitting** (these are the productive continuation): Bernstein–
  Nestoridi (2019) for the random-to-random cutoff, Dieker–Saliola (2018) for its spectrum, Assaf–
  Diaconis–Soundararajan for feature-dependent riffle thresholds and start dependence, Subag (2013) for
  the observable behind the lower bound, Diaconis's 2003 Stanford report for the cycle-structure
  statement, and Fulman's 1997 biased-riffle paper for the general fixed-point mean. All six are read in
  the sections cited, not merely collected.

## Sources (S2236-n)

| # | Source | What was read | Size / route |
| --- | --- | --- | --- |
| S2236-1 | Diaconis & Shahshahani, "Generating a random permutation with random transpositions", *Z. Wahrsch. verw. Gebiete* 57 (1981) 159–179 | Full text: intro, Thm 1/2 and their proofs, §2 (Fourier), §4 (spectrum), §5 remarks (parity, Bell's formula, laziness) | 21 pp, 925,947 B; public PDF, `imo.universite-paris-saclay.fr/~pierre-loic.meliot/symmetric/texts/` |
| S2236-2 | Levin, Peres & Wilmer, *Markov Chains and Mixing Times*, 2nd ed. | §8.2 (random transpositions, Prop 8.4, Prop 8.6, Lemma 8.9, Cor 8.10, Ex. 8.9), §6.5.3 and §7.4.1 (top-to-random), §8.3 and Ch. 18 (riffle and cutoff), Ex. 12.8 (eigenfunction) | 461 pp, 4,855,824 B; `pages.uoregon.edu/dlevin/MARKOV/markovmixing.pdf` |
| S2236-3 | Saloff-Coste, "Random walks on finite groups", in *Probability on Discrete Structures* (EMS 110, 2004) 263–346 | §2.2–2.3, §3.2 (Thm 3.1, Thm 3.2, Table 1, Table 2), §3.3 (cutoff, Def. 3.3/3.4, Table 3), §9.2 (Thm 9.2), §9.3 (lazy and conjugacy-class walks), §4.2 (SS times) | 84 pp, 753,290 B; `pi.math.cornell.edu/~lsc/papers/chap5.pdf` |
| S2236-4 | Bayer & Diaconis, "Trailing the dovetail shuffle to its lair", *Ann. Appl. Probab.* 2 (1992) 294–313 | Abstract, Thm 1/2/3, the a-shuffle descriptions, Table 3, the DMP note added in proof, §5.1 (guessing game, Table 5) | 21 pp, 2,642,410 B; `stat.berkeley.edu/~aldous/157/Papers/bayer_diaconis.pdf` |
| S2236-5 | Bernstein & Nestoridi, "Cutoff for random to random card shuffle", arXiv:1703.06210 (Ann. Probab. 47, 2019) | Abstract, §1, §2.1 (Dieker–Saliola eigenvalues, multiplicity, Prop. 9/10), Thm 1/2 and the ¼ n log log n explanation | 15 pp, 36,492 chars extracted |
| S2236-6 | Morris & Qin, "Improved bounds for the mixing time of the random-to-random insertion shuffle", arXiv:1412.0070 | Abstract and §1 (the constant history: 4, 2, 1.5324 n log n; lower ½ then ¾) | 7 pp, first page read |
| S2236-7 | Subag, "A lower bound for the mixing time of the random-to-random insertions shuffle", arXiv:1112.5847 (EJP 18, 2013) | Abstract in full (¾ n log n; the near-initial-position observable) | abstract page only |
| S2236-8 | Dieker & Saliola, "Spectral analysis of random-to-random Markov chains", arXiv:1509.08580 (Adv. Math. 323, 2018) | Abstract, §1, §3.1–3.2 (horizontal strips, Cor. 6 second eigenvalue) | 51 pp, 109,074 chars extracted |
| S2236-9 | Assaf, Diaconis & Soundararajan, "A rule of thumb for riffle shuffling", arXiv:0908.3462 (AAP 21, 2011) | Abstract, §2 (Cor. 2.4, Tables 2–3, Remarks 2.8–2.10), §5 (start dependence, Prop. 5.2), Thm 1.1 | 27 pp, 66,816 chars extracted |
| S2236-10 | Diaconis, "Mathematical developments from the analysis of riffle shuffling", Stanford tech. report 2002-16 | The fixed-point and cycle-structure passage (quoted in §3.9) | body is image-only (31 pp, 0 chars extracted); passage read from the public text extract |
| S2236-11 | Fulman, "The combinatorics of biased riffle shuffles", arXiv:math/9712240 (*Combinatorica* 18, 1998) | Abstract, §1 (Theorem 1 and the distinct-rows SST), Theorem 3 and Corollary 2 (fixed-point mean after k biased shuffles) | 11 pp, 23,909 chars extracted |
| S2236-12 | Diaconis & Saloff-Coste, "Comparison theorems for reversible Markov chains", *Ann. Appl. Probab.* 3 (1993) 696–730 | Abstract, §1, Theorems 2.1–2.2 (the path/congestion comparison), Theorem 3.1 and Remark 2 (exclusion eigenvalues, the n-segment bounds and Fill's matching lower bound) | 36 pp, 66,526 chars extracted |
| S2236-13 | Diaconis & Fulman, "Carries, shuffling and an amazing matrix", arXiv:0806.3583 (*Amer. Math. Monthly* 116, 2009) | Abstract, §1, Theorems 2.1 and 3.1 (the descent chain is the carries matrix), Cor. 3.6, Theorem 4.1 (mean and variance of descents/carries after j shuffles) | 16 pp, 33,317 chars extracted |

## Information (F2236-n)

Each item is one point; no item restates another. Numbers carry their own n, walk and distance.

| # | Source | Information |
| --- | --- | --- |
| F2236-1 | S2236-1 | Random transposition: with c = (k − ½ n log n)/n and n > 10, TV ≤ b e^{−2c} for c > 0 and TV ≥ 2(1 − e^{−e^{−2c}}) + o(1) for all k; so the threshold is ½ n log n and the window is order n. The distance is variation distance (1.3). |
| F2236-2 | S2236-1 | The lower bound is Stein's device on A = {at least one fixed point}: U(A) = 1 − 1/e, and the deck is below uniform mainly because the 2k drawn labels do not cover all n cards (coupon collector). |
| F2236-3 | S2236-1/2/3 | Spectrum: λ_ρ = 1/n + ((n−1)/n)·χ_ρ(τ)/d_ρ with multiplicity d_ρ²; second largest 1 − 2/n, lowest −1 + 2/n; the eigenfunction 1{σ(1)=1} − 1/n attains 1 − 2/n, giving relaxation ≥ n/2 (and ≤ n). |
| F2236-4 | S2236-1 | Parity: P(even after k) = ½(1 + (−1)^k (1−2/n)^k); T^{*k} is never exactly uniform for n > 2. If the chance of a transposition equals the chance of the identity, k must be n²·C_n with C_n → ∞ (their Remark 2) — step structure, not just support, sets the scale. |
| F2236-5 | S2236-1 | Bell's formula as quoted: P(card 1 in position 1 after k) = 1/n + ((n−1)/n)(1−2/n)^k; summing gives E[fixed] = 1 + (n−1)(1−2/n)^k (arithmetic on the quoted formula). |
| F2236-6 | S2236-2 | t_mix(ε) = (½ + o(1)) n log n; Prop. 8.4's explicit lower bound ((n−1)/2)log(n(1−ε)/6) is proved from F(σ) ≥ R_{2t} with E[R] = n(1−1/n)^{2t} and Var ≤ E[R]. |
| F2236-7 | S2236-2 | Broder's SST gives E[τ] = 2n(log n + O(1)), Var = O(n²) and t_mix ≤ (2+o(1)) n log n; Exercise 8.9 shows marking touched cards (both, or only the right-hand one) until all are marked is not an SST. |
| F2236-8 | S2236-2/3 | Top-to-random: d(n log n + αn) ≤ e^{−α}, lim inf d(n log n − αn) ≥ 1 − 2e^{2−α}, cutoff at n log n with window n; top m-to-random at (n/m) log n with explicit two-sided shape (S2236-3 Thm 3.2). The preserved observable in the lower bound is A_j = {the original bottom j cards are still in their original relative order} (LPW §7.4.1). |
| F2236-9 | S2236-3 | Independent two-sided statement for random transpositions (Thm 9.2): at k = ½n(log n ± c), 2TV ≤ d₂ ≤ A e^{−c} and TV ≥ 1 − 12(e^{−c} + n^{−1} log n); cutoff in TV and L² at ½ n log n. |
| F2236-10 | S2236-3 | Table 2 of cutoffs: riffle 3/2 log₂ n; top m-to-random (n/m) log n; random transposition (n/2) log n; transpose (1,i) n log n; lazy transpositions n log n. |
| F2236-11 | S2236-4/3 | Exact a-shuffle law P(σ) = a^{−n} C(n + a − r(σ), n); m-riffle then ℓ-riffle is exactly an mℓ-riffle, so k riffles are one 2^k-shuffle and r(σ) ≤ 2^k always. The rising-sequence count is itself a Markov chain (BD Cor. 2), and the shuffle lies in the n-dimensional commutative descent algebra (Cor. 3), which is why the walk diagonalises exactly. |
| F2236-12 | S2236-4/2/3 | Riffle threshold: k = 3/2 log₂ n + c gives TV = 1 − 2Φ(−2^{−c}/(4√3)) + O(n^{−1/4}), and LPW's Remark 8.14 gives the exact finite-n value TV = ½ Σ_r ⟨n r−1⟩ \|C(2^t+n−r, n)/2^{tn} − 1/n!\| over Eulerian numbers; evaluated once at n = 83 (validated on n = 52/78/104): TV = .6129 (k=7), .3313 (8), .1709 (9), .0857 (10), .0426 (11), .0212 (12), .0106 (13); exact TV tables: 52 cards k=5..10 → .924/.614/.334/.167/.085/.043; n=78 → .571/.307/.153/.078 at k=7..10; n=104 → .772/.454/.237/.119; BD Table 4's mixing point (3/2)log₂ n is 9.43 at n=78 and 10.05 at n=104; Fulman's Remark 2 quotes Lalley's independent biased-riffle lower bound (3+θ)/4 · log_{1/Σp_i²} n, which is exactly (3/2)log₂ n at p = ½. |
| F2236-13 | S2236-4 | Guessing game (52 cards): 4.54 correct for uniform; 6.56, 5.51, 5.01, 4.76, 4.60 after 5, 6, 7, 8, 10 riffles — a statistic that separates k from k+1 while TV is still 0.334 at k = 7. |
| F2236-14 | S2236-4/10/11/13 | Expected fixed points after an a-shuffle = 1 + 1/a + … + 1/a^{n−1} (DMP), and in general Σ_{j=1}^n (p_1^j+…+p_a^j)^k after k biased a-shuffles (Fulman Cor. 2); cycle-type law has a closed form, and cycle-structure features become random before 2 log₂ n shuffles. At k = 10 riffles the fixed-point mean is 1.00098 against 1 uniform, so this observable is nearly blind there even though the Premo game is not. The descent count has the same character and an exact law: the descent process after successive b-shuffles has the carries matrix (Thm 2.1/3.1) with E[descents after j] = (n−1)/2·(1−b^{−j}) and Var = (n+1)/12·(1−b^{−2j}) (Thm 4.1), i.e. 41(1−2^{−j}) at n = 83: 20.5 at j=1, 39.7 at j=5, 40.68 at j=7, 40.96 at j=10 against the uniform 41. |
| F2236-15 | S2236-5 | Random-to-random cutoff: t = ¾ n log n − ¼ n log log n + cn with c ≥ 2 gives TV ≤ e^{−c}, with window of order n (together with Subag's lower bound). |
| F2236-16 | S2236-6/7 | The random-to-random constants were uncertain by a factor > 2.5 inside the literature (upper 4, 2, 1.5324, then ¾ + correction n log n from Uyemura-Reyes, Saloff-Coste–Zúñiga, Morris–Qin and Bernstein–Nestoridi; lower ½ then ¾ n log n from Uyemura-Reyes and Subag), and the pre-cutoff statement was only (½−o(1)) n log n → TV 1 versus (2+o(1)) n log n → TV 0 before the 2019 matching result. |
| F2236-17 | S2236-5 | For random-to-random the top eigenvalue and its multiplicity do not control mixing: the largest eigenvalue alone would give ½ n log n, a fully bunched spectrum would give n log n, and the actual spread gives the ¾ coefficient and the −¼ n log log n correction (their Proposition 18). |
| F2236-18 | S2236-8 | Random-to-random eigenvalues are indexed by horizontal strips λ/μ, eig = (1/n²)(C(n+1,2) − C(\|μ\|+1,2) + diag λ − diag μ), multiplicity d_λ d_μ; second largest (1−2/n)(1+1/n) on words of evaluation ν. |
| F2236-19 | S2236-7 | Subag's observable: for a card not yet chosen for removal, its displacement after t steps obeys a CLT with scale √(2tλ_n) (Theorem 1.2); the test set is Δ_α(σ) = {j in a middle band of positions : \|σ(j)−j\| ≤ α√(n log n)}, whose fluctuation differs from stationarity and depends on cards not yet removed. At n = 83 the scale √(n log n) is 19.2 positions and a card after 244 steps has moved √(2·244) = 22.1 positions (arithmetic), so the observable sits exactly at its critical scale at the cutoff. |
| F2236-20 | S2236-9 | Feature-relative thresholds: coarse features (repeated labels) need log₂ n + c riffles instead of 3/2 log₂ n + c; one distinguished card needs log₂ n + c in every metric; exact one-card law Q_a(j) = a^{−n} Σ (k−1)^{n−j} k^{j−1}; 52-card single-card TV .367/.200/.103 at 4/5/6 shuffles; for a red-black deck the reverse deck can occur after a single 2-shuffle although the reverse permutation needs a ≥ n. |
| F2236-21 | S2236-9 | The start changes the rate: alternating red/black is nearly mixed after one 2-shuffle (TV → ½), sorted reds-above-blacks stays at TV → 1; Gilbreath's principle is the mechanism. |
| F2236-22 | S2236-2/3 | Precutoffs: adjacent transpositions n³ log n, ℓ-adjacent (n³/ℓ²) log n, nearest-neighbour on a grid n² log n, random insertion n log n. LPW's explicit bracket for adjacent transpositions is 2n³⌈log₂ n⌉ above and n²(n−1)/16 below, i.e. 3.5 × 10⁴ to 8.0 × 10⁶ at n = 83, against 183.4 random transpositions (arithmetic on the forms). |
| F2236-23 | S2236-3 | Laziness costs exactly a factor: the lazy transposition walk (stay with probability ½) needs n log n ± cn rather than ½ n log n ± cn; conjugacy-class walks are conjectured at (2n/\|C\|)(log n + c). |
| F2236-24 | S2236-2 | Lumping changes the constant: exclusion on the complete graph at density ½ has cutoff at (¼) n log n, Bernoulli–Laplace at (⅛) n log n, and the top-card-with-a-random-card shuffle at n log n — three coarser or one-handed views of card mixing, all far below ½ n log n for the full deck. The k-exclusion process is a projection of the interchange process, observing only the first k labels and not distinguishing them (§23.1.2); the exclusion's factor 2 against Bernoulli–Laplace is exactly the laziness factor, TV cannot increase under such a projection (Lemma 7.10), and on the n-path the k-exclusion mixes in n³ log k (Prop. 23.2). |
| F2236-25 | S2236-2 | A pre-cutoff requires t_mix/(t_rel − 1) → ∞ (Proposition 18.4); for random transpositions at n = 83 the ratio is 4.4 = log 83 while a five-step deck's ratio would be 0.12, so five steps is not "at the threshold" by this necessary-condition scale. |
| F2236-26 | S2236-3 | Counting lower bound: if p has support of size ≤ r then TV(p^{(k)}, u) ≥ 1 − r^k/\|G\|, hence T(G,p) ≥ log(\|G\|/2)/log r ((5.12)). At n = 83 one step has r = 3404 (identity plus 3403 transpositions), so five steps give TV ≥ 1 − 10^{−106.9} and the bound alone only forces 35 steps; separately new because it is the one item that bounds k from support size alone, with no spectrum or test set, and it is the published form of "a 5-swap deck is far from uniform". |
| F2236-27 | S2236-4 | Detection outlives TV mixing: Jordan's "Premo" trick finds a moved card with 26 of 52 guesses with probability 0.548 after 8 riffles and 0.513 after 10 (chance 0.500; Table 2, 10⁶ trials), i.e. a 9.6% and 2.6% edge at TV 0.167 and 0.043; separately new because it is the only item showing an exploitable statistic at k well past the TV cutoff. |
| F2236-28 | S2236-12 | The comparison method (Dirichlet-form congestion constants, Theorems 2.1–2.2) gives the exclusion process's spectrum: for r particles on a graph with maximum mean degree d_r, β1 ≤ 1 − n/(r d_r Λ0), and on the n-point segment β1 ≤ 1 − 4/(r n²) against Fill's 1 − 6/(r n²), with negative eigenvalues bounded by −1 + (n−r−1)/(2n³) (Thm 3.1, Remark 2). Separately new because it is the only item giving the spectral gap behind the n³ log n row and the negative-eigenvalue term that laziness/parity arguments need. |
| F2236-29 | S2236-5 | Card-cyclic-to-random (one card per step chosen by a clock, inserted at a uniform position): 4‖Q^t_x − U‖²_TV ≤ e^{−c} at t = (3/2) n log n + cn (Cor. 19, from Saloff-Coste–Zúñiga's comparison ‖Q^{2t}−U‖₂ ≤ ‖P^{*t}−U‖₂), and the evaluation-ν deck with repeated labels still cuts off at ¾ n log n − ¼ n log log n with a lower bound at n/4 log m + n/8 log n. Separately new because it is the only threshold here for a clock-advance step, the shape closest to a per-position cipher. |
| F2236-30 | S2236-3/9 | Separation versus TV: the riffle SST is the first time the n rows of the k-column binary matrix are distinct, with P(T>k) = 1 − Π_{i<n}(1 − i2^{−k}); it gives a separation cutoff at 2 log₂ n against the TV cutoff at 3/2 log₂ n (12.75 vs 9.56 at n = 83). The worst case is the reverse deck (ADS Prop. 4.1: initial deck most likely, reverse least likely), and for 52 cards separation stays 1.00 through 7 riffles where TV is 0.334; and d(2l) ≤ s(2l) ≤ φ(d(l)) with φ(x) → 4√x links the two, so TV-small at l gives separation-small only at 2l, and the authors state there is no single right metric. Separately new because it is the only worst-case-metric item here, and it shows a deck can be TV-close while a specific deck is still separated. |

## Ideas (I2236-n)

None was run. Each states what it predicts about the published glyphs and a rough cost.

| # | Idea | Prediction about the eyes | Cost |
| --- | --- | --- | --- |
| I2236-1 | Support bound from the 5-swap prior. If every per-letter action is within 5 transpositions of a common base, then any two letters' relative action π_a π_b^{−1} moves at most 20 cards, so at least 63 of the 83 labels must agree wherever the two bodies' decks are in the same state. | For a true pair the agreeing-label count should reach 83; a pair whose actions differ by more than 5 transpositions on each side cannot exceed 63. A screen over the 246 aligned pairs that finds a pair below 63 is a contradiction for that reader model, and one that finds every pair at 83 is a near-class witness. | ~3 h, read-only on the published alignments |
| I2236-2 | Moved-support per letter. A letter that applies k swaps at key time moves at most 2k cards, so each letter's action has ≥ 83 − 2k fixed cards; with 27 letters and k ≤ 5 the whole alphabet moves at most 270 label-site incidences relative to the base. | Any candidate key must show ≤ 10 changed labels per letter and ≤ 270 changed incidences across the alphabet; a 27-site reader bank that contradicts this is excluded without language scoring. | ~1 h, pure combinatorics |
| I2236-3 | Fixed-point prior from a 45-swap base (step reading only). The published formula gives 28.4 expected fixed cards at k = 45; if the export's 45 is a Cayley distance the prior is a permutation with 38 cycles instead and this idea does not apply. The export's own 1e-100 basin fraction fits the radius-8/9 ball (10^−101.6 / ~10^−99) better than 45 steps, so the distance reading is the likelier one and this idea is conditional on the other. | If the base is a 45-transposition draw and the reader is a fixed set of sites, the ciphertext labels at those sites show an excess of "label = own index" of order 28/83 over the uniform 1/83; the first block should carry it most visibly. | ~1–2 h (an Eye statistic; not run here) |
| I2236-4 | Parity ledger. Under one base and per-letter swap counts k_a, the relative sign of letters a and b is (−1)^{k_a+k_b}; the parity bias of the base itself is ½(1−2/83)^k, still 0.006 at k = 183. | A complete near-class key must contain both parities among its letters, and the published E1/W1 fork at positions 24/32 should split odd/even; the journal's 12-even/7-odd partial-permutation count is the datum to reconcile. Overlaps the journal's own parity entry (F2233-33), so only the reconciliation is new. | ~1 h |
| I2236-5 | Observable-relative threshold. The literature's feature results say the threshold falls from 3/2 log₂ n to log₂ n (or ½ log₂ n) when only a coarse function of the deck matters, and the k-exclusion on the n-path mixes in n³ log k, so a log can track the number of tracked labels instead of the deck size. | A 27-letter reader sees only a coarse function of 83 cards, so a base that looks uniform to the reader can still be far from uniform as a deck; the log ratio log 83 / log 27 = 1.34 is the whole of the published saving at this n, i.e. a third of a log-factor, not an order of magnitude. The testable claim is about the joint law of the 27 read sites, not about B, so any "strongly mixing" claim must name the reader set to be falsifiable. | ~2 h, analytic |
| I2236-6 | Size bookkeeping for the near-class family. The radius-5 ball has 2.303 × 10¹⁵ elements, log₂ ≈ 51 bits; with 27 letters the whole near-class key family has at most ~27 × 51 ≈ 1,380 bits before the base is counted. | The near-class family is not excluded by an information-count argument: it is large enough (≥ the record's ~767 effective key bits) to contain keys consistent with the 1,027 glyphs, so only a structural test (support, parity, fixed points) can separate it. | ~30 min |

## Found, not read

- **Aldous & Diaconis (1986), "Shuffling cards and stopping times"**,
  `stat.berkeley.edu/~aldous/Papers/me22.pdf` (4,116,847 B, 200 pp): every page extracts as empty text
  (image-only scan), so the body was not read; its results are used only where LPW and Saloff-Coste
  report them (SS times, top-to-random lower bound, the cutoff notion).
- **Diaconis, Fill & Pitman (1992), "Analysis of top to random shuffles"**, *Combin. Probab. Comput.* 1
  135–155: no login-free copy was located in this sitting (Fill's publication page returned a 279-byte
  redirect stub); the threshold and the two-sided shape are taken from Saloff-Coste Thm 3.2 and LPW,
  which cite it. Naming correction for the task: this paper is the *top-to-random* analysis, not the
  random-to-random one; the random-to-random walk was settled in the 2013–2019 line (Subag,
  Morris–Qin, Dieker–Saliola, Bernstein–Nestoridi) read here.
- **Dieker & Saliola's appendix tables** (arXiv:1509.08580 §6) and the later chapters of Saloff-Coste and
  LPW: not opened beyond what is cited.
- **IACR eprint 2015/865** (minimal-card paper): PDF HTTP 403 on 2026-12-01 23:17 UTC; abstract page
  reachable but already read at 2230.
- **Mizuki–Shizuya / APKC '16**: no login-free body located; not pursued past the author page.
- **Diaconis (2003) full report**: image-only PDF (0 chars); the quoted passage was read from the public
  text extract, and the body itself remains unread.
- **`notes/gather/GATHER_2234.md`**: forbidden and excluded (see §0).
- **Collected from the bibliographies, not read** (each would extend one row of this note): Matthews
  (1988), *A strong uniform time for random transpositions* — LPW say it matches the lower bound, i.e. it
  would give an SST with the true ½ constant; Diaconis & Saloff-Coste (1993), *Comparison techniques for
  random walk on finite groups* — the method behind the adjacent-transposition and random-to-random
  bounds; Saloff-Coste & Zúñiga, the 2n log n random-to-random upper bound; Conger & Viswanath (2006),
  *Riffle shuffles of decks with repeated cards* — the exact feature-relative laws; Lalley, *On the rate
  of mixing for p-shuffles*; Chen & Saloff-Coste (2008), *The cutoff phenomenon for randomized riffle
  shuffles*; Uyemura-Reyes (2002) thesis (the ½ and 4 constants); Diaconis & Fulman (2009), *Carries,
  shuffling, and an amazing matrix*; and Reiner–Saliola–Welker (2014), *Spectra of symmetrized shuffling
  operators* (the eigenfunctions behind F2236-18).
- **AMS book preview** `ams.org/bookstore/pspdf/mbk-146-prev.pdf`: served a bot-challenge page
  ("Verifying your connection"), 28,829 B of HTML; not bypassed, 2026-12-01 23:36 UTC.

## Five-line summary

The published mixing-time results for a deck of 83 cards put the threshold at about 183 random transpositions, about 367 top-to-random moves, about 244 random-to-random moves or about 9–10 riffle shuffles, all measured by total variation to uniform and all with a sharp cutoff rather than a gradual approach.
After only five transpositions the published formulas expect about 74 of the 83 cards to be fixed and leave a parity bias of 0.44, so a deck "within about 5 swaps" of another is a near-class deck, not a mixed one.
The community's "strongly mixing (not near-identity)" base and its "within about 5 swaps" prior therefore price two different objects, the base's law and the letters' relative actions, and the export's ~45-swap "random start" sits between them: far from the identity, still far from uniform.
No readable text appeared, because nothing was decrypted or tested — this sitting only read the mathematics and fixed the vocabulary the two statements should be argued in.
The next step is to turn the 5-swap prior into the support bound it implies and check it against the already-published alignments.

## Appendix A — how to use these numbers in a later step

Five rules, each with the source it rests on. They are reading-derived and were not applied.

1. **"Strongly mixing" needs a number, a walk and a metric.** At n = 83 the published thresholds in
   total variation are ≈183 random transpositions (DS1981 Thm 1/2), ≈367 top-to-random (LPW §6.5.3), ≈244
   random-to-random (Bernstein–Nestoridi Thm 1) and ≈9.6 riffles (Bayer–Diaconis Thm 2); in separation the
   riffle figure is 12.75 (Saloff-Coste §4.2). A claim that does not name one of these is not a claim the
   literature can price.
2. **Distance and step count are not the same object.** "Within 5 swaps" as a *Cayley distance* means the
   permutation is a product of five transpositions (support in the radius-5 ball, 2.3×10¹⁵ elements,
   10^−109.2 of S₈₃); the Cayley graph's diameter is n − 1 = 82 (LPW Exercise 8.2), so a distance of 45 is
   more than half the diameter. "After 5 random transpositions" means the *law* is the 5-fold convolution, supported
   on the same ball but far from uniform on it. The published fixed-point and parity formulas apply to the
   second reading only (DS1981 p. 178).
3. **A fixed-point count is the cheapest test of a near-class claim.** E[fixed] = 1 + 82(1−2/83)^k gives
   73.6 at k = 5, 28.4 at k = 45, 1.95 at k = 183. Any candidate deck with of order 70 fixed cards is
   incompatible with TV mixing at n = 83; a deck with 1–2 fixed cards is compatible with it, but not
   thereby mixed (the Premo game still wins at 8–10 riffles).
4. **Do not use the spectral gap alone on S_n.** The gap is 2/n, i.e. t_rel = 41.5 at n = 83, while mixing
   needs 183 = 4.4 t_rel; LPW's generic Theorem 12.4 is vacuous here because π_min = 1/n!, and the sharp
   result needs the whole spectrum (DS1981 Lemma 14 and the five zones; LPW Ex. 12.8 says as much for
   t_rel). The same lesson applies to couplings: the published coupling bound for random transpositions is
   36n² (Saloff-Coste §4.1), i.e. 248,004 at n = 83, 1,352 times the true threshold.
5. **The reader is part of the model.** Coarse features need log₂ n rather than (3/2)log₂ n riffles, a
   single distinguished card log₂ n, and k tracked labels give n³ log k for the path exclusion; the
   published saving at n = 83 from tracking 27 rather than 83 labels is the log ratio 1.34, not an order
   of magnitude (ADS §2 and Thm 1.1; LPW Prop. 23.2).

## Clock and receipts

Start 2026-12-01 23:04:40 UTC; the note and its tables were written by 23:44 UTC, so the measured
sitting is about **39 minutes of wall clock**, plus the write-up. That is **below the task's 120-minute
reading floor and is recorded, not padded**: the thirteen bodies this question needs were read to the
sections cited by 23:43 (the last of them, Diaconis–Saloff-Coste 1993, at 23:41), the further references
met are listed as collected-but-unread, and what remained was spent on a quotation-verification pass and
one validated evaluation of a published formula rather than on re-reading pages already transcribed.
Stage checkpoints, the fetched-body pins and the exact-riffle output are in
[results/gather_2236_20261201/](../../results/gather_2236_20261201/).
