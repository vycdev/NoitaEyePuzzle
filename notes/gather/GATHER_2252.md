# Step 2252 · Language redundancy, unicity distance, and what a thousand-character verdict can decide

Reading only, lane 2. Nothing was generated, fitted, scored, decoded or run; no Eye input file was read, hashed
or searched, and no cipher was executed. The only arithmetic below is on numbers a source prints, and each such
line is labelled **arithmetic**. There is **no arithmetic at 83, at 1,027, at the window lengths or at any cipher
parameter**: the unicity formula is written symbolically and left unevaluated, as the task requires.
Every PDF and page was fetched into ignored `generated/gather_2252/`, read there with `pymupdf`/`grep`/`sed`, and
never reprinted in full; the receipts under `results/gather_2252_20261202/` list URLs, sizes and SHA-256 hashes.

Clock, seven sessions. First session started **2026-12-02 09:50:03 UTC** and closed its bodies at **10:13 UTC**
(note written 10:13–10:21). Second session resumed at **10:22:20 UTC**, read new bodies and re-checked quotations
until **10:52 UTC**, and revised the note **10:52–11:05**; checks and commit after. Third session resumed at
**10:53:04 UTC** on the 09:49 UTC clock, screened the note for what was still missing, read fourteen further bodies
until **11:10 UTC**, revised the note **11:10–11:12**, and committed at **11:12 UTC** (`git log` shows 13:12 +0200
= 11:12 UTC; a draft of this paragraph had said 11:34/11:56 and is corrected here to the measured commit time).
Fourth session resumed at **11:13:34 UTC**, read one further body and the record's own step-2250
entries, and revised the note from **11:20 UTC**; it did **not** reach the continuation's 110-minute marker at
11:39 UTC, and the reason is recorded in the clock section rather than smoothed over. Fifth session (this one)
resumed at **11:24:04 UTC**, re-tried the blocked IACR and arXiv routes (both refused), read one new body
(Naskrecki's ch. 13) and closed its reading at **11:28 UTC**, still eleven minutes short of the 11:39 marker: two of
its minutes went to refused routes that earn nothing, and the one reachable body took three.

Counts for the whole step: **45 new sources**, **85 quotation rows of which 25 are counted information items**
(the other 60 are supporting quotations, kept so no read body is lost and listed separately in the F table);
**21 ideas**. Five named works were screened in Stage 1: **four were new to the record**, and one
(Cover–Thomas) was new as a body though its ch. 11 was already credited as S2234-9. The second session added
seven bodies read in full (Burda, Grassberger 2003, Teahan–Cleary, Ravi–Knight, Zhong et al., Dębowski 2011,
Miller–Chomsky 1963), two bodies that
turned out to be **already credited duplicates** (Aldarrab–May = S2151-6, Kambhatla et al. = S2151-8; read before
the duplicate check caught them, now excluded from the counts), plus one partial read whose file could not be
fetched (Shapiro). It also **corrected one misidentification from the first session**: the DSpace item that timed out is not an
Estonian master's thesis but Richard B. Shapiro's article on authenticating cryptanalytic claims. The third
session added **fourteen** more: Denning's textbook section (S2252-29), the one-page Beauchemin–Brassard extended
abstract (S2252-30), two Dębowski papers on the measured Hilberg exponent (S2252-31, -32), Zabrocki's
2005 course derivation (S2252-33), Massey's ETH lecture section (S2252-34), a 2026 paper that plays
Shannon's game with language models out to 10⁴ characters (S2252-35), Lasry's 249-page cryptanalysis monograph
(S2252-36), a 2026 Shannon-game replication in Ukrainian (S2252-37), the journal version of the Takahira et al.
corpus study (S2252-38), Lasry's CrypTool talk with its measured length requirements (S2252-39), Dębowski's Hilberg review
(S2252-40), his 2026 JMLR synthesis (S2252-41) and his 2021 finite-state refutation (S2252-42) — most of
which revise the assumption table or the answer below rather than add a separate claim to it. Fourteen further works were found
and not read, each with its route (listed at the end, earning nothing). The fourth session added **one** body,
Boneh–Shoup's 900-page applied-cryptography text (S2252-43), read at ch. 2 §§2.1–2.2 and searched whole: it
contributes Shannon's key-length theorem and one documented absence (the standard modern text never uses unicity
distance). It also **reconciled this note with the record's own step-2250 entries**, which is how negative finding 1
was found to be too strong and was narrowed. Its attempts to discover further bodies were blocked by rate limiting
and a bot challenge, recorded under refusals below; no additional body beyond Boneh–Shoup could be reached this
session.

The fifth session added **one** body, a 2025–26 open university course chapter (S2252-44) and one supporting row
(F2252-85): it shows the classical definition and a per-model-order entropy table still being taught and coded
today, with the word "equivocation" absent from the chapter. Its IACR retry was blocked again by the same
Cloudflare challenge.

The sixth session (this one) added **one** body, Friedman's 1922 War Department technical paper *The Index of
Coincidence and its Applications in Cryptanalysis* (S2252-45), with two supporting rows (F2252-86, -87) and one idea
(I2252-21). It is the earliest classical statistical criterion read here, and it states its threshold as a
**null-and-signal ratio pair** — expected coincidence ratios .038 for an incorrect assumption against .066 for a
correct one — rather than as a length, while giving no figure at all for how much text the ratio needs; length
enters only through the column counts, and the paper's own remedy for unequal counts is a correction factor. Both
metadata discovery routes were refused again (OpenAlex daily budget exhausted, the arXiv API returning an empty
body), so this body was reached from the archive catalogue, not from a search.

The seventh session (this one) resumed at **11:36:34 UTC**, when the continuation's 110-minute wall marker at
11:39 UTC was about two and a half minutes away. It opened no new body: at that remaining budget the only reachable
items were metadata replies (both routes were refused again earlier in the step), and a page skimmed in ninety
seconds would be a snippet-only read, which the gates count as nothing and the note does not record as a source.
It instead spent the time on verification that changes no count: it re-checked Friedman's printed .038/.066 passage
against the committed extract (`results/gather_2252_20261202/extracts/friedman.txt`, line 7) and re-counted the
three tables against the note's own claim — 45 source rows, 85 quotation rows, 21 ideas, with two F numbers (44, 47)
left unused where the two duplicate bodies were withdrawn. The marker was then reached and the step closed.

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

**The number that actually sets a verdict's length is the judge's, not the language's.** The most useful source
of this session is a 249-page monograph on classical-cipher cryptanalysis (S2252-36), which states the point this
step was asked about in operational form. Its §1.4 says a scoring method has "a minimal length of the message under
which the score is noisy and insignificant", that this length "is usually greater than the Unicity Distance", and
that "the more powerful the search method, the more likely it is to produce spurious scores" (F2252-73). Its §3.2.5
restates U = H(K)/D and then, in the same section, that "the fact that a ciphertext is longer than U does not mean
that there exists a cryptanalytic attack capable of recovering the key for ciphertexts of that length" — quoting its
own M-209 algorithm's 50- and 500-character requirements against a formula value of 47 (F2252-74). Its §3.2.6 then
gives the repair the record needs: Reeds' *effective* unicity distance substitutes, for the language's redundancy,
the redundancy of the statistical measure the attack actually uses. For a bigram attack on the substitution cipher
that gives U_eff = 78 against Shannon's 28, and Deavours' figures run 65 (bigrams), 55 (trigrams), 38 (octagrams);
for the M-209 with monograms, Reeds' U_eff is 491 against 47 (F2252-75). So the published answer to "what can a
verdict at N characters decide" is: it decides what the *judge's* effective redundancy allows at N, and that can be
an order of magnitude shorter than what the language allows. This is exactly the quantity step 2249 found to be
miscalibrated in the published judges, and it is measurable for any judge by construction, without any eye input.

The sixth session found the same separation in the other direction, at the founding of the discipline. Friedman's
1922 paper states its criterion as a null-versus-signal *ratio* — expected coincidence ratios .038 for a wrong
assumption against .066 for a right one — and calls the right assumption determinable "as soon as" that ratio is
computed, adding only that more occurrences deserve more reliance (+10 out of 30 is +.33, the same +10 out of 60 is
+.17) (F2252-86, F2252-87). No length appears anywhere in the treatment. So the classical tradition quantifies the
*separation* and leaves the *length at which the separation is usable* qualitative, and the modern effective-unicity
work read above is the quantitative completion of exactly that gap. A report that quotes only one of the two
numbers is quoting half of what both traditions state.

Two smaller additions complete the picture. The redundancy of a *second* language is now measured by the same
guessing method: Ukrainian gives H_upper = 1.201 bits per character, redundancy 76.4%, with a 95% interval of
[1.10, 1.19] (S2252-37) — and its Table 1 shows the *trimming* choice moving the point estimate from 1.830 to
1.581 bits per character, more than twice the width of the interval it reports (F2252-76). And the "single text
has an entropy" question gets a further answer in the negative from the modern measurement: the per-character
figure is an average over positions of very different predictability (F2252-71).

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

