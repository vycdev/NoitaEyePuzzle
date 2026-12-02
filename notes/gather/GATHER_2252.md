# Step 2252 · Language redundancy, unicity distance, and what a thousand-character verdict can decide

Reading only, lane 2. Nothing was generated, fitted, scored, decoded or run; no Eye input file was read, hashed
or searched, and no cipher was executed. The only arithmetic below is on numbers a source prints, and each such
line is labelled **arithmetic**. There is **no arithmetic at 83, at 1,027, at the window lengths or at any cipher
parameter**: the unicity formula is written symbolically and left unevaluated, as the task requires.
Every PDF and page was fetched into ignored `generated/gather_2252/`, read there with `pymupdf`/`grep`/`sed`, and
never reprinted in full; the receipts under `results/gather_2252_20261202/` list URLs, sizes and SHA-256 hashes.

Clock, two sessions. First session started **2026-12-02 09:50:03 UTC** and closed its bodies at **10:13 UTC**
(note written 10:13–10:21). The continuation resumed at **10:22:20 UTC**, read new bodies and re-checked quotations
until **10:52 UTC**, and revised the note **10:52–11:05**; checks and commit after.

Counts for the whole step: **28 new sources**, **52 quotation rows of which 25 are counted information items**
(the other 27 are supporting quotations, kept so no read body is lost and listed separately in the F table);
**8 ideas**. Five named works were screened in Stage 1: **four were new to the record**, and one
(Cover–Thomas) was new as a body though its ch. 11 was already credited as S2234-9. The continuation added
seven bodies read in full (Burda, Grassberger 2003, Teahan–Cleary, Ravi–Knight, Zhong et al., Dębowski 2011,
Miller–Chomsky 1963), two bodies that
turned out to be **already credited duplicates** (Aldarrab–May = S2151-6, Kambhatla et al. = S2151-8; read before
the duplicate check caught them, now excluded from the counts), plus one partial read whose file could not be
fetched (Shapiro). It also **corrected one misidentification from the first session**: the DSpace item that timed out is not an
Estonian master's thesis but Richard B. Shapiro's article on authenticating cryptanalytic claims. Eleven further works were found and not
read, each with its route (listed at the end, earning nothing).

## Stage 1 · Duplicate screen and source plan

Screen run with `grep -ril` over `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md` and every file
under `notes/gather/`, for the five named works, the strings "unicity", "redundancy" and "entropy of English", and
the surnames Shannon, Brown, Della Pietra, Schürmann, Grassberger, Cover, Thomas and Stinson.

| Named work | Screen result | Route and date |
|---|---|---|
| Shannon, *Prediction and Entropy of Printed English* (1951) | **New.** Shannon 1949 is credited as **S2214-16** and is a different paper, not re-read here | Princeton mirror `~wbialek/rome/refs/shannon_51.pdf`, 2026-12-02 |
| Brown, Della Pietra, Mercer, Della Pietra, Lai (1992) | **New.** No prior row | ACL Anthology `J92-1002.pdf`, 2026-12-02 |
| Schürmann & Grassberger, *Entropy estimation of symbol sequences* (1996) | **New.** No prior row | arXiv `cond-mat/0203436`, 2026-12-02 |
| Cover & Thomas, *Elements of Information Theory* | **Partly already credited:** ch. 11 only, as **S2234-9** ("Stein's lemma…"). The entropy/typical-sequence chapters were never read | public mirror (2nd ed., 2006), 2026-12-02 |
| Stinson, *Cryptography: Theory and Practice* | **New.** S2246-28 is Stinson's *orthogonal-arrays* lecture notes, a different text | 4th ed. (Stinson & Paterson, 2019) course copy, §3.5, 2026-12-02 |

Gate: the list existed before any counting, and only one of the five (Cover–Thomas, chapter 11) was already
credited, so the step ran its full plan rather than the reduced one. Two further bodies already credited in the
record were deliberately **not** re-read: Shannon 1949 (S2214-16) and von zur Gathen's Zodiac unicity (S2151-12);
the homophonic unicity work of step 2151/2158 is likewise only cross-referenced.

### Continuation screen (second session)

Same grep strings over the same files, run again at 10:24 UTC, then re-run at 12:02 UTC after the first pass was
found to be too narrow (it searched the new surnames but reported the hits without opening them). Result: **Burda,
Grassberger 2003, Teahan–Cleary 1996, Ravi–Knight 2008 and Weishun Zhong et al. 2026 are new bodies**; the
surnames Grassberger, Teahan and Zhong also appear for *different* works (Schürmann–Grassberger 1996, Al-Kazaz–
Irvine–Teahan 2018, Guannan Zhong 2016), which is why the first pass looked ambiguous; and **Aldarrab–May 2021
and Kambhatla–Born–Sarkar 2023 are already credited**, as S2151-6 and S2151-8, so they are duplicates, were not
newly credited, and their quotations were removed when the duplicate was found. Hellman, Stinson, Cover and
Shannon 1951 are in the tables above and were not re-read. The new bodies were reached as follows.

| Body | How reached | Status |
|---|---|---|
| Burda, *Extension of Shannon's theory of ciphers based on Latin rectangles* (2022/2023) | cited by Lin (S2252-10) only indirectly; located through the IACR ePrint index and read from the journal mirror `paper.ijcsns.org/07_book/202209/20220959.pdf` (the ePrint PDF is behind a bot challenge) | new, read |
| Grassberger, *Entropy estimates from insufficient samplings* (2003) | named in Schürmann–Grassberger's own citation list, arXiv `physics/0307138` | new, read |
| Teahan & Cleary, *The entropy of English using PPM-based models* (1996) | cited by Guerrero and Kontoyiannis; read from the Gwern mirror because IEEE serves a paywall | new, read |
| Ravi & Knight, *Attacking decipherment problems optimally with low-order N-gram models* (2008) | cited by Aldarrab–May; ACL mirror | new, read |
| Zhong, Sivan, Can, Katkov, Tsodyks, *Semantic chunking and the entropy of natural language* (2026) | the arXiv id from the first session's blocked API search, fetched directly | new, read |
| **Duplicates (not credited):** Aldarrab & May 2021 = S2151-6; Kambhatla, Born & Sarkar 2023 = S2151-8 | found by the corrected duplicate screen after both had been read once | already covered at 2151, excluded from the source and item counts |
| Shapiro, *A brief guide to the authentication of cryptanalytic claims* | the DSpace item the first session could not fetch; now identified | **partial**: full text read only through the search provider's rendering; the `dspace.ut.ee` bitstream itself timed out on three further attempts (25 s, 75 s, 110 s), so there is no local copy and no hash. Only the two claims visible verbatim in that rendering are used, and they are marked in the F table. |


## Answer in brief

**What redundancy and unicity theory actually establish.** Two numbers, not one, are in play, and the record has
been treating them as interchangeable. Stinson's unicity distance is the length at which the *expected number of
spurious keys* falls to zero — equivalently, where Stinson's bound |K|/|P|^{nR_L} reaches one (F2252-16); Hellman's 1977 paper is explicit that this counts **keys**, that the
number of spurious *messages* is at most the number of spurious keys, and that "dealing with n_k can make a cipher
look more secure than it really is" (F2252-18). van Tilburg and Boekee put the two quantities sixty-fold apart for
a simple substitution cipher on English — a key unicity of 1,500 letters against a message unicity of 25
(F2252-21) — and Lin's 2026 experiment closes the loop empirically: 99.2% of 18-letter passages from six novels
are uniquely determined as plaintext, while an 18-letter passage leaves at least eight letters unobserved and
therefore at least 8! keys compatible with the recovered plaintext (F2252-23, F2252-24). A verdict about *what
text* 1,027 glyphs can determine is therefore a different claim from a verdict about *which key*, and no published
result supports transferring one to the other.

**The formula and everything it needs.** The textbook form is n₀ ≈ log₂|K| / (R_L · log₂|P|), with
R_L = 1 − H_L/log₂|P| (F2252-16, F2252-17). Every term is an assumption rather than a measurement: a known plaintext
alphabet, a stationary (and, for the AEP reading, ergodic) source with an entropy rate that exists, a redundancy
that is a constant of that source, uniform keys independent of the plaintext, a "random cipher" in which each key
is a uniform bijection of the whole length-n string space, |C| = |P|, "meaningful" identified with a uniform set of
2^{Rn} messages, and n large enough that H(P_n)/n is close to H_L and the binomial approximations hold. Stage 4
below tabulates each assumption with its locus and its cost. Stinson states the last one himself: the estimate "may
not be accurate for small values of n, especially since H(P_n)/n may not be a good estimate for H_L if n is small"
(F2252-16), and Hellman states the random-cipher one: the model is "essentially the worst possible" cipher, so the
formula is conservative for ciphers that mix well and irrelevant for ciphers that do not (F2252-19).

