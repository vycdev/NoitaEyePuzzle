Clock: start `date -u` 2026-12-01 23:23:41 UTC. The step ran in six sittings: the first committed this
note at about 00:03 UTC (39 minutes in, roughly 30 of them reading), the second read new sources to 00:26
UTC, the third read to 00:45 UTC, the fourth read two further sources to 00:56 UTC, the fifth — a
continuation brief that fixed the 110-minute mark — read three further sources from 00:57 to 01:04 UTC,
and the sixth read two further sources from 01:06 to 01:13 UTC, which is the 110-minute mark itself
(23:23:41 → 01:13). Total measured wall clock for the step at the close of the sixth sitting's reading:
**110 minutes**; the note edits, receipts, checks and commit that follow run the step's wall clock past
the original brief's 120-minute floor, and the reading stops where the elapsed clock says to. Every item
named in the brief was attempted, and the remaining candidates
either duplicated an item already counted or returned a dated negative (Harvard Stat 110's 403,
`immink.com`'s stub, the CMRR chapter text layer, the Cassuto PDF hosts, Project Euclid's bot wall, the
arXiv metadata API's 403, arXiv's author listing 404, the AMS Bulletin's 403). What stopped the reading
was saturation, not
refusal: by the last three sittings every new source either restated a counted item or supplied a claim
this note already had in a stronger form. The information-item count stands at 74 over the suggested 25,
each extra separately new (76 sources), and the last of the earlier ones, F2237-71, is a named object
rather than a
formula because its equation text layer was unusable. The unread

**Continuation.** A second sitting resumed the step at 00:03 UTC on 2026-12-02 and read new sources to
00:26 UTC: S2237-35 to S2237-49 and F2237-32 to F2237-47, about 15 new sources in all. Nothing already
listed in this note was re-read. The second sitting read the NIST statistical test suite (block
frequency, serial and approximate-entropy tests), the Goulden-Jackson cluster method, Flajolet-Sedgewick's
two Smirnov-word examples, the Chung-Diaconis-Graham universal-cycle paper, Sawada's de Bruijn
construction survey, the constrained-coding textbook and the Immink-Siegel-Wolf recorder survey, a paper
on negative dependence, a birthday-uniformity proof, Queffélec's normality survey, and two statistical
treatments of Markov order. They revise one Stage-4 bullet (the no-repeat encoder) by
splitting it into a memory-1 member and a distance-w member, they add a ceiling on which block-level tests
this corpus can support at all, and they add the direction of the flatness effect on repeats.

**Third sitting (2026-12-02, 00:26–00:45 UTC).** The step resumed once more and read nineteen further sources,
none of them already in this note: S2237-50 to S2237-68, with the information items F2237-48 to F2237-65 and
four more ideas. This sitting does four things the earlier ones did not. It names the object the no-repeat
graph actually is in the published literature (the **Kautz digraph**, closed at S2237-50/S2237-51 after the
first sitting explicitly declined to attribute a name). It prices the *skewed-histogram* side of the same
question, which no earlier item did: coupon collection under unequal probabilities is minimised by the flat
distribution (Schur, F2237-50), has a known asymptotic law and variance (F2237-51), and has a closed
two-class occupancy curve (F2237-55). It adds the one constrained-sequence family whose constraint is on
repeats at *every* distance rather than at lag one, the square-free words of Thue, with published growth-rate
bounds (F2237-52) — and in doing so it corrects a distinction the earlier sittings ran together: a square is
an *adjacent* repetition, so the recorded distant copy windows do **not** refute square-freeness, whereas
they do refute both de Bruijn objects. And it adds a second designed object with a *distinctness* constraint
of a different kind, the Costas permutation, whose constraint is that no displacement vector repeat
(F2237-54), plus the group-sequencing/terrace family and its published nonexistence cases (F2237-56).

**Fifth sitting (2026-12-02, 00:57–01:04 UTC).** The continuation brief fixed a 110-minute reading mark and
sent the step back to the places named in it that were not yet in the note; the only such place left was the
brief's own Stage 5 fallback, "the most promising references met so far". Three were followed, all from the
*estimation* side of occupancy rather than the process side, and all from one literature this lane had not
touched: how much of a symbol set a sample of a given size can be said to have covered, and how precisely a
quantity computed from such a sample can be known. The first two are the estimators; the third names the
object that I2237-2's prefix curve already is (rarefaction, S2237-74), which adds a *without-replacement*
reference curve on a finite collection to the two references that idea already had. Gale and Sampson
(S2237-72) give Good–Turing's estimate of the probability mass still unseen, `P0 = n1/N` from the count of
types seen exactly once, and their own worked example (N = 30,902 tokens, n1 = 120, P0 = 0.0039), plus the
two limitations that matter here: the method does not estimate the *number* of unseen types, and `r* < r`
always because part of any sample must be given to types not yet seen. Vu, Yu and Kass (S2237-73) supply the
bias of the plug-in entropy estimate, `E Ĥ − H = −(m−1)/(2n)`, and the fact that no unbiased entropy
estimator exists at all. Together they close a gap the earlier sittings left open: the first three sittings
said the two recorded facts cannot be *tested* with a block table at this size, and these say the
*quantities themselves* cannot be estimated to the precision the comparison needs — the marginal entropy of
83 labels from 1,027 glyphs is biased low by 0.058 bits (0.9%), and the conditional entropy given one
previous glyph by 4.88 bits against a total of 6.36, so the one estimator I2237-5 proposed would be reading
its own bias. That is a correction to an idea in this note, not a new measurement.

**Sixth sitting (2026-12-02, 01:06–01:13 UTC).** The step resumed a last time, read new sources until the
brief's 110-minute mark, and took the one corner of this literature the lane had never opened: what a
*uniform permutation* looks like in its own statistics — which is what one whole without-replacement block
of 83 labels is — and whether those statistics can separate it from an independent draw. Two sources were
read, neither in the note before: Stanley's *Enumerative Combinatorics* volume 1, §1.4, for descents,
Eulerian numbers and alternating permutations (S2237-75), and Baik–Deift–Johansson for the longest
increasing subsequence of a uniform permutation (S2237-76). The reading returns a *negative* result rather
than a mechanism, and it is the useful kind: every statistic built from the *relative order* of the labels
— descent counts, Eulerian frequencies, alternating patterns, longest increasing subsequence — has the
same distribution under a block draw as under an independent draw, because the relative order of
independent continuous draws is itself a uniform permutation. So the permutation literature prices the
block draw's order statistics exactly (`E[des] = (d−1)/2 = 41` at d = 83, by the reversal symmetry
Stanley states; `E[l_N] = 2√83 − 3.70 ≈ 14.5` with sd ≈ 1.9, by BDJ's centring) and simultaneously shows
that none of them is evidence about the generator. That removes a candidate separator instead of adding
one, and it also caps I2237-15: a sliding 83-window of distinct labels is a permutation *by construction*
under any no-repeat rule, so its "permutation-ness" carries no information beyond its occurrence rate.
The one new idea, I2237-20, therefore uses an order-based statistic only as a check on a *declared* label
order, where a designed zigzag or terrace is visible and a block draw is not.

The question is narrower than "what cipher made the eyes". It is: what do published results say about
the symbol statistics of drawing from a fixed population of 83 labels without replacement, and what do
constrained-sequence results say about the entropy cost and the detectable signature of forbidding
repeats? Every number below carries its own alphabet, population, sample size and constraint. Two
recorded facts are being priced, not tested: [EYE_FACTS](../EYE_FACTS.md) fact 2 (no adjacent equal
output glyphs) and fact 3 (near-flat histogram), over the nine bodies of fact 1 (lengths 98, 102, 117,
101, 136, 123, 118, 119, 113; 1,027 glyphs, 83 observed glyphs). Fact 79 records the count of adjacent
pairs used for the no-double check as **1,018**, i.e. 1,027 minus one per body break.

## Stage 0 · what the record already holds

`git status --porcelain` was empty and `git log -3` showed the step-2234 close-out at the head before
any file was written. Greps for `without replacement`, `hypergeometric`, `occupancy`, `coupon`, `urn`,
`run-length`, `constrained`, `de Bruijn` and `universal cycle` over `notes/EYE_FACTS.md`,
`notes/IDEAS.md`, `notes/GATHER_SHORTLIST.md` and `notes/gather/*.md` return counted, tested or
modelled uses of *occupancy* and *no doubles* in the deck and reader models (for example fact 26's
`(56/83)^27` all-pair rule, fact 66's flatness statistic, fact 80's non-adjacent banks, and the long
occupancy rows of IDEAS), and a single killed de Bruijn *read chart* (IM6-M08, 2026-10-29, doubles 196,
copies 362/409). Fact 83 already built a pooled counter of repeated ordered pairs at gaps 1–12 as a
move-width classifier: its Eye statistic stayed gated and its power was 25/25, 30/24 and 21/28 of 40
(L1249, W4, free), below the 32/40 gate. So the *instrument* for a gap test exists and the *power* for
classifying move width does not; any gap idea below must be scoped to comparing model predictions, not
to width classification. None of the record asks the generative question posed here: what
sampling-without-replacement and constrained-coding theory says about a flat no-repeat stream, and what
each mechanism would predict beyond the two recorded facts.

Neighbouring gather notes that were **not** re-read for credit, as instructed, and are listed only as
already covered: GATHER_2136 (classical reconstruction, Dorabella doubles), GATHER_2143 (letter/word
clocks), GATHER_2146 (early puzzle games and Noita patch history), GATHER_2166 (comma-free dictionaries
and boundary phase). Lane 3's GATHER_2236 (shuffle mixing) and step 2235's files were not opened.

So: no prior note has read the sampling, occupancy, capacity or de Bruijn literature for this question.
Everything in the tables below is new to the ledger except that one killed de Bruijn read chart, which
is marked as covered and not counted.

## Sources read

| ID | Source | What was read | Its own parameters |
| --- | --- | --- | --- |
| S2237-1 | Penn State STAT 506, *Sampling Theory and Methods*, Lesson 1 | Definition 1.5 (SRS without replacement) and the finite-population correction | population N, sample n |
| S2237-2 | Penn State STAT 414, Lesson 7 §7.4 (Hypergeometric Distribution) | the PMF and three worked examples | N=52/n=5/m=4 aces; N=600/n=15/m=80 tagged fish; N=50/n=4/m=5 bulbs |
| S2237-3 | NIST/SEMATECH e-Handbook glossary, "hypergeometric distribution" | the entry | population N, sample n, defectives D |
| S2237-4 | R. Kleinberg, CS 4850 lecture notes (Cornell, 2025), §1.1 | exact no-collision product and the threshold lemma | m balls, n bins; n=365 |
| S2237-5 | same notes, §1.2 | geometric decomposition, mean, variance bound, tail bounds | n bins, stopping time τ |
| S2237-6 | Grinstead & Snell, *Introduction to Probability*, Ch. 6 Ex. 6.1.30 and Ex. 6.11 | geometric waits; harmonic expectation | n pictures/records |
| S2237-7 | same book, Ch. 3 Ex. 3.2.34 and Tables 3.1–3.2 | inclusion–exclusion for a full collection; birthday table | n pictures, m boxes; 365 days, r people |
| S2237-8 | R. O'Neill, "The Classical Occupancy Distribution: Computation and Approximation", *The American Statistician* (open repository copy) | occupancy pmf, Theorems 1A/2A/3A/3B, asymptotics | m bins, n balls |
| S2237-9 | R. Pemantle, "A survey of random processes with reinforcement", arXiv:math/0610076 | §4 Dirichlet/urn limits | d-colour Pólya urn, initial quantities |
| S2237-10 | C. E. Shannon, "A Mathematical Theory of Communication" (1948), Part I §1 | the telegraph no-two-spaces constraint and its capacity | 4 symbols with durations; 2 states |
| S2237-11 | same, Theorem 1 | capacity as log of the largest root of a determinant | m states, symbols with durations |
| S2237-12 | same, §6–7 and Theorems 5–6 | H, G_N, F_N, entropy rate of an order-N source | blocks of N symbols |
| S2237-13 | same, §7 and §2–3 | relative entropy, redundancy, the ladder of approximations to English | 27-symbol alphabet (26 letters + space) |
| S2237-14 | J. K. Wolf, "Constrained Sequences, Crossword Puzzles and Shannon", 2001 Shannon Lecture | both capacity methods, the (1,2) example, encoder efficiency | binary; d=1, k=2 |
| S2237-15 | same lecture | 2-D (d,k) arrays, C2, the crossword counting argument | binary arrays; 27-symbol crossword alphabet |
| S2237-16 | O. Elishco and W. Huleihel, "Optimal Reference for DNA Synthesis", arXiv:2204.07013 | Definition 1/3, Lemma 1/2/3/7, Theorem 2/3 | alphabet size r, run cap k, strand length n |
| S2237-17 | same paper, §III-B | the unique entropy-maximising Markov measure and its transition matrix | graph G, adjacency A, Perron data |
| S2237-18 | same paper, Remark 2 | change-indicator map from run-capped words to RLL words | r-ary words, cap k |
| S2237-19 | same paper, introduction | why homopolymer caps are imposed in DNA synthesis | 4-letter DNA alphabet; practical cap 3 |
| S2237-20 | Marcus, Roth and Siegel, *Introduction to Coding for Constrained Systems*, Ch. 3 "Capacity" (UCSD CMRR open book) | capacity definition and Theorem 3.4; maxentropic chains; Proposition 3.24; the (0,1) example | constrained system S, presentation G |
| S2237-21 | B. Solomyak, Symbolic Dynamics lecture 3 (Bar-Ilan, 2018) | entropy of a shift space, bounds, graph formula, primitivity | alphabet A, shift X, adjacency A |
| S2237-22 | N. G. de Bruijn, "A combinatorial problem" (1946), §1–§3 | P_n-cycles, the doubling theorem, the count | binary alphabet, order n |
| S2237-23 | same paper, §4 | "admissible" tuples with no two consecutive equal digits; Q_n-cycles | 3-symbol alphabet {0,1,2}, order n |
| S2237-24 | A. Campbell, A. Godbole, B. Kay, "Contributions to the Theory of de Bruijn Cycles", arXiv:1304.2820 | the statement of de Bruijn's theorem | k-letter alphabet, n-letter words |
| S2237-25 | debruijnsequence.org (Sawada/Williams project), home and "Graph model and Euler cycles" | the k^n definition; the Eulerian de Bruijn graph | alphabet size k, order n |
| S2237-26 | F. Matúš, "Urns and entropies revisited", ISIT 2017, 1451–1454 (author's open copy) | R_{k,1}, R_{k,2}, multiinformation identity, Theorems 1–4 | urn of n balls, r colours, m draws |
| S2237-27 | O. Johnson, L. Gavalakis, I. Kontoyiannis, "Relative entropy bounds for sampling with and without replacement", arXiv:2404.06632 (J. Appl. Probab. 2025) | hypergeometric vs multinomial; Stam and Diaconis–Freedman bounds; Theorem 1.1 | n balls, c colours, k draws |
| S2237-28 | J. Li and G. Shakan, "On distinct consecutive r-differences", Lemma 2.2 (author's PDF) | the cyclic no-repeat sequence of length |S|(|S|−1)^r | alphabet S, order r+1 |
| S2237-29 | K. Makarychev, M. Z. Rácz, C. Rashtchian, S. Yekhanin, "Batch Optimization for DNA Synthesis", arXiv:2011.14532 | §1.1 universes; §1.2 single-batch bounds; Theorems 1.2–1.3 | alphabet {A,C,G,T}, strand length n, pool M, k batches |
| S2237-30 | P. Harremoës and F. Matúš, "Bounds on the information divergence for hypergeometric distributions", *Kybernetika* 56 (2020) 1111–1132 | Theorems 2.1, 4.3, 4.4, 4.5 | N balls, C colours, n draws |
| S2237-31 | G. Valiant and M. Wootters, CS265/CME309 lecture 14 (Stanford), and D. Anderson, Math 331 lecture 3 (Wisconsin) | the fundamental theorem of Markov chains and Kac's return-time theorem | finite irreducible chain, stationary π |
| S2237-32 | "Mixing times of Markov chains" (Cambridge lecture notes, A. S.) | Definition 4.3 (spectral gap), Definition 4.5 (relaxation time) | reversible chain, eigenvalues λ_1=1 ≥ λ_2 ≥ … |
| S2237-33 | "Expressions for the Entropy of Binomial-Type Distributions", arXiv:1708.06394, §8 | entropy of the hypergeometric count | N population, K success states, n draws |
| S2237-34 | NIST/SEMATECH e-Handbook 1.3.5.13, "Runs Test for Detecting Non-randomness" | the runs statistic and its binomial basis | dichotomised sequence of n values |
| S2237-35 | NIST SP 800-22 Rev 1a, §2.11 "Serial Test" | purpose, the three statistics, the P-value form, the input recommendation, the worked example | binary alphabet; 2^m overlapping m-bit patterns; sequence length n |
| S2237-36 | same document, §2.12 "Approximate Entropy Test" | purpose, statistic, decision rule, the input recommendation | binary; overlapping blocks of m and m+1 bits |
| S2237-37 | J. Noonan and D. Zeilberger, "The Goulden-Jackson Cluster Method: Extensions, Applications and Implementations" (arXiv math/9806036) | the marked-word cluster argument, the master formula, two worked examples | alphabet of d letters; finite forbidden set B |
| S2237-38 | P. Flajolet and R. Sedgewick, *Analytic Combinatorics*, Example III.24 ("Smirnov words") | the definition, the substitution bijection, the OGF and its expansion | alphabet of r letters; letters marked by v_j |
| S2237-39 | same book, Example IV.10 ("Smirnov words and Carlitz compositions") | the probability of being Smirnov and the conditional letter frequency | r-ary alphabet with letter probabilities p_j; r ≥ 3 |
| S2237-40 | F. Chung, P. Diaconis and R. Graham, "Universal cycles for combinatorial structures", *Discrete Math.* 110 (1992) 43–59 | the U-cycle definition, §3 de Bruijn, §4 permutations, §6 k-sets | alphabet size k; n-tuples; k-subsets of an n-set |
| S2237-41 | J. Borcea, P. Brändén and T. M. Liggett, "Negative dependence and the geometry of polynomials" (arXiv:0707.2340) | Definition 2.7 (NA), Theorem 4.1, the Rayleigh/matroid-base attribution | measures on 2^[n]; bases of a matroid |
| S2237-42 | J. Sawada, "De Bruijn Sequence Constructions" (Verona lecture, 2019) | the Euler-cycle criterion, the universal-cycle generalisation, the permutation remark | alphabet size k, order n, object set S |
| S2237-43 | NIST SP 800-22 Rev 1a, §2.2 "Frequency Test within a Block" | statistic, P-value form, input recommendation | binary; N = ⌊n/M⌋ non-overlapping M-bit blocks |
| S2237-44 | G. C. Berresford, "The Uniformity Assumption in the Birthday Problem", *Mathematics Magazine* 53 (1980) 286–288 | Munford's averaging proof and the empirical table | d = 365 days; group size n; 10 rounded probability classes |
| S2237-45 | B. Marcus, R. Roth and P. Siegel, *An Introduction to Coding for Constrained Systems*, 5th ed. (2001), §1.2 and §3 Example 3.3 with Table 3.1 | the (d,k) definition, the forbidden-word view, the characteristic equation, the capacity table | binary; runs of 0s between 1s; 0 ≤ d ≤ k ≤ ∞ |
| S2237-46 | K. A. S. Immink, P. H. Siegel and J. K. Wolf, "Codes for Digital Recorders" (invited paper), §I and §III-A | the recording rationale for RLL constraints and Shannon's capacity bound on encoder rate | binary recording channel; run lengths d and k |
| S2237-48 | Y.-C. Chen, STAT 516 Lecture 6 "Inference on Markov Chain" (Washington, 2026) | the transition-matrix test, its degrees of freedom, the order-0-versus-1 case, the initial-distribution remark | state space of size s; a single observed chain of length n |
| S2237-49 | S. D. Pethel and D. W. Hahs, "Exact test for Markov order" (arXiv:1302.1500) | the surrogate construction and the small-sample claim | order-n versus order-(n+1); M states; N observations |
| S2237-47 | M. Queffélec, "Old and new results on normality", IMS Lecture Notes–Monograph Series 48 (2006) 225–236 (arXiv:math/0608249) | Borel's definition, the ergodic-theorem remark, the "good complexity" formulation and Theorem 2.2 | base q ≥ 2; blocks of length m; complexity function p(n) |

Third sitting:

| ID | Source | What was read | Its own parameters |
| --- | --- | --- | --- |
| S2237-50 | K. Böhmová, C. Dalfó, C. Huemer, "The Diameter of Cyclic Kautz Digraphs", *Filomat* 31:20 (2017) 6551–6560 | §1 definition of Kautz digraphs, order and degree, the comparison with de Bruijn digraphs, the 1968 attribution | alphabet Σ of d+1 symbols; word length ℓ; out-degree d |
| S2237-51 | same authors, "On Cyclic Kautz Digraphs", arXiv:1512.05917, abstract and §1 | the same definition and order stated a second time, and the Kautz-versus-de-Bruijn relation | alphabet of d+1 symbols; order d^ℓ + d^{ℓ−1} |
| S2237-52 | M. Ferrante and M. Saltalamacchia, "The Coupon Collector's Problem", *Materials Matemàtics* (2014), §2–§3 | the uniform expectation, the max–min identity for unequal probabilities, Theorem 1 and Corollaries 1–2, the Mandelbrot illustration | m coupon types; probabilities p_1…p_m |
| S2237-53 | A. V. Doumas and V. G. Papanicolaou, "The Coupon Collector's Problem Revisited", arXiv:1412.3626 | abstract, §2 setup, Theorem 2.1 (the dichotomy) and Theorem 2.2 (the moment asymptotics), the Gumbel remark | N coupon types with probabilities α = {α_j}; m complete sets; T_m(N) |
| S2237-54 | C. Richard and U. Grimm, "On the Entropy and Letter Frequencies of Ternary Square-Free Words", *Electron. J. Combin.* 11 (2004) #R14 | §1 definition and existence, the bound box (4), Theorem 1 | 3-letter alphabet; word length n; growth rate exp(S) |
| S2237-55 | P. Ochem and T. Reix, "Upper bound on the number of ternary square-free words" (LaBRI, author's PDF) | the transfer-matrix method, the new upper bound, the quoted lower bound | 3-letter alphabet; growth rate C |
| S2237-56 | K. Drakakis, "Open problems in Costas arrays", arXiv:1102.5727 | the definition (Definition 1), the distance-vector form, the permutation-array form, the count of comparisons, Problem 1 | permutation f of order n; n(n−1)/2 distance vectors |
| S2237-57 | "The coupon collector urn model with unequal probabilities in ecology and evolution", arXiv:1608.00155 | the risk-distribution model, the P(Y_n = k) inclusion–exclusion formula and E[Y_n] for a two-class risk distribution | N hosts, m of one class with probability α, N−m with β; n draws |
| S2237-58 | M. A. Ollis, "Sequenceable Groups and Related Topics", *Electron. J. Combin.* Dynamic Survey DS10 (v3, 2025) | the definition of a sequencing and of a directed terrace, Theorem 1, the row-complete-latin-square equivalence, the historical remarks on Gordon's classification | group G of order n; an ordering (b_1,…,b_n) with distinct partial products |
| S2237-59 | NIST DATAPLOT reference, `HYPPDF` (Probability Library Functions, 8-121) | the hypergeometric pmf as implemented, and the note on exact versus approximate evaluation | sample K, marked N, population M |
| S2237-60 | A. M. Shur, "Subword complexity and power avoidance", arXiv:1801.05376 | §3.1 (Dejean's threshold), the ternary Thue word, the definition of α-power-freeness, the complexity table | k-ary alphabet; exponent α; n-th subword complexity p(n) |
| S2237-61 | S. Tavarè, "The magical Ewens sampling formula", *Bull. London Math. Soc.* 53 (2021) 1563–1582 | §2.1 the ESF, §2.2 the law of K_n, its Bernoulli representation and mean, §2.4 the laws of succession, the MLE remark | sample of n genes; parameter θ; K_n types |
| S2237-62 | W. J. Ewens, "What does genetic randomness look like?", *Current Contents* Classics commentary (1989), on his 1972 paper | the two passages on what the distribution implies about equal frequencies | population size N, mutation rate u, θ-like product Nu |
| S2237-63 | Y. Luo, F.-W. Fu, A. J. Han Vinck, W. Chen, "On constant-composition codes over Z_q", *IEEE Trans. Inform. Theory* 49 (2003) | the definitions of V_{n,w}(q), V_{w_0…w_{q−1}}, A_q(n,d,[w]) and the multinomial notation | alphabet Z_q; length n; composition w_0+…+w_{q−1}=n; minimum distance d |
| S2237-64 | O. Sabary, H. M. Kiah, P. H. Siegel, E. Yaakobi, "Survey for a Decade of Coding for DNA Storage", *IEEE Trans. Mol. Biol. Multi-Scale Commun.* 10 (2024) | §IV introduction and §IV-A (MHR constraints, the Bornholt scheme, the Immink–Cai precoding), §IV-C remark on the no-runlength constraint and error detection | DNA alphabet of 4 nucleotides; MHR parameter m; rate in bits/nucleotide |
| S2237-68 | S. Vigna, "Large-scale collision and birthday-spacings tests for pseudorandom number generators by space/time tradeoffs" (author's PDF) | §2.2 the collision expectation and its sparse form, §2.3 the birthday-spacings mean, the TestU01 restriction on n | n points into k cells; dimension t; upper bits u |
| S2237-65 | P. Duchon, C. Nicaud, C. Pivoteau, "Gapped Pattern Statistics", CPM 2017 (HAL) | the definition of an α-gapped repeat, Theorem 6 for the uniform distribution, the concentration remark | uniform words of length n over an alphabet of size k; gapped-repeat parameter α |
| S2237-66 | R. Arratia and M. S. Waterman, "Critical Phenomena in Sequence Matching", *Ann. Probab.* 13 (1985) 1236–1249 | the abstract and §1: the M_{m,n} definition, the limit law with constant K, the K=1 condition | two i.i.d. sequences of lengths m, n; p = P(X=Y); alphabet S |
| S2237-67 | R. Arratia, D. Martin, G. Reinert, M. S. Waterman, "Poisson Process Approximation for Sequence Repeats, and Sequencing by Hybridization", *J. Comput. Biol.* 3 (1996) 425–463 | the §1 heuristic: the expected number of l-tuple repeats and the critical boundary | a word of m i.i.d. letters; p = P(two random letters match); tuple length l |

Fourth sitting:

| ID | Source | What was read | Its own parameters |
| --- | --- | --- | --- |
| S2237-69 | P. G. Siegrist, *Probability, Mathematical Statistics and Stochastic Processes*, §12.2 "The Hypergeometric Distribution" (open text, randomservices.org), "Moments" subsection | the indicator decomposition, `E(Y)`, the covariance and correlation of two indicators, the variance, and the remark on what the correlation depends on | population `m`, `r` objects of type 1, sample of `n` drawn without replacement |
| S2237-70 | OpenStax, *Introductory Statistics 2e*, §4.5 "Hypergeometric Distribution" | the five characteristics, the worked team and committee examples, the mean formula | N=11 men + 13 women, sample 10; N=5 + 6, sample 4, r=6 |
| S2237-71 | J. Simpson, "Solved and unsolved problems about abelian squares", arXiv:1802.04481 (survey) | the Parikh-vector definition, the twelve extremal problems, Table 3, the Erdős conjecture and its constructions, the uniform-richness definition | alphabet size t; word length n; linear and circular words; abelian squares counted as total, distinct or non-equivalent |

Fifth sitting:

| ID | Source | What was read | Its own parameters |
| --- | --- | --- | --- |
| S2237-72 | W. A. Gale and G. Sampson, "Good–Turing frequency estimation without tears", *J. Quantitative Linguistics* 2 (1995) 217–237 (author's PDF) | the definitions of `Po` and `r*`, the `E(n_r)` expression, the `Po ≈ n1/N` estimate, the prosody worked example, the two stated limitations | N sample tokens, n_r types seen exactly r times, prosody example N = 30,902, n1 = 120 |
| S2237-73 | V. Q. Vu, B. Yu and R. E. Kass, "Coverage Adjusted Entropy Estimation", Berkeley tech report 727 / *Statistics in Medicine* (2007) | the plugin (MLE) entropy estimator, Basharin's and Miller's bias formula (4), the "no unbiased estimate" remark, the coverage-adjusted estimator and its rates | m distinct words, n observations; rate O_P(1/log n); q-th log-moment class |
| S2237-74 | A. Chao, N. J. Gotelli, T. C. Hsu, E. L. Sander, K. H. Ma, R. K. Colwell, A. M. Ellison, "Rarefaction and extrapolation with Hill numbers", *Ecological Monographs* 84 (2014) 45–67 | the definition of the rarefaction/interpolation curve, the abundance and incidence models, the `S_obs`/`f_k` notation, the sample-coverage definition, the interpolation-versus-extrapolation split, the Hurlbert–Tipper attribution; equations not quotable (see the limits) | reference sample of n individuals, S species with abundances N_i, subsample size m, Hill order q, coverage C(m) |
| S2237-75 | R. P. Stanley, *Enumerative Combinatorics*, vol. 1, 2nd ed. (author's draft, MIT), §1.4 "Descents" | the descent/ascent definition and descent set, Prop. 1.4.1 (`α(S)` as a multinomial), the Eulerian numbers with the table to d = 8, the reversal symmetry, the alternating/reverse-alternating definitions with Euler numbers, Prop. 1.4.5 (the Eulerian EGF) | permutations of [d]; descent set `D(w) ⊆ [d−1]`; the alphabet order 1 < 2 < … < d |
| S2237-76 | J. Baik, P. Deift, K. Johansson, "On the distribution of the length of the longest increasing subsequence of random permutations", arXiv:math/9810105v2 (1999) | the `l_N` definition and RSK remark, the Erdős–Szekeres bound, Ulam's problem, the Tracy–Widom limit with centring `2√N` and scale `N^{1/6}`, the constants `c0 ≈ 0.8132` and `c1 ≈ −1.7711` | uniform permutations of `N`; `l_N` = longest increasing subsequence; `N → ∞` |

## Information items

| ID | Statement (the source's own numbers and constraint) | Source | Note |
| --- | --- | --- | --- |
| F2237-1 | Under simple random sampling without replacement from a population of N units, `Var(ȳ) = (N−n)/N · σ²/n`, and `(N−n)/N` is the finite-population correction; it disappears under sampling with replacement or when n is small relative to N. | S2237-1 | The only explicit finite-population-correction formula met today; it concerns a mean, not counts of labels. |
| F2237-2 | The count of successes in n draws without replacement from N items with m successes has pmf `C(m,x)C(N−m,n−x)/C(N,n)`; the text says the hypergeometric "is associated with sampling without replacement" and that with replacement the count becomes binomial. Worked sets: N=52, n=5, m=4; N=600, n=15, m=80; N=50, n=4, m=5. | S2237-2 | The distinguishing statement: dependence between draws is the defining feature. |
| F2237-3 | The hypergeometric "depends on three parameters, N, n and D": N the known finite population, n the sample size, D the unknown defectives; "unlike the binomial, the hypergeometric assumes sampling is without replacement". | S2237-3 | Definition and scope only; no moments on the page. |
| F2237-4 | For m balls thrown uniformly into n bins, `Pr(no collision) = Π_{k=1}^{m−1}(1 − k/n)`; this is below 1/2 once `m > √(2n ln 2 + 1/4) + 1/2`, which is 22.99994 for n=365. Birthday table (n=365): 23 people give 0.4927028; 40 give 0.1087682; 100 give 0.0000003. The same product is used for riffle-shuffle randomness: with n cards and `2^s` labels, `P(T > s) = 1 − C(2^s,n)n!/2^{sn}`, and for n=52 the average T is about 11.7. | S2237-4, S2237-7 | "No collision" is exactly "m draws from n labels, no label repeated at any distance", i.e. the without-replacement regime; the product is `(n)_m/n^m`. |
| F2237-5 | Coupon collector with n bins: waits `Y_k = τ_{k+1} − τ_k` are independent geometric with parameter `(n−k)/n`, so `E[τ] = n H_n`; `Var(τ) < 2n²`; the median-completion count obeys `n(ln n − 2) ≤ m_coupon(n) ≤ n(ln n + 3)`. | S2237-5 | Independence of the waits is proved in the notes. |
| F2237-6 | `X_k` (boxes bought after k−1 distinct pictures, to get the next new one) is geometric with `p = (n−k+1)/n`, and the expected total is `n(1 + 1/2 + … + 1/n)`; a displayed approximation is `H_n ≈ log n + γ + 1/(2n)`, γ ≈ .5772. | S2237-6 | Parameters: n distinct pictures, drawing with replacement. |
| F2237-7 | The probability of collecting all n pictures in m boxes is `Σ_j (−1)^j C(n,j)((n−j)/n)^m`, and `m = n log n + n log 2` is stated as a good estimate for even odds. | S2237-7 | Inclusion–exclusion; the same formula gives full-occupancy probability. |
| F2237-8 | Classical occupancy: `Occ(k|n,m) = (m)_k S(n,k)/m^n`; `E[K] = m(1 − E_1)`, `Var(K) = m[(m−1)E_2 + E_1 − mE_1²]`, `E_r = (1 − r/m)^n`; asymptotically `E[K] ∼ m(1 − e^{−n/m})`, `Var ∼ m e^{−n/m}(1 − e^{−n/m})`; a normal approximation holds with uniform error `≤ cσ²`. The underlying local limit theorem (Hwang–Janson, *Ann. Probab.* 36, 2008) states `sup_x |P(µ_0(n,M) = µ(n)+xσ(n)) − e^{−x²/2}/(√(2π)σ(n))| = O(σ(n)^{−2})` under the sole condition `Var(µ_0(n,M)) → ∞`, where `µ_0` is the number of empty urns. | S2237-8; Hwang–Janson read only through S2237-8's Theorem 3A and its own introduction | The paper also states the birthday and coupon-collector problems as the events `K < n` and the hitting time `K = m` of this same process. |
| F2237-9 | For a d-colour Pólya urn with initial quantities `R_1(0),…,R_d(0)`, the limiting frequency vector is Dirichlet with those parameters (Blackwell–McQueen, quoted). | S2237-9 | The reinforced-occupancy contrast: an urn does not concentrate frequencies at 1/d unless the initial vector is large; the limit is a random distribution. |
| F2237-10 | Shannon's first constrained example forbids an adjacent repeat: "we might place the restriction on allowable sequences that no spaces follow each other (for if two letter spaces are adjacent, it is identical with a word space)". With dot, dash, letter space and word space of given durations the count obeys `N(t) = N(t−2)+N(t−4)+N(t−5)+N(t−7)+N(t−8)+N(t−10)` and `C = 0.539` (bits per unit time). | S2237-10 | The no-doubles constraint is one of the earliest worked constrained channels: 4 symbols, 2 states. |
| F2237-11 | Theorem 1: for a finite-state constraint with states and symbols of given durations, capacity is `C = log W`, W the largest real root of the determinant equation built from the `W^{−b_ij^{(s)}}` weights. | S2237-11 | The general algebraic route; with equal durations it reduces to the Perron eigenvalue of the adjacency matrix. |
| F2237-12 | `G_N = −(1/N) Σ p(B_i) log p(B_i)` and `F_N = −Σ p(B_i,S_j) log p(S_j|B_i)` both decrease to H; if the source has no influence beyond N symbols then `F_N = H`; "the entropy of the source will be defined as the average of these H_i weighted in accordance with the probability of occurrence of the states". | S2237-12 | Estimator vocabulary: the conditional entropy given one previous symbol equals the entropy rate only for a memory-one source. |
| F2237-13 | "The ratio of the entropy of a source to the maximum value it could have while still restricted to the same symbols will be called its relative entropy. One minus the relative entropy is the redundancy"; the redundancy of ordinary English, ignoring structure beyond about eight letters, is "roughly 50%". A worked example: a 4-symbol source with probabilities 1/2, 1/4, 1/8, 1/8 has `H = 7/4` bits against a maximum `log 4 = 2`, so "the relative entropy is 7/8", achieved by a prefix code (A=0, B=10, C=110, D=111). The ladder of approximations uses a 27-symbol alphabet (26 letters and a space), from zero order (equiprobable independent) through letter frequencies, digrams and trigrams, and "the resemblance to ordinary English text increases quite noticeably at each of the above steps". | S2237-13 | Also gives the maximisation principle: "the source with the maximum entropy subject to the statistical conditions we wish to retain". |
| F2237-14 | Two routes to capacity: the difference-equation/characteristic-root route and the adjacency-matrix route (largest eigenvalue). For binary (1,2) both give 1.3247 and `C = 0.4057`; a variable-rate encoder (0→01, 1→001) has average rate 0.4, "98.6% of the Shannon capacity". | S2237-14 | A worked number for the cost side. |
| F2237-15 | Two-dimensional (d,k) arrays have a capacity `C2` defined by a double limit; `C2` "exists for all values of (d,k) but the exact value is unknown except" when it is 0 or 1, and Kato–Zeger show `C2 = 0` iff `k = d+1` and `d > 0`. | S2237-15 | How sharply the difficulty changes when a constraint applies in two directions rather than one. |
| F2237-16 | Theorem 3: for the r-ary system forbidding runs of length k+1, `cap = log λ_k` with `λ_k` the largest real root of `z^k − Σ_{i<k}(r−1)z^i`; Lemma 7: for k=1 the adjacency is 0 on the diagonal and 1 elsewhere with `x = (1,…,1)` a right Perron vector, so `λ_1 = r−1`. | S2237-16 | Logs in that paper are to base r. For r=83, k=1: λ=82. |
| F2237-17 | There is a unique stationary Markov measure of maximal entropy on a constrained system, `Q_{ij} = A_{ij} φ_j/(λ φ_i)`, `π_i = φ_i ξ_i`; its entropy rate equals the capacity; and for k=1 "the Markov chain µ is the uniform distribution" (Lemma 3). | S2237-17 | The last clause is the published form of the uniformity used in Stage 4. |
| F2237-18 | Remark 2: `x_i = 1` if `w_i ≠ w_{i+1}` and 0 otherwise maps the k-run-capped system onto the `(0,k−1)` RLL system; for k=1 the derived word is a constant string of ones. | S2237-18 | The "did it change" stream carries no information under a strict no-repeat rule. |
| F2237-19 | Homopolymer runs are "a major factor affecting the synthesis and sequencing errors"; runs longer than 4 nucleotides cause significant insertion/deletion errors and encoding algorithms "often ensure that the resulting strands do not contain long runs", with practical maximum run 3. | S2237-19 | A real, designed, industry-wide no-repeat constraint with a measured error cost; k=1 is the extreme member. |
| F2237-20 | `cap(S) = lim (1/ℓ) log N(ℓ;S)` "sets an attainable upper bound on the rate of any finite-state encoder"; Theorem 3.4: `cap(S) = log λ(A_G)`; Proposition 3.14: for an irreducible matrix, `min_u Σ_v A_{uv} ≤ λ(A) ≤ max_u Σ_v A_{uv}` (so a constant row sum `q−1` gives `λ = q−1` directly, which is exactly the no-repeat graph); a maxentropic Markov chain exists and is unique and "defines the frequency with which a symbol appears in a substantial subset of words"; Proposition 3.24: every constrained system is approached from within by finite-type systems S_m with `cap(S_m) → cap(S)`. Example: the (0,1) cover has λ=(1+√5)/2, stationary vector (0.724, 0.276), entropy 0.6942. | S2237-20 | The frequency claim is the piece that matters: at capacity the constraint itself fixes the frequencies; the approximation result says the same capacity can hide any finite memory. |
| F2237-21 | For a shift space over A, `h(X) = lim log|B_n(X)|/n` and `0 ≤ h(X) ≤ log|A|`; the full shift has `h = log|A|`; the golden-mean shift `h = log((1+√5)/2)`; `h(X_G) = log λ`; the edge shift is mixing iff the matrix is primitive. | S2237-21 | The upper bound `log|A|` against which any constraint's loss is measured; `J − I` is primitive, so the no-repeat shift is mixing. |
| F2237-22 | A P_n-cycle is a cycle of 2^n binary digits in which each binary n-tuple occurs exactly once; the number of P_n-cycles is `2^{2^{n−1}−n}` (1, 1, 2, 16, 2048 for n=1..5). | S2237-22 | The original object and its count. |
| F2237-23 | §4 defines an n-tuple over {0,1,2} as "admissible" if "no two consecutive digits are equal" (the last may equal the first); there are `3·2^{n−1}` admissible n-tuples, a Q_n-cycle is a cycle of `3·2^{n−1}` digits listing each admissible n-tuple once, twelve Q_3-cycles exist, and for general n the count is `3·2^{3·2^{n−2}−n−1}`. | S2237-23 | de Bruijn himself built the no-repeat de Bruijn object, over 3 symbols — the closest published relative of the eyes' two facts. |
| F2237-24 | de Bruijn's theorem: cycles exist "for the collection of n-letter words on the k-letter alphabet {0,…,k−1}", and a de Bruijn cycle is a cyclic listing of length A of A objects, each appearing exactly once as consecutive elements. | S2237-24 | General k; length k^n. |
| F2237-25 | "Given an alphabet of size k, a de Bruijn sequence of order n is a cyclic string of length k^n where every k-ary string of length n appears exactly once as a substring"; each de Bruijn graph is connected with in-degree = out-degree = k and is Eulerian; edge labels of an Euler cycle form a DB sequence. | S2237-25 | The Eulerian/balance criterion is the existence argument used for the constrained variant. |
| F2237-26 | Sampling m of n balls without replacement: `R_{k,1}(c) = k_c/n` and `R_{k,2}(c,c) = (k_c/n)((k_c−1)/(n−1))`; the relative entropy between without- and with-replacement sampling equals the multiinformation `m H_{k,1} − H_{k,m}`. Stam: `mH_1 − H_m ≤ ((r−1)/(2(n−1)))·m(m−1)/(n−m+1)`. Asymptotically, with `m/n → q < 1` and every colour a positive fraction of the urn, `mH_1 − H_m → ½(r−1)[−q − ln(1−q)]` (Corollary 3), i.e. about `½(r−1)(q²/2 + q³/3)` nats for small q. | S2237-26 | The exact two-draw repeat probability, which is the quantity eye fact 2 constrains, and the total dependence cost of a without-replacement sample. |
| F2237-27 | With n balls, c colours and k draws, the multivariate hypergeometric H and multinomial B satisfy `‖H−B‖_TV ≤ ck/n` (Diaconis–Freedman) and, for k/n → s with all ℓ_r/n ≥ ε, `lim D(H‖B) = ((c−1)/2)(−log(1−s) − s) ≈ (c−1)(s²/4 + s³/6)`; for the unbalanced c=2 case ℓ=(1,n−1) the limit is `s + (1−s)log(1−s) ≈ s²/2 + s³/6`. The sharp nonasymptotic pair (Harremoës–Matúš, Theorems 4.4 and 4.5) is `D(U_n‖V_n) ≥ ((C−1)/2)(r−1−ln r)` with `r = (N−n+1)/(N−1)`, and `D(U_n‖V_n) ≤ (C−1)((N−n)/(N−1) + 1/(N−n+1) − ln((N−n)/(N−1)))`, for N balls, C colours and n draws. | S2237-27, S2237-30 | How *little* the two samplings differ at small sampling fractions — the reason a histogram cannot separate them. `U_n` is without replacement and `V_n` with replacement. |
| F2237-28 | Lemma 2.2: for any set S there is a cyclic sequence of length `|S|(|S|−1)^r` in which all ordered (r+1)-tuples are distinct and `s_j ≠ s_{j+1}`; the proof takes vertices = length-r tuples with no two consecutive equal, notes in-degree = out-degree = `|S|−1` and strong connectivity, and uses an Eulerian circuit. | S2237-28 | For r=1 and |S|=83: a cycle of 6,806 symbols, every ordered pair of distinct labels once, no doubles at all. |
| F2237-29 | Factorial moments of the multivariate hypergeometric: `E[(S_i)_r] = (ℓ_i)_r (k)_r/(n)_r`, hence `E[S_i] = kℓ_i/n` and `Var(S_i) = k(n−k)ℓ_i(n−ℓ_i)/(n²(n−1))`; third centred moment `kℓ_i(n−k)(n−2k)(n−ℓ_i)(n−2ℓ_i)/(n³(n−1)(n−2))`. | S2237-27, Lemma 2.1 and eqs. (25)–(26) | n balls, k draws, ℓ_i balls of colour i. For n=83, ℓ_i=1 this gives mean k/83 and variance k(83−k)/83² — zero at k=83, as a permutation requires. |
| F2237-31 | The entropy of the hypergeometric count is `H(X) = log C(N,n) − log K! − log(N−K)! + E[log X! + log(n−X)! + log(K−X)! + log(N−K−n+X)!]`, evaluated with the factorial moments `E[(X)_j] = (K)_j(n)_j/(N)_j`; the paper writes `E[log X!] = Σ_{j≥2}(−1)^j c(j)(K)_j(n)_j/(N)_j` and reduces the other three expectations to the same series by the symmetries `HG(k;N,K,n) = HG(n−k;N,N−K,n) = HG(K−k;N,K,N−n)`. | S2237-33 | The only closed form for the entropy of a without-replacement count met today; it shows the entropy depends on N, K, n jointly, not only on the mean. |
| F2237-32 | The serial test counts all `2^m` overlapping m-bit patterns of a sequence of length n, forms `ψ²_m = Σ v_{i1…im}²/(n/2^m) − n` and the differences `∇ψ²_m = ψ²_m − ψ²_{m−1}`, `∇²ψ²_m = ψ²_m − 2ψ²_{m−1} + ψ²_{m−2}`, and refers `∇ψ²_m` and `∇²ψ²_m` to χ² with `2^{m−1}` and `2^{m−2}` degrees of freedom (the `igamc` arguments are `2^{m−2}` and `2^{m−3}`). Recommendation: "Choose m and n such that `m < ⌊log₂ n⌋ − 2`". Worked example n=10, m=3: ψ²₃=2.8, ψ²₂=1.2, ψ²₁=0.4, ∇=1.6, ∇²=0.8. | S2237-35 | Binary alphabet, 2^m categories. The plain (undifferenced) ψ²_m is the direct analogue of a block histogram test and the degree-of-freedom accounting is what a q-ary version would inherit. |
| F2237-33 | The approximate-entropy test compares the frequency of overlapping blocks of two adjacent lengths and uses `χ² = 2n[log 2 − (φ^{(m)} − φ^{(m+1)})]` with `2^m − 1` degrees of freedom; the recommendation is "Choose m and n such that `m < ⌊log₂ n⌋ − 5`", and "small values of ApEn(m) would imply strong regularity". | S2237-36 | Binary. The published input rule is the only statement met today that fixes, as a function of n, how long a block the standard battery is allowed to look at. |
| F2237-34 | The cluster method writes the generating function of the words avoiding a finite forbidden set B as `f(s) = 1/(1 − ds − weight(C))`, where d is the alphabet size and `weight(C)` solves the linear system over clusters; worked example: 26 letters avoiding PIPI and CACA gives `f(s) = (1+s²)/(1 − 26s + s² − 26s³ + 2s⁴)`. | S2237-37 | General alphabet and arbitrary forbidden set, so it covers forbidding a *selected* set of bigrams, not only all doubles. |
| F2237-35 | A Smirnov word is "any word that has no consecutive equal letters"; "arbitrary words are derived from Smirnov words by a simultaneous substitution", each letter replaced by a non-empty run of itself, and "any word can be associated to a unique Smirnov word by collapsing into single letters maximal groups of contiguous equal letters"; the OGF is `1/(1 − rz/(1+z)) = (1+z)/(1 − (r−1)z) = 1 + Σ_{n≥1} r(r−1)^{n−1} zⁿ`, "consistent with elementary combinatorics". | S2237-38 | Alphabet of r letters. This is the structural statement: the no-repeat stream is the unique skeleton of an arbitrary stream under run-collapse. |
| F2237-36 | For i.i.d. letters with probabilities p_j, the probability that a random length-n word is Smirnov is `~ C·ρ^{−n}` with ρ the unique positive root of `Σ_j p_jρ/(1+p_jρ) = 1` and `C = (Σ_j p_jρ/(1+p_jρ)²)^{−1}`; conditioned on being Smirnov, letter j has asymptotic frequency `q_j = p_j(1+p_jρ)^{−2}/Q`, `Q = Σ_k p_k(1+p_kρ)^{−2}`; in the equiprobable case "ρ = r/(r−1)". The example imposes r ≥ 3 "since for r = 2, the only Smirnov words are ababa… and babab…". | S2237-39 | Two things at once: an exponential penalty for the constraint (rate log ρ) and an exact conditional frequency for each letter. For r=2 the constraint is rigid — a reminder that "no repeats" degenerates when the alphabet is barely larger than the forbidden pattern. |
| F2237-37 | A universal cycle for a family of objects is a cyclic word in which "each element of S appears exactly once" as a block of the required length; for permutations of an n-set, "it is clear why we must in general take N > n since blocks of length n must always consist of n distinct symbols", and for k-subsets a necessary condition is `k | C(n−1,k−1)`, while "each 3-set might occur in any of 6 possible orders … but it is only allowed to occur once". | S2237-40 | The published response to a no-repeat requirement is to change the representation (order-isomorphism, shorthand) rather than to allow repeats. |
| F2237-38 | Negative association (NA): `∫F dµ ∫G dµ ≥ ∫FG dµ` for any increasing F, G on 2^[n] depending on disjoint coordinates; the paper's Theorem 4.1 gives the pairwise form `(∂g/∂z_i)(∂g/∂z_j) ≥ (∂²g/∂z_i∂z_j)·g` for a stable multi-affine g at every real point, and shows strongly Rayleigh measures "enjoy all virtues of negative dependence, including the strongest form of negative association CNA+"; the notion "was first considered for uniform measures on the set of bases of a matroid". | S2237-41 | A uniform k-subset of an N-set is the uniform measure on the bases of the uniform matroid U_{k,N}, so its indicator vector is NA: the counts of distinct labels repel each other. |
| F2237-39 | A directed graph "has an Euler cycle if and only if for every vertex the in-degree equals the out-degree and the graph is strongly connected"; "a DB sequence is in 1-1 correspondence with an Euler cycle in the de Bruijn graph"; more generally "such a set S will have a universal cycle if and only if its corresponding de Bruijn graph has an Euler cycle", and "the set of permutations of order n in one line notation does not have a universal cycle". | S2237-42 | The existence criterion in its most usable form, and the same "one-line notation cannot do it" verdict as S2237-40. |
| F2237-40 | The block-frequency test partitions the sequence into `N = ⌊n/M⌋` non-overlapping M-bit blocks, uses `χ²(obs) = 4M Σ_i (π_i − ½)²` with N degrees of freedom, and recommends "a minimum of 100 bits", with "M ≥ 20, M > .01n and N < 100". | S2237-43 | The published instrument for *local* flatness as opposed to the whole-sequence histogram, with an explicit block-count budget: this is the tool any residue-class or windowed-flatness claim would use. |
| F2237-41 | "In a group of n people, the probability of a shared birthday is least for the uniform distribution", and the proof replaces two unequal probabilities by their common mean, which leaves their sum unchanged and raises the all-distinct probability because `p₁p₂ < ((p₁+p₂)/2)²`, "merely the statement that the geometric mean of two unequal numbers is less than their arithmetic mean"; the empirical table for 365 days with 10 rounded probability classes gives a shared-birthday probability of .5073 uniform against .5101 non-uniform at n=23. | S2237-44 | The direction of the effect matters for the eyes: uniformity is the *least* favourable case for avoiding a repeat, so skew can only make a no-double stream harder to obtain, never easier. Parameters: 365 labels, 23 draws, 10 classes. |
| F2237-42 | de Bruijn sequences have a "run property: there are an equal number of runs of 0s and 1s of same length" and are balanced, and "some DB sequences have discrepancy ≤ 2n or up to Θ(2n log n/n)", with "Construct a DB sequence with discrepancy close to what is expected from a random sequence" on the open-problem list. | S2237-42 | A published statement that these objects retain structure beyond the forbidden block — run-length symmetry and anomalous discrepancy — so a de Bruijn fragment is detectable by more than its pair list. Parameters: binary, order n, n-bit windows. |
| F2237-43 | The (d,k)-RLL constraint requires "the runs of 0's have length at most k" and "the runs of 0's between successive 1's have length at least d", is presented by a (k+1)-state graph, and is equivalently a list of forbidden words (the (1,3) constraint is "the set of sequences that do not contain any word of the list {11, 0000}"); for the Shannon cover `λ` is "the largest positive solution of `z^{k+2} − z^{k+1} − z^{k−d+1} + 1 = 0`", and Table 3.1 gives capacities .6942 at (0,1), .4057 at (1,2), .4057 at (2,4), .2232 at (3,4), .6942 at (∞,1). | S2237-45 | The published capacity table for the canonical designed no-repeat family, with the alphabet fixed at two and the constraint on one distinguished symbol. |
| F2237-44 | RLL constraints are imposed because "if successive 1's are too close together … inter-symbol interference" degrades the signal, while "during a long run of 0's, the ideal received signal will not contain any peaks", so timing control needs a maximum run; commercial systems use (1,7), (2,7), (1,3) and (2,10), and Shannon's result bounds "the rate p/q of a constrained encoder" by the capacity. | S2237-45, S2237-46 | The designed-constraint literature is a rate-versus-reliability trade in recording hardware, not a concealment device: the constraint is announced, its capacity is tabulated, and the encoder is built to sit just below it. |
| F2237-46 | The transition-matrix test uses `T_n = Σ_{i,j:P_ij>0}(O_ij − E_ij)²/E_ij` against χ² with `Σ I(P_ij>0) − s` degrees of freedom for a fully specified matrix, and testing independence against a first-order chain gives "the remaining degrees of freedom … (s² − s) − (s − 1) = (s − 1)²"; and "For the initial distribution ν, unfortunately we cannot test it because we only observed a single Markov chain … the initial state only occurs once, so there is no way to test its distribution." | S2237-48 | Two things for the eyes: at s=83 the order test has 6,724 degrees of freedom, the same ceiling as the 83-ary serial test reached from another literature; and a single stream cannot test its own initial condition, which is the statistical form of the reset/labelling ambiguity the record already carries. |
| F2237-47 | The exact order test "does not rely on asymptotic properties, but instead builds up the test statistic distribution via surrogate data and is valid for any sample size", with surrogates drawn "uniformly from the set of sequences that exactly match the nth order properties of the observed data". | S2237-49 | The published escape from the degrees-of-freedom ceiling: it is exact at any n, but it needs a uniform sampler for the null, which is a stronger requirement than a shuffled-label null. |
| F2237-45 | Normality to base q means every word of length m "occurs … with frequency q^{−m}", and because "the dynamical system (I, T_q, m) is ergodic", "Borel's result is thus a consequence of the Birkhoff Ergodic Theorem"; the modern formulation replaces the frequency property by the combinatorial one, "asserting that p(n), the number of words of length n occurring in the q-expansion of x, is maximal, i.e., p(n) = qⁿ", with Sturmian sequences having `p(n) = n + q − 1` and Theorem 2.2 giving `lim inf (p(n) − n) = +∞` for irrational algebraic x. | S2237-47 | Two formulations of one ideal: frequency-flat at every block length, and maximal block complexity. The eyes satisfy the m=1 frequency version (fact 3) and fail the m=2 version completely (fact 2), so they sit at the opposite complexity extreme from `qⁿ` at n=2 — the no-repeat stream has `p(n) = q(q−1)^{n−1}`, which is *saturated* among legal words and maximally deficient against all words. |
| F2237-30 | For a random strand printed by the periodic reference (ACGT)*, the waiting times are i.i.d. uniform on {1,2,3,4} (mean 2.5) when strands are unconstrained, but "in the case of strands without homopolymers, {X_i} are independent, with X_1 uniform on {1,2,3,4} and X_i uniform on {1,2,3} for i ≥ 2" (mean 2); the expected cost is `2.5n` unconstrained and `2n + 1/2` without homopolymers, with maxima `4n` and `3n + 1`; the single-batch cost is `2.5n + 3√(n log M)` and `2n + 3√(n log M)`, and with k batches `2.5nk` versus `2nk` at leading order. | S2237-29 | The no-repeat rule removes exactly one of the r available symbols at every step after the first, so the wait distribution narrows from r values to r−1 and the expected cost per symbol falls by (r−1)/r in this 4-letter setting. |

| F2237-48 | Kautz digraphs K(d,ℓ) have as vertices all length-ℓ words a_1…a_ℓ over an alphabet of **d+1** symbols with *different consecutive symbols* (a_i ≠ a_{i+1}), and arcs a_1…a_ℓ → a_2…a_ℓa_{ℓ+1}; they are d-regular, have order `d^ℓ + d^{ℓ−1}`, diameter ℓ, and "the smallest diameter among all digraphs with their number of vertices and degree". Kautz introduced them in 1968 and they are "useful as network topologies for connecting processors". | S2237-50, S2237-51 | Alphabet d+1, word length ℓ, out-degree d. The published name for the object the earlier sittings called "the no-repeat graph". With q=83 labels: d=82. |
| F2237-49 | De Bruijn digraphs B(d,ℓ) are defined "in the same way as Kautz digraphs, but without the restriction that adjacent symbols in the label of a vertex have to be distinct", have order `d^ℓ` and degree d "equal to the cardinality of the alphabet"; Kautz digraphs are therefore "induced subdigraphs of De Bruijn digraphs", and the paper warns that both are often "inaccurately referred to as … 'graphs'" when the underlying undirected object is meant. | S2237-50 | Same d and ℓ in both families; the only difference is the loop deletion. At ℓ=1 the Kautz digraph is the complete digraph without loops on 83 vertices, out-degree 82, i.e. 6,806 arcs. |
| F2237-50 | Uniform coupons: `E[X] = m Σ_{i=1}^m 1/i` (m coupon types). Unequal probabilities: `E[Y] = Σ_i 1/p_i − Σ_{i<j} 1/(p_i+p_j) + Σ_{i<j<k} 1/(p_i+p_j+p_k) − … + (−1)^{m+1}/(p_1+…+p_m)` by the maximum–minimums identity. Theorem 1: `P(X_p ≤ n)` is a Schur-concave function of p; Corollary 1: "if p ≺ q, then X_p is stochastically smaller than X_q. In particular: X_(1/N,…,1/N) is stochastically smaller than X_p for all p"; Corollary 2: `E[X_p]` is Schur convex, so "E[X_(1/N,…,1/N)] ≤ E[X_(p_1,…,p_N)] for all p". | S2237-52 | m coupon types, probabilities summing to 1, sampling with replacement. The published form of "flat is the fastest histogram": any skew can only delay completion. |
| F2237-51 | For unequal probabilities with `L_1(α;m) < ∞`, `E[T_m(N)] = A_N L_1(α;m)(1+δ_N)` and `E[T_m(N)(T_m(N)+1)] = A_N² L_2(α;m)(1+Δ_N)`, hence `V[T_m(N)] = A_N²[L_2(α;m) − L_1(α;m)²](1+o(1))` with the bracket strictly positive; `L_1 < ∞` iff `L_2 < ∞` iff some `ξ ∈ (0,1)` has `Σ_j ξ^{a_j} < ∞` (the "dichotomy"). For "large classes of coupon probabilities" the normalised `T_m(N)` converges in distribution "to a Gumbel random variable", generalising the Erdős–Rényi uniform case, but "in many cases, albeit not always". | S2237-53 | N coupon types with probabilities α={α_j}; m complete sets; T_m(N) the number of purchases. |
| F2237-52 | "A word w is called square-free if w = xyyz, with words x, y and z, implies that y = λ"; i.e. square-free words "do not contain an adjacent repetition of any subword". In two letters there are only finitely many (`λ`, a, b, ab, ba, aba, bab), and "appending any letter to those two words inevitably results in a square", but "there do exist infinite ternary square-free words". For ternary: the entropy `S = lim (1/n) log s_n` exists, and `1.1184 ≈ 110^{1/42} ≤ exp(S) < 1.30201064`, with "the exact value unknown"; `s_0…s_3 = 1, 3, 6, 12`. | S2237-54 | Alphabet of 3 letters; n-letter words; s_n the count. |
| F2237-53 | The transfer-matrix method "lower[s] the best known upper bounds on the growth rate of ternary square-free words from 1.30193812.. to 1.30178858..", and "Kolpakov recently proved a lower bound of 1.30125"; for a factorial language the growth rate is `C = lim (t_n)^{1/n}`, and if the language is the full shift `C = s`, otherwise `1 ≤ C < s`. | S2237-55 | s-letter alphabet; t_n words of length n; the ternary case s=3. |
| F2237-54 | A Costas array is a permutation array, "that is, they are permutation arrays", "such that all vectors between dots are distinct": for a bijection `f:[n]→[n]`, the collection `{(i−j, f(i)−f(j)) : 1 ≤ j < i ≤ n}` of "distance vectors" must be all distinct (Definition 1). Equivalently no entry repeats within a row of the difference triangle; verifying it naively takes `Σ_{k=1}^{n−1} C(n−k,2) = C(n,3)` comparisons of pairs of values; there are exactly `n(n−1)/2` distance vectors and exactly `n−k` of them with first coordinate k. Problem 1: "Determine the number C(n) of Costas arrays of order n … is C(n) > 0 for all n > 0?" is open. | S2237-56 | Permutation of order n; n(n−1)/2 vectors; integer (not modular) differences. |
| F2237-55 | For a population of N hosts split into m with risk α and N−m with risk β, the number Y_n of distinct hosts hit in n draws has `E[Y_n] = N − m(1−α)^n − (N−m)(1−β)^n` and `P(Y_n = k) = Σ_{j=1}^k (−1)^{k−j} C(N−j,k−j) Σ_{i=0}^j C(m,i)C(N−m,j−i)(iα−(j−i)β)^n`. | S2237-57 | N hosts, two risk classes of sizes m and N−m, n draws, with replacement. Setting α=β=1/N returns the uniform occupancy `N(1−(1−1/N)^n)`. |
| F2237-56 | A finite group G of order n "is said to be sequenceable if its elements can be arranged in a sequence (b_1,…,b_n) in such a way that the partial products (a_1,…,a_n), where a_i = b_1…b_i, are distinct"; the sequence (a_1,…,a_n) is a "basic directed terrace", and Theorem 1: "Let G be a sequenceable group and (b_1,…,b_n) be a sequencing … Then L = (l_ij), where l_ij = a_i^{-1}a_j, is a complete latin square". A complete latin square "is equivalent to a decomposition of the complete graph on n vertices into n disjoint Hamiltonian paths", i.e. "each ordered pair of symbols (x,y) occurs exactly once in adjacent horizontal cells". Gordon "completely classified the sequenceable abelian groups" and noted that Q_8, D_6 and D_8 "are not sequenceable". | S2237-58 | Group of order n; n partial products; ordered pairs of distinct symbols. |
| F2237-57 | Dejean showed that "α = (7/4)⁺ is the minimal power that can be avoided by an infinite ternary word"; square-free words exist over three letters (Thue), and the ternary Thue word "has critical exponent 2, which is not reached, so T is square-free", with `p_T(n) = p_t(n+1)` against the Thue–Morse word t. A word is α-power-free "if it has no factors that are β-powers for β ≥ α", and α⁺-power-free if none has β > α. | S2237-60 | 3-letter alphabet; exponent α of a block power; subword complexity p(n). |
| F2237-58 | Under the Ewens sampling formula with parameter θ on a sample of n genes, the number of distinct types satisfies `P(K_n = k) = θ^k [n k] / θ^{(n)}` (unsigned Stirling numbers), `K_n = Σ_{j=1}^n ξ_j` with independent `P(ξ_j = 1) = θ/(θ+j−1)`, so `E[K_n] = Σ_{j=1}^n θ/(θ+j−1)` and `Var[K_n] = Σ θ/(θ+j−1) − Σ (θ/(θ+j−1))²`; the next draw is a new type with probability `θ/(θ+n)` and a copy of a type present in m copies with probability `m/(θ+n)`; the MLE of θ is asymptotically normal with variance `θ/log n`, because "effective sample sizes are roughly the logarithm of the observed sample size". | S2237-61 | Sample of n genes, n types at most, one parameter θ. |
| F2237-59 | Of the same distribution Ewens writes: "it shows that under the neutral theory the least likely configuration to be observed in a sample of genes is one in which all allelic types arising in the sample occur with equal frequency", because types "arose by mutation at different times … and thus tend, at one given time, to have different frequencies". | S2237-62 | Sample of genes from a population of size N with mutation rate u, through the product Nu. |
| F2237-65 | In the collision test "the number C of collisions, that is, of points that land in an already occupied cell, is n minus the number of distinct occupied cells", with `E[C] = n − k + k(1 − 1/k)^n`, and "in the sparse regime n ≪ k the leading term is `n²/2k`"; the birthday-spacings test counts coincidences among the sorted spacings, "approximately Poisson with mean `λ = n³/(4k)`", and TestU01 restricts it to `8rλ ≤ k^{1/4}`, i.e. `n ≤ k^{5/12}/(2r)^{1/3}`, "a region in which the Poisson approximation is accurate". | S2237-68 | n points, k cells, r repetitions. |
| F2237-63 | For the uniform distribution on words of length n over an alphabet of size k, "the expected length of the longest α-gapped repeat (or palindrome) is asymptotically equivalent to (α + 1) log_k n. Moreover, the random variable L_n is concentrated around its mean"; an α-gapped repeat is a factor `uvu` with `|u| = l` and `|u| ≤ |v| ≤ αl`. | S2237-65 | Uniform i.i.d. letters; word length n; alphabet size k; gap ratio α. |
| F2237-64 | Between two independent i.i.d. sequences of lengths m and n, the longest matching consecutive subsequence obeys `M_{m,n}/log_{1/p}(mn) → K` with `K = K(μ,ν,λ) ∈ (0,1]` and `K = 1` when m = n and μ = ν (p = P(X_1=Y_1)). Within a single sequence, "there are about C(m,2)p^l expected repeats of length l, and solving 1 = C(m,2)p^l yields a critical boundary at l = log_{1/p}(C(m,2))", so "the longest repeat in a random sequence is approximately" that value. | S2237-66, S2237-67 | i.i.d. letters; p = P(two random letters match) = 1/q under uniformity; lengths m, n; tuple length l. |
| F2237-61 | A practical designed no-repeat code exists and its rate is published: Bornholt et al. "proposed a simple variable-length coding scheme that completely eliminates repetitions of nucleotides; that is, the strings AA, GG, CC, TT are forbidden … This code has a maximum homopolymer runlength m = 1, with a rate of 1.6 bits/nt", using "a Huffman code to translate binary bytes into strings of 5 (or occasionally 6) digits over the alphabet {0, 1, 2}" and "a rotating mapping in which the nucleotide associated with each ternary digit depends on the previous nucleotide". | S2237-64 | 4-nucleotide alphabet; m = 1 (no adjacent equal); rate in bits per nucleotide. |
| F2237-66 | With indicators `X_i` for "the i-th object drawn is of type 1", `E(X_i) = r/m`, `var(X_i) = (r/m)(1−r/m)`, and for distinct `i, j`, `cov(X_i,X_j) = −(r/m)(1−r/m)/(m−1)` and `cor(X_i,X_j) = −1/(m−1)`, so `var(Y) = n(r/m)(1−r/m)(m−n)/(m−1)`; the text notes that "the event of a type 1 object on draw i and the event of a type 1 object on draw j are negatively correlated, but **the correlation depends only on the population size and not on the number of type 1 objects**". | S2237-69 | Population `m`, `r` of type 1, `n` draws without replacement; `Y` the count of type-1 objects. |
| F2237-67 | An introductory treatment states the five characteristics of the model, including "You sample without replacement from the combined groups" and "Each pick is not independent, since sampling is without replacement", and gives the mean as `μ = n·r/(r+b)`, evaluated as `(4)(6)/(6+5) = 2.18` for a committee of 4 from 6 men and 5 women. | S2237-70 | Two groups of sizes `r` and `b`, sample `n`; worked N=11+13/n=10 and N=6+5/n=4. |
| F2237-68 | "An abelian square is a factor uv in which `P(u) = P(v)`", where `P(w) = [|w|_{a1},…,|w|_{at}]` is the Parikh vector, so the two halves need only have the *same multiset* of letters: "abab and abba are equivalent abelian squares but abba and aaaa are non-equivalent". The survey tabulates the minimum number of distinct/non-equivalent abelian squares in a word of length `n`: at alphabet size 2 it is "conjectured ⌊n/4⌋", at size 3 "conjectured ≤ 3", and at size 4 it is 0 — Erdős conjectured in 1957 that a word with no abelian square exists on 4 letters, constructions followed on 25 letters (Evdokimov) and 5 (Pleasants), and Keränen "used an 85-uniform morphism on a four letter alphabet to construct such an infinite word". A word is "uniformly abelian-square rich" if every length-`n` factor has at least `Cn²` abelian-square factors, and the Thue–Morse word and certain Sturmian words are. | S2237-71 | Alphabet size t ∈ {2,3,4}; word length n; linear vs circular; total/distinct/non-equivalent counting |
| F2237-69 | Good–Turing estimates "an estimate for the total population frequency of all unseen species taken together" as `P0 ≈ n1/N`, where `n1` is the number of types observed exactly once in a sample of N tokens; "The quantity `r*` will normally be less than `r`, since if the sample were perfectly representative part of it would be taken up by unseen species"; and two limits are stated outright: the techniques "do not in themselves tell one how to share `Po` between the separate unseen species" and "do not yield estimates for the number of unseen species, where this is not known independently". Worked example: N = 30,902 speech-segment tokens, 120 singleton types, so `P0 = 120/30,902 = 0.0039`, and "If another ten thousand strings were sampled … we estimate that 39 of them would represent some string or strings not found in TIMIT." | S2237-72 | N = 30,902 tokens; n1 = 120 types; the estimate is of *mass*, not of type count |
| F2237-70 | The empirical plug-in entropy estimate `Ĥ = −Σ_x (n_x/n) log(n_x/n)` "is negatively biased unless P is trivial" (Jensen), "no unbiased estimate of entropy exists", and in the finite-m case the bias is `E Ĥ − H = −(m−1)/(2n) + O(1/n²)` (Basharin; Miller), which "dominates the mean squared error"; the suggested correction of adding `(m−1)/(2n)` "is known as the Miller–Maddow correction" but "is an asymptotic correction that depends on the unknown parameter m". The coverage-adjusted estimator of Chao and Shen plugs a coverage-adjusted probability into the Horvitz–Thompson estimator of a population total, does not require knowledge of m, and is consistent and first-order optimal at rate `O_P(1/log n)`; the Good–Turing coverage estimate converges at `O_P(1/(log n)^q)` under a finite q-th log-moment. | S2237-73 | m distinct words, n observations; bias in nats |
| F2237-71 | The *rarefaction* (interpolation) curve is the "expected species richness" in "a sample of ﬁnite size m drawn at random from the entire assemblage", plotted against m; it is attributed to Hurlbert (1971) and Tipper (1979) and is described as the classical "species accumulation curve", with `n = Σ_k k f_k`, `S_obs = Σ_k f_k` and the model written as a multinomial over the `S` species with relative abundances `p_i = N_i/N`. The paper also splits interpolation (`m < n`) from extrapolation (`m > n`) and defines sample completeness `C(m)` as the second axis of the same curve, with the note that for species richness and expected sample completeness "these two approaches give identical formulas". | S2237-74 | n reference individuals, S species, abundances N_i, subsample size m; Hill order q (q=0 is richness) |
| F2237-62 | Immink and Cai "associated q-ary sequences satisfying the MHR constraint with m = k+1 to k-constrained q-ary sequences in which nonzero symbols are separated by a run of zero symbols of length 0 to k, and they determined the information capacity of the q-ary k-constrained system"; the survey also records, for the no-runlength constraint, the maximum size of a single error-detecting code "i.e., with minimum distance two, with a specified GC-weight". | S2237-64 | q-ary alphabet; MHR m = k+1; k-constrained sequences; GC-weight w. |
| F2237-60 | A constant-composition code is a subset of `V_{w_0…w_{q−1}}`, "the set of n-tuples over Z_q of the fixed composition [w_0,…,w_{q−1}]", i.e. tuples in which "the number of 0's, 1's, …, (q−1)'s … is given by w_0, w_1, …, w_{q−1}", with `n = w_0 + … + w_{q−1}`; its size bound is written `A_q(n, d, [w_0,…,w_{q−1}])`, and the multinomial coefficient is defined as `C(n; w_0,…,w_{q−1}) = n!/(w_0!…w_{q−1}!)`. The whole type class `V_w` therefore has exactly that multinomial size. | S2237-63 | Alphabet Z_q, length n, composition w, minimum distance d. |
| F2237-72 | For a uniformly random permutation of `[d]` the number of descents is Eulerian: `A(d,k)` counts permutations with `k−1` descents, with the published row `A(8,·) = 1, 247, 4293, 15619, 15619, 4293, 247, 1`; reversal sends `des(w)` to `d−1−des(w)`, so the mean is `(d−1)/2` (arithmetic on the stated symmetry). Alternating (zigzag) permutations are counted by the Euler numbers `E_d`, a vanishing fraction of `d!`. | S2237-75 | d = 83 gives 41 descents on average; the statistic exists only relative to a declared label order. |
| F2237-73 | For a uniformly random permutation of `N`, `E[l_N] = 2√N + c1 N^{1/6}` with `c1 ≈ −1.7711` and `Var(l_N) = c0 N^{1/3}` with `c0 ≈ 0.8132`, the centred and scaled law being Tracy–Widom; Erdős–Szekeres gives only `E[l_N] ≥ ½√N − 1`. | S2237-76 | N = 83: 14.5 with sd ≈ 1.9 (arithmetic on the source's own centring). |
| F2237-74 | One whole without-replacement block of the 83 labels *is* a uniform permutation, and the relative order of independent continuous draws is itself a uniform permutation (elementary; not a published theorem in this form). Hence descent counts, Eulerian frequencies, alternating patterns and the longest increasing subsequence have the **same** distribution under a block draw and under an independent draw, and none of them can separate the two mechanisms. | S2237-75, S2237-76 | A negative result: it removes a candidate separator. The separating statistics stay equality-based — repeats, occupancy, lag correlation. |

Seventy-four items are claimed, forty-nine above the suggested 25. The first twenty-two extras were justified
item by item in the previous sitting and the justification is unchanged; the nine third-sitting items were
justified in the third sitting; the three fourth-sitting items are each separately new for these reasons.
F2237-66 is the only item in the note that states the pairwise correlation of a without-replacement draw
*with its sign* and with the published clause that it is independent of the composition, which is what
makes the lag-profile prediction below a statement about the population size alone; F2237-67 is the only
item from an introductory teaching text met here, and it is kept because it is the one source that prints
the mean formula with worked numbers for three different `(N, n, r)` triples, which is what an independent
reader would reproduce; F2237-68 is the only item defining a constraint on repeated *multisets* and giving
the alphabet thresholds 2/3/4 at which the three constraints of this note become satisfiable. The three
fifth-sitting items are separately new because F2237-69 is the only item that estimates a *quantity of the
sample* (the unseen probability mass) rather than a property of a process, and the only one that states two
limitations of one estimator in the same place, while F2237-70 is the only item giving the finite-sample
*bias* of an entropy estimate and the only one asserting that no unbiased estimator of entropy exists —
which is what turns this note's "the facts cannot be tested with a block table" into "some of the
quantities cannot be estimated to the precision a comparison needs"; and F2237-71 is the only item naming
the published object that I2237-2's prefix curve already is (rarefaction), and the only one that attributes
that curve to a without-replacement formula on a finite collection. None of the three depends on any
earlier item and no earlier item depends on any of them. The three sixth-sitting items are separately new
because F2237-72 is the only item in the note giving the *exact distribution* of an order statistic of a
uniform permutation (the Eulerian row and the reversal symmetry) and the only one naming the Euler-number
count of alternating permutations; F2237-73 is the only item with an asymptotic constant for a
permutation statistic (`c0`, `c1` and the `N^{1/6}` scale) rather than an exact small-`d` table; and
F2237-74 is the only *negative* item of the three — the only statement in the note that a whole family of
statistics is powerless to separate two mechanisms — which no earlier item supplies. None of the three
depends on any earlier item and no earlier item depends on any of them. F2237-48 is the only item naming the no-repeat digraph (Kautz) and
giving its order `d^ℓ + d^{ℓ−1}` from two independent papers; F2237-49 is the only item fixing the
Kautz-versus-de-Bruijn baseline (`d^ℓ` with degree equal to the alphabet) that tells a reader which of the
two families has 83 or 82 as its per-vertex branching; F2237-50 is the only statement that unequal coupon
probabilities can only *slow* completion, with the Schur-ordering proof; F2237-51 is the only asymptotic law
and variance for unequal-probability completion; F2237-52 is the only definition of square-freeness with a
published growth-rate *bound*; F2237-53 is the only improved upper bound and quoted lower bound for that
same constant; F2237-54 is the only designed object whose constraint is on repeated *displacement vectors*
rather than repeated symbols; F2237-55 is the only closed two-class occupancy expectation under unequal
probabilities; F2237-56 is the only statement that an ordering of n labels with distinct partial products is
a named design object with an existence classification and a row-complete-latin-square equivalence;
F2237-57 is the only statement of an *unavoidability* threshold (over three letters, exponent (7/4)⁺ cannot
be avoided), which is the complement of every other item here: the others say what a constraint costs, this
one says what no constraint can remove; F2237-58 is the only occupancy law in the note with a closed-form
mean *and* variance for the number of distinct labels in n draws from an open population; F2237-59 is the
only published statement that flatness is the *least* likely configuration of an occupancy process, which is
the opposite direction to F2237-41 and F2237-50 and therefore not a duplicate of them; F2237-60 is the only
item giving the exact size of a fixed-composition type class, which is what makes "exact flatness" a
countable constraint rather than a slogan; F2237-61 is the only item giving a *deployed* no-repeat code's
achieved rate, and F2237-62 the only statement that the no-repeat constraint is equivalent to an RLL
constraint under precoding and that it supports single-error *detection* as a design goal; F2237-63 is the
only published length law for *gapped* repeats, and F2237-64 the only contiguous-repeat and matching law,
which together are what make the recorded windows comparable to a random stream at all; F2237-65 is the only
item stating the *occupancy* statistic as a randomness test with its own expectation and validity region.
F2237-26 is the
only source with an exact without-replacement two-draw repeat probability and the identity "relative
entropy = multiinformation"; F2237-27 the only one with a quantitative with/without distance at a
general sampling fraction; F2237-28 the only one stating the general-alphabet no-repeat cyclic sequence
and its length; F2237-29 the only one giving the exact moments of the label count under
without-replacement sampling; F2237-30 the only one pricing the no-repeat rule as a per-step resource
cost with the waiting-time distribution that produces it (it comes from the stage-5 follow-up of the DNA
paper's reference [26]); F2237-31 the only closed form for the entropy of a without-replacement count.
From the second sitting: F2237-32 the only published block-histogram test with both an explicit
degree-of-freedom accounting and an m-versus-n rule; F2237-33 the only published ceiling on block length
as a function of n; F2237-34 the only generating-function route that handles a *selected* set of
forbidden bigrams rather than all doubles; F2237-35 the only statement of the run-collapse bijection,
which says what a no-repeat stream structurally *is*; F2237-36 the only statement of the exact
exponential penalty and the exact conditional letter frequency under the constraint; F2237-37 the only
primary universal-cycle statement about permutations and one-line notation; F2237-38 the only statement
of negative association and its matroid-base scope; F2237-39 the only Euler-cycle existence criterion
phrased for an arbitrary object set; F2237-40 the only published block-count budget for testing local
flatness. F2237-41 the only statement of the direction of the flatness effect on repeats; F2237-42 the
only published admission that these objects' structure beyond the forbidden block is detectable;
F2237-43 the only capacity table for the canonical designed no-repeat family; F2237-44 the only
statement of why such constraints are designed at all; F2237-45 the only statement of normality in both
its frequency and its complexity formulation; F2237-46 the only statement of the order test's degrees of freedom and of the untestability of the initial distribution; F2237-47 the only published exact alternative to the asymptotic battery. None of the other 25 depends on any of the twenty-two; the nine third-sitting items depend on none of them either, and none of the earlier items depends on the nine.

## Arithmetic on the sources' own formulas (labelled; not a measurement)

These are computed with a calculator from formulas above, for an alphabet of q=83 labels and a stream
of the recorded size. They are predictions for a hypothetical stream, not statistics of the eyes.

- Unconstrained symbol: `log₂ 83 = 6.375039` bits. No-adjacent-repeat capacity (F2237-16 with k=1,
  F2237-26's Perron vector): `log₂ 82 = 6.357552` bits. Loss `0.017487` bits per symbol = 0.274%, or
  17.96 bits over 1,027 glyphs. In general the loss is `log₂(q/(q−1)) ≈ 1/(q ln 2)` bits, i.e. about
  `1/q` nats, so forbidding adjacent repeats costs about one part in q of the alphabet — the same
  shrinking-cost pattern as the (d,1) RLL capacity `≈ (log d)/d` in S2237-20's Problem 3.3.
- Full without-replacement draw of all 83 labels (a permutation): entropy `log₂ 83! = 413.899` bits,
  i.e. 4.986739 bits per symbol — 1.388301 bits (21.8%) below the unconstrained symbol. Equivalently
  the multiinformation of F2237-26 at m=n=83, k_c=1 is `83 ln 83 − ln 83! = 79.871` nats = 115.229 bits.
  So "no repeats *at any distance*" is expensive; "no adjacent repeats" is nearly free.
- With replacement, the expected number of adjacent equal pairs in 1,018 pairs is `1,018/83 = 12.265`
  and `Pr(zero) = (82/83)^{1,018} = 4.375×10⁻⁶`.
- Occupancy with replacement at m=1,027 draws, n=83 bins (F2237-8): expected distinct
  `83(1 − (82/83)^{1,027}) = 82.9997`; at m=24 it is 20.951, at m=41 it is 32.505, at m=83 it is 52.651.
- Coupon completion for 83 labels (F2237-5): `83·H_83 = 415.172` draws.
- Under the maxentropic no-repeat chain the return gap to a given label is geometric with mean
  `1/π = 83` (Kac's lemma, `π_i = 1/E_i T_i`, S2237-31), so `P(gap = 2) = 1/82` and the expected count of
  `aba` triples in 1,009 triples is 12.30.
- Count variance per label: multinomial `1,027·(1/83)(82/83) = 12.224`; the no-repeat chain scales it
  by `(q−2)/q = 0.9759` (second eigenvalue `−1/82`), giving 11.930. A 2.41% variance change is far
  below what 1,027 draws can resolve, whereas the double count changes from 12.3 to 0.
- Runs view of the no-double fact: with `R = 1 + #{i : x_i ≠ x_{i+1}}` runs of equal symbols (the
  NIST runs statistic applied to equality, S2237-34), independent uniform draws over 83 labels give
  `E[R] = 1 + 1,018·(82/83) = 1,006.9`; the recorded zero changes would give `R = 1,019`, i.e. every
  symbol its own run. The runs count is just the double count in another coordinate.
- Distinct ordered pairs at 1,018 bigrams out of 6,806 equally likely unequal pairs:
  `6,806(1 − e^{−1,018/6,806}) = 945.5`.
- Mixing of the maxentropic no-repeat chain: the adjacency `J − I` has eigenvalues `q−1 = 82` (simple)
  and `−1` with multiplicity 82, so after the Perron normalisation the error term of the convergence
  theorem decays like `|θ/λ|^ℓ = (1/82)^ℓ ≈ 0.0122^ℓ` (F2237-20's Theorem 3.17, F2237-21's spectral
  formula), the absolute spectral gap is `γ* = 1 − 1/82 = 0.9878` and the relaxation time `1/γ* ≈ 1.012`
  steps (S2237-32). The histogram therefore reaches 1/83 within about two steps, which is why the
  marginal cannot carry information about the history.

## Arithmetic on the second sitting's formulas (labelled; not a measurement)

Same conventions as above: computed with a calculator from the sources' own formulas, for an alphabet of
q=83 labels and a stream of the recorded size. These are predictions for a hypothetical stream.

- **A third route to `log₂(q−1)`.** F2237-35 states the count outright, `a_n = r(r−1)^{n−1}`, so the
  growth per symbol is `r−1` and the capacity is `log₂ 82 = 6.357552` bits — the same number as
  F2237-16's `log_r(r−1)` (k=1) and F2237-20's Perron root, now obtained from a generating function
  rather than from an adjacency matrix. Sanity check on the generating function: at n=1 it returns
  `r`, as it must.
- **The same count from the cluster method** (F2237-34, arithmetic). For `B = {aa : a ∈ V}` with d
  letters, the clusters of a letter are its maximal runs, so `weight(C[aa]) = −s²(1+s+s²+…) = −s²/(1+s)`,
  `weight(C) = −ds²/(1+s)`, and
  `f(s) = 1/(1 − ds + ds²/(1+s)) = (1+s)/(1 − (d−1)s)`, i.e. `a_n = d(d−1)^{n−1}`; with d=83,
  `a_98 = 83·82^97`.
- **The constraint as an exponential penalty in probability.** With `p_j = 1/83`, F2237-36 gives
  `ρ = 83/82` and `C = 83/82`, so `P(Smirnov at length n) ≈ (83/82)(82/83)^n`: 0.309 at n=98, 0.195 at
  n=136 and 3.97×10⁻⁶ at n=1,027, and exactly 1 at n=1. The rate is `ln(83/82) = 0.012121` nats =
  `0.017487` bits per symbol — numerically the same as the capacity loss above, which is the point:
  the rate loss and the probability penalty are one number.
- **Exactly flat under the constraint, by conditioning.** With `p_j = 1/83`, `p_jρ = 1/82` and
  `1+p_jρ = 83/82`, so `Q = (82/83)²` and `q_j = (1/83)(82/83)²/(82/83)² = 1/83` for every j: the law
  conditioned to be Smirnov is exactly uniform. This is F2237-17's "the Markov chain is the uniform
  distribution" reached by conditioning instead of by Perron–Frobenius, and it says the constraint is
  flat *by symmetry of the constraint*, not by tuning.
- **The finite-population correction on a count** (F2237-29, arithmetic). For k draws without
  replacement from N=83 labels, `Var(S_i) = k(N−k)/N²` against the independent `k(N−1)/N²`, a ratio
  `(N−k)/(N−1)`: 1.000 at k=1, 0.512 at k=41, 0 at k=83. The correction is negligible when the draw
  is a small fraction of the population and enormous when it is a large one — which is the block-draw
  regime and not the 1,027-of-unbounded regime. The pairwise correlation is exactly `−1/(N−1)` =
  −0.012195 at N=83 for every k (F2237-38's NA property, in numbers).
- **Distance-w variant** (arithmetic on F2237-20's Theorem 3.4; no source read today states this case).
  If the constraint forbids equal labels at every lag up to w, the presentation's states are the
  w-tuples of distinct labels and each state has exactly `q−w` successors, so the adjacency has constant
  row sum `q−w` and `cap = log₂(83−w)`: 6.3576 at w=1 (agreeing with the memory-1 number), 6.3399 at
  w=2, 6.2854 at w=5, 5.9069 at w=23, 0 at w=82. At w=23 the loss is 0.4681 bits per symbol (7.34%),
  480.8 bits over 1,027 glyphs.
- **One symbol constrained versus all symbols** (arithmetic on F2237-43 and F2237-16). The published RLL
  family keeps a binary alphabet and constrains runs of one distinguished symbol: at (d,k)=(0,1) the
  capacity is 0.6942 against 1 bit, a 30.58% loss for forbidding "00". Eye fact 2 constrains every pair
  of the 83 labels, i.e. the conjunction of 83 such one-symbol rules, and its capacity is 6.3576 against
  6.3750 bits, a 0.27% loss. The same kind of rule costs about 112 times more, in relative terms, when
  the alphabet is 2 than when it is 83 — which is why the recording literature's numbers look alarming
  and the eye constraint's do not.
- **The block-test ceiling at this corpus size** (arithmetic; the 83-ary adaptation is mine, not a
  published 83-ary test). A q-ary block test at block length m has `q^m` cells: at m=2 and q=83 that is
  6,889 cells against 1,018 pairs, 0.148 per cell before any constraint, and a five-per-cell rule would
  need about 34,445 pairs, 33.8 times the corpus, at 6,888 degrees of freedom. NIST's own binary rules
  (F2237-32, F2237-33) give the matching verdict in the length coordinate: `m < ⌊log₂1,027⌋ − 2 = 8` for
  the serial test and `m < 5` for approximate entropy.
- **Local flatness at this corpus size** (arithmetic on F2237-40). NIST's block-frequency rule
  `M ≥ 20, M > .01n, N < 100` applied to n=1,027 forces `M ≥ 20` and hence `N ≤ 51` blocks; at M=20 there
  are 51 blocks and 51 degrees of freedom, so local flatness is testable at about a 20-glyph granularity
  and not per glyph, and a 20-glyph block holds `20/83 = 0.241` expected copies of any given label.

## Arithmetic on the third sitting's formulas (labelled; not a measurement)

Same conventions: calculator arithmetic on the sources' own formulas, for q=83 labels and a stream of the
recorded size. Predictions for a hypothetical stream, not statistics of the eyes.

- **The no-repeat graph under its published name.** With q=83 labels, d+1=83 so d=82 (F2237-48). At word
  length ℓ=1 the Kautz digraph K(82,1) has `82¹ + 82⁰ = 83` vertices, out-degree 82, and `83·82 = 6,806`
  arcs; an Euler cycle through those arcs is a sequence of 6,806 symbols with every ordered pair of
  distinct labels once and no doubles — F2237-28's cycle reached again, now with a name and a degree
  count. At ℓ=2 it has `82² + 82 = 6,806` vertices and `6,806·82 = 558,092` arcs, the same number as the
  length-3 windows with no adjacent repeat, `83·82²`. The de Bruijn digraph B(82,ℓ) at the same
  parameters has `82^ℓ` vertices (F2237-49), so the loop deletion costs a factor `(83/82)^ℓ` in vertex
  count — the same 1.2% per symbol that the capacity loss already priced.
- **Square-free cost at three letters, and why it does not transfer.** With exp(S) bounded between 1.1184
  and 1.30201064 (F2237-52), the entropy of ternary square-free words is between `log₂1.1184 = 0.1614`
  and `log₂1.30201064 = 0.3807` bits per symbol, against `log₂3 = 1.5850` for the unconstrained ternary
  alphabet: the constraint on repeats of *every* length removes between 76% and 90% of the per-symbol
  information. Nothing here fixes the q=83 rate, and this note does not guess it; the only general
  statement the sources support is that the binary case has *no* infinite square-free word at all
  (F2237-52), so this family needs at least three letters — an alphabet of 2 cannot host the constraint,
  while an alphabet of 83 trivially can.
- **Completion time is minimised by flatness** (F2237-50, arithmetic on the Schur corollary). Flat 83
  labels: `E[X] = 83·H_83 = 415.17`. A histogram whose least frequent label has probability `p_min` forces
  `E[X] ≥ 1/p_min` by the union bound on that label alone (elementary, labelled): at `p_min = 1/83` this
  is 83, at half the flat rate it is 166, at a tenth of it 830. So the near-flat fact 3 is not merely
  compatible with a 1,027-glyph stream — it is the histogram that makes 1,027 draws enough to see all 83
  labels, and any real skew lengthens the stream needed. This is the quantitative version of the
  one-sentence remark in the second sitting (F2237-41).
- **The two-class occupancy curve** (F2237-55, arithmetic). With N=83, m=1 and α, β the two class risks,
  `E[Y_n] = 83 − (1−α)^n − 82(1−β)^n`. At α=β=1/83 this returns `83(1 − (82/83)^n)`: 52.65 at n=83,
  71.90 at n=166, 82.46 at n=415 — the same curve as F2237-8, which is the consistency check that the
  two-class formula is the uniform one when the classes are equal. With one label at α=1/10 and the
  other 82 at β=(9/10)/82 the same n=83 gives `83 − (0.9)^83 − 82(0.98902)^83 = 83 − 0.00016 − 32.81 =
  50.19`, i.e. about 2.5 fewer distinct labels than the flat 52.65. The occupancy curve therefore *does*
  separate flat from skewed at this sample size, which the count variance does not.
- **Costas-style distinctness at 83 labels** (F2237-54, arithmetic). A permutation of 83 labels has
  `83·82/2 = 3,403` displacement vectors, `83−k` of them at lag k. Within a lag the second coordinates
  take at most 165 integer values, so a random permutation has about `C(83−k,2)/165` equal pairs in the
  lag-k row: 20.13 at k=1, 19.64 at k=2, 18.2 at k=5. A Costas permutation has zero in every row. So at
  this order the distinctness constraint is a 20-fold suppression of a quantity that is measurable in
  principle — but on a *permutation* of 83, which is the block object again, not on a 1,027-glyph stream.

- **The finite-block correction to the no-repeat capacity** (F2237-61/F2237-62 with F2237-16, arithmetic).
  The asymptotic capacity of the q-ary no-adjacent-repeat constraint is `log₂(q−1)`, but a *block* of b
  symbols has `q(q−1)^{b−1}` legal words, so the rate available at block length b is
  `log₂q + (b−1)log₂(q−1))/b = log₂(q−1) + (log₂q − log₂(q−1))/b`. At q=4 and b=5 that is
  `1.5850 + 0.4150/5 = 1.6680` bits per nucleotide, and the deployed Bornholt scheme's quoted 1.6 bits/nt is
  96% of it (and 1% *above* the asymptotic 1.5850, which is only possible because of the 4-choice first
  symbol). At q=83 and b=98 the bonus is `0.0175/98 = 0.00018` bits per symbol, i.e. negligible: the
  finite-block correction that matters in DNA code design at 4 letters and 5 nucleotides is three orders of
  magnitude smaller at 83 labels and body length. This is the constrained-coding analogue of the
  finite-population correction, and it is the one place where the note's two literal numbers (18 bits over
  1,027 glyphs) and the coding literature's rate claims can be compared directly.

- **Contiguous repeats are short; gapped repeats are long — and that changes what the copy windows mean**
  (F2237-63, F2237-64; arithmetic). Under uniformity the longest *contiguous* repeat inside one stream of
  m letters sits near `log_{1/p}(m²/2)`; at q=83 and m=1,027 that is `(2·ln1027 − ln2)/ln83 = 2.98`
  glyphs, i.e. three. But the longest `α`-*gapped* repeat sits near `(α+1)·log_83(1027) = (α+1)·1.569`, so
  a repeated window of 30 glyphs is expected as soon as the gap ratio reaches `α ≈ 18.1`, i.e. a gap of
  about 543 glyphs, which is well inside a 1,027-glyph corpus. The recorded windows of fact 6 are
  *non-adjacent* copies, so their length alone is **not** surprising at this n and q: what would be
  surprising is a long window at a *small* gap. This is a correction to how the record's own copy statistics
  should be read, and it is a statement about a random 83-ary stream, not about the eyes.
- **The same number from the other direction** (F2237-62, F2237-64). The counting heuristic that produces
  the gapped-repeat threshold is the same one that produces the expected number of repeated `l`-tuples,
  `C(m,2)p^l`, which at m=1,027, p=1/83 gives `1` repeat at `l = 3` and `2.6×10^{-4}` expected repeats at
  `l = 12`. Both statements are asymptotic and both are known to over-predict at finite n (the sources
  themselves note the bias), so they are used here only as orders of magnitude.

## Stage 2 addendum (third sitting): the constraint on repeats at every distance

The RLL family read in the second sitting constrains runs of one distinguished symbol. The family read in
the third sitting constrains repetitions of *whole blocks*: a square-free word contains no `xx` with x
non-empty, at any offset and any length (F2237-52). Three published facts follow.

(i) The constraint is *incompatible with a two-letter alphabet at all*: only `λ, a, b, ab, ba, aba, bab`
are square-free, and "appending any letter to those two words inevitably results in a square". So the
"minimal alphabet for the constraint" grows with the strength of the constraint: 2 letters for
no-adjacent-repeat (trivially, `abab…`), 3 for square-free, 4 for the `(7/4)⁺`-power-free words quoted in
S2237-47's neighbourhood. With 83 labels this is never the binding constraint.

(ii) The cost is not small. Ternary square-free words grow at rate between 1.1184 and 1.30201064 against 3
for the full shift (F2237-52, F2237-53: upper bound 1.30178858, lower bound 1.30125, so the constant is
known to about 0.04%). This is the opposite end of the cost scale from the no-adjacent-repeat constraint,
which costs 0.27% at 83 labels: forbidding repeats of every length is expensive, forbidding the length-one
repeat is nearly free at large alphabet.

(iii) **A correction to the earlier sittings.** Stage 3 said that any genuine repeated window refutes"the constrained object". That is true of the two de Bruijn objects, because they constrain *pairs*. It is
**not** true of square-freeness: a square is an *adjacent* repetition `xx`, and the recorded windows of
fact 6 are repeats at a distance of at least about 24 glyphs, i.e. `x…x`, not `xx`. A stream can be
square-free and still carry every recorded copy window, provided no copy sits immediately after its
original. So square-freeness is *not* refuted by the record, is not a mechanism that predicts anything
about the copies, and adds a third member to the "compatible with the copies" list beside the distance-w
encoder of the second sitting. What it does predict is strong and cheap: no `xx` of any length, which at
1,027 glyphs means the shortest repeated adjacent block is absent — a handful of integers to check.

(iv) **What no constraint can remove.** Dejean's threshold (F2237-57) says that over three letters theminimal avoidable power is `(7/4)⁺`, i.e. *every* infinite ternary word contains a factor of exponent
greater than 7/4, while square-freeness is achievable. So repetition in a long word is not optional in
general: over any fixed alphabet some repeated-block structure is forced, and the informative question about
the eyes is therefore never "are there repeats" but "at what offsets and lengths do they appear, and are
those compatible with the constraint the mechanism claims". This is a formal version of a point the record
already makes informally (facts 6–8, 15–17), and it does not depend on any count taken here.

## Stage 2 addendum (fourth sitting): the constraint that forbids a repeated *multiset*

The square-freeness of the third sitting forbids an adjacent copy of a word. F2237-68 gives the weaker
and, for this question, more interesting relative: an abelian square is an adjacent pair `uv` whose
halves have the same *Parikh vector*, i.e. the same multiset of letters in any order. Three statements
follow, each with its own parameters.

(i) At half-length one the two constraints coincide. If `|u| = |v| = 1`, `P(u) = P(v)` means the two
letters are equal, so an *abelian* square of half-length 1 is exactly an adjacent double. Eye fact 2 is
therefore the h=1 case of the abelian-square constraint and says nothing about h ≥ 2. This is the same
structural point the third sitting made about ordinary squares, in a weaker constraint.

(ii) The alphabet threshold is 4, not 3. Table 3 of S2237-71 records the minimum number of
distinct/non-equivalent abelian squares in a length-`n` word: "conjectured ⌊n/4⌋" over 2 letters,
"conjectured ≤ 3" over 3, and 0 over 4 — Erdős conjectured avoidability on 4 letters in 1957 and
Keränen built the word with an 85-uniform morphism. So the family of constraints "no repeated multiset",
"no repeated word", "no repeated letter" needs 4, 3 and 2 letters respectively to be satisfiable
infinitely; at 83 labels none of them binds, and the informativity of the whole family for these eyes
sits entirely in the *half-lengths* the record can and cannot see.

(iii) A block draw satisfies the strong version for free (arithmetic on F2237-68's definition). Inside a
permutation all letters are distinct, so two disjoint consecutive halves cannot have equal Parikh
vectors: a without-replacement block of 83 is abelian-square-free at every half-length up to 41. So this
constraint is another member of the "compatible with the copies and with a block generator" list, and it
adds a prediction the record has not tested: no adjacent pair of half-blocks of equal length shares a
multiset, at any `h` from 2 to 8 within a body.

(iv) The published rich words show the other direction. Fici–Mignosi's "uniformly abelian-square rich"
property (quoted in S2237-71) requires *every* length-`n` factor to carry at least `Cn²` abelian-square
factors, and Thue–Morse and certain Sturmian words have it. So structured, highly non-random words can be
*saturated* with repeated multisets, which is the opposite of what the eyes' flat histogram suggests: the
record's near-flat histogram is a statement about the whole 1,027 glyphs, not about any local window, and
the abelian-square census is the local counterpart that would test it.



A de Bruijn sequence of order two over an 83-symbol alphabet has, by F2237-25 with k=83 and n=2,
period `83² = 6,889`, and each of the 6,889 ordered pairs — including the 83 pairs `(a,a)` — occurs
exactly once per period. Two consequences follow by arithmetic from the definition: (i) such a cycle
contains exactly 83 adjacent equal pairs per period, one for each symbol, so its no-double rate is not
zero; (ii) every ordered pair is unique within a period, so a window of length ≥ 2 repeats only at a
multiple of 6,889. A third consequence is worth recording because it cuts the other way: each symbol
begins exactly 83 of the pairs, so each symbol occurs exactly 83 times per 6,889 — the plain order-2
de Bruijn object is *exactly* flat, and therefore satisfies eye fact 3 perfectly while failing fact 2.

de Bruijn's own §4 object (F2237-23) is the no-repeat variant: over {0,1,2} the admissible n-tuples
are those with no two consecutive equal digits, there are `3·2^{n−1}`, and a Q_n-cycle of exactly that
length lists each once. F2237-28 gives the general alphabet: for any set S and any r there is a cycle
of length `|S|(|S|−1)^r` with all ordered (r+1)-tuples distinct and no equal neighbours. With r=1 and
|S|=83 this is a cycle of `83·82 = 6,806` symbols containing every ordered pair of *distinct* labels
exactly once and no doubles at all. (The graph used in that lemma is the one usually called the
no-repeat or de Bruijn-without-loops graph; no source read today names it "Kautz", so that name is not
attributed here.)

Judgement tied to the recorded repeats. [EYE_FACTS](../EYE_FACTS.md) fact 7 records a proposed source
contract of 18 windows and 378 equalities, fact 6 records 18 nonliteral windows of length at least 24,
and fact 8's independent selection finds 25 windows. If any of those windows is a genuine equal-text
copy of length ≥ 2, then the eyes contain a repeated ordered pair, and *neither* de Bruijn object can
host it: the plain object allows each pair once per 6,889 and the no-repeat object allows each unequal
pair once per 6,806, while all nine bodies together are 1,027 glyphs — less than a sixth of either
period. A copy of 25–34 glyphs would have to sit a full period apart, which is impossible inside 1,027
glyphs. This is conditional on the copies being real (facts 15–17 record that the literal copy
assertions conflict with the right-action family), and it is a statement about the objects, not a
measurement: no count was taken here. Note also what the copies do *not* refute: a block
without-replacement generator is only excluded if the copy offset is shorter than the block length,
which the record does not state.

**Stage 3 addendum, second sitting.** The primary universal-cycle paper (S2237-40) and Sawada's survey
(S2237-42) put the de Bruijn object inside a family with an exact existence criterion: "such a set S will
have a universal cycle if and only if its corresponding de Bruijn graph has an Euler cycle", i.e. iff
in-degree equals out-degree at every vertex and the graph is strongly connected. Two consequences matter
here.

(i) The no-repeat object is not exotic. Deleting the loops from the order-2 de Bruijn graph over 83
labels leaves every vertex with in-degree = out-degree = 82 (each label has the 82 labels other than
itself as successors) and, for 83 ≥ 3, strongly connected; the criterion is met and a cycle of length
`83·82 = 6,806` exists — F2237-28 reached from the other direction, and de Bruijn's own Q_n object
(F2237-23) is its 3-symbol ancestor.

(ii) The published response to a no-repeat requirement is to change the representation, not to allow
repeats: "it is clear why we must in general take N > n since blocks of length n must always consist of n
distinct symbols" (S2237-40 §4), and Sawada records that permutations in one-line notation have no
universal cycle while a shorthand representation does (F2237-39). As a design judgement, this is the
sharpest thing the universal-cycle literature says about the eyes: a stream that lists objects *and*
never repeats has to encode the object in a derived form (order type, shorthand), so a no-repeat eyes
stream carrying 18 repeated windows would have to be the derived form, not the literal one. That is a
judgement tied to the copy windows of fact 6, not a measurement.

## Stage 4 · what each mechanism predicts for a 1,027-glyph, 83-label stream

Every line names its source and the recorded fact it touches. "Predicts" means predicts, not measures.

- **No-replacement draw.** Drawing k positions from 83 labels without replacement gives each label
  `E[S] = k/83` and `Var(S) = k(83−k)/83²` (F2237-29 with n=83, ℓ_i=1), and a run longer than 83 is
  impossible: at k=83 the block is a permutation, the variance is zero, the histogram is exactly flat
  and nothing repeats at any distance (F2237-2, F2237-4, F2237-26, F2237-29). It predicts more than
  fact 2 (zero repeats at every lag below the block length, not just adjacent) and more than fact 3
  (exact, not near, flatness); the bodies of fact 1 are 98–136 glyphs, so one block cannot cover a body
  and the mechanism must renew about 13 times over 1,027 glyphs. The same cap appears in the universal-
  cycle literature: cycles for the *k-permutations* of an n-set exist only while k < n, because a word
  of distinct letters cannot be longer than its alphabet (S2237-24's problem list, PROBLEM 477). The
  excess over the recorded facts is its signature.
- **Occupancy with replacement.** After m draws the expected number of distinct labels is
  `83(1 − (82/83)^m)` (F2237-8), which is 82.9997 at m=1,027; it predicts a near-flat but not exactly
  flat histogram, and about 12.265 adjacent equal pairs in 1,018 pairs, with `Pr(zero) = 4.375×10⁻⁶`
  (arithmetic). That is the direct clash with fact 2: occupancy alone is excluded, and only a no-repeat
  rule or a reader that cannot repeat makes fact 2 likely.
- **Reinforced urn.** A d-colour Pólya urn limits to a Dirichlet frequency vector (F2237-9), i.e. a
  random, generally uneven histogram. It predicts a non-flat histogram, so it points away from fact 3;
  it is the natural null for "flatness is evidence of something".
- **No-repeat constrained encoder at capacity.** For an r-ary alphabet the capacity is `log_r(r−1)`
  (F2237-16 with k=1), i.e. `log₂82 = 6.357552` against `log₂83 = 6.375039`, a loss of 0.017487 bits
  per symbol (0.274%, 18 bits over 1,027). The extremal measure is the unique maxentropic Markov chain
  (F2237-17, F2237-20), and for k=1 it is the uniform distribution (F2237-17 Lemma 3): marginals
  exactly 1/83, all 6,806 unequal pairs equal, and `μ(ab^i)=μ(ba^i)=μ(ac^i)` (F2237-16 Theorem 2). It
  therefore predicts *exactly* facts 2 and 3 and nothing else. Two further predictions are testable:
  the change stream is constant (F2237-18), so no information can sit in it; and the return gap is
  geometric with mean 83, so `aba` triples should occur at rate 1/82.
- **de Bruijn traversal.** The plain order-2 object predicts period 6,889, every ordered pair once,
  83 doubles per period and an exactly flat histogram (each symbol 83 times); the no-repeat object
  predicts period 6,806, every unequal pair once, no doubles, and also exact flatness (each symbol
  appears 82 times per period, arithmetic). So fact 3 alone cannot choose between them or between them
  and the maxentropic chain; fact 2 picks the no-repeat object or the chain, and the copies pick
  neither. Both de Bruijn objects predict a rigid pair structure that any genuine repeated window
  refutes (Stage 3), and neither can be a 1,027-glyph fragment carrying 18 windows.
- **What separates them.** Four observables, cheapest first. (i) The count of equal labels at gap 2
  (the `aba` pattern): a block draw gives zero; the maxentropic no-repeat chain gives about 12.3 in
  1,009 triples; a no-repeat de Bruijn fragment also gives about 12.3, so gap 2 separates *block* from
  *adjacency-only* but not Markov from de Bruijn. (ii) Pair uniqueness at lag 2, i.e. whether any
  trigram repeats: de Bruijn objects give none outside copies, the Markov chain repeats freely.
  (iii) The prefix occupancy curve of distinct labels (identity up to 83 for a block draw; F2237-8's
  curve for occupancy). (iv) The conditional entropy given one previous symbol, which is `F_1` and
  equals the entropy rate only for a memory-one source (F2237-12). The *marginal* facts 2 and 3 cannot
  separate any of these mechanisms: at a small sampling fraction the without- and with-replacement
  laws differ in relative entropy by only `((c−1)/2)(−log(1−s)−s) ≈ (c−1)s²/4` (F2237-27), and the
  no-repeat chain changes count variance by 2.41% while changing the double count from 12.3 to 0.
  Only the gap, pair and occupancy structure can discriminate, and every such test must mask the
  recorded copies. The disagreement begins exactly at three symbols: the first two symbols of a
  without-replacement draw from an 83-label urn with one ball per label have joint law `1/(83·82)` on
  unequal pairs and zero on equal ones, which is exactly the stationary pair law of the maxentropic
  no-adjacent-repeat chain; but the third symbol differs. The chain allows `X_3 = X_1` with probability
  `1/82` (the `aba` pattern, `1/(83·82²)` per ordered triple), while the urn gives it probability zero
  and instead requires `X_3` to be one of the 81 remaining labels. Harremoës–Matúš bound the adjacent
  mutual information of the without-replacement draw by `(C−1)/(N−j)²` (Lemma 4.2, read through
  S2237-30), which at the first step of an 83-ball, 83-colour urn is `82/82² = 0.012195` nats =
  0.017594 bits, within 0.6% of the chain's exact `log(83/82) = 0.017487` bits — so pairwise statistics
  cannot separate the two mechanisms, and only the third-symbol (and longer) structure can.

## Stage 4 addendum, second sitting: one bullet split, and a ceiling on the instrument

The first sitting listed six mechanisms. The second sitting does not add a seventh: it splits the
no-repeat encoder bullet into two members, because the literature distinguishes a *memory-1* constraint
from a *distance-w* one, and they predict different things.

- **No-repeat encoder, memory-1 member** (as above): capacity `log₂82`, maxentropic law uniform over the
  82 allowed successors, *exactly* facts 2 and 3, `aba` triples at rate 1/82 (about 12.3 in 1,009
  triples), flatness exact by the constraint's own symmetry (F2237-35, F2237-36: the conditional law is
  uniform for every letter, and the constraint is invariant under permuting labels).
- **No-repeat encoder, distance-w member.** Forbidding equal labels at every lag up to w keeps exact
  flatness (same symmetry argument) and keeps fact 3, strengthens fact 2 to "no equal labels at any lag
  ≤ w", and costs `log₂(83/(83−w))` bits per symbol: 0.0352 at w=2, 0.4681 at w=23 (7.34%). This member
  is the first mechanism in the list that is *compatible with the recorded copies and with a renewal
  block at the same time*: if the 18 windows of fact 6 sit at offsets larger than w, a distance-w
  generator reproduces them happily, whereas the block draw of I2237-1 needs the copy offset to exceed
  the block length. It also predicts something the memory-1 member does not — zero equal labels at lag 2
  — so the `aba` count separates them, which corrects the first-sitting sentence that gap 2 separates
  only block from adjacency-only.
- **The instrument ceiling.** The published asymptotic block-level instruments cannot check the difference at
  this corpus size in either coordinate. In the length coordinate NIST's own rules allow m ≤ 4 (F2237-33)
  or m ≤ 7 (F2237-32) at n=1,027; in the alphabet coordinate an 83-ary m=2 test has 6,889 cells against
  1,018 pairs, and the Markov order test has (83−1)² = 6,724 degrees of freedom (F2237-46) — the same
  verdict from two literatures. So "no structure beyond the forbidden pair" is not assertable from a χ²
  battery, and any claim to the contrary is a statement about the instrument, not about the stream. The
  ceiling is *not* absolute: the exact surrogate test (F2237-47) is valid at any sample size, but it
  needs a uniform sampler for the null hypothesis, which is a stronger object than a shuffle; and a
  one-cell statistic with an exact binomial null (I2237-9, I2237-11) needs no table at all. What is not
  available is a powered *omnibus* test.
- **The two recorded facts point the same way, not opposite ways.** Bloom's theorem (F2237-41) says
  uniformity *minimises* the chance of a repeat: any skew in the 83-label histogram would make the zero
  doubles harder, not easier. So fact 3 cannot be evidence for fact 2 and cannot substitute for a
  no-repeat mechanism; the two facts are one constraint plus one symmetry, and the mechanism must supply
  both. The magnitude of the skew effect at the source's own scale is small (.5073 to .5101 at n=23 with
  365 days and 10 classes), which is consistent with 2234's finding that the histogram is only assertable
  to about 0.10 in total variation: the eyes' histogram is not flat enough to matter either way.

## Stage 4 addendum, third sitting: the three mechanisms that were missing

- **The histogram as a cost, not a symmetry** (F2237-50, F2237-55). Fact 3 (near-flat) and fact 2 (no
  doubles) were treated in the second sitting as one constraint plus one symmetry, with the direction of
  the effect supplied by Bloom's theorem. The coupon literature supplies a second and stronger direction:
  flat is the *stochastic minimum* of the completion time, so a flat histogram is what makes a 1,027-draw
  stream able to show all 83 labels, and `E[X] ≥ 1/p_min` is the crude form of the same statement. The
  prediction is that a generator whose histogram is skewed needs *more* than 1,027 draws to cover the
  alphabet — and the first-completion positions of I2237-6 are therefore a test of skew, not only of
  occupancy.
- **Kautz naming changes no prediction but fixes the branching factor** (F2237-48, F2237-49). The
  no-repeat digraph on 83 labels is K(82,1): 83 vertices, out-degree 82, and the de Bruijn digraph at the
  same parameters is B(82,1) with out-degree 83 including the loops. So a reader built on the constrained
  graph chooses among 82 successors and not 83 — which is exactly the 1/82-versus-1/83 distinction that
  I2237-9 tests, now with a published name and a degree count behind it. The Kautz literature also makes
  the *pair* version of the object (every unequal ordered pair once, 6,806 symbols) a standard network
  topology rather than an exotic construction, which is a reason to expect such objects to appear in
  engineering-style puzzle generation.
- **Designed distinctness of a different kind** (F2237-54, F2237-56). Costas permutations forbid a
  repeated displacement vector (zero duplicates in every lag row of the difference triangle, against about
  20 per lag row for a random permutation at order 83); group sequencings forbid a repeated partial
  product (a permutation of the 83 labels whose 83 partial sums are all distinct, equivalently a complete
  latin square and a decomposition of the complete digraph into 83 Hamiltonian paths). Neither constrains
  *distances between copies*, so neither is refuted by the recorded copy windows, and neither predicts
  anything about a stream longer than one block. Their signature is a duplicate-free lag structure, which
  is what I2237-13 measures — and the fact that some small groups are *not* sequenceable (Q_8, D_6, D_8)
  is a reminder that these designs have arithmetic obstructions, so "a designed block" is not a
  cost-free hypothesis.

- **An occupancy law that predicts the opposite histogram** (F2237-58, F2237-59). The Ewens
  infinite-alleles occupancy has `E[K_n] = Σ_{j=1}^n θ/(θ+j−1)` distinct types in n draws, and its author's
  own summary says the *least* likely configuration is the one in which all observed types occur with equal
  frequency. So of the four occupancy laws now in this note, uniform sampling with replacement has flat
  *marginals* but a random histogram, the maxentropic no-repeat chain has an exactly flat law, the two-class
  risk model allows a chosen amount of skew, and this one makes flatness the *improbable* configuration.
  Fact 3 therefore does discriminate among occupancy models even though it cannot discriminate among the two
  no-repeat mechanisms: a flat 83-label histogram at 1,027 glyphs is the least Ewens-like outcome.
- **Exact flatness as a design constraint, priced** (F2237-60). The coding-theory object for "every label
  exactly the same number of times" is a constant-composition word, and the number of such words is the
  multinomial `n!/(w_0!…w_{q−1}!)`. Requiring exact flatness at n=1,027 and q=83 (the balanced integer
  composition 31 parts of 13 and 52 of 12) leaves `2^{6290.96}` words out of `83^{1027} = 2^{6547.17}`, a
  cost of 256.2 bits, or 0.249 bits per symbol: about fourteen times the cost of the no-adjacent-repeat
  rule (18 bits) and about a fifth of the cost of a full permutation (1,426 bits over the same 1,027
glyphs). So fact 3, if it is a
  design constraint rather than an accident of large q, sits between the two: cheap enough to be plausible,
  expensive enough to be a real constraint.

## Stage 4 addendum, fifth sitting: the rarefaction object, and the ceiling on estimates

- **The prefix-occupancy curve has a published exact form, and it is the finite-population one** (F2237-71).
  I2237-2 proposed the prefix occupancy curve but compared it only with the *with-replacement* law
  `83(1−(82/83)^m)` (F2237-8) and with the identity curve of a block draw. The ecology literature calls this
  curve *rarefaction*, defines it as the expected number of types in a random subsample of size m from a
  reference collection, and attributes the formula to Hurlbert (1971) and Tipper (1979) — a
  **without-replacement** expectation on a finite collection, which is exactly the reference that I2237-2
  was missing. Its value for the eyes is that it supplies a third reference curve sitting between the two
  the note already had: a 1,027-glyph stream with counts 12–13 per label is a finite collection, and the
  rarefaction curve of that collection is computable from its own histogram without assuming any generator.
  Stated as a prediction: a block-draw generator's prefix curve is *above* the independent curve at small m,
  an independent generator follows `83(1−(82/83)^m)`, and rarefaction of the observed collection is the
  in-between reference that neither extreme implies. No count was taken here.
- **The estimation ceiling, applied to this note's own proposals** (F2237-69, F2237-70). Two of the ideas
  above rest on estimators: I2237-5 on an entropy estimate and I2237-19 on a coverage estimate. At n=1,027
  and q=83 the first carries an unavoidable downward bias of 0.058 bits in its marginal form and 4.88 bits in
  its conditional form, and the second is degenerate because no label is expected to appear once. So the
  order of work is fixed by the sources: the counting statistics (I2237-4, I2237-9, I2237-12, I2237-14,
  I2237-15, I2237-18) come first because they need no estimator and carry no bias, and the estimation
  statistics come last, if at all.


## Stage 4 addendum, fourth sitting: the sign and the lag profile of the dependence

The three earlier sittings recorded the *strength* of the without-replacement dependence (a variance
ratio, a relative-entropy bound) and concluded that only third-symbol structure separates a block draw
from a maxentropic no-repeat chain. F2237-66 states the pairwise law in a form that adds one thing the
earlier items did not: the sign and the lag profile.

- **The correlation is a constant with a sign.** For any two distinct positions `i ≠ j` inside one
  without-replacement block, `cor(X_i, X_j) = −1/(m−1)`, and the source stresses that this "depends only
  on the population size and not on the number of type 1 objects". With `m = 83` that is exactly
  `−1/82 = −0.012195`, the same number the note already derived twice (F2237-29's variance ratio, and
  F2237-38's negative association), now with a textbook derivation and a composition-independence clause.
- **The lag profile is flat, not decaying** (arithmetic on F2237-66). Because the draws in a block are
  exchangeable, the covariance is the same for every pair of distinct positions, so a block draw's
  indicator correlation at lag `k` is `−1/82` for *every* `k` while both positions lie in the same block,
  with no decay in `k`. The maxentropic no-adjacent-repeat chain has the second eigenvalue `−1/82`
  (arithmetic recorded earlier), so its lag-`k` correlation is `(−1/82)^k`: `−0.0122` at lag 1,
  `+0.000149` at lag 2, `−1.8×10⁻⁶` at lag 3. An independent source has 0 at every lag. So the *shape in
  k* — constant versus alternating-and-decaying versus flat zero — separates the three mechanisms, and it
  does so with a signed statistic rather than a count.
- **A consistency check on this note's own arithmetic.** Substituting `r = 1`, `m = 83` into
  F2237-66's variance gives `k(1/83)(82/83)(83−k)/82 = k(83−k)/83²`, which is exactly the expression this
  note obtained from F2237-29's factorial moments. Two independent presentations of the finite-population
  correction therefore agree on the number used in the Stage 4 bullet, and the correction is a factor
  `(83−k)/82` on the independent variance: 0.012 at `k = 82`, 1.000 at `k = 1`.
- **What this does not do.** It does not strengthen the marginal case. At `n = 1,027` a correlation of
  `−0.0122` per pair is far below what 1,026 usable pairs can resolve without pooling, and pooling across
  lags is exactly what the recorded copy windows corrupt. It is a prediction with a clean shape, not a
  measured effect, and no such statistic was computed here.



## Arithmetic on the fifth sitting's formulas (labelled; not a measurement)

Same conventions: calculator arithmetic on the sources' own formulas, for q=83 labels and a stream of the
recorded size. Predictions for a hypothetical stream, not statistics of the eyes.

- **The entropy bias at this corpus size, marginal and conditional** (F2237-70, arithmetic). With m=83 and
  n=1,027 the Miller–Madow bias is `(83−1)/(2·1,027) = 0.039922` nats = `0.057595` bits, i.e. 0.90% of
  `log₂83 = 6.375039`. An estimate would therefore come out about 0.058 bits low even for a perfectly flat
  source, which is 3.3 times the *whole* no-repeat constraint's cost (0.0175 bits). With one previous glyph
  as the context the state count is `m = 83² = 6,889` and the usable count is `n = 1,018`, so the same
  formula gives `6,888/2,036 = 3.383` nats = `4.881` bits against a total of `log₂82 = 6.3576` — 77% of the
  quantity being estimated. This is why I2237-5 has to be restated as a ceiling with an explicit bias
  subtraction rather than an estimate, and why the 83-ary m=2 table is not merely low-powered (F2237-46) but
  unestimable.
- **Good–Turing is degenerate at these parameters** (F2237-69, arithmetic). `P0 = n1/N` needs singleton
  types. Under the flat histogram the record describes (12 or 13 occurrences per label) `n1 = 0` and the
  estimate of unseen mass is exactly 0; but under independent uniform draws the expected number of labels
  seen exactly once is `1,027·(82/83)^{1,026} = 0.0041` labels — also effectively zero. So the estimator
  that is sharp in a corpus where most types are rare is *uninformative* in one where every label appears a
  dozen times, and the singleton count cannot separate a designed flat histogram from an i.i.d. one at
  `n/q = 12.4`. What it would separate is skew: a generator with a rare class makes `n1` large and the
  unseen mass positive, which is the same direction as F2237-50's completion bound and F2237-41's birthday
  direction, from a third literature.
- **What this does not license.** Neither formula is an Eye statistic. The bias numbers are properties of an
  estimator applied to a hypothetical stream of the recorded size; they say what any future measurement of
  this note's own predicted quantities would be able to resolve, and nothing about what the eyes contain.

## Stage 4 addendum, sixth sitting: the separator the permutation literature removes

- **A block draw and an independent draw are indistinguishable in their order statistics** (F2237-72 to
  F2237-74). The within-block sequence of a block draw is a uniform permutation, and the relative order of
  independent continuous draws is one too, so descents (Eulerian, mean 41 of 82 positions at d = 83),
  alternating patterns (Euler numbers, a vanishing fraction) and the longest increasing subsequence
  (14.5 ± 1.9 at N = 83) predict the *same* thing under both mechanisms. A test built on any of them tests
  neither. This is the only bullet in this section that predicts nothing distinguishing, and it is stated
  so that no later reader mistakes an order-based statistic for a mechanism test. Against recorded facts 2
  and 3 it is silent: both are equality facts, and order statistics are blind to equality.
- **The exception is a designed order** (F2237-72's alternating permutations, and the terrace/sequencing
  family at S2237-58). A zigzag or a terrace is defined by its ascent-descent word *in the generator's own
  label order*; a relabelling destroys the property. So this is a real prediction beyond "no doubles,
  near-flat", but it is a prediction about a *design*, not about a sampling process, and it can only be
  written down if the 83 labels come with an authored order — which the record does not supply (the
  inventory is a set of glyphs).
- **Consequence for I2237-15, one line and no new source:** under any no-repeat rule a sliding 83-window of
  distinct labels *is* a permutation by construction, so a permutation-window test reads the rule's
  occurrence rate and nothing else; the permutation literature adds no power to it.

## Stage 5 · what was followed, and what was declined

**Fifth sitting.** The only route left in the brief was its Stage 5 fallback, "the most promising
references met so far", and the most promising of those was the estimation side of occupancy, which the
note had not opened at all: every earlier item describes a process, none describes what a *sample* of
1,027 draws from 83 labels can be made to say. Three references met in the first sitting's own vocabulary
(the Good–Turing estimate, which F2237-8's occupancy paper names; Chao–Shen's coverage-adjusted
estimator, which appears in the same literature; and the ecology rarefaction curve, which is the same
object as this note's prefix-occupancy idea) were followed to their original statements: Gale and
Sampson's account of Good–Turing with its worked example and its two stated limits, Vu–Yu–Kass for the
plug-in entropy bias, and Chao et al.'s rarefaction–extrapolation framework for the definition and
attribution of the rarefaction object. All three were fetched as public PDFs on 2026-12-02 (HTTP 200,
1,609,879, 860,276 and 1,267,127 bytes). What the first two produced is a correction rather than an
addition: the note's earlier claim that the two recorded facts cannot be *tested* at this size now has a
companion claim, that two of the mechanisms' distinguishing quantities cannot be *estimated* at this size
either, with the numbers. The third produced no number at all — its two-column layout extracts with the
binomial coefficients displaced — and is recorded only for naming the object.

Lane 2's not-yet-visited entry after 2237 is "the references met in the coding and probability reading",
and that is exactly what the second sitting followed, in this order: the NIST battery (because every
statement about "no detectable structure" needs the instrument's own limits), the cluster method and
Smirnov words (because they give a second and third route to the count and a structural description of a
no-repeat stream), the universal-cycle primary paper and a modern construction survey (because Stage 3
asked for one and the existence criterion was missing), and negative dependence (because it is the one
published statement that says *how much* flatter a without-replacement draw is than an independent one,
and the answer is "by `(83−k)/82` in variance, exactly `−1/82` in correlation"). Last came the
constrained-coding textbook and the Immink–Siegel–Wolf recorder survey, because Stage 2 asked for one
accessible RLL survey and the first two routes had failed. Two routes stay dated negatives rather than
guesses: `immink.com` served a 114-byte stub to every path tried, and the CMRR book's own chapter files
4–5 have an unusable text layer — the book's single-file edition, fetched later from the Technion mirror,
is the one cited. The Maple packages were not downloaded and nothing depends on them. Nothing from
the famous-puzzle history, from 2228's attack minimums, 2230's card protocols, 2234's sample-size and
selection material or 2236's shuffle mixing was reopened.

**Fourth sitting.** Lane 2's remaining note after this step is still "the references met in the coding and
probability reading", and the fourth sitting followed it to the two references the earlier sittings had
left as second-hand: the hypergeometric's own textbook moments (S2237-69, which replaced a re-derivation
from a paper's factorial moments with a stated theorem and turned up the composition-independence clause)
and an introductory teaching statement of the same model (S2237-70). The abelian-square route, whose
author listing returned 404, was reached instead through Simpson's survey (S2237-71), which supplies the
multiset-copy definition, the 2/3/4-letter thresholds and the h=1 coincidence with eye fact 2. One further
route was declined rather than guessed — Project Euclid's Diaconis–Freedman full text (bot wall) — so the
1980 original stays unread and is recorded as a dated negative.

## Ideas (none run)

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| I2237-1 | Gap census scoped to model comparison: count equal-label pairs at lags 1–20 outside the recorded copy cells and compare the numbers with zero (block draw), 1/82 per position (maxentropic no-adjacency-only chain) and 1/83 (independent draws). The exact three-symbol separator is the `aba` pattern: probability `1/(83·82²)` per ordered triple under the chain and exactly 0 under a without-replacement urn with one ball per label. | The models predict 0 versus about 12 per lag, so the informative split is block versus not; fact 83 already showed this statistic cannot classify move width (25/25, 30/24, 21/28 of 40), so this row may only report a descriptive model comparison and must not be sold as a width test. | 45–60 min plus a shuffled-gap null; lower value than it first appears because of the fact-83 power result |
| I2237-2 | Prefix occupancy curve: for m = 8, 16, 24, 41, 64, 83 count distinct labels in the first m cells of each body and pool; compare with 20.951, 32.505, 52.651 at m=24/41/83 and with the identity curve of a block draw. | A pooled deficit of several labels at m=83 favours occupancy; exact 83 at m=83 favours a block. | 40–60 min, no solver |
| I2237-3 | Residue-class flatness: if the population were renewed every 83 cells, the 83 residue histograms would each be near-flat with about 12 members; check all 83. | A block generator predicts it; a Markov reader predicts the same marginal, so a clean refutation is possible but a pass is uninformative. Second-sitting caveat: 83 classes of about 12 falls below NIST's `M ≥ 20` block floor (F2237-40), so this design sits outside the published regime, and the within-regime version is a 51-block test at M=20, which is a coarser and different statement. | 30–45 min |
| I2237-4 | Pair-uniqueness certificate from the recorded windows alone: list the repeated ordered pairs each window of length ≥ 2 forces, and compare with the uniqueness a de Bruijn order-2 fragment requires. | If the windows are genuine, a pair-unique object is refuted with no new data; the same list gives the mask that I2237-1 and I2237-7 must use. | 20–30 min, bookkeeping |
| I2237-5 | Conditional-entropy ceiling: estimate `F_1` over the nine bodies with a bias-corrected estimator and compare with `log₂82 = 6.3576`. | A maxentropic no-repeat source sits at 6.3576; any residual structure sits below it. This is a ceiling, not a fit. | 60–90 min including a synthetic bias check |
| I2237-6 | Coupon-completion timing: find where the last of the 83 labels first appears in each body; compare with `83·H_83 = 415.17` and with 83. | Bodies are 98–136 glyphs, all shorter than 415 and all longer than 83, so frequent completions refute occupancy and non-completions in the first 83 refute a single block. | 30 min |
| I2237-7 | Bigram occupancy: count distinct ordered pairs and compare with `945.5` expected from 1,018 draws over 6,806 equal pairs, and with 1,018 distinct for a pair-unique fragment. | The gap between 945.5 and 1,018 is large enough to see at this size, but copies inflate repeated pairs, so the count must be taken outside the copy cells. | 45 min |
| I2237-8 | Sensitivity of I2237-1 to the copy hypothesis: rerun the gap census under the 18-window mask, the 12 merged windows of fact 9, and no mask at all. | If the verdict flips between masks, the test is about the copy hypothesis rather than about the generator. | 45–60 min |
| I2237-9 | Single-cell `aba` test instead of a block table: count the positions with `x_i = x_{i+2}` (about 1,009 usable triples after body breaks) and compare with an exact binomial tail under `p = 1/82` (memory-1 no-repeat chain: mean 12.30, `P(0) = (81/82)^{1,009} ≈ 4.5×10⁻⁶`) and under `p = 0` (any distance-w design with w ≥ 2). Report the count, not a χ² over 6,889 cells. | A zero count is the distance-w signature and is impossible to reach under the memory-1 chain; a count near 12 is the opposite. This is the only form of the test that the corpus can actually power (see the arithmetic note on 6,889 cells versus 1,018 pairs). | 20–30 min plus a shuffled-label null |
| I2237-10 | Pooling audit of the record's no-double and window statistics: for every published count state whether it is pooled over nine bodies or per body, and recompute the per-body view for the no-double fact, where the per-body probability under i.i.d. uniform is about 0.31 at n≈100 against 3.97×10⁻⁶ pooled. | A per-body treatment of the no-double fact has almost no power (nine units against p≈0.31); if any published claim rests on per-body counts it is weaker than it looks, and if the windows were selected per body the correction differs from the pooled one. | 30–45 min, bookkeeping only |
| I2237-11 | Self-consistent null for the double count: instead of a flat reference, use the observed histogram as the plug-in null, whose expected adjacent-equal pairs are `1,018·Σ_i p̂_i² = 1,018(1 + χ²/n)/83 ≥ 12.265`, so the reference expectation can only rise with skew (F2237-41). | Under any histogram compatible with the record, independent draws give at least about 12.3 doubles, so a zero count cannot be attributed to a skewed label distribution; the test removes the last escape route for an i.i.d. source. | 15–20 min, no solver |
| I2237-12 | Block-complexity profile at n = 3, 4, 5, 6 (n=2 is I2237-7): count the distinct n-blocks in each body and pool, and compare with the saturated counts of a legal-word process (`83·82^{n−1}`) and with the `qⁿ` ceiling (F2237-45). | A no-repeat Markov source saturates the legal count at every small n; a de Bruijn order-2 fragment has p(2) = number of pairs and then saturates immediately; any copy window forces a deficit. The profile is a handful of integers, so it needs no cell table and no power argument beyond ordering. | 20–30 min, no solver |
| I2237-13 | Lag-wise difference-duplicate census (the Costas/Kautz signature, F2237-54): for each lag k = 1…12 list the consecutive differences `x_{i+k} − x_i` within each body and count how often a value repeats within that lag. Compare with zero (a Costas-style design), with about `C(83−k,2)/165` duplicate pairs per lag (random permutation: 20.13, 19.64, 18.2 at k = 1, 2, 5), and with a Markov reference. | A designed permutation block predicts no repeats in any lag row; a memory-1 reader predicts the random-permutation count; the gap is a factor of about 20 at lag 1, so this is one of the few statistics here with real separation — but it is again a *block* hypothesis, and a defect at lag k is not evidence about the reader. | 30–45 min, no solver |
| I2237-14 | Shortest-square census (F2237-52 and the distance-w correction): for each body find the smallest half-length h ≥ 1 for which some `xx` with |x| = h occurs adjacently, the number of squares at each h up to 6, and the longest square-free prefix. | This is the sharpest single test the reading produced. Fact 2 already forbids h = 1. A distance-w encoder forbids every square with h ≤ w and permits h > w, so the shortest observed square gives the bound `w < h_min` directly; a square-free generator predicts no square at any h, and the memory-1 chain permits h ≥ 2 freely. One integer separates three mechanisms. | 20–30 min, bookkeeping |
| I2237-15 | Sliding 83-window permutation check: at every start position in each body, ask whether the 83 consecutive glyphs are all distinct, and pool the indicator over the roughly 300 available windows. | A block draw with block length 83 gives a permutation window at each block start, up to body truncation; a maxentropic no-repeat chain gives a permutation window with probability `83!/83^83 = 2^{-115.2}`, i.e. never. Unlike I2237-2's prefix curve this uses every window, and unlike I2237-6 it does not depend on where a renewal would start. | 30 min, no solver |
| I2237-16 | Gap-ratio census of the recorded windows (F2237-63, F2237-64): for each of the windows of facts 6/8, take the observed offset and length and form `α = gap/length`; then compare the length against the random-stream prediction `(α+1)·1.569` glyphs at k=83, n=1,027, and report the *smallest* α among the windows. | This is the reading's sharpest reframing: a 30-glyph copy at offset 543 is exactly what a random 83-ary stream of this size produces, so the informative quantity is α and not the length. If every window has α near or above the random prediction, the copy evidence is much weaker than the record's framing suggests; if any window has α of 1–2 at a length of 20 or more, no random stream explains it. | 20–30 min, bookkeeping on the recorded offsets only |
| I2237-17 | Signed lag-correlation profile (F2237-66, fourth sitting): pool the indicator `1[x_i = a]` over the 83 labels and, for each lag `k = 1…12`, form the pooled correlation of `1[x_i = a]` with `1[x_{i+k} = a]` outside the recorded copy cells. The three references are `−1/82` flat in `k` (a block without-replacement draw, correlation independent of lag and of composition), `(−1/82)^k` alternating and decaying (the maxentropic no-adjacent-repeat chain), and 0 (independent draws). | The prediction is about the *shape in k* and carries a sign, which no other statistic in this list does: a block draw is flat at `−0.0122`, a Markov reader alternates `−0.0122, +0.00015, −0.000002`, an independent source is 0. At 1,026 pairs a single lag cannot resolve `0.0122`, so the test is only meaningful pooled, and the pooled null must carry the copy mask. It is a test of block length as well as of mechanism, since the flat stretch ends at the block boundary. | 45–60 min plus a copy-masked pooled null; the honest expectation is a null result, and reporting it as descriptive is the point |
| I2237-18 | Abelian-square (multiset-copy) census: for each body and each half-length h = 2…8, ask whether any adjacent pair of blocks `u, v` with `|u| = |v| = h` has equal Parikh vectors (F2237-68). At h = 1 this is the recorded no-double fact; at h ≥ 2 it is a constraint no source in this note has measured on the eyes. A block draw predicts zero at every h up to 41 (arithmetic on the definition), a maxentropic no-repeat chain predicts a computable small number, and a Thue–Morse-like rich word predicts many. | It extends the shortest-square test (I2237-14) from exact copies to same-multiset copies, which is the weakest form of "the flat histogram repeats": a hit at h = 2–3 would be a designed aggregate signature that no random 83-ary stream would produce, and a clean zero at every h is the expected outcome and must be reported as such. Cheap because the count is a few thousand integer comparisons and needs no cell table. | 20–30 min, bookkeeping; no solver, no fit |
| I2237-19 | Singleton and coverage census (F2237-69, F2237-70): count the labels occurring exactly once, twice, … across the pooled 1,027 glyphs, and report the Good–Turing unseen-mass estimate `n1/N` with its published limitations; alongside it, report the bias-corrected and uncorrected marginal entropy so the 0.058-bit correction is visible. | Predicts about the published glyphs: nothing sharp, and that is the finding. At `n/q = 12.4` the expected singleton count is 0.0041 under i.i.d. uniform and 0 under a designed flat histogram, so the count cannot separate them; it can only show skew, which the record's own histogram bound already covers. The value is a *ceiling on what any entropy or coverage number can mean* at this size, and it is exactly the arithmetic that a later report of an entropy estimate must subtract. | 20–30 min, bookkeeping; no solver |
| I2237-20 | Declared-order zigzag and terrace check: under an explicitly declared order of the 83 labels (the game's own glyph inventory order, if one exists), read the ascent/descent word of each body, count descents, and compare with the Eulerian mean `(d−1)/2` and with the Euler-all-alternating count `E_d/d!`; alongside it, the longest increasing subsequence of each body against `2√d + c1 d^{1/6}`. | Predicts about the published glyphs: a designed zigzag or terrace gives an all-alternating or near-maximal-LIS pattern, while a block draw and an i.i.d. draw are *indistinguishable* here (F2237-74), so a pass is uninformative and only a designed pattern counts. The prediction is one-sided and exists only relative to the declared order; with no authored order there is nothing to test. | 20–30 min, bookkeeping; no solver, no fit |

## Found, not read

- Harvard Stat 110 course page, lecture notes and strategic-practice PDFs (`stat110.hsites.harvard.edu`,
  `projects.iq.harvard.edu/stat110`, `stat110.net`): all three returned HTTP 403 to a normal browser
  user agent on 2026-12-01. Birthday/occupancy content was taken instead from S2237-4, S2237-5, S2237-8.
- Marcus, Siegel and Wolf, "Finite-state modulation codes for data storage": not located at Brian
  Marcus's public publications page (which lists current arXiv papers only). Covered by S2237-20 and
  S2237-14.
- Kees Immink's RLL survey: not fetched; S2237-14 and S2237-20 already give the (d,k) capacity facts.
- Harremoës and Matúš, "Bounds on the information divergence for hypergeometric distributions"
  (Kybernetika 56, 2020): the repository bitstream link returned HTTP 500; its Theorem 4.4/4.5 bounds
  are quoted at second hand in S2237-27.
- Grinstead & Snell's book has no coupon-collector section; used only for F2237-6 and F2237-7.
- Pemantle's survey is about reinforced processes, not occupancy counts; only its Dirichlet limit
  (F2237-9) was used.
- Kees Immink's site (`immink.com`) served a 114-byte stub to every path tried on 2026-12-02, so no
  Immink book chapter was read there; the Immink-Siegel-Wolf recorder survey was obtained from the CMRR
  open publications page instead (S2237-46), and F2237-16's root formula plus S2237-45's table cover the
  general run cap. The stub route stays a dated negative.
- Marcus, Roth and Siegel, *Introduction to Coding for Constrained Systems*, chapters 4–5 (finite-state
  encoders, sliding-block decodability) were fetched as separate CMRR chapter files on 2026-12-02 but
  their text layer extracts with punctuation and numerals shifted (`Theorem /4/./8/`), so nothing is
  quoted from them. A single-file edition of the whole book was then fetched from the Technion mirror and
  *is* readable; §1.2 and §3 Example 3.3 with Table 3.1 are cited as S2237-45, while chapters 4–5 remain
  unread, so the claim that a finite-type constraint leaves only bounded anticipation in the encoder is
  *not* made here.
- Noonan and Zeilberger's Maple packages (the paper's own website) were not downloaded; only the paper's
  formulas were used, so nothing here depends on an implementation.
- Hemo and Cassuto, "A Constrained Coding Scheme for Correcting Asymmetric Magnitude-1 Errors in q-ary
  Channels": both Technion PDF URLs returned a 574-byte HTML shell on 2026-12-02, so the q-ary
  non-consecutive-constraint rate formula quoted in one search summary is *not* claimed here. Dated
  negative.
- Harvard Stat 110, Harremoës–Matúš's bitstream and debruijnsequence.org's properties page remain the
  dated negatives recorded above; none was retried.

Sixth sitting (2026-12-02), one dated negative:

- Aldous and Diaconis, "Longest increasing subsequences: from patience sorting to the Baik–Deift–Johansson theorem", *Bull. Amer. Math. Soc.* 36 (1999): the AMS PDF host returned HTTP 403 with a 29,099-byte body on 2026-12-02, so the survey was not read. The statements used here come from the BDJ preprint (S2237-76); the survey is recorded only as a route that refused.

Third sitting (2026-12-02), each a dated negative:

- `export.arxiv.org/api/query` returned HTTP 403 with a 134-byte body to every query tried, with and
  without a browser user agent and over both http and https, so no arXiv *metadata* API search was
  possible; every arXiv item read was fetched as a PDF from `arxiv.org/pdf`, which works.
- The NIST/SEMATECH e-Handbook has **no** dedicated hypergeometric page in its Gallery of Distributions:
  the gallery index lists nineteen distributions (Normal to Poisson) and none is hypergeometric, and the
  `eda366k`–`eda366p` paths that would follow it return HTTP 200 with a generic "Information Technology
  Laboratory" shell. The nearest NIST statements are the glossary entry (already S2237-3) and the DATAPLOT
  `HYPPDF` reference (S2237-59), which restates the pmf and adds only the note that the implementation uses
  an exact log-factorial algorithm for small parameters and a binomial approximation (Ling–Pratt) for
  large ones. It supplied no new information item.
- A. Fog, "Calculation methods for Wallenius' noncentral hypergeometric distribution"
  (`agner.org/random/nchyp.pdf`): the transfer ended after 1,496 bytes and the PDF extractor reported
  "Stream has ended unexpectedly", so the biased-without-replacement distribution was **not** read and no
  claim about Wallenius sampling is made here. Dated negative.
- The single-file CMRR edition of *An Introduction to Coding for Constrained Systems*
  (`ronny.cswp.cs.technion.ac.il/.../chapters1-9.pdf`, 1.8 MB) was fetched on 2026-12-02 and its first
  sixty pages were searched for a conjugacy or sofic-shift statement about the no-repeat constraint. The
  pages carry the (d,k) material already cited as S2237-45 but no quotable conjugacy sentence in that
  range, so **no claim** that the no-repeat shift is conjugate to a full shift on q−1 symbols is made here;
  the statement would need chapters 4–5, whose text layer is unusable in the separate chapter files.
- The EMIS mirror of Drakakis's Costas review (`emis.muni.cz/.../026385.pdf`) returned HTTP 000 with zero
  bytes; the same author's arXiv:1102.5727 was read instead (S2237-56), so nothing is lost but the mirror
  is recorded.

Fourth sitting (2026-12-02), each a dated negative:

- Project Euclid's full-text page for Diaconis and Freedman, "Finite exchangeable sequences" (*Ann.
  Probab.* 8, 1980) returned a 1,053-byte bot-wall shell (Distil/Incapsula iframe) to a normal browser
  user agent, so the 1980 original was **not** read and the `2k/n` total-variation bound is still quoted
  only at second hand through S2237-27. Dated negative; no bypass attempted.
- `arxiv.org/a/keranen_v_1` (the author listing that would lead to Keränen's own abelian-square papers)
  returned HTTP 404 with a 5,404-byte error page. The abelian-square *literature* was then reached
  instead through the survey arXiv:1802.04481 (S2237-71), whose PDF served normally; Keränen's 1985
  paper itself, and the Evdokimov and Pleasants constructions, were **not** read, so the morphism is
  quoted only as the survey describes it and no growth-rate number for four-letter abelian-square-free
  words is claimed here.
- The LibreTexts path for Siegrist's §12.2 returned HTTP 404 although the same chapter on the author's
  own open service (randomservices.org) served normally and is cited as S2237-69; the mirror is recorded
  only so a later reader does not retry it.

## Limits and controls

Every number is quoted with the source's own alphabet, population, sample size and constraint; where I
did arithmetic on a source's formula it is in the two labelled sections above and the formula is named.
No Eye count, frequency, gap, entropy or occupancy was computed; `notes/EYE_FACTS.md` is cited only for
what it records. Every mechanism statement is a prediction for a hypothetical stream of the recorded
size, not a measurement. The de Bruijn incompatibility is conditional on the copy windows being real,
which facts 15–17 leave open, and the block-draw exclusion is conditional on copy offsets being shorter
than the block length, which the record does not state. The only pre-existing item in the record is the
killed de Bruijn read chart (IM6-M08), listed as covered and not counted. Three second-sitting caveats:
the distance-w capacity `log₂(83−w)` is arithmetic on a theorem, not a statement in any paper read; the
83-ary block-test cell count is my adaptation of a binary test and is labelled as such; and nothing is
quoted from the CMRR encoder chapters, whose text layer was unusable. Third-sitting caveats: the ternary
square-free growth rate is quoted only for three letters and is *not* transferred to 83 anywhere; the
Costas and sequencing objects are designs on permutations of order n, so every statement about them is a
statement about a *block*, not about a 1,027-glyph stream; the Kautz name and order are quoted from two
papers that state the same definitions, and the arithmetical readings of `d=82`, of the 6,806 arcs and of
the `(83/82)^ℓ` vertex ratio are mine; the two-class occupancy formula is a with-replacement model; and
the bound `E[X] ≥ 1/p_min` is elementary and labelled as arithmetic, not attributed to S2237-52.
Fourth-sitting caveat: the flat-in-`k` correlation profile is arithmetic on F2237-66's single-pair
covariance plus exchangeability within a block; no source read states the lag profile, and the
alternating `(−1/82)^k` profile is arithmetic on the `J − I` eigenvalue already used. The abelian-square
material is quoted from one survey (S2237-71) and the constructions it cites were not read, so nothing
here bears on the *number* of abelian-square-free words over four letters; the only use made of it is the
definition, the alphabet thresholds, and the observation that h=1 coincides with the recorded fact.
Fifth-sitting caveat: the two bias numbers are arithmetic on Miller's formula (F2237-70) applied to a
hypothetical stream of the recorded size, not Eye estimates; the Good–Turing expectation `0.0041` singletons
is arithmetic on the uniform model, not a prediction of any mechanism in this note; and neither source was
read beyond its first eight pages (Gale–Sampson's §1–§3 and Vu–Yu–Kass's §1–§4), so the Simple Good–Turing
smoothing algorithm itself and the Chao–Shen interval construction are **not** claimed here. S2237-74 is
worse: its two-column layout extracts with the binomial coefficients and equation numbers displaced, so
**no formula from it is quoted** — the item F2237-71 records only what the prose states about the object
(what rarefaction is, who it is attributed to, and that it is the expectation for a random subsample), and
the Hurlbert–Tipper expression itself is not written down here. The rarefaction bullet is therefore a
pointer to an instrument, not the instrument.

**Fourth sitting (2026-12-02, 00:47–00:56 UTC).** Three new sources, S2237-69 to S2237-71, and three new
information items, F2237-66 to F2237-68. It adds the one thing the earlier sittings' treatment of the
without-replacement dependence lacked: its *sign*, `−1/(m−1)`, published with the clause that the
correlation does not depend on the composition of the population — which turns the dependence into a
prediction about the *profile in lag* rather than only about its size, so a block draw is flat at `−1/82`
while a maxentropic no-repeat chain alternates as `(−1/82)^k` and independent draws sit at zero. It also
opens the constraint on repeated *multisets* (abelian squares), whose half-length-one case is exactly eye
fact 2 and whose alphabet thresholds are 2/3/4 for the letter/word/multiset constraints.

**Fifth sitting (2026-12-02, 00:57–01:04 UTC).** Three new sources, S2237-72 to S2237-74, and three new
information items, F2237-69 to F2237-71, plus one new idea (I2237-19). It is the first sitting to work on
the *estimation* side of the question rather than the generative side: what a sample of 1,027 draws from 83
labels can be made to say about the quantities the mechanisms differ in. The answer is a bound the note did
not have — the marginal entropy is biased low by 0.058 bits (0.90%) and the conditional entropy given one
previous glyph by 4.88 bits out of 6.36, so the entropy route to separating the mechanisms is closed at this
corpus size in the same way the block-table route was closed in the second sitting, but for a different
reason (bias rather than cell count). The Good–Turing coverage estimate turns out to be degenerate here
rather than informative: with 12 or 13 occurrences per label expected, the singleton count that drives it is
zero under both a designed flat histogram and an i.i.d. one.

## Summary (five lines)

Drawing without replacement from 83 labels cannot produce a 1,027-symbol stream in one run: a full run
of 83 is a permutation, so the histogram is exactly flat and nothing repeats at any distance, which is
a stronger signature than the recorded no-doubles and near-flat facts, and its count variance is only
`(83−k)/82` of the independent one, so the finite-population correction is invisible until a draw
approaches the population size.
Drawing with replacement reaches 1,027 symbols and predicts about 12.3 adjacent equal pairs in 1,018
pairs, so the occupancy story needs a no-repeat rule or a reader that cannot repeat to match the record.
The no-adjacent-repeat constraint costs 0.0175 bits per symbol at 83 labels, its maximum-entropy form is
exactly uniform, and the generating-function, Perron–Frobenius and cluster-method routes all return the
same `log₂82 = 6.3576`, so both recorded facts are free under it and cannot single it out; a
distance-w variant costs 0.47 bits per symbol at w=23 and is the only mechanism met here that is
compatible with both the recorded copies and a no-repeat rule.
de Bruijn traversals predict a rigid pair structure — every ordered pair once per 6,889 symbols, or once
per 6,806 for the no-repeat variant — and any genuine repeated window of 25 to 34 glyphs is incompatible
with both inside 1,027 glyphs, while the universal-cycle literature answers a no-repeat requirement by
changing representation rather than by allowing repeats.
The observation that would separate the mechanisms is a one-cell count — equal labels at lag 2, or
whether trigrams repeat — not the marginal histogram and not a block table, since an 83-ary m=2 test
needs 6,889 cells against 1,018 pairs and NIST's own rules cap the block length at 4 at this size; the
sharpest addition from the third sitting is the shortest adjacent square, whose half-length bounds a
distance-w encoder from above and vanishes under a square-free one, and the sharpest from the fourth is
the *shape in lag* of the indicator correlation, which is flat at `−1/82` for a block draw, alternating
and decaying as `(−1/82)^k` for a maxentropic no-repeat chain, and zero for independent draws, so one
signed profile separates three mechanisms; twenty untested ideas are listed above and none was run. The no-repeat digraph is the Kautz
digraph `K(82,1)` with 83 vertices and 6,806 arcs; flatness is the *fastest* histogram for coupon
completion (any skew can only delay it, and a least label at probability `p_min` forces `E[X] ≥ 1/p_min`),
so the two recorded facts pull in the same direction rather than trading off; and square-freeness, which
forbids adjacent repeats of every length, is *not* refuted by the recorded distant copy windows, unlike
both de Bruijn objects. The fifth sitting adds a ceiling rather than a mechanism: at 1,027 draws from 83
labels the marginal entropy is biased low by 0.058 bits (0.90%) and the entropy given one previous glyph by
4.88 of 6.36 bits, so the entropy route to separating the mechanisms is closed at this size for the same
kind of reason the block-table route is, and the Good–Turing coverage estimate is degenerate here because a
stream with 12 or 13 occurrences per label has no singletons at all. The sixth sitting subtracts a
candidate separator rather than adding one: a block draw's order statistics — descents, Eulerian
frequencies, alternating patterns, longest increasing subsequence — are distributed exactly as an
independent draw's, because the relative order of independent draws is itself a uniform permutation, so
only equality structure (repeats, occupancy, lag correlation) can tell the mechanisms apart, and the
permutation literature's only real predictions here are for a *designed* label order that the record does
not supply.