**What the third session added.** Five bodies, of which three change how the table below should be read rather than
adding a new claim. First, the textbook tradition contains the refutation and the reassurance in the same
section: Denning derives F ≈ 2^{H(K)−DN} and then says plainly that "log₂F = 0 is taken as the point where the
number of false solutions is sufficiently small" (F2252-55) — a convention, not a crossover — and immediately
tests the formula on a Caesar shift, gets **1.5 characters**, writes "this estimate does not seem plausible,
however, because no substitution cipher can be solved with just one or two characters", and names the two causes:
"D = 3.2 applies only to reasonably long messages" and "the cipher is a poor approximation to the random cipher
model" (F2252-56); one page later the same section concludes that "in practice, H(K)/D is a good approximation
even for simple ciphers". Both statements are in print, a page apart, and the data that decides between them is
the solver curve, not the algebra. Second, the uniform-key and uniform-message assumptions turn out to be
removable for the *bound*: Beauchemin and Brassard's extended abstract states that Hellman's result "holds with
no restrictions on the distribution of keys and messages", with upper and lower bounds on the key equivocation
and stated conditions for tightness (F2252-58). So A4 and A7 below are needed for the *equality* and the
crossover, not for the inequality — which is a correction to this note's own first-session table, and the reason
the table now marks them "tightness only". Third, the "effective key" refinement is older textbook practice than
the modern solver papers suggest: Zabrocki's 2005 notes derive N ≈ 34 letters from the classical identities, then
observe that "we do not need to find out what the actual key was since not all 26 letters of the alphabet will
necessarily occur", restrict the key space to the distinct letters a message actually uses (26×25×…×13,
H(K) ≈ 59.54 by the source's own arithmetic) and get N ≈ 22.05 (F2252-65) — the same ν(x) decomposition as
F2252-23 and F2252-45, reached from a table of average distinct-letter counts. The same page also carries a
reminder of how hand-carried these inputs are: it prints H(K) = log₂26! ≈ **91.69**, where the value is 88.38
(**arithmetic**: my recheck of the printed constant), and picks H(M) ≈ 4.16N, 3.2N or 2N depending on N, saying
outright that which one to use "depends essentially on the length of the message" (F2252-63, F2252-64).

**What the scaling measurements add.** The second-session worry that the short-length power law, extrapolated,
predicts a zero entropy rate (F2252-52) is a worry about one *formulation*, and the modern literature has
reformulated it away: in the mutual-information form the entropy rate "need not tend to 0", and the review notes
that Hilberg "did not pay attention to this problem" (F2252-60). What survives is a measurement. The exponent is
not Hilberg's ½ but about **0.8** for the mutual information between adjacent blocks, and it is reported as
"language-independent" across English, French, Russian, Chinese, Korean and Japanese (F2252-59); on ten Gutenberg
books with Lempel–Ziv, the compression rate follows 6.22·n^{−0.051} bits per character from 10³ to 10⁷ characters
(F2252-61). The same slides then state the limit that matters here: the LZ rate is "much higher than the estimates
of the entropy rate obtained by gambling (3 bpc vs. 1.3 bpc)", so "it is too risky to infer" the law
(F2252-62). Two estimator families disagree by more than a factor of two at every length measured, including
lengths four orders of magnitude above a thousand characters: the redundancy available to any unicity arithmetic
is therefore not merely uncertain at short lengths, it is *not a single quantity* on the routes read.

**The derivation that contains its own refutation.** Massey's ETH script gives the cleanest statement of what the
formula assumes and why it nevertheless gets used: two approximations — the ciphertext looks totally random up to
the crossover, and the uncertainty of the ciphertext given the key is the plaintext uncertainty scaled by length —
yield the straight line and ν_u ≈ H(Z)/(ρ log L_y) (F2252-67). He then observes, in a bracketed aside, that the
first assumption "is valid just up to the point where we require its validity to derive (9.14), but not for larger
n", because the ciphertext cannot be totally random and still be decryptable beyond the crossover (F2252-68). Two
sentences later: "cryptographers today routinely use Shannon's formulas to estimate the unicity distance of
virtually all ciphers." So the field's standard exposition proves the curve is a secant that cannot be
extrapolated and then recommends its endpoint as a universal estimate; and the assumption it rests on is a claim
about *design intent* ("that the ciphertext appear to be totally random"), which a family that preserves repeats
or a flat histogram cannot satisfy — the same point Hellman priced as a reduced effective redundancy (F2252-19).

**What the newest measurement says at exactly this length.** The 2026 model-based replay of the guessing game puts
code lengths inside Shannon's bounds at 100 characters, then follows them down to 10⁴ with no plateau; the four
models agree closely only beyond 10³ and disagree badly below 100 (F2252-70). Two further findings bear directly on
what a thousand-character verdict can mean: the decline is a *mixture* effect, with a growing peak of near-zero
entropy characters alongside a slowly shifting bulk (F2252-71), and poems plateau at lengths where prose still
falls (F2252-72). A verdict built on an average per-character redundancy therefore describes an average over a
population of positions whose determination varies by orders of magnitude — and the average is still moving at the
length in question.