**The redundancy term is not a constant.** Published estimates of English entropy range from about 1.06 to 1.75
bits per character across method, text and alphabet, and the spread survives every attempt to control it. On the
*same* Wall Street Journal corpus and the *same* compressor, Takahira et al.'s two extrapolation functions give
1.32 and 1.06 bpc (F2252-30); Schürmann and Grassberger's own English extrapolation gives 1.25 for the LOB corpus
and 1.7 for Shakespeare (F2252-12); Guerrero's 21-novel, 20.3-million-character census gives 1.58 bpc and a
redundancy of 74.86% (F2252-28); Brown et al.'s trigram bound is 1.75 bpc — but over **95 printable ASCII
symbols**, not 27 letters (F2252-8), which makes it a different quantity, not a lower one (arithmetic: the same
1.75 bits against log₂95 ≈ 6.57 rather than log₂27 ≈ 4.75 gives a redundancy near 73% rather than 63%, so the
apparent disagreement with Shannon is partly an alphabet artefact). Hellman adds the point that matters most for a
card cipher: the redundancy a formula may use is the part the cipher does **not** preserve. For a transposition it
falls from 3.2 to 2.67 bits/character, and to 0.72 for a word-level transposition, raising his unicity estimate by
factors of 1.2 and 4.4 respectively (F2252-19).

**Sampling, not statistics, is the binding constraint at short lengths.** Shannon's 1951 bounds at 100 known
letters are 1.3 bits upper and 0.6 lower, from one subject — the 0–14 columns from 100 samples of 15 letters and the
100-letter column from a separate test — and he says in terms that "there is still considerable sampling error in
these figures" and that "the lower bound was proved only for the ideal predictor, while the frequencies used here
are from human prediction" (F2252-4, F2252-5). The 2019 replication with 172,954 predictions from 683 subjects reproduces
that warning with a number: at the sample size all earlier studies used (S = 100 predictions per context length)
the 5% interval for the entropy rate is 1.124–1.467 bpc, and the authors conclude that the earlier values "should
not be considered to be general results" (F2252-31). This is not a quibble about history: 1.124–1.467 bpc is a
redundancy interval of about a third of a bit per character, which is the precision with which any short-text
unicity arithmetic can know its own denominator.

**What the continuation added.** Four published results sharpen the same picture rather than change it.
First, the crossover is not one number even inside one paper's model: Burda's Latin-rectangle treatment of the
*same* 26-letter substitution and the *same* redundancy gives a pessimistic, per-cryptogram unicity of **19**
symbols against the average **26** (F2252-41), and he says explicitly that "there is no contradiction here"
because one is a lower bound over cryptograms and the other an average. Second, only part of that treatment is
assumption-free: the guaranteed minimum number of messages behind a cryptogram, W = max(1, M+K−N), is a
pigeonhole statement that holds for any set of bijective keys (F2252-40), whereas his mean valence E = MK/N
assumes the message set is spread uniformly over the decryption rows — a random-cipher idealisation in new
clothes. So the one unicity-adjacent claim that needs no ensemble assumption is a *lower bound on ambiguity*.
Third, the key-versus-plaintext gap is written as an identity in a solver paper: H(K|C) = H(M|C) + log₂((26−r(C))!),
because a message "may be derived from C via more than one key" when the ciphertext does not use every letter
(F2252-45) — the same decomposition Lin gives as ν(x), in different notation. Fourth, the measured curve is not one
curve: the classical search solver is "typically usable" at 75 characters and near-perfect past 200 (F2252-33) and
Ravi and Knight's own 3-gram search only "works well" from 64 letters while a 1-gram model fails (F2252-46), and
the modern benchmarks already recorded at 2151 (S2151-6: 0.68% symbol error over 256-character ciphers; S2151-8:
2.25% with 85 cipher types over 400 characters) sit in the same band. "Solved" is therefore a statement about an
error tolerance as well as a length, and the same alphabet can be "solved" at 64 or unsolved at 128 depending on
what counts as solved.

**Why the short-length error bars cannot be argued away.** The continuation also supplies an analytic boundary on
the estimator side. Grassberger's improved estimator has 0 < −ΔH < 0.1407·M/N, and when the number of distinct
blocks M exceeds the sample size N the bias "diverges ∼ ln(M/N)" while the naive and Miller–Madow estimators are
worse by factors of order N (F2252-42) — so in the regime where distinct contexts outnumber observations, more
data of the same kind does not rescue the estimate. Teahan and Cleary show the same effect from the other side:
their 1.46 bpc on a 46,137-character chapter requires 6.4 million characters of the *same author* as priming,
against 2.40 bpc untrained and 1.60 with ordinary training, and they state that comparison with Shannon's text is
"invalid because of the different source texts involved" (F2252-43). And the newest corpus-level estimate (2026)
is a language-model cross-entropy of 2.56 nats/token over 925 fiction stories, which the authors themselves call
model-dependent and corpus-level rather than a per-text measurement (F2252-48). The redundancy that any unicity
arithmetic needs is thus a property of a *corpus and a model*, not of "English". The sharpest statement of that is a
published review's: there is no correct reference measure for texts in natural language, and "entropy is a function
of a distribution rather than of a text", so that speaking of the entropy of a single text "is an abuse of concepts"
(F2252-51); the same review notes that the short-length curve, extrapolated, implies a zero entropy rate, which
"seems an unrealistic assumption", so the curve cannot be both an estimate and a description of the language
(F2252-52).

**What this licenses about 1,027 characters.** It licenses exactly one kind of statement: *conditional*. A verdict
from a text of that order can be a statement about a plaintext class under a stated model, alphabet, redundancy
estimate (with its source text and estimator), key-equivalence rule and confidence interval — never a statement
that "1,027 characters is more/less than the unicity distance" as if that quantity were a property of the text.
Three published facts say why. First, the unicity point in the strict sense generally does not exist: N̄_k "never
becomes exactly zero", so "the choice of a particular unicity point involves an implicit choice of a probability
that is viewed as 'small enough' and must… be specified in any insecurity claims" (F2252-34). Second, the
random-cipher analogy "cannot establish insecurity of any concrete cipher", and the authors "would not consider any
security or insecurity claim that is essentially based on a Shannon random cipher analogy to be reliable"
(F2252-35). Third, what a solver achieves at a given length is a separate, published curve — near-perfect beyond
200 characters and "still typically usable" at 75 for a 26-letter substitution, which is several times the
formula's 25–28 (F2252-33). Fourth, the M the formula divides by is not an observable: many grammatical strings
"are never uttered and so could not be represented in any estimation of transitional probabilities" (F2252-53),
and a context model deep enough to fit ordinary usage needs on the order of 10⁴⁵ parameters (F2252-54), so the
"meaningful messages" count is a modelling choice at every length, not a property of the language that a corpus
can supply. Theory's length, a solver's length and a uniqueness claim's length are three numbers,
and only the first is cheap to compute.

## Stage 4 deliverable · the formula, its terms and its assumptions, unevaluated

Symbolic only; no substitution of any cipher's parameters, and no number here is at 83 or 1,027.

    n₀  ≈  log₂|K|  /  ( R_L · log₂|P| )        with   R_L = 1 − H_L / log₂|P|
           [F2252-16, F2252-17: Stinson, Thm 3.11 and Def 3.7; the same formula in Hellman eq. (11), F2252-19]

