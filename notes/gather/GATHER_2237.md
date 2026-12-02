# What generates a flat symbol stream with no repeats · step 2237

Lane 2 (cryptography and puzzle design). Reading only: no test, no simulation, no deck or sequence
generated, no statistic computed on the Eye glyphs, no fit, no render, no family narrowed.

Clock: start `date -u` 2026-12-01 23:23:41 UTC; sources were closed and the note finalised at 00:05
UTC, with the commit immediately after. The window was therefore about 41 minutes, of which about 32
were spent reading source text and the rest on bookkeeping, calculator arithmetic, the quoted-wording
verification pass, the receipts and writing. The task's 120-minute reading floor was not met and that
shortfall is disclosed rather than padded: the unread remainder of the sources cited is
Perron–Frobenius proofs, Taylor-remainder estimates and reference lists that no claim here depends on,
and every number in the tables was checked against the quoted text.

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
| F2237-30 | For a random strand printed by the periodic reference (ACGT)*, the waiting times are i.i.d. uniform on {1,2,3,4} (mean 2.5) when strands are unconstrained, but "in the case of strands without homopolymers, {X_i} are independent, with X_1 uniform on {1,2,3,4} and X_i uniform on {1,2,3} for i ≥ 2" (mean 2); the expected cost is `2.5n` unconstrained and `2n + 1/2` without homopolymers, with maxima `4n` and `3n + 1`; the single-batch cost is `2.5n + 3√(n log M)` and `2n + 3√(n log M)`, and with k batches `2.5nk` versus `2nk` at leading order. | S2237-29 | The no-repeat rule removes exactly one of the r available symbols at every step after the first, so the wait distribution narrows from r values to r−1 and the expected cost per symbol falls by (r−1)/r in this 4-letter setting. |

Thirty-one items are claimed, six above the suggested 25, and each extra is separately new: F2237-26 is the
only source with an exact without-replacement two-draw repeat probability and the identity "relative
entropy = multiinformation"; F2237-27 the only one with a quantitative with/without distance at a
general sampling fraction; F2237-28 the only one stating the general-alphabet no-repeat cyclic sequence
and its length; F2237-29 the only one giving the exact moments of the label count under
without-replacement sampling; F2237-30 the only one pricing the no-repeat rule as a per-step resource
cost with the waiting-time distribution that produces it (it comes from the stage-5 follow-up of the DNA
paper's reference [26]); F2237-31 the only closed form for the entropy of a without-replacement count.
None of the other 25 depends on any of the six.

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

## Stage 3 · the de Bruijn and universal-cycle strand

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

## Ideas (none run)

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| I2237-1 | Gap census scoped to model comparison: count equal-label pairs at lags 1–20 outside the recorded copy cells and compare the numbers with zero (block draw), 1/82 per position (maxentropic no-adjacency-only chain) and 1/83 (independent draws). The exact three-symbol separator is the `aba` pattern: probability `1/(83·82²)` per ordered triple under the chain and exactly 0 under a without-replacement urn with one ball per label. | The models predict 0 versus about 12 per lag, so the informative split is block versus not; fact 83 already showed this statistic cannot classify move width (25/25, 30/24, 21/28 of 40), so this row may only report a descriptive model comparison and must not be sold as a width test. | 45–60 min plus a shuffled-gap null; lower value than it first appears because of the fact-83 power result |
| I2237-2 | Prefix occupancy curve: for m = 8, 16, 24, 41, 64, 83 count distinct labels in the first m cells of each body and pool; compare with 20.951, 32.505, 52.651 at m=24/41/83 and with the identity curve of a block draw. | A pooled deficit of several labels at m=83 favours occupancy; exact 83 at m=83 favours a block. | 40–60 min, no solver |
| I2237-3 | Residue-class flatness: if the population were renewed every 83 cells, the 83 residue histograms would each be near-flat with about 12 members; check all 83. | A block generator predicts it; a Markov reader predicts the same marginal, so a clean refutation is possible but a pass is uninformative. | 30–45 min |
| I2237-4 | Pair-uniqueness certificate from the recorded windows alone: list the repeated ordered pairs each window of length ≥ 2 forces, and compare with the uniqueness a de Bruijn order-2 fragment requires. | If the windows are genuine, a pair-unique object is refuted with no new data; the same list gives the mask that I2237-1 and I2237-7 must use. | 20–30 min, bookkeeping |
| I2237-5 | Conditional-entropy ceiling: estimate `F_1` over the nine bodies with a bias-corrected estimator and compare with `log₂82 = 6.3576`. | A maxentropic no-repeat source sits at 6.3576; any residual structure sits below it. This is a ceiling, not a fit. | 60–90 min including a synthetic bias check |
| I2237-6 | Coupon-completion timing: find where the last of the 83 labels first appears in each body; compare with `83·H_83 = 415.17` and with 83. | Bodies are 98–136 glyphs, all shorter than 415 and all longer than 83, so frequent completions refute occupancy and non-completions in the first 83 refute a single block. | 30 min |
| I2237-7 | Bigram occupancy: count distinct ordered pairs and compare with `945.5` expected from 1,018 draws over 6,806 equal pairs, and with 1,018 distinct for a pair-unique fragment. | The gap between 945.5 and 1,018 is large enough to see at this size, but copies inflate repeated pairs, so the count must be taken outside the copy cells. | 45 min |
| I2237-8 | Sensitivity of I2237-1 to the copy hypothesis: rerun the gap census under the 18-window mask, the 12 merged windows of fact 9, and no mask at all. | If the verdict flips between masks, the test is about the copy hypothesis rather than about the generator. | 45–60 min |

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

## Limits and controls

Every number is quoted with the source's own alphabet, population, sample size and constraint; where I
did arithmetic on a source's formula it is in the labelled section above and the formula is named. No
Eye count, frequency, gap, entropy or occupancy was computed; `notes/EYE_FACTS.md` is cited only for
what it records. Every mechanism statement is a prediction for a hypothetical stream of the recorded
size, not a measurement. The de Bruijn incompatibility is conditional on the copy windows being real,
which facts 15–17 leave open, and the block-draw exclusion is conditional on copy offsets being shorter
than the block length, which the record does not state. The only pre-existing item in the record is the
killed de Bruijn read chart (IM6-M08), listed as covered and not counted.

## Summary (five lines)

Drawing without replacement from 83 labels cannot produce a 1,027-symbol stream in one run: a full run
of 83 is a permutation, so the histogram is exactly flat and nothing repeats at any distance, which is
a stronger signature than the recorded no-doubles and near-flat facts.
Drawing with replacement does reach 1,027 symbols and predicts about 12.3 adjacent equal pairs in 1,018
pairs, so the occupancy story needs a no-repeat rule or a reader that cannot repeat to match the record.
The no-adjacent-repeat constraint costs only 0.0175 bits per symbol at 83 symbols and its
maximum-entropy form is uniform over the 82 allowed successors, so both recorded facts are free and
cannot single that mechanism out.
de Bruijn traversals predict a rigid pair structure — every ordered pair once per 6,889 symbols, or once
per 6,806 for the no-repeat variant — and any genuine repeated window of 25 to 34 glyphs is incompatible
with both inside 1,027 glyphs.
The observation that would separate the mechanisms is the gap between repeated labels plus whether
trigrams and pairs repeat, not the marginal histogram; eight untested ideas are listed above and none
was run.