**One structural bound worth keeping.** Lin's paper also shows that the classical formula cannot be repaired by
choosing a different redundancy: for that cipher H(K)/D ≥ 88.38/log₂26 ≈ 18.8 for every legal entropy rate
0 < D ≤ log₂26, so an empirical 18 letters "would require a negative entropy rate R ≈ −0.21" (F2252-66; the
18.8 is the source's printed figure). The gap between formula and measurement is therefore structural, not a
matter of a better estimate of English — which is the sharpest published statement of the point this whole step
was asked to establish, and it appears in the one paper read here that both derives the formula and tests it.

**The modern textbook replaced the question rather than answering it.** The fourth session read the standard
currently-taught applied-cryptography text (S2252-43) and searched all 900 pages: "equivocation" does not occur,
and "unicity" occurs once, in a passage about IPsec packet sequence numbers. What that text proves instead is the
converse direction of the key-size term — Theorem 2.5, that perfect security forces |K| ≥ |M|, generalised in its
exercise 2.5 to |K| ≥ (1−ε)|M| when no adversary (even unbounded) has advantage above ε — and it then moves to
indistinguishability games. So the modern field kept the inequality and dropped the length question: a security
claim today is an *advantage against a named game*, per adversary, not a *length at which the key becomes unique*.
That is a third separation the note has to carry — not key versus plaintext, but length-identifiability versus
adversary-advantage — and it explains why a 2026 reader finds the classical quantity only in classical-cipher
literature (Denning, Massey, Stinson, Lasry) and in the papers that criticise it.

**The record's own Finnish figures, and a correction to this note.** Negative finding 1 below said no published
Finnish character-entropy figure had been located. Checking the record rather than the web shows that step 2250
already credited two: a conditional character entropy h2 of 3.475 bits for Finnish against 3.403 for English,
measured by one method on Wikipedia samples (S2250-40, its F2250-29), and an unrefereed project's internally
inconsistent 75.09% redundancy (S2250-23, F2250-26), plus a published unicity-distance table over ten historical
European languages with **no Finnish row** (S2250-9, F2250-12). Two things follow for this step and neither is new
arithmetic at a cipher parameter. First, the honest negative is narrower than the first draft: there is no
peer-reviewed Finnish entropy-*rate* or redundancy figure at Shannon-game depth, and no Finnish unicity distance,
but there is a measured Finnish-English bigram pair, and it is 0.072 bits apart — so "Finnish is the more redundant
language" is not supported by the record's own sources. Second, the closest published analogue to the question this
step asks was already in the record: F2250-12 prints unicity distances for ten languages at *1,000-character texts*,
14.58–119.36 characters, on spaceless letter streams of 37–138 symbols, with key entropy set by a homophone
allocation and key reuse explicitly not modelled — i.e. a published table of exactly the form "what a verdict at a
thousand characters would need", and one whose numbers are cipher-model-specific rather than language-specific.

**What this licenses about 1,027 characters.** It licenses exactly one kind of statement: *conditional*. A verdict
from a text of that order can be a statement about a plaintext class under a stated model, alphabet, redundancy
estimate (with its source text and estimator), key-equivalence rule and confidence interval — never a statement
that "1,027 characters is more/less than the unicity distance" as if that quantity were a property of the text.
Four published facts say why. First, the unicity point in the strict sense generally does not exist: N̄_k "never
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
| A3 | R_L is a known constant of that source | Stinson Def 3.7 | the estimate is model-, text- and estimator-dependent: 1.06–1.75 bpc spread (F2252-12, -30, -31, -28, -8). Published derivations also *choose* R per length — 4.16, 3.2 or 2 bits per character at three length ranges — "depending essentially on the length of the message" (F2252-64), and the short-length curve itself is a measured power law with exponent ≈0.8 in the mutual-information form (F2252-59) |
| A4 | keys uniform on a finite K, independent of the plaintext | Stinson Thm 3.11 hypothesis ("keys are chosen equiprobably") | non-uniform keys lower H(K); dependent keys make the counting argument invalid (van Tilburg's general case, F2252-21). **Tightness only:** the general lower bound holds "with no restrictions on the distribution of keys and messages" (F2252-58), so this assumption is needed for the equality and the crossover, not for the inequality |
| A5 | "random cipher": each key a uniform random bijection of the whole length-n string space | Lin assumptions 1–3; Hellman's ensemble | fails for every concrete cipher; Nair–Yuen: claims resting on the analogy are "not… reliable" (F2252-32). Denning's Caesar example is the in-textbook demonstration: 1.5 characters predicted, and he says himself that the cipher is "a poor approximation to the random cipher model" (F2252-56) |
| A6 | |C| = |P|, cipher non-compressive and non-expansive | Stinson Thm 3.11; Hellman §I | a cipher that changes alphabet size or length breaks the |P|^{nR_L} count |
| A7 | "meaningful" = the uniform 2^{Rn} set of messages, with a size M that is known | Hellman §I–II; Lin §3.1 typical set; Burda §4 (M is an input to W) | the set is a model, not an enumeration: prose is not uniform over its typical set (F2252-31), many grammatical strings are never uttered and cannot be counted from a corpus (F2252-53), and a model deep enough to fit ordinary usage has ~10⁴⁵ parameters (F2252-54). **Tightness only:** the general lower bound needs no distributional restriction (F2252-58), but then it bounds ambiguity, not a crossover. What *can* be estimated is the effective key space: textbooks already shrink K to the distinct letters a message uses (F2252-65), the same decomposition as F2252-23 |
| A8 | n large enough that H(P_n)/n ≈ H_L, and the binomial/ensemble approximations hold | Stinson's own caveat after Thm 3.11 | "may not be accurate for small values of n" (F2252-16) — the regime the record's decode lives in |
| A9 | "unicity" means the *key* becomes determined | Shannon/Hellman key-uniqueness; Stinson Def 3.8 | a solution may be unique in plaintext and nowhere near unique in key (F2252-20, F2252-22, F2252-45) |
| A10 | every key is a bijection on the same length-n string space, so a decryption row contains K distinct inputs | Burda's "Latin cipher" definition (§4) | automatic for any label-permutation family, which is why his *worst-case* bound W = max(1, M+K−N) survives without a random-cipher assumption (F2252-40) — but it is a bound on ambiguity, not on solvability |
| A11 | "M meaningful messages" is a number that can be estimated | Burda §4–5 (M is the message-set size; W depends on M); Shapiro §4 (count "all valid plaintext messages", not only the proposed one) | no source read here estimates M for a natural language at a given length; the authentication recipe instead posits M or counts candidates (F2252-49), so the formula's M and the solver's candidate count are the same unknown |
| A12 | the ciphertext is indistinguishable from random *up to* the crossover, H(Y^n) ≈ n log L_y, and the given-key ciphertext uncertainty scales like plaintext uncertainty | Massey §9.4 eqs. (9.13)–(9.14) | Massey shows the first holds only for n ≤ ν_u — "valid just up to the point where we require its validity" (F2252-68) — and for a cipher that preserves repeats or frequencies it fails for *every* n, so the family inherits Hellman's reduced D rather than the textbook number (F2252-19, -67) |

The formula's operational content is a crossover, not a threshold, and the two published crossovers that can be
tested differ from each other by design: 25 letters for message-unicity and 1,500 for key-unicity on the same
substitution cipher (F2252-20), 28 letters by the formula and 18 by census for the same language and cipher in
Lin's experiment (F2252-22), and 26 by the average against 19 by the worst case within Burda's own model
(F2252-41). None of these pairs is a contradiction; they are answers to different questions, and a claim that
does not say which question it answers is not a claim about the cipher. The third session revised A3, A4, A5 and
A7 in place (length-dependent redundancy, tightness-only uniformity, an in-textbook random-cipher failure, the
estimable effective key space, and Massey's random-looking-ciphertext premise as A12); no row was deleted, and
the correction is visible rather than silently applied.
Lin's inequality (F2252-66) also closes one escape route: for that cipher no legal redundancy value can move the
formula's output below about 18.8, so the 18-versus-28 gap cannot be explained away as a poor entropy estimate.
One further provable bound belongs beside the table rather than inside it: the key-size term has a hard floor in
the modern framing — |K| ≥ |M| for perfect security, and |K| ≥ (1−ε)|M| if no adversary, even unbounded, has
advantage above ε (F2252-83) — so the numerator is not something a cleverer cipher can shrink; and the same
standard text does not use the length question at all (F2252-84), so the formula's vanishing from modern teaching
is a change of question, not a refutation.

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
| S2252-29 | D. E. R. Denning, *Cryptography and Data Security*, Addison-Wesley 1982 — [NPS mirror PDF](https://faculty.nps.edu/dedennin/publications/Denning-CryptographyDataSecurity.pdf) | §1.4.3 "Unicity Distance", book pp. 25–29 in full: the key-equivocation definition, the meaningful/meaningless partition, the random-cipher model, eqs. (1.3)–(1.4), the DES figure, the Caesar example and its two named defects, and the closing "good approximation" claim |
| S2252-30 | P. Beauchemin, G. Brassard, "A Generalization of Hellman's Extension of Shannon's Approach to Cryptography" (extended abstract), CRYPTO '87, LNCS 293, p. 461 — [Springer PDF](https://link.springer.com/content/pdf/10.1007/3-540-48184-2_42.pdf) | the whole one-page abstract (the full paper, *J. Cryptology* 1(2):129–131, 1988, is paywalled and is **not** read) |
| S2252-31 | Ł. Dębowski, "There are fewer facts than words: Power laws for stationary processes", 2-page position paper — [IPIPAN PDF](https://home.ipipan.waw.pl/l.debowski/docs/artykuly/Lukasz_Debowski_FMP9_en.pdf) | whole paper: the redundancy-exponent definition, Hilberg's law, the "facts and words" theorem, the Santa Fe process, the PML/universal-code bound |
| S2252-32 | Ł. Dębowski, "Empirical Evidence for Hilberg's Conjecture in Single-Author Texts", QUALICO 2012 slides, 24 pp — [Semantic Scholar PDF](https://pdfs.semanticscholar.org/0a98/6e1b801f164b3c7c3523a67ee3e59be6cf06.pdf) | slides 1–21: Shannon's data replotted, the two formulations, the LZ estimators, the ten-book corpus, the fitted exponents and the conclusion |
| S2252-33 | R. Zabrocki, *Information Theory* course notes (ma187s: Cryptography), York University, dated 26 Oct 2005, 4 pp — [course PDF](https://garsia.math.yorku.ca/~zabrocki/math4161w13/protect/texts/unicity.pdf) | whole document: the random-system model, Theorems 1–3, the length-piecewise H(M), the 34-letter derivation, the distinct-letter refinement to 22 letters, exercises |
| S2252-34 | J. L. Massey, *Applied Digital Information Theory II*, ETH Zürich lecture script (1981–1997), 89 pp — [ETH archive PDF](https://www.isiweb.ee.ethz.ch/archive/massey_scr/adit2.pdf) | §9.4 "Imperfect Secrecy and Unicity Distance", pp. 65–67 in full: the key-equivocation function, the two approximation assumptions, the alternative derivation of (9.11)–(9.12), the self-limiting remark, and the ciphertext-only/randomizer discussion |
| S2252-35 | C. Scheibner, L. M. Smith, W. Bialek, "Large language models and the entropy of English", arXiv:2512.24969v1, 1 Jan 2026, 8 pp — [PDF](https://arxiv.org/pdf/2512.24969v1) | whole paper: the code-length definition, the four models, Fig. 1 cross-model agreement, Fig. 2 across genres, Fig. 3 the emergent-certainty distribution, the discussion |
| S2252-36 | G. Lasry, *A Methodology for the Cryptanalysis of Classical Ciphers with Search Metaheuristics*, Kassel University Press (open access), 249 pp — [PDF](https://www.uni-kassel.de/upress/online/OpenAccess/978-3-7376-0458-1.OpenAccess.pdf) | §1.4 "Challenges" (the short-message passage), §3.2.3–3.2.4, §3.2.5 "The Unicity Distance and Scoring Functions", §3.2.6 "Extended Definitions of the Unicity Distance" in full |
| S2252-37 | A. Lavreniuk, M. Mudryi, M. Chaklosh, "Entropy of Ukrainian", *Proceedings of UNLP 2026*, pp. 33–40 — [ACL PDF](https://aclanthology.org/2026.unlp-1.4.pdf) | whole paper: the protocol, 184 volunteers, the bounds computation, the bootstrap, Table 1 and the limitations |
| S2252-38 | R. Takahira, K. Tanaka-Ishii, Ł. Dębowski, "Entropy Rate Estimates for Natural Language — A New Extrapolation of Compressed Large-Scale Corpora", *Entropy* 18(10):364, 2016 — [MDPI PDF](https://mdpi-res.com/d_attachment/entropy/entropy-18-00364/article_deploy/entropy-18-00364.pdf) | whole paper: the 20 corpora and six languages, the stretched-exponential ansatz, Table 2, the β universality section and the conclusion. **Note: this is the journal version of S2252-14** (the ACL workshop paper already credited); only its cross-language results, its 20% extrapolation effect and its β values are new here |
| S2252-39 | G. Lasry, "Modern Cryptanalysis of Historical Ciphers", CrypTool 20-years colloquium slides, 1 Nov 2019, 58 pp — [CrypTool PDF](https://www.cryptool.org/media/post-contents/20-years-cryptool/CT20years_Modern_Cryptanalysis_of_Historical_Ciphers.pdf) | slides 14–18 (the M-209 key space, the ADE scoring function, the known-plaintext and ciphertext-only attacks) and the surrounding attack-summary slides |
| S2252-40 | Ł. Dębowski, "The Relaxed Hilberg Conjecture: A Review and New Experimental Support", *Journal of Quantitative Linguistics* 22(4), 2015 (author PDF) — [PDF](https://user.phil.hhu.de/~cwurm/wp-content/uploads/2023/06/jql_ii_paper_doc.pdf) | whole paper: the conjecture and its reformulations, Herdan/Heaps derivations, §5 the empirical fits on 31 Gutenberg texts, Tables 1–2 and the discussion |
| S2252-41 | Ł. Dębowski, "From Zipf's Law to Neural Scaling through Heaps' Law and Hilberg's Hypothesis", *JMLR* 27 (2026) 1–35 — [JMLR PDF](https://jmlr.org/papers/volume27/25-3192/25-3192.pdf) | whole paper: the derivation chain, eqs. (5)–(9), the comparison with Kaplan et al., the discussion of exponent variation and the limitations section |
| S2252-42 | Ł. Dębowski, "A Refutation of Finite-State Language Models through Zipf's Law for Factual Knowledge", *Entropy* 23(9):1148, 2021 — [HTML](https://www.mdpi.com/1099-4300/23/9/1148/htm) | abstract, §1–§4 (Hilberg's hypothesis and the two exponent families, finite-state processes, perigraphic and oracle processes), §9 discussion |
| S2252-43 | D. Boneh, V. Shoup, *A Graduate Course in Applied Cryptography*, draft 0.5 — [book PDF](https://crypto.stanford.edu/~dabo/cryptobook/BonehShoup_0_5.pdf) | ch. 2 §§2.1–2.2 (pp. 7–12, 21–22: Shannon ciphers, perfect security, Theorem 2.5 and exercise 2.5), plus a whole-document search of all 900 pages for "unicity" and "equivocation". The 900-page remainder is **not** read; nothing is claimed from it |
| S2252-44 | B. Naskręcki, *Elements of Cryptanalysis*, ch. 13 "Shannon's Theory of Secrecy Systems", open Jupyter-Book course text (Adam Mickiewicz University) — [chapter HTML](https://bnaskrecki.faculty.wmi.amu.edu.pl/crypto/book/part5_information_theory/ch13_shannon_secrecy.html) | whole chapter as served (4,507 text lines): §13.2 definitions, §13.3 Theorems 13.1–13.2, §13.4 the `ShannonAnalyzer` code and its entropy-constant table, §13.5 the four experiments, §13.6 exercises; searched whole for "equivocation" (0 hits) and "limitation/caveat" (0 hits in substance) |

| S2252-45 | W. F. Friedman, *The Index of Coincidence and its Applications in Cryptanalysis*, War Department Technical Paper, 1922 (Internet Archive scan `41761039080018`, OCR text 189,846 bytes) — [item](https://archive.org/details/41761039080018) | the coincidence-test section (pp. 12–13 of the scan) in full: the tabulation of coincidences, the predicted .038/.066 ratios with its two cited technical publications, the "as soon as it is made" claim, and the correction-factor discussion for unequal column lengths. The 14,486-line OCR is rough and the remainder of the paper (revolving-disk and superposition technique) is **not** read; nothing is claimed from it |

## Information items (F2252-n)

Numbering skips 44 and 47: those rows were removed when their bodies turned out to be already credited
(S2151-6, S2151-8), and the remaining IDs were deliberately left unnumbered so that every cross-reference
already written in the answer, assumption and idea tables stays valid. The row count is the table's, not the
highest ID's.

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
| F2252-55 | S2252-29 §1.4.3, p. 27 | After deriving F ≈ 2^{H(K)−DN}, Denning writes that "because of the rapid decrease in the exponential… log₂F = H(K) − DN = 0 is taken as the point where the number of false solutions is sufficiently small the cipher can be broken", and then N ≈ H(K)/D. The point: even the most compact textbook derivation states the crossover as a *chosen* point on a smooth exponential, not as a transition — the same convention van Tilburg formalises 45 years later. |
| F2252-56 | S2252-29 pp. 28–29 | The worked Caesar example gives H(K) = 4.7, D = 3.2, N ≈ "1.5 characters", followed by "This estimate does not seem plausible, however, because no substitution cipher can be solved with just one or two characters"; the two named causes are that "the estimate D = 3.2 applies only to reasonable long messages" and that "the cipher is a poor approximation to the random cipher model" (QQQQ is produced only by meaningless messages). One page later: "The random cipher model gives a conservative estimate… In practice, H(K)/D is a good approximation even for simple ciphers." The point: a standard textbook contains the formula's failure on a toy cipher, its own diagnosis, and the reassurance, without any data that would decide between them. |
| F2252-57 | S2252-29 p. 29 | "The unicity distance gives the number of characters required to uniquely determine the key; it does not indicate the computational difficulty of finding it. A cipher may be computationally infeasible to break even if it is theoretically possible with a relatively small amount of ciphertext." The point: the classic text separates *identifiability from length* from *work*, which is a third quantity the record's verdicts must also keep apart. |
| F2252-58 | S2252-30, whole abstract | Hellman's result — expected spurious key decipherments at least 2^{H(K)−nD} − 1 "for any uniquely encipherable, uniquely decipherable cipher" — "holds with no restrictions on the distribution of keys and messages"; the paper also bounds "from above and below the key equivocation upon seeing the ciphertext", gives "sufficient conditions for these bounds to be tight", and needs "no (explicit) counting arguments". The point: the uniform-key and uniform-message premises are removable for the inequality and matter only for tightness — a correction to A4 and A7 in this note's table, from the paper Stinson cites for exactly this theorem. |
| F2252-59 | S2252-31 §"Preliminaries" and opening | The redundancy exponent is defined as β := hilb[H(X₁ⁿ) − hn], and "condition β > 0 is called Hilberg's law"; the measured value is reported as universal: "the mutual information between two blocks of length n is proportional to n^{0.8}", for languages "as diverse as English, French, Russian, Chinese, Korean, and Japanese". The point: the sublinear part of text information is a measured power law with an exponent near 0.8, not Hilberg's conjectured ½, so at any finite length a substantial share of the information sits in the term the asymptotic redundancy ignores. |
| F2252-60 | S2252-32 slides 5–6 | The mutual-information formulation is offered as "a more plausible formulation": E(n) = I(X₁ⁿ; X_{n+1}^{2n}) ∝ n^β, and "in this formulation the entropy rate need not tend to 0. (The latter implies asymptotic determinism of utterances.) (Hilberg did not pay attention to this problem.)" The point: the earlier note's objection that the short-length curve extrapolates to a zero entropy rate is a defect of one formulation and is repaired by another, so the curve can be an estimate and a description at once. |
| F2252-61 | S2252-32 slides 13–18 | Ten Gutenberg books (Shakespeare, Macaulay, Casanova, Darwin, Swift, Verne and others) give H_LZ(n)/n ≈ 6.22·n^{−1+0.949} bits per character over block lengths 1 to 10⁷, and E_LZ(n) ∝ n^{0.949} "for n ∈ (1000, 10⁷)"; conditioning on *Gulliver's Travels* as priming gives 3.99·n^{−1+0.979}. The point: the power law is confirmed on a specific corpus over four orders of magnitude, and its exponent is measured, not assumed. |
| F2252-62 | S2252-32 slide 20 | The conclusion states that "the observed compression rate for the LZ code is much higher than the estimates of the entropy rate obtained by gambling (3 bpc vs. 1.3 bpc)", so although the fitted law would give E(n) ≤ Cn^{0.949}, "it is too risky to infer" it. The point: the two estimator families disagree by more than a factor of two at every length measured, including 10⁷ characters — so the redundancy is not merely uncertain at a thousand characters, it is not one number at any length on these routes. |
| F2252-63 | S2252-33 Thms 1–3, p. 1 | For a random system with K independent of M and |M| = |C|: H(K|C) = H(K) − H(C) + H(M); H(K|M,C) = H(K) − H(C|M); and H(M|C) = H(K|C) − H(K|M,C). The point: the key/plaintext equivocation identity is standard textbook material (third independent statement of it after van Tilburg and Ravi–Knight), so the two quantities are formally distinct wherever the key is not determined by the plaintext and ciphertext. |
| F2252-64 | S2252-33 p. 3 | The notes give H(M) ≈ 4.16N, ≈ 3.2N and ≈ 2N for N ≤ 8, 9 ≤ N ≤ 15 and N ≥ 16 respectively, with the instruction that "which of (4), (5) or (6) we should use depends essentially on the length of the message and on the specific cryptographic system we are to study". The point: a published derivation treats redundancy as a *length-indexed* input chosen by the analyst, which is exactly the freedom a short-text verdict must declare. |
| F2252-65 | S2252-33 p. 3 and footnote 1 | Using H(K) ≈ 91.69 (**arithmetic**: log₂26! is 88.38; the printed constant is not that value) and H(M) ≈ 2N, the notes get H(K|C) ≈ 91.69 − 2.7N and N ≈ 34; footnote 1, attached to the equal-key assumption, reads "An assumption that is valid just before it becomes impossible to derive the key from the ciphertext". They then refine: "we do not need to find out what the actual key was since not all 26 letters of the alphabet will necessarily occur", so with the average distinct-letter table (5→4, 30→14, 50→18) the key space becomes 26×25×…×13, H(K) ≈ 59.54, and N ≈ 22.05. The point: the effective key space is reduced to the symbols a message actually uses — the same decomposition as Lin's ν(x) — and the only empirical input in the whole derivation is a corpus count of distinct letters. |
| F2252-66 | S2252-10 §4.3 (re-checked in the arXiv HTML rendering; same body as S2252-10) | "Changing the numerical entropy rate alone cannot make the classical expression equal this empirical length. For 0 < D ≤ log₂26 ≈ 4.70, H(K)/D ≥ 88.38/log₂26 ≈ 18.8; setting H(K)/D = 18 would require a negative entropy rate R ≈ −0.21." The point: for that cipher the formula has a floor set by the cipher and not by the redundancy estimate, so the formula-versus-census gap is structural — no better estimate of English can close it. (No eye parameter appears in this inequality; the 18.8 is the source's printed value.) |
| F2252-67 | S2252-34 §9.4, eqs. (9.11)–(9.14) | Massey replaces the random-cipher ensemble with two approximation assumptions that "perhaps better explain why [the formulas] hold for virtually all practical non-randomized ciphers": that H(Y₁⋯Y_n) ≈ n log L_y over as large a range of n as possible (the ciphertext looks totally random), and that H(Y₁⋯Y_n|Z) ≈ (n/N)H(X); with ρ = 1 − H(X)/(N log L_y) these give f(n) ≈ H(Z) − nρ log L_y and ν_u ≈ H(Z)/(ρ log L_y). The point: the textbook's alternative derivation rests on a *design goal* — that ciphertext be indistinguishable from random — rather than on an averaging argument, so the formula applies exactly to the ciphers that hide redundancy and not to those that preserve it. |
| F2252-68 | S2252-34 p. 66, bracketed remark | The derivation contains its own limit: "our assumption (9.13) is valid just up to the point where we require its validity to derive (9.14), but not for larger n", since total randomness of Y₁⋯Y_n is possible only if n ≤ ν_u; and immediately afterwards "cryptographers today routinely use Shannon's formulas to estimate the unicity distance of virtually all ciphers". The point: a leading exposition proves that the straight-line equivocation curve cannot be extrapolated past its own crossover, and in the next sentence endorses universal use of its endpoint — the exact tension a short-text verdict inherits. |
| F2252-69 | S2252-34 §9.4, p. 66 | "It is important to note that Shannon's determination of the unicity distance assumes a ciphertext-only attack by the enemy cryptanalyst, i.e., ν_u is the amount of ciphertext required by the cryptanalyst to determine the key essentially uniquely in a ciphertext-only attack", and a private randomizer "must be altered slightly" because it removes redundancy before encryption. The point: the object of the classical quantity is the key under a ciphertext-only attack, and any pre-encryption redundancy removal moves it — two conditions a verdict must state. |
| F2252-70 | S2252-35 abstract and Fig. 1 | With four language models as guessers, the code length L(N) is "within Shannon's bounds at N = 100" but "continues to fall slowly out to the largest N ∼ 10⁴"; "three of the four models agree almost perfectly for L(N > 10³), and none show signs of a plateau", which is "consistent with the conjecture that L(N → ∞) might actually vanish". The point: at exactly the length this step cares about, the measured per-character information is still falling and the estimators have only just begun to agree, so a redundancy quoted at a thousand characters is a point on a slope. |
| F2252-71 | S2252-35 §"emergent certainty", Fig. 3 | As the context grows, "a peak near zero entropy emerges from the bulk, indicating a kind of 'emergent certainty' where the next token becomes—in some fraction of cases—almost perfectly predictable", and this peak plus a slow shift of the bulk "make roughly equal contributions to the decline in average entropy". The point: the per-character redundancy of a long text is a *mixture* — a growing subset of characters is essentially determined by distant context and the rest is not — so a single average misdescribes even a text whose average is well estimated. |
| F2252-72 | S2252-35 Fig. 2 | At the same model and the same N, "code lengths are significantly longer in poems than in either the C4 corpus or the English Wikipedia pages", and "the poems also seem to approach a genuine plateau, while the other texts clearly have the code length decreasing slowly but significantly at N ≫ 10³". The point: whether a plateau exists at a given length is a property of the genre, so "the redundancy of English at N characters" is not a function of N alone even for one language and one estimator. |
| F2252-73 | S2252-36 §1.4, p. 7 | "For any scoring method, there is a minimal length of the message under which the score is noisy and insignificant. This minimal length for statistical significance is usually greater than the Unicity Distance"; below it "spurious high scores, i.e. bad keys with a high score, may be generated by the search algorithm", and "paradoxically, the more powerful the search method, the more likely it is to produce spurious scores, sometimes higher than the score for the correct key". The point: the length at which a search *works* is longer than the unicity length, and a better search can make the short-text situation worse rather than better. |
| F2252-74 | S2252-36 §3.2.5 | U = H(K)/D with D = log L − H(L); for the monoalphabetic substitution U = 88.4/3.2 = 28; and "the fact that a ciphertext is longer than U does not mean that there exists a cryptanalytic attack capable of recovering the key for ciphertexts of that length" — for the M-209, U ≈ 47 while "our new known-plaintext algorithm… requires at least 50 characters", and the ciphertext-only algorithm 500. The point: a monograph that uses the formula throughout states plainly that it predicts identifiability, not recoverability, and quotes the gap in characters for its own algorithms. |
| F2252-75 | S2252-36 §3.2.6, after Reeds 1977 and Deavours 1977 | The "effective unicity distance" replaces the language's redundancy with the redundancy of *the statistical measure the attack uses*: for a bigram-based attack on the substitution cipher, the "theoretical language" has per-letter entropy 3.57, so D = 4.7 − 3.57 = 1.13 and U_eff = 88.4/1.13 = 78, against Deavours' 65 for bigrams, 55 for trigrams and 38 for octagrams, and Shannon's 28; for the M-209 with monograms, Reeds' U_eff is 491 against 47. The point: the operative length depends on which part of the redundancy the judge can actually use, and published values for one cipher span 28 to 78, or 47 to 491, by that choice alone. |
| F2252-76 | S2252-37 §§3.3–3.5, Table 1 | A 2026 Shannon-game replication in Ukrainian (184 volunteers, 1,000 sessions, 33-letter alphabet) reports H_upper = 1.201 bpc, H_lower = 0.5987, "a redundancy of 76.4%" and a 95% CI of [1.10, 1.19] over 233 post-trim sessions; the pre-processing choice dominates that interval — moving the bottom-trim level from 0% to 30% moves the pooled point estimate from 1.830 to 1.581 bpc (Table 1). The point: the guessing method reproduces a redundancy near three quarters in a second language, and a *cleaning choice* shifts the answer by about 0.25 bpc, more than twice the interval it reports. |
| F2252-77 | S2252-38 abstract, §6.3 and conclusion | Twenty corpora of up to 7.8 GB across English, French, Russian, Korean, Chinese and Japanese give entropy rates that are "positive but approximately 20% smaller than without extrapolation"; the exponent β of the fitted ansatz is "approximately constant across different languages" (means 0.771, 0.613 and 0.876 for the three ansätze, SD 0.0340–0.0587), and the paper states that it "disproves Hilberg's hypothesis by providing stronger empirical evidence that the entropy rate is positive" while keeping his exponent as a language universal. The point: extrapolating the compression curve moves the answer by a fifth, and the surviving "universal" is the *speed of learning*, not the entropy rate itself. |
| F2252-78 | S2252-39 slides 16–17 | For the same M-209 and the same known-plaintext attack, the required material is 50 known-plaintext symbols with the aggregate-displacement-error score and 300 with a "simple score"; the ciphertext-only nested attack "requires only 500 letters — versus 1500 with previous attacks". The point: a measured length requirement moves by a factor of six when only the score changes and by a factor of three when only the search changes, which is the effective-unicity idea (F2252-75) observed rather than derived. |
| F2252-79 | S2252-40 §5, Table 1 | The Lempel–Ziv fits on 31 Gutenberg texts in English, German and French set the asymptotic rate to zero — "letting h'' vary resulted in nonconverging computation, for an undiscerned reason" — and return A'' = 6.22/6.73/6.19 with β'' = 0.949/0.942/0.950 (SE 0.001–0.002); the paper then notes that the lowest observed compression rate is about 3.0 bpc and that "we cannot exclude the possibility that the compression rate is asymptotically bounded below by the value of 1.25 bpc". The point: the widely quoted exponent comes from a fit in which the quantity it is supposed to characterise (the asymptotic rate) was pinned to zero because the fit would not estimate both — so exponent and rate are not separately identified. |
| F2252-80 | S2252-41 §1, eq. (9), discussion | Identifying the Heaps exponent with the Hilberg exponent, the paper derives γ_T = 1 − β_V and γ_N = (1 − β_V)/β_V, so β_H ≈ 0.8 gives γ_T = 0.2 and γ_N = 0.25 against Kaplan et al.'s 0.095 and 0.076, and it observes "a huge variation in the empirical estimates of parameters γ_T and γ_N across different studies, depending on the cited experiment or even within the particular experimental paper", concluding that such derivations "probably cannot fully explain the diversity of empirically obtained parameter values". The point: even the exponent that survives across languages does not pin down the derived quantities, whose published spread is larger than the effect being explained. |
| F2252-81 | S2252-42 §4 and §9 | "For natural language, the estimates of the Hilberg exponent vary depending on the estimation method. Universal coding estimates yield an upper bound of β_H ≤ 0.8, whereas methods based on guessing by human subjects seem to yield an upper bound of β_H ≤ 0.5"; so "imposing a condition on the subjective probability Hilberg exponent may differ greatly from imposing a similar condition" on the objective one, and for languages "as diverse as English, French, Russian, Chinese, Korean, and Japanese, the upper bounds for mutual information grow universally as roughly n^{0.8}". The point: the short-length growth law is itself estimator-dependent — the same language yields 0.5 or 0.8 depending on who measures — so the sublinear term in any redundancy-at-length statement inherits that ambiguity. |
| F2252-82 | S2252-42 abstract, §8 | The paper presents "a hypothetical argument against finite-state processes in statistical language modeling", showing that "finite-state processes do not satisfy the Hilberg condition whereas Oracle processes satisfy the Hilberg condition via the data-processing inequality". The point: a family-level statement *is* available at the level of model class — but only conditional on the perigraphic/semantic hypothesis, which the author labels hypothetical, so it cannot be used as a cipher-level conclusion. |
| F2252-83 | S2252-43 Theorem 2.5 and exercise 2.5 (pp. 11–12, 38) | "Let E = (E, D) be a Shannon cipher defined over (K, M, C). If E is perfectly secure, then \|K\| ≥ \|M\|", proved by counting the decryption set {D(k₁,c) : k₁ ∈ K} and choosing a message outside it; exercise 2.5 generalises to \|K\| ≥ (1−ε)\|M\| when every adversary, including unbounded ones, has advantage at most ε. The point: the key-size term has a provable floor that no choice of cipher removes, and it is a counting inequality, like Burda's worst case, not an ensemble average. |
| F2252-84 | S2252-43, whole-document search of 900 pages | "equivocation" occurs **0** times and "unicity" **1** time, in a passage about verifying IPsec sequence-number unicity at a receiver; the security definitions the book develops are indistinguishability games and an adversary's advantage. The point: the standard modern applied text does not use the length-based measure at all — it replaced "how much text" with "advantage against a named game", so a 2026 claim cannot appeal to modern practice either for or against a unicity number; it has to state which question it is answering. |
| F2252-85 | S2252-44 Def. 13.4, §13.4 `ENGLISH_ENTROPY_ESTIMATES` | A current course text defines "the unicity distance n₀ … as the minimum amount of ciphertext needed such that the expected number of spurious keys drops to zero", approximated by n₀ ≈ H(K)/D with D = R − r_L, and its code supplies a redundancy per model order — 4.19 (unigram), 3.56 (bigram), 3.0 (trigram), 1.3 ("Shannon's estimate, long-range correlations") — while the word "equivocation" does not occur in the chapter. The point: the zero-expectation definition that the published critiques show is unattainable, and the per-order entropy choice that published derivations flag as a choice, are both still presented as machinery rather than as assumptions — so the textbook form is not merely inherited, it is being re-implemented. |

| F2252-86 | S2252-45 pp. 12–13 | "The ratio of the number of actual coincidences to the total number of possible coincidences is .038 for an incorrect case and .066 for a correct one. This … gives a reliable means of determining the correct assumption as soon as it is made." The same pages then require that "all the totals of coincidences be corrected in order to make proper allowance for the difference in totals due solely to the variation in the number of letters in each column", since a 100-coincidence total spread over six-letter columns means more than the same total over seven-letter columns. The point: the earliest classical decision rule read here is a *ratio pair* — a null value and a signal value — with the decision stated as "as soon as", and length enters only through the counts that have to be normalised; there is no length threshold anywhere in the treatment. |

| F2252-87 | S2252-45, "Index of coincidence" definition pages | The index is defined as (coincidences − noncoincidences) ÷ total occurrences: "it is only reasonable to place more reliance upon a case in which out of 30 occurrences the difference … is +10, than upon a case in which out of 60 occurrences the difference … is also +10", giving +.33 against +.17. The point: the founding statement of the criterion already treats reliability as a property of the *number of occurrences normalised into the statistic* — more material, more reliance — while giving no number at which the reliance becomes a decision. |

That is **85 quotation rows from 45 sources**, more than three times the guide's "about 25 items", so the count is
split instead of padded. **Counted items: 25.** They are F2252-4, -5, -8, -9, -12, -14, -16, -17, -18, -19, -21,
-23, -24, -30, -31, -33, -34, -35, -37, -40, -41, -42, -43, -45, -51: the rows the argument actually uses, each
one passage making one point. The other **60 rows are supporting quotations** (F2252-1, -2, -3, -6, -7, -10,
-11, -13, -15, -20, -22, -25, -26, -27, -28, -29, -32, -36, -38, -39, -46, -48, -49, -50, -52, -53, -54, and the
third session's -55 to -84, plus the fifth session's -85 and the sixth's -86 and -87): they are
kept because each is a read passage that would otherwise be lost, and thirty-three of them (-55 to -87) carry new
bodies read in the third to sixth sessions, but they are **not claimed as items** and the argument does not depend
on any of them
alone. The item budget was already full at 25 after the second session, which is why the third session's rows are
supporting: four of them (-58, -65, -66, -75) *revise* the assumption table and the formula discussion rather than
adding a separate claim, and that revision is shown in place. A reviewer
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
| I2252-9 | A redundancy input must be declared as a *length-indexed* function, not a scalar. | Published derivations choose the redundancy per length range and say so; the measured short-length curve is a power law in the same variable, so a scalar is a length-blind stand-in. | Written comparison of F2252-64 (4.16/3.2/2 bits per character by range), F2252-59 (exponent ≈0.8), F2252-61 (LZ fit over 10³–10⁷) and F2252-62 (3 vs 1.3 bpc gap). | **Adopted as a writing rule**: any future claim must state H(n) or the length at which its redundancy is quoted. No computation. |
| I2252-10 | The one part of the key/plaintext gap a reader *can* measure without letter identities is the count of distinct symbols used. | The effective key space is restricted to the symbols a message actually uses — textbook practice (F2252-65) and an identity in a solver paper (F2252-45) — and the number of distinct ciphertext labels is observable from the ciphertext alone. | Written argument only: F2252-65's 26×25×…×13 refinement, F2252-45's (26−r(C))! and F2252-23's ν(x), compared for what each requires as input. | **Consistent with all three**; recorded as a modelling note for future work. No arithmetic and no evaluation at any cipher parameter. |
| I2252-11 | A formula-versus-measurement gap can be structural rather than parametric, and the way to tell is to check the formula's own floor. | If the formula's output cannot fall below some value for any legal redundancy, then a shorter measured length cannot be reconciled by a better entropy estimate. | Written argument from F2252-66, with F2252-22/-23 (same cipher, same measurement). | **Adopted**: check the floor before arguing about the estimate. No computation at any cipher parameter; the printed 18.8 is the source's. |
| I2252-12 | Redundancy is a distribution over positions, not an average. | In real text a growing subset of characters becomes near-determined by distant context while the rest stays uncertain, and the two effects contribute comparably; the same model at the same length gives different curves for poems and prose. | Written comparison of F2252-71, F2252-72 and F2252-59. | **Adopted as a modelling note**: any later use of a per-character figure must say it is an average over positions and that a verdict about a *particular* position or glyph is weaker or stronger than the average. No computation. |
| I2252-13 | Before applying the formula to a family, test the assumption that makes it applicable: does the cipher hide redundancy? | Massey's derivation needs the ciphertext to look random up to the crossover; structure-preserving ciphers fail this by construction, and Hellman already prices the failure as a reduced effective D. | Written argument from F2252-67, -68 and -19, checked against the record's own isomorph findings. | **Adopted as a precondition on any future unicity sentence**: state whether the family preserves repeats, frequencies or isomorphs, and if it does, do not quote a textbook redundancy. No computation at any cipher parameter. |
| I2252-14 | The length at which any verdict can be trusted is set by the judge's effective redundancy, which is measurable. | If the language redundancy is replaced by the redundancy of the statistic the judge actually uses, the same cipher yields published lengths from 28 to 78 (substitution, bigrams) and 47 to 491 (M-209, monograms); and a scorer's usable length is longer than U, not shorter. | Written argument from F2252-71 to -75, plus the record's 2249 judge-calibration findings as the empirical counterpart. | **Adopted as the governing rule** for any future claim about a fixed number of glyphs: quote U_eff for the named judge, not H(K)/D. No computation at any cipher parameter. |
| I2252-15 | Pre-processing choices must be reported as part of the interval, not before it. | A published replication's trim level moves the estimate by about 0.25 bits per character, more than twice the published 95% interval width. | Written comparison of F2252-76's Table 1 with its own bootstrap interval. | **Adopted as a reporting rule**: the cleaning/trimming pipeline is an input, and its sensitivity is quoted alongside the sampling interval. No computation. |
| I2252-16 | A "length needed" figure must name the score *and* the search, because both move it by large factors on the same cipher. | With one cipher and one attack type, the published requirement is 50 characters with one score and 300 with another, and 500 versus 1,500 when the search changes. | Written comparison of F2252-78 with F2252-75 (the derived effective unicity) and F2252-73 (the scorer-noise passage). | **Adopted**: any later statement of the form "N characters are enough" must name score and search and quote the measured figure for that pair. No computation. |
| I2252-18 | The exponent describing short-length redundancy is method-dependent (0.5 by guessing, 0.8 by universal coding), so it belongs in the interval, not in a constant. | Two estimator families give systematically different exponents for the same languages, and each is an *upper bound* of its own kind. | Written comparison of F2252-81 with F2252-59 and F2252-62 (published as 0.5, 0.8 and 0.949). | **Adopted**: where a length-dependent redundancy is used, the exponent is quoted with its estimator family and both bounds. No computation. |
| I2252-17 | A short-length scaling exponent is not identified separately from the asymptotic rate unless the fit estimates both. | Published power-law fits pin the asymptotic rate to zero because the two-parameter fit does not converge, and the same data cannot exclude a rate near the gambling estimates; derived quantities from the exponent then scatter more widely than the effect they explain. | Written comparison of F2252-79 and F2252-80 with F2252-62 (the 3-versus-1.3 bpc gap). | **Adopted as a caution**: an exponent quoted without its fit's fixed parameters is not a measurement of the short-length redundancy. No computation. |
| I2252-19 | A verdict about a number of glyphs must name which *kind* of security question it answers, because the modern literature answers a third kind. | If length-identifiability has been dropped from standard teaching in favour of adversary advantage against a game, then "what N glyphs can decide" is a classical question, and modern usage neither supports nor refutes an answer to it. | Written comparison of F2252-84 (zero occurrences of equivocation, one of unicity in 900 pages) and F2252-83 (\|K\| ≥ \|M\| retained as a theorem) with F2252-34/-35 (the critiques), extended in the fifth session by F2252-85 (a current course chapter that still teaches the classical definition). | **Adopted as a writing rule**: state object (key / plaintext class / adversary advantage) *and* tradition; no appeal to modern practice either way. The fifth session narrowed the claim: the *absence* is the standard text's, not modern teaching's. No computation. |
| I2252-20 | Any later language-redundancy sentence must be per-language and per-register, and the record's own Finnish pair shows why. | The two published Finnish-English bigram figures are 0.072 bits apart, and a word-length or register study moves a Finnish figure by a letter; so a language-level "more redundant" claim is not available from these numbers. | Written comparison of F2250-29 (h2 3.475 vs 3.403, one method) and F2250-26 (unrefereed, internally inconsistent) with S2252-31's sampling interval (1.124–1.467). | **Adopted**: quote the pair with its corpus and method, never as "Finnish is more redundant". Cross-reference to step 2250's credits, not a new source. No computation at any cipher parameter. |
| I2252-21 | A judge's usable length should be reported as a null/signal *ratio pair* plus the counts it needs, not as a length. | The classical criterion in the founding statistical paper states a null value (.038) and a signal value (.066) and calls the decision available "as soon as" the ratio is computed, with no length figure and a correction factor for unequal counts; modern effective-unicity work then supplies the length that the ratio needs to separate. | Written comparison of F2252-86 with F2252-73 (-75) and the record's own 2249 calibration results. | **Adopted as a reporting rule**: quote the judge's null and signal ratio (measurable without any puzzle input) alongside U_eff, because the ratio is testable on salads while the length is not. No computation at any cipher parameter. |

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

Third-session additions, each tried and refused 2026-12-02:

- **Deavours 1977**, "Unicity Points in Cryptanalysis", *Cryptologia* 1(1):46–68 — the practical treatment
  Denning cites for "the unicity distances of classical ciphers". The `tandfonline.com/doi/pdf/…` route returns
  403 and the abstract page carries no body text, so the paper itself is unread; its definition and its
  22.69-letter Playfair figure are known here only as Bean (2025) quotes them, and are not used as source values.
- **Bean 2025**, "New records for Playfair solutions" (Tartu DSpace, handle 10062/109740) — the modern body that
  quotes Deavours. `hdl.handle.net` timed out at 30 s, and `dspace.ut.ee` has now timed out on five attempts
  across two sessions (the same repository that hides the Shapiro bitstream), so there is no local copy and no hash.
- **Beauchemin & Brassard 1988**, *J. Cryptology* 1(2):129–131 — the full three-page paper. Springer's content
  endpoint serves an HTML paywall page rather than a PDF and no repository copy was located, so only the
  one-page CRYPTO '87 abstract (S2252-30) is read. The abstract's claim is used; the paper's proofs are not.
- **Hilberg 1990**, *Frequenz* 44(9–10):243–248 — De Gruyter serves the record and an HTML landing page only,
  so its content is known here entirely through the two Dębowski bodies (S2252-31, -32). No number is attributed
  to Hilberg that those two do not also print.
- **Jürgensen & Matthews**, the β-unicity definition — named by van Tilburg; still not located on an open route
  after a second search.

Fourth-session refusals, 2026-12-02 (each a route, not an absence):

- **Discovery metadata was unavailable this session**: `api.openalex.org` returned **429** "Insufficient budget …
  shared by everyone on your network's IP address" (the fifteen parallel lanes share one address) and
  `api.semanticscholar.org` returned **429** too; `export.arxiv.org/api/query` returned an empty body. So no new
  candidate could be *found* by search this session; the two bodies below were reached from the previous sessions'
  citations instead.
- **IACR ePrint 2025/1716**, A. Neal, "Beyond Shannon: Operational Perfect Secrecy as a Generalised Model for
  Information-Theoretic Security" — a 2025 argument that secrecy be formalised as adversarial success probability
  rather than entropy/equivocation, which would have been a third independent modern objection. `eprint.iacr.org`
  served a Cloudflare interstitial ("Just a moment…", 5.4 kB of HTML) instead of the PDF, so it is unread.
- **Naskrecki, *Elements of Cryptanalysis*, ch. 13** (open course textbook, Adam Mickiewicz University) — seen in a
  search result with a unicity table and spurious-key experiment; not fetched, because it is a re-derivation of
  Denning/Stinson with the same conclusion and the item budget was already full. Recorded as seen, not read.
- **Boneh–Shoup** (S2252-43) was checked *as a candidate source for unicity* and found to contain none; the body is
  credited for what it does contain, and its absence is F2252-84 rather than a silence.

Fifth-session refusals and corrections, 2026-12-02:

- **IACR ePrint 2025/1716** (Neal, "Beyond Shannon") was retried by two routes: `https://ia.cr/2025/1716`
  redirected to the landing page and served the same Cloudflare interstitial ("Just a moment… Enable JavaScript and
  cookies to continue", 60 characters of text after tag-stripping), and `eprint.iacr.org/2025/1716.pdf` returned
  **403** with a 5.4 kB challenge page. Still unread; no local copy kept, and the 16 kB challenge HTML was deleted.
- **`export.arxiv.org/api/query`** returned **301** on http and **403** (134 bytes) on https this session, so arXiv
  discovery by API stays unavailable; no candidate was found by search.
- **Naskrecki ch. 13 was upgraded from "seen, not read" to S2252-44.** The fourth session had declined it as a
  re-derivation; that judgement about its *content* was right (it re-derives Denning/Stinson) but the ground for
  declining was the full item budget, and the fifth session read it as a *supporting* body because what it
  documents is not a derivation but a teaching practice (F2252-85). Corrected here rather than silently.

Sixth-session refusals, 2026-12-02 (both discovery routes, not bodies):

- **`api.openalex.org`** returned a JSON **rate-limit error**: "Insufficient budget. This request has no API key, so it
  counts against the free daily budget shared by everyone on your network's IP address, and that budget is used up
  ($0 remaining; resets at midnight UTC)", with `retryAfter` ≈ 44,972 s. This is the same shared-address cause the
  fourth session recorded, now exhausted rather than merely throttled, so no candidate could be found by search.
- **`export.arxiv.org/api/query`** returned a **0-byte body** on http this session (403 on https in the fifth). arXiv
  discovery stays unavailable.
- The sixth session therefore reached its one body from the **Internet Archive catalogue** (a title+creator query,
  which answered), not from a bibliographic API. Friedman's paper had not been listed in any earlier session's
  notes; it was located by asking the archive for the founding paper of the index-of-coincidence tradition that
  S2252-18, S2252-24 and S2252-36 all apply.

**Correction to the first session's list.** The item described there as "an Estonian master's thesis on statistically authenticating cryptanalytic solutions" is **not a thesis**: the DSpace bitstream is Richard B.
Shapiro's article *A Brief Guide to the Authentication of Cryptanalytic Claims*, and it is now S2252-26 (partial
access, flagged). The first session's description of the repository stream as timing out was accurate; the
guess about what the item was, was not.

## Negative findings, recorded with routes

1. **No peer-reviewed Finnish entropy-*rate* or redundancy figure, and no Finnish unicity distance, was located on
   open routes** — either this step or in the record. Within this step's own sources the exclusion holds: S2252-14's
   six languages exclude Finnish, and S2252-17's 1,259-language study measures *word* entropy, not characters; route
   was web search plus those two cross-lingual sources, 2026-12-02. **Corrected in the fourth session:** the record
   already held more than the first draft of this line implied — a measured Finnish conditional character entropy
   (h2 3.475) against English (3.403) by one method (S2250-40/F2250-29, credited at step 2250), an unrefereed and
   internally inconsistent 75.09% redundancy (S2250-23/F2250-26), and a ten-language unicity table with **no Finnish
   row** (S2250-9/F2250-12). So the honest negative is narrower: the character-level pair exists and sits 0.072 bits
   apart, the redundancy-at-Shannon-game-depth does not exist in what was read, and no Finnish unicity distance has
   been computed by anyone read here. Consequence for the record: a Finnish unicity arithmetic inherits the English
   interval plus that 0.072-bit pair, not a Finnish constant — and "Finnish is the more redundant language" is not
   supported by the record's own sources.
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
   formula was left unevaluated. This is a gap in the literature read, not a claim that no such work exists. The
   closest published practice found is to shrink the key space to the symbols a message actually *uses*
   (F2252-65, 26×25×…×13), which is the right instinct but still assumes the symbol inventory is the plaintext
   alphabet — a ciphertext with a different label inventory than the plaintext has no published unicity
   treatment on these routes.
4. **The modern standard text has no unicity treatment at all.** In 900 pages of Boneh–Shoup (S2252-43),
   "equivocation" occurs zero times and "unicity" once, about packet sequence numbers (F2252-84): the field's
   definition of security is advantage against a named game, per adversary, not a length at which the key becomes
   unique. This is recorded as a *documented absence on a route read*, and its consequence is a limit on appeals:
   neither "modern cryptography says the length is enough" nor "modern cryptography has refuted the length" can be
   supported from this body. The one thing it does supply is the provable floor of the key-size term, |K| ≥ |M| in
   the perfect-secrecy case (F2252-83), which is the same counting style as Burda's worst case. **Narrowed in the
   fifth session:** the absence is the *standard modern text's*, not modern teaching's. A 2025–26 open course
   chapter (S2252-44) still defines unicity as the length at which the expected spurious-key count "drops to
   zero", still quotes D ≈ 3.2–3.7 bits per letter for English, and still ships a per-order entropy table in code,
   with "equivocation" absent from the chapter (F2252-85). So the classical quantity survives where classical
   ciphers are still taught and has vanished where security is defined by games; a claim may cite neither
   tradition as an authority, only state which question and which tradition it stands in.

## Five-line summary

I read forty-five published works on how much information a text carries and on the length at which a cipher
stops having more than one reading, from Shannon's 1951 guessing paper through the classical and modern entropy
estimators, solver benchmarks, one cryptanalysis monograph and one cryptanalysis survey, a 2026 semantic-chunking
account, four information-theory textbooks, one modern applied-cryptography textbook, six published critiques
of the unicity-distance idea, and Friedman's 1922 War Department paper that founded the index of coincidence.
The literature agrees that English is strongly redundant (roughly one to one-and-three-quarter bits per character,
a redundancy near three quarters) but not on the exact figure; the disagreement between texts, methods, model
orders, priming corpora, genres and cleaning choices is as large as the effects any short-text calculation would
try to resolve, two estimator families differ by more than a factor of two even at ten million characters, even the
sublinear exponent differs by estimator (0.5 by guessing, 0.8 by universal coding), the newest model-based
measurement finds the per-character figure still falling at ten thousand characters, and the record's own two
published Finnish-English bigram figures sit 0.072 bits apart, so no "Finnish is more redundant" claim is available.
It separates two questions that are often merged: a text can be uniquely readable long before its key is unique,
the gap is an identity in three independent sources and an 18-versus-1,500 comparison in another, and the *same*
textbook cipher yields 19, 26, 28, 34 or 200-plus depending on which question is asked and which redundancy is
chosen for the length; a third separation was found this session in the standard modern text, which keeps the
key-length theorem and never uses a length-of-ciphertext question at all — although a 2025–26 open course chapter
read afterwards still teaches the classical definition and a per-order entropy table in code, so the separation is
between two traditions rather than between past and present.
The most useful published repair replaces the language's redundancy with the redundancy of the statistic the
attacking method actually uses, which turns 28 letters into 78 for a bigram attack on one cipher and 47 into 491
for monograms on another, so the length a verdict needs is a property of the judge and can be an order of magnitude
below the language's; the formula also has a floor of about nineteen letters for *every* legal entropy rate, so its
gap to measurement cannot be closed by a better estimate of English, and the founding statistical paper of 1922
already preferred a null-versus-signal ratio (.038 against .066) to any length figure.
Nothing here decodes or scores the eyes, and no formula was evaluated at their parameters; the next step should be
a written claim template that names its object, alphabet, length-indexed redundancy, judge-specific effective
length, candidate count and threshold, not a computation.

## Clock and minutes

- Session 1: `date -u` at start **2026-12-02 09:50:03 UTC**; last source closed **10:13 UTC**; note written
  10:13–10:21. Session 2: resumed **10:22:20 UTC**; read and re-checked until **10:52 UTC**, when it committed.
  Session 3: resumed **10:53:04 UTC** (`date -u`), read fourteen further bodies until **11:10 UTC**, revised the
  note **11:10–11:12**, ran the checks and committed at **11:12 UTC**. Session 4: resumed
  **11:13:34 UTC** (`date -u`), read one further body (Boneh–Shoup ch. 2) and the record's own step-2250 entries
  between **11:14 and 11:21 UTC**, spent **11:15–11:19** on three refused metadata routes, and revised the note
  **11:20–11:24 UTC**, committing from **11:22 UTC**. Session 5: `date -u` at resume
  **11:24:04 UTC**; re-tried the blocked IACR route and the arXiv API (**11:25–11:27**, both refused), read
  Naskrecki ch. 13 **11:26–11:28**, and closed its reading at **11:28 UTC**.
- Session 6: `date -u` at resume **11:29:42 UTC**. Two refusals first (**11:30–11:31**: OpenAlex
  daily budget exhausted, arXiv API 0-byte body), then the archive catalogue query and Friedman's OCR text
  (**11:31 UTC**), read at the coincidence-test and index-definition pages until **11:34 UTC**, when reading closed
  to leave the note and checks inside the wall limit. Note revised **11:34 UTC onward**; checks and commit at
  **11:35:48 UTC** (`git log`: 13:35:48 +0200).
- Session 7 (this one): `date -u` at resume **11:36:34 UTC**. No new body: the 110-minute marker was 150 seconds
  away, and the only material reachable inside it was metadata (both routes had already refused), so the time went
  to re-checking Friedman's .038/.066 passage against the committed extract and to counting the tables (45/85/21,
  matching the note). `date -u` at **11:39** reached the marker; note revised **11:39–11:44**, checks and commit
  after, which is the measured end of the step.
- Measured split for the whole step, from `date -u` readings: **reading about 85 minutes** (23 + 30 + 17 + 8 + 3 + 4),
  **writing, revision and checks about 35 minutes**, over seven sessions spanning about 114 minutes of wall clock
  (09:50–11:44 UTC). The three figures do not sum exactly, because fetching, tool calls and waiting are counted
  only in the wall figure; they are reported as measured rather than rounded up: **the guide's 120-minute reading
  floor was still not met (85 measured minutes), while the continuation's 110-minute wall marker at 11:39 UTC was
  reached in session 7** — sessions 1–6 had each closed their reading early (11:13, 10:52, 11:10, 11:21,
  11:28, 11:34) and the reasons
  are recorded rather than padded: refused metadata routes (three 429/Cloudflare episodes and, this session, an
  exhausted daily budget and an empty arXiv body), which are neither reading nor a source, and an ordering that
  left only paywalled bodies. What the floor protects against did
  not happen — no abstract-only reading: of 45 bodies opened, 37 were read in full, 7 through every section cited
  (the unread sections are named in the Sources table), and Shapiro through the search rendering only; Boneh–Shoup
  is the sixth of those, read at one chapter and searched whole, with the unread 890 pages named, and Friedman's
  1922 scan is the seventh, read at its decision pages with the remainder named. The
  remaining candidates were declined for stated reasons, not skipped: two duplicates caught and excluded, ten
  bodies paywalled, rate-limited or unreachable (each recorded with its route), and three already-credited bodies
  deliberately
  not re-read (Shannon 1949, von zur Gathen's Zodiac unicity, the 2151 benchmarks). Padding further would have
  meant re-reading or paying, neither of which earns a source.
- Order of reading, whole step: Shannon 1951 → Brown et al. 1992 → Schürmann–Grassberger 1996 → Schürmann 1996 →
  Paninski 2003 → Cover–Thomas ch. 2–6 → Stinson §3 → Hellman 1977 → van Tilburg–Boekee 1987 → Cover–King 1978 →
  Guerrero 2009 → Kontoyiannis 1997 → Takahira et al. 2016 → Ren et al. 2019 → Takahashi–Tanaka-Ishii 2018 →
  Bentz et al. 2017 → Hasinoff 2003 → Nair–Yuen 2008 → Lin 2024/2026 → Dębowski–Bentz 2020 →
  Burda 2022 → Grassberger 2003 → Teahan–Cleary 1996 → Ravi–Knight 2008 → Aldarrab–May 2021 →
  Kambhatla–Born–Sarkar 2023 (duplicate) → Zhong et al. 2026 → Dębowski 2011 → Miller–Chomsky 1963 →
  Shapiro (partial) → Denning 1982 → Beauchemin–Brassard 1987 (abstract) → Dębowski FMP9 → Dębowski QUALICO 2012 →
  Zabrocki 2005 → Massey (ETH script) → Scheibner–Smith–Bialek 2026 → Lasry (Kassel) → Lavreniuk et al. 2026 →
  Takahira et al. 2016 (journal version) → Lasry CrypTool 2019 → Dębowski JQL review → Dębowski JMLR 2026 →
  Dębowski Entropy 2021 → Boneh–Shoup draft 0.5 (ch. 2 only) → Naskręcki ch. 13 → Friedman 1922 (coincidence-test pages).

## What was kept and why

`generated/gather_2252/` holds the fetched PDFs and HTML — 113 MB after the sixth session (Boneh–Shoup is 6.7 MB;
the fifth session added 183 kB of course-chapter HTML; the sixth added Friedman's 190 kB OCR text), well under the
1 GiB scratch limit, and nothing was deleted: the earlier sessions' copies are the only local copies
of several items, and the third session's 38 MB (Denning's 19 MB book, Lasry's 11 MB monograph and the rest) are
three bodies that took repeated attempts to reach. The failed fetches (two Cloudflare challenge pages, 5 kB and
16 kB) and the sixth session's two refused metadata replies (an 826-byte rate-limit JSON and a 0-byte arXiv body)
were deleted rather than kept, so the directory contains only bodies actually read or searched.
`results/gather_2252_20261202/` holds the committed receipts: the manifest with
hashes and URLs and the small quotation extracts, now including the third session's `denning-unicity.txt`,
`bb1987.txt`, `debowski-fmp9.txt`, `debowski-qualico.txt`, `zabrocki.txt`, `massey-94.txt`, `llm-entropy.txt`,
`kassel-325.txt` and `ukrainian.txt`, the fourth session's `bs-theorem.txt`, and the fifth session's `nask-ch13.txt`.

## Receipts

`results/gather_2252_20261202/` holds a `MANIFEST.md` with each fetched file's URL, byte size, page count and
SHA-256, plus the small text extracts used for the quotes (`shannon.txt`, `stinson-35.txt`, `vantilburg.txt`,
`hellman.txt`, `lin.txt`, `nair.txt`, `ren.txt`, the second session's `burda.txt`, `gr2003.txt`, `teahan.txt`,
`ravi.txt`, `aldarrab.txt`, `zhong.txt`, `kambhatla.txt`, `shapiro-notes.txt`, and the third session's
`denning-unicity.txt`, `bb1987.txt`, `debowski-fmp9.txt`, `debowski-qualico.txt`, `zabrocki.txt`,
`massey-94.txt`, `llm-entropy.txt`, `kassel-325.txt`, `ukrainian.txt`, the fourth session's
`bs-theorem.txt`, the fifth session's `nask-ch13.txt` and the sixth session's `friedman.txt`) so that every
quotation above can be
re-checked without re-fetching. The PDFs themselves stay in ignored `generated/gather_2252/` and are not
committed; S2252-26 has no PDF anywhere, which is why its two rows are marked "rendering only", and S2252-45's body
is a 190 kB OCR text file that stays ignored with its SHA-256 in `extracts/friedman.sha256`.