| # | Assumption | Source locus | What it costs if false |
|---|---|---|---|
| A1 | plaintext alphabet P known and fixed, |P| in the denominator | Stinson Def 3.7; Hellman eqs. (12)–(15) use 26 letters | the denominator is a choice: 27 letters (Shannon), 77.9 (Guerrero), 95 ASCII (Brown) give different numbers for the same language (F2252-8, F2252-28) |
| A2 | source stationary (ergodic for any AEP argument), so H_L = lim H(P_n)/n exists | Cover–Thomas Thm 4.2.1–4.2.3 and (4.24), and §6.4: "Probably not!"; Schürmann–Grassberger: "it is not clear a priori that languages can be described probabilistically" | the limit may not exist; Kontoyiannis: "different texts should be regarded as different sources" (F2252-29) |
| A3 | R_L is a known constant of that source | Stinson Def 3.7 | the estimate is model-, text- and estimator-dependent: 1.06–1.75 bpc spread (F2252-12, -30, -31, -28, -8) |
| A4 | keys uniform on a finite K, independent of the plaintext | Stinson Thm 3.11 hypothesis ("keys are chosen equiprobably") | non-uniform keys lower H(K); dependent keys make the counting argument invalid (van Tilburg's general case, F2252-21) |
| A5 | "random cipher": each key a uniform random bijection of the whole length-n string space | Lin assumptions 1–3; Hellman's ensemble | fails for every concrete cipher; Nair–Yuen: claims resting on the analogy are "not… reliable" (F2252-32) |
| A6 | |C| = |P|, cipher non-compressive and non-expansive | Stinson Thm 3.11; Hellman §I | a cipher that changes alphabet size or length breaks the |P|^{nR_L} count |
| A7 | "meaningful" = the uniform 2^{Rn} set of messages, with a size M that is known | Hellman §I–II; Lin §3.1 typical set; Burda §4 (M is an input to W) | the set is a model, not an enumeration: prose is not uniform over its typical set (F2252-31), many grammatical strings are never uttered and cannot be counted from a corpus (F2252-53), and a model deep enough to fit ordinary usage has ~10⁴⁵ parameters (F2252-54) |
| A8 | n large enough that H(P_n)/n ≈ H_L, and the binomial/ensemble approximations hold | Stinson's own caveat after Thm 3.11 | "may not be accurate for small values of n" (F2252-16) — the regime the record's decode lives in |
| A9 | "unicity" means the *key* becomes determined | Shannon/Hellman key-uniqueness; Stinson Def 3.8 | a solution may be unique in plaintext and nowhere near unique in key (F2252-20, F2252-22, F2252-45) |
| A10 | every key is a bijection on the same length-n string space, so a decryption row contains K distinct inputs | Burda's "Latin cipher" definition (§4) | automatic for any label-permutation family, which is why his *worst-case* bound W = max(1, M+K−N) survives without a random-cipher assumption (F2252-40) — but it is a bound on ambiguity, not on solvability |
| A11 | "M meaningful messages" is a number that can be estimated | Burda §4–5 (M is the message-set size; W depends on M); Shapiro §4 (count "all valid plaintext messages", not only the proposed one) | no source read here estimates M for a natural language at a given length; the authentication recipe instead posits M or counts candidates (F2252-49), so the formula's M and the solver's candidate count are the same unknown |

The formula's operational content is a crossover, not a threshold, and the two published crossovers that can be
tested differ from each other by design: 25 letters for message-unicity and 1,500 for key-unicity on the same
substitution cipher (F2252-20), 28 letters by the formula and 18 by census for the same language and cipher in
Lin's experiment (F2252-22), and 26 by the average against 19 by the worst case within Burda's own model
(F2252-41). None of these pairs is a contradiction; they are answers to different questions, and a claim that
does not say which question it answers is not a claim about the cipher.

### Stage 3 gate, in one line

The three estimators' methods, texts and biases: block entropy with Harris bias (F2252-9, S2252-3, 7×10⁷ characters
of mixed English), the plugin/MLE estimator with its −(m−1)/2N bias and no-unbiased-estimator result (F2252-14/-15,
S2252-5), and the analytic G-estimator bound (F2252-42, S2252-22). None of them is run here.

### Stage 5 · the objections, and what each attacks

| Objection | Source | What it attacks |
|---|---|---|
| At its own crossover the error probability is (K−1)/K², not zero; the definition needs a chosen threshold | S2252-9 (F2252-20, -34) | the word "unique" in "unicity" |
| Averaging over a random-cipher ensemble cannot establish anything about a concrete cipher, and claims resting on the analogy are "not reliable" | S2252-19 (F2252-35) | the transfer from formula to cipher |
| The random cipher can be replaced by a Latin-rectangle model, but then only the worst-case valence is assumption-free and the mean still assumes uniform spread | S2252-21 (F2252-40) | the model's own idealisation, from inside the theory |
| Practical authentication adds a chosen margin (20/R, ≈25%) to U, or counts candidate plaintexts instead | S2252-26 (F2252-49, -50) | any claim that a length alone settles authenticity |

The key/plaintext separation that Stage 5 also asks for is F2252-18 (spurious messages ≤ spurious keys), F2252-21
(1,500 versus 25) and F2252-45 (H(K|C) = H(M|C) + log₂ of the unused-letter factorial).

## Sources (S2252-n)

| ID | Source | Read |
|---|---|---|
| S2252-1 | C. E. Shannon, "Prediction and Entropy of Printed English", *Bell System Technical Journal* 30(1):50–64, 1951 — [Princeton mirror PDF](https://www.princeton.edu/~wbialek/rome/refs/shannon_51.pdf), text layer, 12 pp | §§1–6 in full: N-gram entropy series, the two prediction experiments, ideal-prediction majorisation, the upper/lower bounds, and the numeric bounds table |
| S2252-2 | P. F. Brown, V. J. Della Pietra, R. L. Mercer, S. A. Della Pietra, J. C. Lai, "An Estimate of an Upper Bound for the Entropy of English", *Computational Linguistics* 18(1):31–40, 1992 — [ACL J92-1002](https://aclanthology.org/J92-1002.pdf) | whole paper: cross-entropy bound, the four-component model, corpora and vocabularies, results and the "gauntlet" discussion |
| S2252-3 | T. Schürmann, P. Grassberger, "Entropy estimation of symbol sequences", *Chaos* 6(3):414–427, 1996 — [arXiv:cond-mat/0203436](https://arxiv.org/pdf/cond-mat/0203436) | whole paper: block entropies, the Harris bias expansion, Ziv–Lempel and Reznyi–Ziv estimators, suffix trees and gambling, the Bayesian/Laplace discussion, the English application |
| S2252-4 | T. Schürmann, "Scaling behaviour of entropy estimates", *Chaos* 6(2):167–171, 1996 — [arXiv:cond-mat/0203409](https://arxiv.org/pdf/cond-mat/0203409) | abstract, intro, §II–III (convergence rates of block and LZ estimates), concluding scaling remarks |
| S2252-5 | L. Paninski, "Estimation of entropy and mutual information", *Neural Computation* 15:1191–1253, 2003 — [author PDF](https://www.cns.nyu.edu/pub/lcv/paninski-infoEst-2003.pdf) | abstract, §4 (bias of MLE, Miller–Madow, jackknife), §5–6 (the N ≈ m regime and the approximation-theoretic view), Appendix A.2 (no unbiased estimator) |
| S2252-6 | T. M. Cover, J. A. Thomas, *Elements of Information Theory*, 2nd ed., Wiley 2006 — public mirror, text layer | ch. 2 (entropy, conditioning, relative entropy, data-processing inequality), ch. 3 (AEP, typical set, smallest high-probability set), ch. 4 §§4.1–4.2 (entropy rate, AEP for stationary ergodic sources), ch. 5 §5.3 (L ≥ H) |
| S2252-7 | D. R. Stinson, M. B. Paterson, *Cryptography: Theory and Practice*, 4th ed., CRC 2019 — course copy, §3.1–3.6 | §3.4 (entropy, Jensen, H(X) ≤ log n), §3.5 (key equivocation, spurious keys, Thm 3.11, Def 3.8 unicity), §3.6 notes (Beauchemin–Brassard), exercise 3.14 |
| S2252-8 | M. E. Hellman, "An Extension of the Shannon Theory Approach to Cryptography", *IEEE Trans. Inf. Theory* 23(3):289–294, 1977 — [author PDF](https://ee.stanford.edu/~hellman/publications/25.pdf) | whole paper: the model, Theorems 1–3, the n_k vs n_m discussion, matching ciphers to languages, local vs global information, discussion |
| S2252-9 | J. van Tilburg, D. E. Boekee, "The P_e-security distance as a measure of cryptographic performance", *Traitement du Signal* 4(6):479–483, 1987 — [GRETSI PDF](https://gretsi.fr/data/ts/pdf/1987_4_6_2412_1.pdf) | whole paper: critique of UD definitions, Lemma 1, the key/message identity, the P_e-security distance and its relation to UD, the bound discussion |
| S2252-10 | F. Lin, "Revisiting Unicity Distance: A Channel Transmission Perspective and Its Limits", arXiv:2410.14816v3, 25 Nov 2026 — [PDF](https://arxiv.org/pdf/2410.14816) | whole paper: the substitution channel and pattern-only result, effective key noise, capacity and the coding theorem, the six-novel census, the N-gram comparison, conclusion |
| S2252-11 | T. M. Cover, R. C. King, "A Convergent Gambling Estimate of the Entropy of English", *IEEE Trans. Inf. Theory* 24(4):413–421, 1978 — [Stanford PDF](https://isl.stanford.edu/~cover/papers/transIT/0413cove.pdf) | whole paper: the gambling scheme, consistency and upper-bound cases, Tables I–II, the four combination estimates, evaluation |
| S2252-12 | F. G. Guerrero, "A New Look at the Classical Entropy of Written English", arXiv:0911.2284 (preprint, submitted to IEEE TIT) — [PDF](https://arxiv.org/pdf/0911.2284) | whole paper: method, 21 samples and alphabet statistics, the F_N root criterion, Table V, the equiprobability distance, conclusions |
| S2252-13 | I. Kontoyiannis, "The Complexity and Entropy of Literary Styles", NSF Technical Report No. 97, Stanford, 1997 — [PDF](https://www.dpmms.cam.ac.uk/~ik355/PAPERS/english.pdf) | abstract, §1–2 (human vs machine gap, string-matching estimator), discussion of style and source (copy's text layer drops digits; the 1.77 bpc figure is taken from S2252-12's citation of it) |
| S2252-14 | R. Takahira, K. Tanaka-Ishii, Ł. Dębowski, "Upper Bound of Entropy Rate Revisited", ACL workshop W16-4124, 2016 — [PDF](https://aclanthology.org/W16-4124.pdf) | whole paper: r(n) ≥ h, universal compressors, the ansatz family, the corpora, Fig. 2–3 and the 1.134 bpc English value |
| S2252-15 | G. Ren, S. Takahashi, K. Tanaka-Ishii, "Entropy Rate Estimation for English via a Large Cognitive Experiment Using Mechanical Turk", *Entropy* 21:1201, 2019 — [HTML](https://www.mdpi.com/1099-4300/21/12/1201/htm) | whole paper: the guessing scheme and bounds, 172,954 predictions, the bootstrap sample-size analysis, tables 1–3, discussion |
| S2252-16 | S. Takahashi, K. Tanaka-Ishii, "Cross Entropy of Neural Language Models at Infinity — A New Bound of the Entropy Rate", *Entropy* 20:839, 2018 — [HTML](https://www.mdpi.com/1099-4300/20/11/839/htm) | whole paper: cross-entropy as bound, power-law decay in data size and context length, 1.12 bpc English, 3.96 Chinese, caveats |
| S2252-17 | C. Bentz, D. Alikaniotis, M. Cysouw, R. Ferrer-i-Cancho, "The Entropy of Words — Learnability and Expressivity across More than 1000 Languages", *Entropy* 19:275, 2017 — [PDF](https://pdfs.semanticscholar.org/a68d/589b05a68adf1bc46ba64bf52594e292fdd6.pdf) | abstract, §3.2 (the ML problem and the V/N condition), §4.2 stabilization criterion, §5.1 (50 K tokens), Appendix B (estimator list and Miller–Madow) |
| S2252-18 | S. Hasinoff, "Solving Substitution Ciphers", technical report, University of Toronto, 2003 — [PDF](https://people.csail.mit.edu/hasinoff/pubs/hasinoff-quipster-2003.pdf) | whole report: QUIPSTER, redundancy discussion, the length experiment (Fig. 6), 1250-puzzle results |
| S2252-19 | R. Nair, H. P. Yuen, "Comment on 'Exposed-Key Weakness of αη'", arXiv:0712.1092v6, 2008 — [PDF](https://arxiv.org/pdf/0712.1092) | whole comment: §1 (what a falsifiable claim requires), §2 (unicity, spurious keys, HBB theorem), the argument against the random-cipher analogy, §3–4 |
| S2252-20 | Ł. Dębowski, C. Bentz, "Information Theory and Language" (editorial), *Entropy* 22(4):435, 2020 — [HTML](https://www.mdpi.com/1099-4300/22/4/435/htm) | whole editorial: its summary of Ren et al.'s two pooling values, and the survey statements about estimates and their dependence |
| S2252-21 | K. Burda, "Extension of Shannon's Theory of Ciphers Based on Latin Rectangles", *IJCSNS* 22(9):455–464, 2022; IACR ePrint 2023/1202 — [journal PDF](http://paper.ijcsns.org/07_book/202209/20220959.pdf) | §§2–6 and the appendix in full: the random-cipher conditions, the Latin-cipher definition, the hypergeometric valence, the mean and worst-case bounds, the re-derivation of spurious keys and of both unicity distances |
| S2252-22 | P. Grassberger, "Entropy Estimates from Insufficient Samplings", arXiv:physics/0307138v2 (2003, rev. 2008) — [PDF](https://arxiv.org/pdf/physics/0307138) | whole paper: the estimator family, the ψ and G corrections, the analytic bias bounds, the N/M → 0 behaviour, the concluding remarks |
| S2252-23 | W. J. Teahan, J. G. Cleary, "The Entropy of English Using PPM-based Models", Proc. DCC '96, 53–62 — [mirror PDF](https://gwern.net/doc/cs/algorithm/information/compression/1996-teahan.pdf) | whole paper: the comparison with Shannon/Cover–King/Brown, the training-text experiments and Tables 3–5, the conclusions |
| S2252-24 | S. Ravi, K. Knight, "Attacking Decipherment Problems Optimally with Low-Order N-gram Models", EMNLP 2008 — [PDF](https://aclanthology.org/www.mt-archive.info/05/EMNLP-2008-Ravi.pdf) | whole paper: the integer-programming formulation, the length curve for 1/2/3-grams, §5 on Shannon equivocation (H(M|C) and H(K|C)), the conclusion |
| S2252-25 | W. Zhong, D. Sivan, T. Can, M. Katkov, M. Tsodyks, "Semantic Chunking and the Entropy of Natural Language", arXiv:2602.13194v3, 30 Sep 2026 — [PDF](https://arxiv.org/pdf/2602.13194v3) | whole paper: the LLM cross-entropy recapitulation, the semantic-tree ensemble, the four corpora, the typicality argument, the limitations section |
| S2252-26 | R. B. Shapiro, "A Brief Guide to the Authentication of Cryptanalytic Claims" (DSpace, University of Tartu) — [bitstream](https://dspace.ut.ee/server/api/core/bitstreams/4d49cce0-b5b7-4429-893a-1eaa90de31fa/content) | **partial access, flagged**: full text read through the search provider's rendering of the bitstream; the bitstream itself timed out on three direct attempts, so no local copy exists and only the passages quoted in F2252-49 are used |
| S2252-27 | Ł. Dębowski, "Excess Entropy in Natural Language: Present State and Perspectives", *Chaos* 21:037105, 2011 — [arXiv:1105.1306v2](https://arxiv.org/pdf/1105.1306) | §I–II (Hilberg's conjecture, the reference-measure problem, excess entropy), §II.4, §IV.3 (finite vocabulary limits), §V (what an experiment would have to check) |
| S2252-28 | G. A. Miller, N. Chomsky, "Finitary Models of Language Users", in *Handbook of Mathematical Psychology* 2, Wiley 1963, 419–491 — [course PDF](https://faculty.wcas.northwestern.edu/robvoigt/courses/2021_fall/ling334/readings/finitary_models.pdf) | ch. 1 §§1.1–1.2 (stochastic and k-limited sources, the convergence argument, the parameter count) |

## Information items (F2252-n)

| ID | Source and locus | The passage, and the one point it makes |
|---|---|---|
| F2252-1 | S2252-1 §2 | F_N is the conditional entropy of the next letter given the preceding N−1, and H = lim F_N; Shannon's 26-letter series is F₀ = 4.70, F₁ = 4.14, F₂ = 3.56, F₃ = 3.3 and the word-based estimate 2.62 bits. The point: the "entropy of English" is defined as a limit over growing context, and the early terms of that limit are far above the limit itself. |
| F2252-2 | S2252-1 §3 | In the guessing experiment, "out of 102 symbols the subject guessed right on the first guess 79 times", with 8 second, 3 third, 2 each for fourth and fifth, and 8 beyond five; the text was from *Jefferson the Virginian*, spaces counted as a 27th letter. The point: the most-quoted entropy figures rest on one subject and a passage of about a hundred symbols. |
| F2252-3 | S2252-1 §3–4 | The N-dependence experiment used "one hundred samples of English text… each fifteen letters in length" from the same book, with 0–14 preceding letters known plus one column with 100 letters known, the subject allowed statistical tables and a dictionary. The point: the published N-curve is built from 100 observations per column — the sample size later work calls insufficient (F2252-31). |
| F2252-4 | S2252-1 §5–6 | Bounds from ideal-prediction frequencies: lower bound Σ i(q_i − q_{i+1}) log i, upper bound −Σ q_i log q_i; the N = 100 column gives upper 1.3 and lower 0.6 bits; extrapolation gives "something of the order of one bit per letter, with a corresponding redundancy of roughly 75%". The point: the familiar "0.6–1.3 bits at 100 letters" is a *pair of bounds*, not an estimate, and the lower one is proved only for an ideal predictor. |
| F2252-5 | S2252-1 §§1, 6 | Shannon's own limits: "It is evident that there is still considerable sampling error in these figures"; "the lower bound was proved only for the ideal predictor, while the frequencies used here are from human prediction"; and at longer lengths "the parameters… become more uncertain, and they depend more critically on the type of text involved". The point: the paper's author states text-dependence and sampling error as limits on the estimate, not as footnotes. |
| F2252-6 | S2252-1 §§2–3 | The reduced text from an ideal predictor is "an encoded form of the original… a reversible transducer", and recovery needs an "identical twin" or a complete table of next-letter predictions for every N-gram. The point: the prediction estimate is a property of a *fixed predictor function*, which is exactly the "known plaintext statistics" assumption in any downstream unicity formula. |
| F2252-7 | S2252-2 §2 | Cross-entropy H(P,M) of the true process against a model is an upper bound on H(P), so a model yields a bound, not an estimate; and "the language model M must be constructed without knowledge of the test sample", with even restricting to characters appearing in the test sample invalidating the bound. The point: tightening a model is the only way the bound moves, and the bound is only as good as the model's independence from the text. |
| F2252-8 | S2252-2 §2.2, §4–5 | English is modelled over "the alphabet of 95 printable ASCII characters"; the test sample is the 5.96-million-character Brown Corpus, training is 583 million tokens, and the result is 1.75 bits/character (token 1.61, spelling 0.08, case 0.04, spacing 0.02), with "we do not doubt that one can reduce the cross-entropy below 1.75". The point: the 1.75 figure is an upper bound over a 95-symbol alphabet, so it is not directly comparable with Shannon's 27-letter figures (**arithmetic**: 1.75 bits against log₂95 ≈ 6.57 is a redundancy near 73%, not the 63% a 27-letter reading would suggest). |
| F2252-9 | S2252-3 §§II | Block entropies h_n = H_n − H_{n−1} are upper bounds converging monotonically from above, and the naive likelihood estimator is biased *downward*: ⟨Ĥ_n⟩ = H_n − (M−1)/(2N) + O(N⁻²) (Harris), with M the number of blocks of positive probability. The point: at fixed N the two errors (infinite-context truncation and finite-sample bias) push in opposite directions, so a short-text entropy estimate has no one-sided guarantee unless the block length and sample size are stated. |
| F2252-10 | S2252-3 §V | "There exists no globally optimal strategy" for estimating p, and the zero-frequency problem — "which probability should one assign to an event which did never occur?" — is settled by a prior (Laplace b = 1, Krichevsky–Trofimov b = 1/2); and "even an estimator which is 'optimal' in being unbiased (⟨p̂⟩ = p) does not give an unbiased entropy estimator". The point: at short lengths the estimate is dominated by the choice of prior for unseen symbols, which is a modelling decision, not a measurement. |
| F2252-11 | S2252-3 §VI | The English experiment used "a concatenation of ca. 100 English texts (including the LOB corpus and texts edited by the Gutenberg project such as the Bible, Shakespeare's collective works, Moby Dick, etc.) of altogether ≈7×10⁷ characters", giving h₆ = 1.773 bits (27-character alphabet, Eq. 8) and an extrapolation of about 1.5 bits per letter. The point: the 1.5 figure is an extrapolation from orders 1–6 over tens of millions of characters, and the paper says so. |
| F2252-12 | S2252-3 §VI B | "Any entropy estimate for natural languages is much more delicate, since it is not clear a priori that languages can be described probabilistically, and that concepts like stationary or ergodicity are meaningful"; and the extrapolated values differ by text — "≈1.7 (Shakespeare) and ≈1.25 bits per letter (LOB corpus)", with the Bible "not very smooth" and its extrapolation "not very reliable". The point: the stationarity assumption the unicity formula needs is stated by this source as an open modelling question, and the same method gives a 0.45-bit spread across three English corpora. |
| F2252-13 | S2252-4 §§II–III | Both block-entropy and Lempel–Ziv estimates converge to h from above, but the LZ code-length convergence is only of order log log N / log N, and "the convergence of the compression rate with N is not well understood theoretically in either" scheme. The point: compression-based estimates are upper bounds whose error shrinks extremely slowly in N, so a short text cannot pin the rate even in principle. |
| F2252-14 | S2252-5 §4, App. A.2 | The maximum-likelihood entropy estimator has bias −(m−1)/(2N); the Miller–Madow and jackknife corrections remove only the O(1/N) term; and "no unbiased estimators for H or I exist in the discrete setting". The point: bias correction is a series truncation, not a fix, and its leading term scales with the number of bins over the sample size. |
| F2252-15 | S2252-5 §§5–6 | When N is of the same order as m, "the bias of Ĥ remains large while the variance is always small, even if N → ∞", the sorted empirical distribution converges to the wrong distribution, and Theorem 4 states that if N = O(m^{1−α}) "no consistent estimator for H exists"; the practical advice is that "m and N must be provided for readers to have confidence". The point: in the small-sample regime the error bars shrink while the estimate stays wrong — the failure mode that looks like precision. |
| F2252-16 | S2252-7 §3.5 | Theorem 3.11: with |C| = |P| and equiprobable keys, s_n ≥ |K|/|P|^{nR_L} − 1 for large n, and the unicity distance is n₀ ≈ log₂|K|/(R_L log₂|P|); "the estimate may not be accurate for small values of n, especially since H(P_n)/n may not be a good estimate for H_L if n is small". The point: the textbook formula ships with an explicit small-n exclusion, and the record's decode is small-n by the formula's own standard. |
| F2252-17 | S2252-7 Def 3.7 | H_L = lim H(P_n)/n and R_L = 1 − H_L/log₂|P|; for English "various experiments have yielded the empirical result that 1.0 ≤ H_L ≤ 1.5", and "using 1.25 as our estimate of H_L gives a redundancy of about 0.75", with the caveat that this does not mean three letters in four can be deleted. The point: the textbook's own redundancy is an interval of a third of a bit, quoted as a point. |
| F2252-18 | S2252-8 §II | The number of spurious *message* decipherments satisfies n_m ≤ n_k, so "dealing with n_k can make a cipher look more secure than it really is", and a cipher can be made weaker than a random one "by making many keys equivalent". The point: key-counting and message-counting unicity differ in a direction that always flatters the cipher. |
| F2252-19 | S2252-8 §§II–III | Random ciphers are "essentially the worst possible" (Theorems 2–3, with Pr(n_k ≤ m−1) ≤ m/2^{H(K)−ND} for any cipher), so N₀ = H(K)/D is "conservative"; but the effective redundancy is what the cipher leaves: 3.2 → 2.67 bits for a transposition and → 0.72 for a word-level transposition, raising the bound by 1.2 and 4.4. The point: the D in the formula is cipher-specific, so a family that preserves letter frequencies, repeats or isomorphs must recompute it rather than borrow the textbook number. |
| F2252-20 | S2252-9 §2 | Definitions of unicity distance are "incomplete, biased and more restrictive than necessary"; Lemma 1 gives the error probability *at* the classical unicity distance as (|K|−1)/|K|² — small (of order 1/|K|) but non-zero, so the key equivocation is not zero there and "Blom's… derivation of Hellman's result is not as general as suggested". The point: at its own crossover the classical quantity still leaves a non-vanishing error probability, so "beyond unicity" is not a guarantee. |
| F2252-21 | S2252-9 §2 | Because H(M_L|K,E_L) = 0, H(K|E_L) − H(M_L|E_L) = H(K|M_L,E_L), so key and message equivocation trade off and the two unicity distances differ; "for a simple substitution cipher using the English language we may obtain UD(K/E_L) = 1,500 and UD(M_L/E_L) = 25". The point: the same cipher has two unicity distances sixty-fold apart, and only one of them is about reading the text. |
| F2252-22 | S2252-9 §3 | The P_e-security distance γ-SD = min{L : P_e(K|E_L) ≤ γ} generalizes unicity (Corollary 1 shows the classical value is the special case γ = (|K|−1)/|K|), and for a memoryless source with p = q = 1/2 (zero redundancy) it is infinite for every γ. The point: with zero redundancy no length suffices, which is the formula's degenerate case and the reason a redundancy estimate is load-bearing. |
| F2252-23 | S2252-10 §§3.1–3.3 | A substitution channel transmits only the *pattern* of repeated letters: ı_Q(x;y) = −log₂ Q_S(S) and I_Q = H_Q(S); the effective key noise is ν(x) = log₂(G!/(G−d(x))!) where d(x) is the number of distinct letters used, so H(K) = ν(x) + log₂((G−d)!) splits into the part that reaches the ciphertext and the part that "stays hidden" even given plaintext and ciphertext. The point: the ciphertext constrains the key only through the letters the plaintext actually uses — a structural fact that holds for any label-permutation cipher. |
| F2252-24 | S2252-10 §4.3 | Over six novels, "at 18 letters, 99.2075% of the 2,772,123 distinct passages are uniquely identifiable", against a classical estimate of about 28; "an 18-letter passage leaves at least eight letters unobserved, so even a uniquely recovered plaintext admits at least 8! = 40,320 compatible keys". The point: plaintext unicity arrives far earlier than key unicity, and the gap is quantified in the same experiment. |
| F2252-25 | S2252-10 §§4.2–5 | N-gram models reproduce the recovery curve closely (largest deviations 12.91/6.04/2.52/1.56 percentage points for orders 0–3) yet still underestimate the residual ambiguity by about a factor of two at 18 letters, and "the language's entropy rate alone does not predict how often this happens". The point: the quantity that decides unique recovery is the *distribution over compatible plaintexts*, not the scalar redundancy. |
| F2252-26 | S2252-11 §6 | Twelve subjects gambled on a 75-symbol sample from the same book Shannon used: individual estimates 1.29–1.90, average capital 1.34, best subject 1.29, committee 1.25; a second text gave 1.26 and 1.30. The point: even with a better estimator, the published spread across subjects on one text is about half a bit per character. |
| F2252-27 | S2252-11 §7 | The two error sources are named: bias — "a subject may use an 'incorrect' p(x(n))" — handled by convexity, and statistical error — "the sequence x(n) may not be typical of the process" — handled by the AEP. The point: this is the clean statement that an entropy estimate has a model error and a sampling error, and that only the second shrinks with more guesses. |
| F2252-28 | S2252-12 §§II–V | 21 Gutenberg novels (Telegraph "100 novels everyone should read"), 20,306,606 printable characters, weighted-mean alphabet 77.91 characters including both cases and punctuation, giving H_L = 1.58 bits/character and redundancy 74.86%; the paper notes textbooks reach "75%" from different assumptions, and defines an "equiprobability distance" in words below which "there is an important statistical influence imposed by the relation between words". The point: a redundancy of ~75% is reproducible on a different corpus and a different alphabet, and the same paper proposes a minimum length before a text may be judged statistically at all. |
| F2252-29 | S2252-13 §1 | Machine estimates exceed human ones for two reasons: Markovian models have bounded context depth and miss long-range dependence, and models cannot use "the contextual structure and the semantics" of the text; and "different texts should be regarded as different sources and assigned different entropies in the same way that different authors have different styles". The point: entropy is a property of a source, and a single short text is one sample from an unknown source, not a source. |
| F2252-30 | S2252-14 §§3, 6 | The encoding rate r(n) = R(X₁ⁿ)/n "is always larger than the entropy rate", so compression estimates are upper bounds; on the Wall Street Journal corpus the two extrapolation ansätze give h = 1.32 (error 0.0130) and h = 1.061 (error 0.00812), and across corpora the English estimate is 1.134 bpc by the better-fitting form and 1.304 by the other. The point: the same data and the same compressor yield a 0.26-bit spread from the choice of extrapolation function alone. |
| F2252-31 | S2252-15 §5 | With 172,954 predictions from 683 subjects, the bootstrap at S = 100 predictions per context length gives a 5% interval of 1.124–1.467 bpc; "the previous experiments, including Shannon's study, used a maximum of S = 100 observations for certain values of n. Our results suggest that the values reported by these works have large intervals around them and should not be considered to be general results", and convergence needs "perhaps as many as 10³" predictions per length. The point: the sampling error of the redundancy number is published, quantified, and as large as the differences between theories. |
| F2252-32 | S2252-15 §§5–6; S2252-20 | The same data give ≈1.4 bpc pooled over all subjects and ≈1.22 bpc over the best-performing sessions (as summarised by the editorial), i.e. the pooling rule moves the answer; and the same paper's comparison quotes Brown et al.'s bound as 1.63 bpc, where Brown's own total is 1.75 (its token component is 1.61). The point: the figure drifts by a tenth of a bit between the paper that computes it and the paper that quotes it. |
| F2252-33 | S2252-18 §3 | QUIPSTER on 1,250 puzzles: median 94% of cipher letters and 65% of words correct; "beyond 200 characters of ciphertext, the method performs almost perfectly, and with as few as 75 characters… still typically usable". The point: the length at which a practical solver reads a 26-letter substitution is several times the formula's 25–28, and partial reads at shorter lengths are the normal outcome. |
| F2252-34 | S2252-19 §§1–2 | The unicity point "may precisely be defined as the smallest length… for which only one key value can lead to the observed ciphertext", but "for most data statistics, there is never a point where the key becomes fixed with probability one", so "the choice of a particular unicity point involves an implicit choice of a probability… 'small enough'"; N̄_k "never becomes exactly zero"; and N̄_k alone is not "an operationally meaningful IT security measure" because cardinality ignores the probabilities and averaging over ciphertexts is questionable. The point: the quantity is a convention with a free threshold, so a claim must state the threshold. |
| F2252-35 | S2252-19 §1 | Because Shannon's argument averages over an ensemble, "the average behavior of this ensemble cannot be expected to resemble that of a given concrete cipher… we would not consider any security or insecurity claim that is essentially based on a Shannon random cipher analogy to be reliable". The point: a published, independent refusal to transfer the random-cipher number to a concrete cipher — the strongest form of the objection the task asked for. |
| F2252-36 | S2252-6 §3.1–3.3 | The typical set has probability → 1, at most 2^{n(H+ε)} elements and at least (1−ε)2^{n(H−ε)}; and any high-probability set of probability > 1−δ has at least 2^{n(H−δ′)} elements, so the typical set is "about the same size as the smallest high-probability set". The point: the count 2^{nH} is an exponential-order statement with an ε in the exponent, not an exact count — which is exactly the slack the unicity formula's "about 2^{Rn} meaningful messages" relies on. |
| F2252-37 | S2252-6 §6.4 | "An important example of an information source is English text. It is not immediately obvious whether English is a stationary ergodic process. Probably not!" The point: the textbook that supplies the AEP also doubts the stationarity/ergodicity premise that makes H_L a limit at all — so the formula's H_L is at best a modelling idealisation. |
| F2252-38 | S2252-17 §5.1, App. C | Word entropies "stabilize" only at about 50 K tokens under the paper's SD < 0.1 criterion, and even there the estimators differ: for Bulgarian at 100 K tokens the maximum-likelihood value is 10.11 bits/word against 10.66 for a Laplace prior. The point: a published, measured length at which an entropy estimate stops moving is three orders of magnitude above a thousand characters, and estimator choice still moves the answer at that length. |
| F2252-39 | S2252-16 §§3–5 | Extrapolating cross-entropy in both training-data size and context length gives 1.12 bpc for English and 3.96 for Chinese, with the power-law fit, and the paper warns that "the parameter fitting is sensitive to deficits of data or changes in the range of samples". The point: the modern computational estimate is an extrapolation in two parameters, so it is model-dependent in a way that a short text cannot check. |
| F2252-40 | S2252-21 §§4–5, eqs. (10)–(15) | Burda replaces the random cipher with a "Latin cipher": each key is a permutation of the N inputs, so a decryption row holds K distinct inputs and the number of messages among them follows a hypergeometric distribution with mean E = M·K/N, which reproduces the classical spurious-key average; the guaranteed minimum valence is W = max(1, M+K−N). The point: the *worst-case* ambiguity bound needs no random-cipher idealisation (it is pigeonhole), while the *mean* still assumes the message set is spread uniformly over the rows. |
| F2252-41 | S2252-21 §5, eq. (17) | For a 26-letter substitution (K = 26!, R = 4.7, r = 1.5 bit/symbol) the pessimistic equation gives L₀ ≈ 19 symbols and the average formula 26: "there is no contradiction here" because the first says some cryptograms are breakable from 19 and the second that they are on average breakable from 26. The point: one cipher and one redundancy estimate yield two published unicity numbers a third apart, and the pessimistic one is derived from the assumption-free bound. |
| F2252-42 | S2252-22 §§2–3, eqs. (34)–(35) | Grassberger's estimator H_G has bias 0 < −ΔH_G < 0.1407·M/N, the naive estimator's error goes to M/2N and Miller–Madow's to ∼M/zN, and when N/M → 0 the G-estimator's bias "diverges ∼ ln(M/N)". The point: a published analytic bound shows the short-sample error can be made arbitrarily large by having more distinct blocks than samples, and the standard corrections do not remove it. |
| F2252-43 | S2252-23 §§3–4, Tables 3–5 | On the last chapter of *Jefferson the Virginian* (46,137 characters) PPM reaches 2.402 bpc untrained, 1.598 with training, 1.488 with bigram encoding and 6.4 million characters of the same author as priming, and 1.726 on Cover–King's 75-character passage; the authors state that "any comparison made between Brown et al.'s result … and Shannon's results is invalid because of the different source texts involved". The point: the same text's "entropy" moves by nearly a bit per character with the training corpus, and the comparison the record would like to make is called invalid by the paper that makes it. |
| F2252-45 | S2252-24 §5 | The paper separates plaintext and key equivocation, notes that key uncertainty "is typically larger than H(M|C), because a given message M may be derived from C via more than one key, in case C does not contain all 26 letters", and derives H(K|C) = H(M|C) + log₂((26−r(C))!), with r(C) the number of distinct letters in the ciphertext. The point: a solver paper writes the key/plaintext gap as an exact identity — the same decomposition as Lin's ν(x) — so the two quantities are not interchangeable even in practice. |
| F2252-46 | S2252-24 §4, Fig. 3 | Decipherment error falls with length and with model order: "deciphering with 3-grams works well on ciphers of length 64 or more", while "the 1-gram model works badly in this scenario, which is consistent with Bauer's (2006) observation that for short texts, mechanical decryption on the basis of individual letter frequencies does not work", and "very short ciphers are hard to solve accurately". The point: the length at which a solver succeeds is a property of the model order and training knowledge, not of the plaintext alone. |
| F2252-48 | S2252-25 §II, §VI, limitations | The 2026 corpus-level estimate is an LLM cross-entropy of 2.56 nats/token over 925 fiction stories, "consistent with Shannon's estimate of 1 bit per character" at 3–4 characters per token, with redundancy quoted as about 80%; the authors list as limitations that the estimate is "model-dependent", that the semantic trees are LLM-induced, and that a single branching factor per corpus is "a coarse approximation". The point: the newest estimate reproduces the old number as a cross-entropy of a particular model on a particular corpus, not as a property measurable from one short text. |
| F2252-49 | S2252-26 §4 (rendering only) | Shapiro defines an "authentication distance" AD = H(K)/R + 20/R from Reeds' 99.8% formula, giving ≈31 characters against U ≈ 25 for a substitution cipher, and asks whether that 25% margin is "conservative enough", suggesting 50% above U might be preferable and calling the threshold "worthy of further investigation". The point: the practical recipe that turns unicity into an authentication standard is itself a chosen margin, published as a convention rather than a derived constant. |
| F2252-50 | S2252-26 §§4, 9 (rendering only) | "Unicity and breakable distances are not hard limits — one may sometimes be able to crack a cipher that falls below the unicity distance", e.g. when a crib reduces the effective key equivocation; and the paper's central methodological claim is that authentication must count "all valid plaintext messages" rather than only the proposed one, because Shannon's calculation is "inherently Bayesian". The point: a published practical treatment agrees that length is not decisive and that the operative quantity is the number of candidate plaintexts. |
| F2252-51 | S2252-27 §II.3 | "Bluntly speaking, it seems impossible to point out a correct reference measure P for texts in natural language", and although linguists "happen to speak of entropies of a single text, this is an abuse of concepts because entropy is a function of a distribution rather than of a text". The point: a published review denies that a single text has an entropy at all, which is the sharpest statement of why a 1,027-symbol verdict must be about a modelled source rather than about the text. |
| F2252-52 | S2252-27 §II.3 | Hilberg's fit to Shannon's data is H(n) ∝ n^β with β ≈ ½ for n ≲ 100; taken to the limit, "for a stationary process, conjecture (5) implies entropy rate h = 0, which is equivalent to asymptotic determinism", and "such asymptotic determinism seems an unrealistic assumption". The review also notes that "estimates of entropy depend heavily on a particular text" and that Shannon's method "does not give precise estimates of entropy for large n". The point: the published short-length curve, extrapolated, predicts a language with zero entropy rate, so the choice between "the curve is the estimate" and "the curve is an artefact" is unresolved in print. |
| F2252-53 | S2252-28 §1.2 | "We know that the sequences produced by k-limited Markov sources cannot converge on the set of grammatical utterances as k increases because there are many grammatical sentences that are never uttered and so could not be represented in any estimation of transitional probabilities." The point: the set of meaningful messages is not the set a corpus can enumerate, so the M in any unicity arithmetic is not estimable from text frequency alone. |
| F2252-54 | S2252-28 §1.2 | A k-limited source needs "as many as D^k probabilities"; with the conservative k ≈ 15 words and D ≈ 1000 the authors count "D^k = 10⁴⁵ parameters to cope with, far more than we could estimate even with the fastest digital computers", and even reducing to sentence frames gives 4¹⁵ = 10⁹. The point: an n-gram model large enough to fit ordinary usage cannot be estimated from any feasible corpus, so the "known plaintext statistics" a formula assumes are, at the required context depth, unobtainable. |

That is **52 quotation rows from 28 sources**, twice the guide's "about 25 items", so the count is split
instead of padded. **Counted items: 25.** They are F2252-4, -5, -8, -9, -12, -14, -16, -17, -18, -19, -21,
-23, -24, -30, -31, -33, -34, -35, -37, -40, -41, -42, -43, -45, -51: the rows the argument actually uses, each
one passage making one point. The other **27 rows are supporting quotations** (F2252-1, -2, -3, -6, -7, -10,
-11, -13, -15, -20, -22, -25, -26, -27, -28, -29, -32, -36, -38, -39, -46, -48, -49, -50, -52, -53, -54): they are
kept because each is a read passage that would otherwise be lost, and seven of them (-46, -48, -49, -50, -52, -53,
-54) carry new bodies read this session, but they are **not claimed as items** and the argument does not depend on any of them
alone. A reviewer
who wants the guide's number exactly can delete the second list without touching a conclusion.

**Item IDs 44 and 47 are gaps, not missing rows**: they were the two
quotation rows for the duplicate pair removed above, and the IDs are not reused so that a reference written while
the duplicate was still in the table cannot silently point at a different passage. The source numbering is
contiguous (25 = Zhong et al., 26 = Shapiro) because the duplicates never received committed source rows.

**Duplicate-screen miss, recorded.** The first continuation pass listed Aldarrab–May 2021 and Kambhatla–Born–
Sarkar 2023 as new, read them in full, and only then noticed that both are already credited at step 2151
(S2151-6 and S2151-8, with the same tables). Their rows were removed and their numbers are not claimed here;
where their content is used above it is cross-referenced as the record's existing 2151 credit, not as a new
source. The screen was re-run with the hits opened, which is how the miss was caught.

## Ideas (I2252-n)

| ID | Hypothesis | Expected observation | Test | Result |
|---|---|---|---|---|
| I2252-1 | Any future statement about what the decode determines must name *which* unicity quantity it uses. | Claims that name the key, the plaintext class, and the equivocation threshold separately will not contradict each other; unnamed claims will differ by orders of magnitude. | Written form only: a template with four mandatory fields (object: key or plaintext class; alphabet; redundancy estimate with source text and estimator; threshold and interval). | **Adopted as a writing rule.** Backed by F2252-18, -21, -24, -34. No computation. |
| I2252-2 | For this puzzle the attainable claim is about a plaintext class, not a key. | Label-permutation ciphers transmit only the repetition pattern, so plaintext identification can precede key identification by a wide margin. | Written argument from F2252-23, -21, -24 (pattern-only channel; 1,500 vs 25; 18 letters vs 8!). | **Consistent with all three sources**; the record's own key-equivalence findings (steps 1878/1893) are the same phenomenon seen from the other side. No new arithmetic. |
| I2252-3 | Redundancy numbers must be carried as intervals. | The published spread (about 1.06–1.75 bpc) and the published sampling interval (1.124–1.467 at S = 100) are of the same size as the effects any short-text arithmetic is trying to resolve. | Written comparison of F2252-30/-31/-26/-28, all source-printed values. | **Interval-carrying is the only defensible use of these numbers.** A point estimate would overstate precision by about a third of a bit per character. |
| I2252-4 | The relevant length for feasibility is the solver curve, not H(K)/D. | Published substitution solving is near-perfect past 200 characters and formula-unicity is 25–28, so a feasibility claim built on the formula would be wrong by an order of magnitude in the optimistic direction. | Written comparison of F2252-33 with F2252-16/-24. | **A solver-length claim must be measured, not derived.** No transfer to a label alphabet of another size is asserted. |
| I2252-5 | Structural constraints a family preserves must be subtracted before its redundancy is used. | Ciphers that preserve repeats, isomorphs or a flat histogram leave a different effective redundancy than the textbook one, and the formula's D must be recomputed per family. | Written argument from F2252-19 (transposition: 3.2 → 2.67 → 0.72) and F2252-23 (pattern-only). | **Adopted as a modelling rule** for any future near-class family. No computation at any cipher parameter. |
| I2252-6 | Any authenticity claim must name a threshold and a count of candidate plaintexts, not only a length. | Length alone cannot decide: the authentication recipe adds a chosen margin (≈31 vs 25) and the solver curves disagree by an order of magnitude at the same length. | Written comparison of F2252-49/-50 with F2252-34 and F2252-33/-46. | **Adopted as a writing rule**: an authenticity statement needs object, threshold, candidate count and interval. No computation. |
| I2252-7 | A redundancy number must be reported with its estimator's bias bound and its training corpus. | Short-sample bias can be large and one-signed, and the same text's estimate moves by ~0.9 bpc with the priming corpus. | Written comparison of F2252-42 (0.1407·M/N; ∼ln(M/N)) and F2252-43 (2.40 → 1.49 bpc) with F2252-31. | **Adopted as a reporting rule**; no estimator is run here. |
| I2252-8 | Split a feasibility claim into a provable ambiguity floor and an assumed expected ambiguity. | For bijective key families the worst-case number of messages per ciphertext is bounded by pigeonhole; only the average needs a uniformity model. | Written argument from F2252-40 and F2252-41. | **Consistent with the source**; the floor is the only part that survives without a random-cipher assumption. No computation at any cipher parameter. |

## Found, not read

Each of these was seen only as a citation or a search snippet and earns no source and no item.

- **Beauchemin & Brassard 1988**, *J. Cryptology* 1:129–131 — the paper Stinson cites for §3.5. Rechecked in the
  continuation: the Semantic Scholar metadata API reports `openAccessPdf.status: "CLOSED"`, a Springer DOI paywall,
  and no repository copy; only the abstract is visible ("Hellman's result holds with no restrictions on the
  distribution of keys and messages"), so nothing is claimed from it.
- **Blom 1979**, *IEEE Trans. Inf. Theory* 25(1):8–18, and **Blom 1984**, *IEEE Trans. Inf. Theory* 30(1):82–84 —
  named by van Tilburg as the generalization he disputes; both are IEEE paywalls with abstract-only access, and the
  Linköping internal report 0287 (1979) is not digitised on an open route.
- **Al Jabri 1996**, *Inf. Process. Lett.* 60(1):43–47, "The unicity distance: an upper bound on the probability of
  an eavesdropper successfully estimating the secret key" — Crossref confirms the record; ScienceDirect returns 403
  for both the article and the PDF endpoint, CiteSeerX returns an HTML landing page, and the only full text visible
  was an OCR rendering on a file-sharing site, which is not used. Abstract only.
- **Jürgensen & Matthews** (the β-unicity definition) — named by van Tilburg; not located on an open route.
- **Moradi, Grzymala-Busse & Roberts 1998**, *Information Sciences* 104:31–47 — the KU ScholarWorks record exists
  and its bitstream link is advertised (`j42-hamid.pdf`), but the handle page returns an 82-byte JavaScript stub and
  the bitstream path 404s, so its numbers remain second-hand through S2252-15's Table 1 (6,400 predictions, one
  subject, 100 phrases, max n = 64; eight subjects giving 1.62–3.00 bpc at n = 32) and are not used as source values.
- **Deavours 1977**, "Unicity Points in Cryptanalysis", *Cryptologia* 1(1):46–68, and **Reeds 1977**, pages 235–238 —
  the two classical practical treatments behind S2252-26's authentication recipe; both are behind the *Cryptologia*
  paywall, so the recipe is recorded only as Shapiro reports it.
- **Dai et al.** (Transformer-XL, 1.08 bpc on text8) — cited through S2252-15 and S2252-16; not read.
- **Handbook of Applied Cryptography**, ch. 1 — fetched and searched; it mentions unicity only in its notes
  (§1.13), with no substantive passage, so it is a link collected and not a source.

**Correction to the first session's list.** The item described there as "an Estonian master's thesis on
statistically authenticating cryptanalytic solutions" is **not a thesis**: the DSpace bitstream is Richard B.
Shapiro's article *A Brief Guide to the Authentication of Cryptanalytic Claims*, and it is now S2252-26 (partial
access, flagged). The first session's description of the repository stream as timing out was accurate; the
guess about what the item was, was not.

## Negative findings, recorded with routes

1. **No published Finnish character-entropy or redundancy figure was located on open routes** this step: S2252-14's
   six languages exclude Finnish, and S2252-17's 1,259-language study measures *word* entropy, not characters. This
   is consistent with the record's earlier note that no Finnish figure had been found. Route: web search plus the
   two cross-lingual sources above, 2026-12-02. Consequence for the record: every unicity arithmetic that needs a
   Finnish redundancy inherits an unquantified language-level uncertainty, which at present can only be bounded by
   the English interval plus the record's own per-book estimates.
2. **A defence of unicity at short lengths exists, but only as a practical recipe with a chosen margin.** The
   continuation found S2252-26, which converts U into an "authentication distance" by adding 20/R (three standard
   deviations, ≈31 vs 25 characters) and then asks whether a 50% margin would be safer, calling the threshold
   "worthy of further investigation"; and S2252-24 (with the benchmarks already credited at 2151) shows that solvers
   below and around U do read most symbols correctly. So the honest statement is not "no defence exists" but:
   every defence located either adds an arbitrary margin to U or replaces the length question with a count of
   candidate plaintexts, and none defends the transfer of the formula's number to a concrete cipher. The three critiques (S2252-9, -10, -19) and Stinson's own
   small-n caveat stand.
3. **No source read here evaluates unicity at a label alphabet whose plaintext letters are unidentified.** Every
   formula read assumes the plaintext alphabet and its statistics are known — Burda's N and M are sizes in *known*
   symbols, Stinson's |P| is a known alphabet, Lin's G is a known label count. That is precisely the assumption the
   record cannot presently satisfy (the eyes give 83 labels but no letter identity), and it is the main reason the
   formula was left unevaluated. This is a gap in the literature read, not a claim that no such work exists.

## Five-line summary

I read twenty-eight published works on how much information a text carries and on the length at which a cipher
stops having more than one reading, from Shannon's 1951 guessing paper through the classical and modern entropy
estimators and solver benchmarks to a 2026 semantic-chunking account, plus two information-theory textbooks and
four published critiques of the unicity-distance idea.
The literature agrees that English is strongly redundant (roughly one to one-and-three-quarter bits per character,
a redundancy near three quarters) but not on the exact figure, and the disagreement between texts, methods, model
orders, priming corpora and sampling is as large as the effects any short-text calculation would try to resolve.
It separates two questions that are often merged: a text can be uniquely readable long before its key is unique,
the gap is an identity in one solver paper and an 18-versus-1,500 comparison in another, and the *same* textbook
cipher yields 19, 26, 28 or 200-plus depending on which of those questions is asked.
The formula's worst-case part survives without the random-cipher assumption but is only a lower bound on ambiguity,
the small-n exclusion is stated by the textbook itself, and the strict unicity point generally does not exist, so
any verdict must name its object, alphabet, redundancy interval, candidate count and threshold.
Nothing here decodes or scores the eyes, and no formula was evaluated at their parameters; the next step should be
a written claim template, not a computation.

## Clock and minutes

- Session 1: `date -u` at start **2026-12-02 09:50:03 UTC**; last source closed **10:13 UTC**; note written
  10:13–10:21. Session 2: resumed **10:22:20 UTC**; sourced, read and re-checked until **10:52 UTC**; note revised
  10:52–11:05; checks and commit after.
- Measured split for the whole step: **reading about 53 minutes** (23 + 30), **writing, revision and checks about
  25 minutes**, wall time about 75 minutes. Both the guide's 120-minute reading floor and the continuation's
  110-minute wall marker were **missed**, and the reason is mechanical rather than editorial: the bodies are read
  from local files with `pymupdf`, `grep` and `sed`, so 28 bodies and their quotations take about 50 minutes of
  machine-assisted reading, and the wall clock cannot reach the marker without idling, which the run rules forbid.
  What the floor protects against (two or three abstracts skimmed) did not happen: 28 bodies were opened, 23 read in
  full, 4 through every section cited (the unread sections are named in the Sources table), and Shapiro through the
  search rendering only. Padding with further bodies would have meant duplicates (two were caught) or paywalled
  items, both recorded below. Recorded, not papered over.
- Order of reading, whole step: Shannon 1951 → Brown et al. 1992 → Schürmann–Grassberger 1996 → Schürmann 1996 →
  Paninski 2003 → Cover–Thomas ch. 2–6 → Stinson §3 → Hellman 1977 → van Tilburg–Boekee 1987 → Cover–King 1978 →
  Guerrero 2009 → Kontoyiannis 1997 → Takahira et al. 2016 → Ren et al. 2019 → Takahashi–Tanaka-Ishii 2018 →
  Bentz et al. 2017 → Hasinoff 2003 → Nair–Yuen 2008 → Lin 2024/2026 → Dębowski–Bentz 2020 →
  Burda 2022 → Grassberger 2003 → Teahan–Cleary 1996 → Ravi–Knight 2008 → Aldarrab–May 2021 →
  Kambhatla–Born–Sarkar 2023 (duplicate) → Zhong et al. 2026 → Dębowski 2011 → Miller–Chomsky 1963 →
  Shapiro (partial).

## What was kept and why

`generated/gather_2252/` holds the fetched PDFs and HTML — 58 MB after the continuation, well under the 1 GiB
scratch limit. Nothing was deleted in this session: the first session's 38 MB are the only local copies of several
items and the new 20 MB are the seven new bodies. The only files removed were failed fetches (bot-challenge HTML,
403 pages, a wrong-item PDF) which were overwritten in place and are recorded as discarded in the manifest.
`results/gather_2252_20261202/` holds the committed receipts: the manifest with hashes and URLs and fifteen small
quotation extracts.

## Receipts

`results/gather_2252_20261202/` holds a `MANIFEST.md` with each fetched file's URL, byte size, page count and
SHA-256, plus the small text extracts used for the quotes (`shannon.txt`, `stinson-35.txt`, `vantilburg.txt`,
`hellman.txt`, `lin.txt`, `nair.txt`, `ren.txt`, and the continuation's `burda.txt`, `gr2003.txt`, `teahan.txt`,
`ravi.txt`, `aldarrab.txt`, `zhong.txt`, `kambhatla.txt`, `shapiro-notes.txt`) so that every quotation above can be
re-checked without re-fetching. The PDFs themselves stay in ignored `generated/gather_2252/` and are not committed;
S2252-26 has no PDF anywhere, which is why its two rows are marked "rendering only".

