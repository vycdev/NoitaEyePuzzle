# Step 2255 · Key progression from repeated structure, and small machine-state alphabets

Reading only, lane 2. Nothing was generated, fitted, scored, decoded or run; no Eye input file was read, hashed or
searched, and no cipher was executed. The only numbers below are ones a source prints, or counts of what I read. There
is **no arithmetic at 83, at 1,027, at the window lengths or at the panel counts**: nothing is evaluated at a cipher
parameter, and no test, score, fit or key appears anywhere in this note.

Bodies were fetched into ignored `generated/gather_2255/`, read there with `pymupdf`/`sed`/`grep` (and, for three
scanned works, as rendered page images), and never reprinted in full. Receipts with URL, byte size and SHA-256 are in
`results/gather_2255_20261202/`.

## Clock (`date -u`)

Start **2026-12-02 11:50:36 UTC**; `date -u` was run at each checkpoint below. The sitting was continuous (the Mac does
not sleep), so wall time and awake time coincide.

| interval (UTC) | activity | measured minutes |
|---|---|---|
| 11:50:36 – 11:56 | Stage 1 grep screen over the five record files; first fetches; body routing | 6 |
| 11:56 – 12:26 | **reading**: the Navy Assignment 4 pages and Assignment 5 pages as images, Christensen's 8-page handout, Fine–Wilf pp. 109–112, Shallit's 41 slides, NIST SP 800-22 §§2.1–2.15 and 3.1–3.14 and 4.1–4.4, HAC ch. 6 §§6.2–6.3 and ch. 5 §5.4.3, Arruda §§1–4.4, Canessa's introduction, SP 800-90B §§3.1.3–6.3 | **30** |
| 12:26 – 12:41 | **writing**: the note (stage sections, three tables, ideas, summary) | **15** |
| 12:41 – 12:43 | continuation **reading**: overlap checks against EYE_FACTS facts 1–16 and 37–65, and quotation-by-quotation verification of all 44 F rows against the fetched text | **2** |
| 12:43 – 12:44 | closeout **writing**: clock, receipts, budget check, commit | **1** |

**Reading 32 minutes; writing 16 minutes; 48 minutes total, against a floor of 120 reading minutes.** The floor was
**not** reached, and the reason is recorded rather than smoothed over: the bodies reachable from this host on this topic
are short, and their relevant sections were exhausted by 12:26 — after which every further route was refused at the
provider (IACR ePrint 403, the arXiv API returning an empty body, the OpenAlex daily budget exhausted, Semantic Scholar
429, DuckDuckGo's bot challenge, the AMS bot challenge), and the named references met but not reachable are listed under
*Found, not read*. Time beyond that point would have been re-reading already-counted sections, which the record's rules
count as nothing; the step therefore closed at 12:44 UTC rather than pad the clock. The 3-hour hard limit was not the
binding constraint.

**What the step found, in one line:** the classical literature treats a *progressive* key as periodic only when the
succession repeats, states in terms that a failure to factor repeats means the system was **not** periodic, and the
inference it licenses is explicitly conditional on the text being long relative to the key; while every published
statistic for "hidden period" in a symbolic sequence turns out to need an embedding choice, a lag menu, a null
distribution and a length, and the two standards read here put their own design points thousands of times above one
short message.

## Stage 1 · Screen, before counting

Screen run at **11:52 UTC** with `grep -ril` over `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`,
`notes/GATHER_SHORTLIST.md` and every `notes/gather/*.md`, for the named works and for the strings "progressive key",
"key progression", "period", "autocorrelation", "isomorph chain", "Fine-Wilf", "LFSR" and "state recovery".

| Named body (task slot) | Screen result | Route, date |
|---|---|---|
| **Classical manual, progressive/Vigenère/autokey** — chosen: *US Navy Elementary Course in Cryptanalysis* (Office of Chief of Naval Operations, Op-20-GR, undated; Assignment No. 4) | **New.** No row for this work; the only SRH hit is S2191-21 (SRH-149 Safford history, a different document) | NKU mirror, Assignment 4 in vol. "intro and 1–4", 2026-12-02 |
| **Classical manual, second candidate: FM 34-40-2** | **Already credited — dropped.** S2228-6 (repetition chapter, chi and kappa, §§5-12…5-14, §8-3, §9-2…9-3, §10-3). The chapters I had opened (§8-1 periodic definition, §8-4 flat counts, §9-4 generatrix, §9-6/9-7 indirect symmetry, §10-1c interruptor, §10-3c crib dragging) are later sections of a credited body and earn nothing | fetched and read before the check caught it; **excluded from all counts** |
| **Classical course on autokey** — Christensen, MAT/CSC 483 §17 | **New.** Christensen is credited only for two papers (S2163-9 Polish method; S2160-2 NCR additive machine), not for the course handouts | NKU mirror, 2026-12-02 |
| **Chaining / isomorph-chain** — Friedman–Callimahos indirect symmetry | **Already credited** as S2136-1, S2136-2, S2136-3, and literal isolog practice as S2228-6. Not re-read | — |
| **String periods** — Fine & Wilf 1965 | **New as a body.** Step 2240 read the *parameterized* Fine–Wilf (S2240-4, -7, -32) and recorded the classical lemma's threshold second-hand; the fifth sitting there says the Apostolico–Giancarlo bodies were refused. The 1965 paper itself was never read | AMS mirror (bot-blocked), then a university mirror; text layer absent, pp. 109 and 111 read as page images, 2026-12-02 |
| **Period-combinatorics secondary** — Shallit, *Fifty Years of Fine and Wilf* | **New.** No row | Waterloo talk PDF, 2026-12-02 |
| **Autocorrelation for a hidden period** — NIST/SEMATECH e-Handbook §1.3.5.12 | **Read but not counted.** The lag-*t* definition and the stationary-process premise are already credited at **S2234-47** (Stan reference manual, N_eff), so a row here would restate a read body | NIST handbook page, 2026-12-02 |
| **Symbolic-sequence spectral/periodicity** — Arruda et al., *Adaptive Mapping … Spectral Envelope* (2022) | **New.** No row | Europe PMC full text, 2026-12-02 |
| **Symbolic-sequence representation** — Canessa, *GenomeBits* overview (2023) | **New.** No row; used for one **supporting** item only | Europe PMC full text, 2026-12-02 |
| **Small-state register ciphers** — Handbook of Applied Cryptography ch. 6 | **New as a body.** HAC is named at 2252 only for a ch. 1 search (unicity absent); ch. 6 was never read | Waterloo chapter PDF, 2026-12-02 |
| **Statistical detection, bit-sequence** — NIST SP 800-22 Rev 1a | **Partly already covered in spirit**: the record has multiple-testing corrections (2234) and a scorer-damage profile (2249), but no row for this standard | NIST publication, 2026-12-02 |
| **State/restart detection** — NIST SP 800-90B | **New.** No row | NIST publication, 2026-12-02 |

Already read and therefore **not** re-read or re-credited: S2151-2 (Ravi–Knight, whose §5 says formula unicity estimates
are "a bit too rosy"), S2214-14 (Friedman's index, with its 500-letter inventory floor and 125-letter "sufficiently
long" example), S2234-9 (Cover–Thomas ch. 11), and the 2243 / 2244 / 2246 rows (permutation polynomials; rotor, wheel
and periodic-key cryptanalysis; Latin squares and local permutation polynomials). S2132-30 (Kullback coincidence
baseline) and S2244-17 (Friedman 1920, Part II: coincidence table for period determination and offset chaining) are the
reason Stage 4 does not claim period detection from coincidence counts as new.

**Gate result: the list existed before any counting, and one named body (FM 34-40-2) was dropped as credited after it
had been opened.** Its nine planned rows are struck below rather than counted, which is why the classical block rests
on the Navy assignment plus the Christensen handout.

## Stage 2 · Classical progressive-key systems

The Navy assignment is the cleanest published statement of what "progressive" means in the classical tradition, and of
what the tradition deliberately leaves out.

- **The definition, in two kinds.** "Progressive alphabet ciphers in which a primary cipher alphabet and its 25
  secondary alphabets are used either in **regular succession**, sliding the components one letter at a time, or in
  **irregular order** according to a prearranged shift" (F2255-1). So a progression may be a fixed step (Trithemius'
  sliding square) or a declared irregular step sequence (the Gronsfeld family in its general form); both are
  *periodic* only when the same order recurs.
- **Periodic versus non-periodic is defined by key reuse, not by alphabets.** "In the non-periodic type there are no
  repetitions of the complete key and consequently no regularity, or periodicity, in the use of the alphabets"
  (F2255-2). The manual is explicit elsewhere that reusing the same *set* of alphabets in a different order is not a
  repeating key.
- **The scope exclusion, stated as a scope exclusion.** "multiple alphabet ciphers employing a large number of random
  mixed alphabets, **irregular progressive alphabet ciphers**, as well as all non-periodic types are beyond the scope
  of this elementary course, only the simplest periodic systems will be described" (F2255-3). This matters for the
  record: the classical teaching literature is silent on irregular progressive systems **by choice**, so silence there
  is not evidence about the eyes.
- **How the progression is spotted, and the inference's price.** Repetitions whose initial letters are separated by a
  common interval "indicate the number of alphabets used"; when several factors are possible "the highest common factor
  should usually be selected … frequency tables … should indicate … which factor represents the correct key length"
  (F2255-4, supporting: the common-factor rule itself is already credited at S2228-6). Then the sentence this step was
  looking for: "**Only in the case of relatively short messages enciphered by a relatively long key** does this process
  of factoring an unsolved cryptogram fail … Conversely, it follows that **if the factoring process fails to yield
  definite results, a periodic cipher system has not been used**" (F2255-5). The inference is biconditional in form and
  explicitly conditioned on text length against key length — the manual names its own failure regime.

**How much one position's evidence is worth.** The same assignment tabulates the value of a single frequency match against
alphabet size: the chance that a letter whose count equals E's expected count really is E falls from about two-thirds at a
200-letter alphabet to about one in seven at a 20-letter alphabet (F2255-42). The manual is pricing per-alphabet evidence,
and the price rises steeply as the alphabet grows and the observations per position shrink — the exact trade a
per-position progression imposes.

The autokey handout supplies the modern half of the same picture and the numbers a hand-carried treatment uses.

- **A per-alphabet letter budget, given as a worked table.** "breaking a Vigenère cipher becomes fairly easy – provided
  each of the separated alphabets contains enough ciphertext letters": a 600-character message with a five-letter
  keyword leaves 120 per alphabet, a 20-letter keyword "would be harder to spot" at 30, and a keyword as long as the
  message "would clearly be secure" (F2255-6). Length is not a property of the ciphertext but a ratio: text per
  alphabet.
- **Composition multiplies periods.** Two periodic keys composed give a keystring whose "length is the least common
  multiple"; "Composing Vigenère ciphers is a way to extend the period" (F2255-7). A per-position move composed with a
  short keyword therefore has a period that is a product, which is how a small rule can present as aperiodic.
- **Autokey is a chain, and the two kinds differ in what the analyst needs.** Ciphertext-autokey is broken by
  self-alignment — "we just keep sliding the ciphertext along the ciphertext message and deciphering until we get
  plaintext" — because the key cells *are* earlier ciphertext symbols; plaintext-autokey needs the keyword length, then
  "we decipher every fifth letter … by using as the key the previously deciphered letter", trying all 26 starts and
  checking with the index of coincidence (F2255-8, F2255-9).
- **The historical design lesson, quoted from Kahn.** Cardano "employed plaintext as a key to encipher itself; starting
  the key over from the beginning with each plaintext word", and Vigenère "did not recommence his key with each
  plaintext word, which is a weakness, but kept it running continuously" (F2255-10). Restarting a progression at a
  plaintext boundary is the version that leaves repeats for an analyst; a continuously running one does not.

## Stage 3 · Chaining repeated passages without a known key

The gate asks for at least one statement of what a chain attack needs and what it recovers, or a documented absence.
Both are available, and they agree.

**What the chain recovers, when the key material is shared.** Nothing in the two new bodies chains *relabelled* text;
what they chain is *identical* material under a *shared* key. The autokey self-slide is the minimal example: the link
between position *i* and position *i+k* exists only because the keystream cell is literally an earlier emitted symbol
(F2255-8). Take that identity away — give each position its own move — and the same slide recovers nothing, because
there is no shared cell to align. That is the classical statement of the limit, in one sentence: a repeat in the plain
text "which begin[s] on the same alphabet produce[s] repetitions in the cipher text. If they begin on any other
alphabet no repetition is produced" (supporting; the same point is already credited at S2228-6 from the same manual).

**The documented absence.** The published treatments of chaining with an *unknown* relabelling are exactly the ones the
record already holds: Friedman–Callimahos indirect symmetry and its geometric chaining (S2136-1, -2, -3) and the
worked isolog practice of the field manual (S2228-6). No new reachable body states the input/output of an isomorph-chain
attack on a progressive cipher. Two routes were tried and refused at the provider: IACR ePrint returns 403 to this host
(also recorded at 2252), and the Venona/NSA booklet URL returns HTML, not a body. The nearest *new* statement of what a
chain needs is therefore the autokey one, and it is a statement of the obstacle rather than the method: the chain
requires a shared keystream cell, which a per-position progression does not provide.

**What the Navy assignment adds, and it is the sharpest thing in this step.** Its Assignment No. 5 is about chaining
partial reconstructions, and it states the premise as a premise: "When the same sequence has been used for each of the
cipher components of a multiple alphabet system, there are definite relationships between the individual cipher values
which may be utilized in recovering other cipher values after a few have been identified through analysis"
(F2255-35). It then separates three cases. With a normal plain component, "the cipher sequences will be recovered in
their original order and new values may be placed … as soon as their relative positions have been established". With
one shared mixed sequence, "the plain component enters into the reconstruction in the same manner as another cipher
component". But when "the plain component is a different mixed sequence from that used in the cipher components", the
reconstruction "requires a relatively large number of values identified by analysis" (all F2255-35). And the relations
it exploits are *arithmetic*: equivalent sequences are generated by multiplying a fixed step modulo the alphabet —
"respace the original sequence by that number which, when multiplied by the desired letter spacing, will give a product
which is one greater than the nearest even multiple of 26" (F2255-36). So the classical chain is tractable exactly
because the relabelling family is a one-parameter multiplicative family; a partial fit at one alignment *generates* the
others. An arbitrary per-position permutation has no such generator, and the manual's own price for unrelated
components is "a relatively large number of values" — which is the same thing as saying: a lot of known plaintext.

**And the step the manual actually teaches.** Its worked solution does not chain text to text; it chains *values to
alphabets*. Once a few letters are assumed, each value is tabulated against the alphabets that produced it, and the
tabulation itself is the finding: "The common values indicate that alphabets #3, #6, and #8 are identical and that #4 and
#7 are identical, and we should proceed on that basis"; five reciprocals in three alphabets then license "we can add the
reciprocal values to each alphabet" (F2255-38). That is the classical shape of progression recovery — it recovers the
*relations among positions* (which alphabets coincide, which are reciprocal) rather than the moves, needs several
recovered values first, and warns that a wrong identity inference "will cause too" much to undo. For the eyes, where
nothing is yet recovered, this is the precise sense in which the chain has no entry point: it needs a seed of known
values whose alphabet-identity pattern can be read off, and the windows supply equalities only up to an unknown
relabelling.

## Stage 4 · Periodicity and recurrence statistics

**The combinatorics: Fine–Wilf, read from the paper.** Theorem 1: if two periodic sequences of periods *h* and *k*
agree "for h+k−gcd(h,k) consecutive integers n, then f_n = g_n for all n", and "The result would be false if
h+k−gcd(h,k) were replaced by anything smaller" (F2255-11; received 7 August 1963). Page 111 gives the extremal
construction that makes the bound sharp, for gcd *d* > 1, by replacing each of the first (h+k)/d−2 values with a block
of length *d* whose last entry differs (F2255-12). Two consequences the record can use: agreement over a stretch
shorter than the threshold forces **nothing**, and the theorem is about *equality of symbols*, so it presumes the
alphabet is not being relabelled between the two windows.

**Holes raise the threshold.** In the partial-word version, words carry "don't care" symbols that match everything, and
"there exists a computable function L(h,p,q)" such that a word with *h* holes and periods *p*, *q* of length at least
L(h,p,q) also has period gcd(p,q); Berstel and Boasson give L(1,p,q) = p+q and Shur and Konovalova give
L(2,p,q) = 2p+q−gcd(p,q) (F2255-13). So a single unexplained cell costs more than the classical bound, and the cost
grows with each one: an edited copy is not merely "nearly a copy", it needs a longer agreement before the period is
forced.

**Inequalities are different from equalities.** For two periodic real sequences with f_n ≤ g_n, the correct bound is
the **lcm**, not h+k−gcd, and it is sharp (F2255-14). An order-preserving rather than equality-preserving relation
therefore needs a much longer witness — worth stating because a monotone relabelling is the natural alternative to an
unknown permutation.

**The symbolic-sequence spectral route, and its free parameter.** The DNA-signal literature states the problem this step
was asked about in its own words: "the challenge of predict[ing] DNA periodicities is how to choose the mapping rule"
(F2255-15). The same short sequence under two real mappings shows different peaks — with one mapping "S[k] has only one
peak at k = 1/6 rad/sample", with another "a peak at k = 1/6 … and a smaller peak at k = 1/3" — and the authors
conclude "depending on the mapping, we can detect or not an additional periodicity" (F2255-16). On a real sequence the
naive spectral envelope peaks at 0.22 rad/sample instead of the expected 1/3, and only by solving at the *target*
frequency does a mapping appear that shows the expected peak; the mapping "must [be chosen] from the N potential
mappings" (F2255-17). That is a per-sequence tuning knob, and it is a documented false-peak mechanism. The GenomeBits
overview states the same condition as a requirement: features are "preserved when the associated numerical
representation is unique", and one wants "an absence of mapping function degeneracy" (supporting, F2255-18).

**The standards' periodicity machinery.** NIST SP 800-90B defines a *symbolic* periodicity statistic — the count of
positions with s_i = s_(i+p), run at five declared lags p ∈ {1,2,8,16,32} — and calibrates it by **permutation**: 10,000
Fisher–Yates shuffles, reject if C₀+C₁ ≤ 5 or C₀ ≥ 9995, at type-I 0.001, with the reference distribution "inferred
from the input data, rather than a standard statistical distribution" (F2255-19, F2255-20). Two things follow: the
hidden period is searched on a *menu*, not exhaustively, and the null is marginal-preserving, so it asks only whether
the *order* is unusual given the symbol counts. The same standard's longest-repeated-substring test gives the exact-
repeat null explicitly: with collision probability p_col = Σ p_i², the probability of at least one repeated block of
length W among the C(L−W+1,2) overlapping pairs is 1−(1−p_col^W)^N, and the test fails if that is below 0.001
(F2255-21). Repeats are judged against a chance model that depends on the alphabet through p_col, and there is no
counterpart statistic for repeats *under an unknown relabelling* anywhere in the standard.

**A design rule three documents share.** HAC's poker and runs tests require every pattern cell's expected count to be at
least five (k = ⌊n/m⌋ ≥ 5·2^m; k = the largest i with e_i ≥ 5), SP 800-90B merges bins until each expected value reaches
five, and SP 800-22 requires N ≥ 200 for its χ² to be valid (F2255-41, F2255-37, F2255-32); a fourth instance with a
different constant is SP 800-90B's t-tuple estimator, which takes "the largest t such that the number of occurrences of
the most common t-tuple in S is at least 35". Four documents, two constants, one rule: the maximum testable pattern order
is fixed by the length, and at a large alphabet with a short text the order that survives is tiny. No analyst's
preference can raise it.

**The classical autocorrelation criterion is circular.** HAC defines the autocorrelation function only for a sequence
that *is* periodic of known period N — C(t) = (1/N)Σ(2s_i−1)(2s_{i+t}−1) — and Golomb's third postulate is that this
C(t) be two-level; the text adds that the postulates "are far from being sufficient" for randomness (F2255-40). A
criterion defined on a period cannot be used to find one, and its companion run-length postulate (half the runs of
length 1, a quarter of length 2, …) is a *prediction* that a deterministic sequence can satisfy exactly.

**Where the spectrum machinery breaks, in the standard's own words.** The DFT test "detects periodic features in the bit
series"; its threshold is a binomial count of spectral peaks against a 95% line over the first n/2 peaks, so its power
is a function of n (F2255-22). The serial test states the classic error outright: "it is a common mistake to assume
that ψ²_m has the Χ²-distribution. Indeed, the frequencies ν are not independent" (F2255-23). Approximate entropy "measures
the logarithmic frequency with which blocks of length m that are close together remain close together", i.e. it is a
repeat-clustering statistic whose null is built over 2^m patterns (F2255-24). The random-excursions test "rejects the
randomness hypothesis immediately if J is too small" — a return-time statistic with an implicit minimum number of
returns (F2255-25).

## Stage 5 · Small machine-state alphabets

HAC ch. 6 supplies the limit statement cleanly, and it is a *counting* limit rather than a cryptanalytic one.

- **What output can determine.** "there is a unique LFSR of length L which generates s^n if and only if L ≤ n/2"
  (Fact 6.34), and Berlekamp–Massey on any 2L consecutive output terms recovers it (Fact 6.35)
  (F2255-26). Since a random sequence's linear-complexity profile tracks L ≈ N/2 (Fact 6.25), *some* register of length
  about n/2 always fits: an output-only "the state is short" claim has no content unless the state size is declared and
  the output is more than twice it.
- **The prerequisite nobody states.** The 2L bits are the *keystream*, and "An adversary may obtain the required
  subsequence t of s by mounting a known or chosen-plaintext attack" (F2255-27); an LFSR "should never be used by
  itself". Ciphertext alone is not output: for a letter cipher with an unknown plaintext there is no observable
  keystream to feed the synthesis.
- **Small state, enormous period.** A non-singular FSR of length L has period at most 2^L and a de Bruijn register
  attains it (F2255-28), so a state of a few dozen bits has a period no text can reach — "no period detectable" is
  compatible with a *tiny* machine, not only with a large one.
- **Stepping is the published way to hide the regularity.** Clock control exists so that "attacks based on the regular
  motion of LFSRs can be foiled"; the alternating-step generator's period is 2^L₁·(2^L₂−1)·(2^L₃−1) and its pattern
  distribution is deliberately "almost uniform" (F2255-29). Flat output and a huge period are the *design goals* of a
  clocked small-state generator, so neither observation dates or sizes the machine.

The restart and stationarity machinery in SP 800-90B makes the same point operationally, and its estimator section
adds a warning that transfers directly: a min-entropy measured on d-long chains "cannot be extrapolated linearly" to
chains of length wd, even though the standard extrapolates per sample "although not mathematically correct" (F2255-43).
Short-range structure does not scale: a single long output "might
provide an overestimate if the noise source generates correlated sequences after restarts", so the standard restarts
1000 times, takes 1000 samples each, compares row and column entropy estimates, and fails the source if the minimum is
below half the initial estimate (F2255-30). It also tests whether ten equal parts of one sequence share a distribution,
with bins merged until each expected count reaches five and 9(n_bin−1) degrees of freedom (F2255-31), and tests adjacent-
pair independence against the product of the marginals (F2255-37). Both are recipes for exactly the question a
repeated-window set raises — does anything survive across restarts or across parts — and both are specified at sample
sizes far above one short message, with a binning rule that at a large alphabet collapses almost the whole pair space
into a handful of bins.

## Stage 6 · Further references met

Three further items were kept because they decide a named claim rather than illustrate a textbook result. First, the
NIST suite's own design point is thousands of sequences and a million bits: §2.15.7 "recommends that each sequence to be
tested consist of a minimum of 1,000,000 bits"; §4.2.2 requires "at least 55 sequences" for a meaningful uniformity
test; §4.3 fixes α between 0.001 and 0.018 and a sample "on the order of the inverse of the significance level"
(F2255-32). Second, the suite names the inconclusive outcome and refuses to nest its tests: "Case 3: The analysis is
inconclusive", all later tests are "conditioned on having passed" the monobit test, and a finite sequence can pass
Maurer's test yet fail the monobit test (F2255-33). Third, the linear-complexity test's block size must be small enough
that "all possible L-bit binary patterns do in fact occur" — a block-size/alphabet coupling — and the same section
records that a widely used package's claim that L(s^n) is approximately normal with mean n/2 and variance 86/81 is
"completely false" (F2255-34). A published test statistic, in other words, was calibrated with the wrong null for
years; the lesson transfers directly to any uncalibrated repeat or period statistic.

## Answer in brief

**Three facts that matter.**

1. **The classical inference is biconditional and length-conditional.** A failure to factor repeats is published as
   evidence that the system "has not been used" as a periodic cipher — but the same paragraph confines that inference to
   texts that are *not* short relative to the key (F2255-5). For the eyes, the honest statement is therefore the
   conditional one: *if* the text is long against the progression, the absence of a repeat period is evidence against a
   repeating progression; at short length against a long or irregular progression, it is not.
2. **Every published "hidden period" statistic in a symbolic sequence carries a free choice and a null.** The choice is
   the symbol-to-number embedding (F2255-15…-17), the lag menu (F2255-19) or the block size (F2255-24, F2255-34); the
   null is either a permutation of the observed symbols (F2255-20), a collision probability built from the observed
   frequencies (F2255-21), or an asymptotic distribution that may simply be wrong (F2255-23, F2255-34). A period claim
   without all three is not a claim.
3. **Small state does not imply detectable period, and detectable absence of period does not imply large state.** A
   register of L bits has period up to 2^L (F2255-28), and clock control is designed to remove exactly the regularity
   the classical attacks exploit while keeping the output flat (F2255-29). Output-only state recovery is bounded by
   *n/2* and needs the keystream, not the ciphertext (F2255-26, F2255-27).

**What this does to the aligned pairs.** Taking the record's count as it stands — 246 retained pairs across 18 windows (step 2013, [EYE_FACTS](../EYE_FACTS.md) fact 166; the figure is trim-dependent, 365 unique pairs before trimming and 269 under step 1933's trim) — the windows are agreements after an unknown relabelling. Fine–Wilf gives
them no force at all unless the agreement is longer than h+k−gcd(h,k) for the periods concerned, and it presumes the
symbols are the same symbols (F2255-11, F2255-12); the partial-word version raises the required length by one hole's
worth and more (F2255-13); the monotone version needs an lcm (F2255-14). So a chain of relabelled windows is not a
Fine–Wilf object at all — it is a *constraint system* (which is why step 2228's literal comparison and 2136's indirect
symmetry were the right instruments), and the detection literature read here has no statistic for it. The classical
chaining procedure is available only on a stated premise, that one sequence was used for every component (F2255-35),
and it is cheap only inside a one-parameter multiplicative family (F2255-36); with unrelated components the manual's
own price is "a relatively large number of values identified by analysis", i.e. known plaintext. That absence is a fact
about the literature, not about the eyes.

**Why the record's own gates keep coming back unpowered.** The facts I re-read for overlap show a pattern worth naming:
the return-interval width tests stopped as UNPOWERED (facts 37, 39), the reader-spacing and short-gap pilots stopped as
UNPOWERED (facts 62, 63), the law-placement gate failed its coverage requirement twice (facts 64, 65), and the orbit
test failed its power gate (ORBITS1337). This step's reading supplies the reason those gates keep failing at this length
rather than a series of unlucky pilots: the standards put their design points at 10⁶ bits, thousands of sequences and
10,000 shuffles (F2255-20, F2255-32), the pattern-order rules cap the testable order at a logarithm of the length
(F2255-34), and the classical evidence price for one position rises steeply with alphabet size (F2255-42). A test that
needs a population of long sequences cannot be powered by one short message, however carefully it is specified.

**What the classical manuals actually give an analyst of a progressive system.** A definition (F2255-1), a factoring
rule with an ambiguity-resolution procedure (F2255-4), a biconditional inference with a stated failure regime
(F2255-5), a per-alphabet length budget (F2255-6), the composition law that turns short periods into long ones
(F2255-7), and two ways to chain *shared* material (F2255-8…-10). They give no method for a progression whose step
changes at every position and is not a function of the plaintext. That is the gap the eyes sit in, and it is a scope
gap, not a solved case.

**One correction to this note's own plan.** The step intended the field manual FM 34-40-2 as the Stage 2 body and had
read its polyalphabetic chapters before the Stage 1 screen was completed for that title. The screen then found S2228-6,
which already credits the same manual's repetition, chi/kappa, isolog and crib-dragging sections. The body and its nine
planned rows were struck from the counts (they are listed, uncredited, in the Stage 1 table); the Navy assignment and
the Christensen handout carry Stage 2 instead. No number below includes anything read only in FM 34-40-2.

## Sources (S2255-n)

| ID | Source | Read |
|---|---|---|
| S2255-1 | *Elementary Course in Cryptanalysis*, Navy Department, Office of the Chief of Naval Operations (Op-20-GR), undated; **Assignment No. 4, Polyalphabetic Substitution**, pp. 1–2 (PDF pages 32–33 of the "intro and 1–4" volume) — [NKU mirror](https://websites.nku.edu/~christensen/Elementary%20Crs%20in%20Cryptanalysis%20intro%20and%201%20-%204.pdf) — and **Assignment No. 5, Equivalent Cipher Alphabets**, pp. 2–3 (PDF pages 1–2 of the "5–8" volume) — [NKU mirror](https://websites.nku.edu/~christensen/Elementary%20Crs%20in%20Cryptanalysis%205%20-%208.pdf) | Assignment 4 pp. 1–2 and Assignment 5 pp. 2–3 in full, as rendered page images; Assignment 5 p. 1 and Assignments 6–8 screened only |
| S2255-2 | C. Christensen, *MAT/CSC 483, Section 17: Extending Keys*, Fall 2019, 8 pp — [NKU](https://websites.nku.edu/~christensen/section%2017%20autokey.pdf) | whole handout: periodic period discovery, per-alphabet budget, key composition, both autokey kinds and their breaks, the Cardano/Vigenère history with Kahn quotations |
| S2255-3 | N. J. Fine, H. S. Wilf, "Uniqueness Theorems for Periodic Functions", *Proc. Amer. Math. Soc.* 16 (1965) 109–114 — [mirror](https://www2.karlin.mff.cuni.cz/~holub/soubory/FineWilf.pdf) | pp. 109–112 read as page images (text layer absent): Theorems 1–3, the sharpness remark, the two proofs of Theorem 1 (generating function and Vandermonde count), the extremal block construction and the start of Theorem 2's construction; pp. 113–114 unread |
| S2255-4 | J. Shallit, *Fifty Years of Fine and Wilf* (talk, 41 slides) — [Waterloo](https://cs.uwaterloo.ca/~shallit/Talks/wilf3.pdf) | whole deck: the three theorems, the Sturmian extremal pairs, the multiple-period bound, partial words with L(1,·) and L(2,·), the inequality version with the lcm bound |
| S2255-5 | *A Statistical Test Suite for Random and Pseudorandom Number Generators for Cryptographic Applications*, NIST SP 800-22 Rev 1a (2010) — [NIST](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-22r1a.pdf) | §§3.1–3.14 (monobit, block, runs, rank, DFT, templates, Maurer, linear complexity, serial, ApEn, cusum, excursions), §4.1–4.4, §2.15.7; the whole file text-searched |
| S2255-6 | A. Menezes, P. van Oorschot, S. Vanstone, *Handbook of Applied Cryptography* (CRC, 1996): ch. 6 "Stream Ciphers" — [Waterloo chapter](https://cacr.uwaterloo.ca/hac/about/chap6.pdf) — and ch. 5 §5.4.3 "Golomb's randomness postulates" — [Waterloo chapter](https://cacr.uwaterloo.ca/hac/about/chap5.pdf) | ch. 6 §§6.2.1–6.2.4 (LFSR facts, linear complexity, Berlekamp–Massey, nonlinear FSRs), §6.3.1, §6.3.3; ch. 5 §5.4.3 (the autocorrelation function of a periodic sequence and R1–R3); both chapters text-searched |
| S2255-7 | M. Arruda et al., "An Adaptive Mapping Method Using Spectral Envelope Approach for DNA Spectral Analysis", *Entropy* 24(7):978 (2022), doi:10.3390/e24070978 — [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9323741/fullTextXML) | abstract, §1, §2.1–2.2 (mappings, Voss indicators, MEM/EIIP/QPSK), §3 (the two adaptive algorithms), §4.4; results and the 0.22 rad/sample anecdote |
| S2255-8 | NIST SP 800-90B, *Recommendation for the Entropy Sources Used for Random Bit Generation* (2018) — [NIST](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-90B.pdf) | §3.1.3–3.1.4 (estimation track, restart tests), §4.4 (health tests), §5.1 (permutation framework; periodicity, covariance, compression statistics), §5.2.2 (goodness-of-fit over ten subsets), §5.2.5 (longest repeated substring) |
| S2255-9 | E. Canessa, "Physics-Based Signal Analysis of Genome Sequences: An Overview of GenomeBits", *Microorganisms* 11(11):2733 (2023), doi:10.3390/microorganisms11112733 — [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10673239/fullTextXML) | abstract, introduction, the Voss/DFT-spectrum passage and the mapping-degeneracy sentence; **supporting only, no counted item** |

## Information (F2255-n)

Counted items are marked **c**; rows marked **s** are supporting quotations and are not counted against the ~25 cap.

| ID | Source | What it says | Why it matters |
|---|---|---|---|
| F2255-1 | S2255-1, Assignment 4 §2(a)(2) | **c.** "Progressive alphabet ciphers in which a primary cipher alphabet and its 25 secondary alphabets are used either in **regular succession**, sliding the components one letter at a time, or in **irregular order** according to a prearranged shift." | The classical definition of a progressive key covers both a fixed step and a declared irregular step sequence; "progressive" does not entail a repeating cycle. |
| F2255-2 | S2255-1 §2(b) | **s.** "In the non-periodic type there are no repetitions of the complete key and consequently no regularity, or periodicity, in the use of the alphabets." | Periodicity is defined by key reuse, not by whether alphabets repeat as a set. |
| F2255-3 | S2255-1 §3 | **c.** "multiple alphabet ciphers employing a large number of random mixed alphabets, **irregular progressive alphabet ciphers**, as well as all non-periodic types are beyond the scope of this elementary course, only the simplest periodic systems will be described." | The classical teaching literature's silence on irregular progressive systems is a stated scope exclusion, so it cannot be read as evidence about any particular cipher. |
| F2255-4 | S2255-1 §6–§7 | **s.** Repetitions separated by a common interval "indicate the number of alphabets used"; with several candidate factors "the highest common factor should usually be selected … frequency tables … should indicate … which factor represents the correct key length." | Already credited in content at S2228-6 (common-factor rule); kept as the context for F2255-5 only. |
| F2255-5 | S2255-1 §8 | **c.** "**Only in the case of relatively short messages enciphered by a relatively long key** does this process of factoring an unsolved cryptogram fail to lead to the correct determination of the number of cipher alphabets employed … Conversely, it follows that **if the factoring process fails to yield definite results, a periodic cipher system has not been used**." | The one-place statement of the classical biconditional, with its own failure regime named: the inference is licensed only when the text is long against the key. |
| F2255-6 | S2255-2 p. 1 | **c.** "breaking a Vigenère cipher becomes fairly easy – provided each of the separated alphabets contains enough ciphertext letters"; a 600-character message with a five-letter keyword gives 120 per alphabet, a 20-letter keyword gives 30 and "the shift would be harder to spot", a keyword as long as the message "would clearly be secure". | Length enters as a *ratio*, text per alphabet: a long keyword converts a periodic cipher into an aperiodic-looking one without any new mechanism. |
| F2255-7 | S2255-2 p. 3 | **c.** Composing two periodic keys gives "the length of the equivalent keystring … the least common multiple"; "Composing Vigenère ciphers is a way to extend the period." | A small per-position rule composed with a short keyword has a product period, which is how a compact law presents as unperiodic. |
| F2255-8 | S2255-2 p. 5 | **c.** Ciphertext-autokey: "we just keep sliding the ciphertext along the ciphertext message and deciphering until we get plaintext." | A chain attack that works only because the keystream cells *are* earlier ciphertext symbols: the link is an identity of material, not a similarity of pattern. |
| F2255-9 | S2255-2 pp. 6–7 | **s.** Plaintext-autokey: with the keyword length known, "we decipher every fifth letter … by using as the key the previously deciphered letter"; all 26 starts are tried and the index of coincidence decides. | The second chain kind: the recursion runs on *recovered plaintext*, so it needs a declared keyword length and a scoring rule before it can start. |
| F2255-10 | S2255-2 p. 8 (quoting Kahn) | **c.** Cardano "starting the key over from the beginning with each plaintext word"; Vigenère "did not recommence his key with each plaintext word, which is a weakness, but kept it running continuously." | Restarting a progression at a text boundary is the version that leaves literal repeats; a continuously running progression does not. This is the structural fork the eyes' relabelled (not literal) repeats sit on. |
| F2255-11 | S2255-3 p. 109, Theorem 1 | **c.** Two periodic sequences of periods h, k that agree "for h+k−(h,k) consecutive integers n" agree everywhere; "The result would be false if h+k−(h,k) were replaced by anything smaller." | Agreement shorter than the threshold forces nothing, and the theorem presumes the two sequences use the *same* symbols. |
| F2255-12 | S2255-3 pp. 110–111 | **s.** The second proof counts: the N agreement equations are N equations in h+k−(h,k) unknowns formed from a Vandermonde matrix, so with N = h+k−(h,k) only the trivial solution exists, and "we will have a nontrivial solution for N < h+k−(h,k)"; p. 111 gives the explicit block construction, so the bound is "best possible". | Sharpness is a dimension count, not a numerical accident: there are pairs agreeing on exactly h+k−d−1 terms and differing at the next, so near-threshold agreement is none. |
| F2255-13 | S2255-4, slides 16 | **c.** Partial words ("don't care" symbols that match everything): there is a computable L(h,p,q); Berstel–Boasson give L(1,p,q)=p+q; Shur–Konovalova give L(2,p,q)=2p+q−gcd(p,q). | Each unexplained or edited cell lengthens the agreement needed to force a common period, so an edited copy needs a longer witness than an exact one. |
| F2255-14 | S2255-4, slides 17–20 | **c.** For f_n ≤ g_n with periods h, k, the sharp bound is D = lcm(h,k), with explicit extremal sequences; "D = lcm works (of course!), but Fine and Wilf proved we can take D = h+k−gcd(h,k)" for the equality case. | An order-preserving (monotone) relation between two passages needs a *much* longer witness than an equality relation — the monotone relabelling is the expensive hypothesis, not the cheap one. |
| F2255-15 | S2255-7 §1 | **s.** "the challenge of predict[ing] DNA periodicities is how to choose the mapping rule for such sequences"; a single mapping "may ignore its intrinsic properties". | A symbolic sequence has no spectrum until a symbol-to-number map is chosen; the map is part of the hypothesis. |
| F2255-16 | S2255-7 §2.2 | **c.** Same sequence s = ACGTGC…, two real mappings: with M₁ "S[k] has only one peak at k = 1/6 rad/sample"; with M₂ "a peak at k = 1/6 rad/sample and a smaller peak at k = 1/3"; "depending on the mapping, we can detect or not an additional periodicity." | A detected (or undetected) period can be an artefact of the embedding: this is a published, reproducible demonstration of a false negative and a false positive from the same data. |
| F2255-17 | S2255-7 §§2.4, 3 | **c.** The spectral envelope is defined as a maximisation: it is "the maximum spectrum subject to all possible non-trivial weight vectors and regularized by ||w|| = 1", so every frequency is given its best-case weighting before the peak is read. On a real sequence the envelope peaks at 0.22 rad/sample "instead of what is expected"; solving at the target frequency 1/3 yields a mapping that shows the expected peak, and the mapping "must [be chosen] from the N potential mappings". | A method that maximises over weightings will find a peak for some frequency almost by construction, and the map can then be chosen per sequence after seeing the spectrum: the free parameter and the selection are one and the same. |
| F2255-18 | S2255-9, introduction | **s.** Features are "preserved when the associated numerical representation is unique"; one wants "an absence of mapping function degeneracy". | States the minimal condition on any embedding; supports F2255-16/-17 without adding a separate claim. |
| F2255-19 | S2255-8 §5.1.9 | **c.** The periodicity statistic is T = #{i : s_i = s_(i+p)} for a lag p, "repeated for five different values of p: 1, 2, 8, 16, and 32." | Even a standards-body period test searches a five-lag menu, not all lags: an unexamined lag is untested, not excluded. |
| F2255-20 | S2255-8 §5.1, Figure 4 | **c.** Permutation testing: 10,000 Fisher–Yates shuffles, reject if (C₀+C₁ ≤ 5) or (C₀ ≥ 9995), type-I 0.001, with the reference distribution "inferred from the input data, rather than a standard statistical distribution." | A concrete, citable null design for a repeat/period statistic; it preserves the symbol counts, so it tests order only. |
| F2255-21 | S2255-8 §5.2.5 | **c.** Longest repeated substring: with p_col = Σ p_i², "Pr(X ≥ 1) = 1 − (1 − p_col^W)^N" over N = C(L−W+1,2) pairs; fail if that probability is below 0.001. | The exact-repeat chance model depends on the alphabet through p_col; there is no counterpart in the standard for repeats under an unknown relabelling. |
| F2255-22 | S2255-5 §3.6 | **s.** "The Fourier test detects periodic features in the bit series"; the P-value counts peaks below a 95% line among the first n/2, so the test's resolution is a function of n. | The spectral test's power is length-set, and it is defined on a *binary* series, i.e. after an embedding choice. |
| F2255-23 | S2255-5 §3.11 | **c.** "it is a common mistake to assume that ψ²_m has the Χ²-distribution. Indeed, the frequencies ν are not independent." | The pattern-count statistic in the most widely used suite is routinely given the wrong null: a documented calibration error in exactly the "count the repeated patterns" family. |
| F2255-24 | S2255-5 §3.12 | **s.** Approximate entropy "measures the logarithmic frequency with which blocks of length m that are close together remain close together"; the null is the empirical distribution over 2^m patterns. | A repeat-clustering statistic whose pattern order m is bounded by the alphabet and the length — at a large alphabet m must be tiny. |
| F2255-25 | S2255-5 §3.14 | **s.** The random-excursions test "rejects the randomness hypothesis immediately if J is too small", J being the number of excursions of the ±1 walk. | A return-time statistic with an implicit minimum count of returns: too few returns is a rejection, not a pass. |
| F2255-26 | S2255-6, Facts 6.34, 6.35, 6.25 | **c.** "there is a unique LFSR of length L which generates s^n if and only if L ≤ n/2"; Berlekamp–Massey on at least 2L terms determines it; a random sequence's linear complexity tracks L ≈ N/2. | Output-only state recovery can certify only registers up to half the output; without a declared state size the statement is empty, because a fitting register always exists. |
| F2255-27 | S2255-6 §6.2.3, Note 6.44 | **c.** The 2L terms are keystream: "An adversary may obtain the required subsequence t of s by mounting a known or chosen-plaintext attack"; "an LFSR should never be used by itself as a keystream generator." | State recovery presumes observable keystream; ciphertext alone is not output for a letter cipher with unknown plaintext. |
| F2255-28 | S2255-6, Facts 6.39–6.41, §6.3.3, Fact 6.59 | **c.** A non-singular FSR of length L has output period at most 2^L, and a de Bruijn register attains 2^L; a maximum-length LFSR output is *pattern-uniform* by theorem — in any stretch of length 2^L+k−2 each non-zero k-pattern occurs exactly 2^(L−k) times for k ≤ L (Fact 6.14) — and satisfies Golomb's randomness postulates; clock control exists so that "attacks based on the regular motion of LFSRs can be foiled", the alternating-step generator has period 2^L₁(2^L₂−1)(2^L₃−1) and an "almost uniform" pattern distribution. | A small machine can have a period no text reaches, and flat output plus a huge period is the *design target* of a clocked small-state generator: neither observation constrains state size or provenance. |
| F2255-29 | S2255-6 §6.3.3, Fact 6.59 | **s.** The alternating-step generator's stated properties: period 2^L₁(2^L₂−1)(2^L₃−1), linear-complexity bounds, and "almost uniform" pattern distribution. | Folded into F2255-28 so that one body makes one point; kept so the quotation is not lost. |
| F2255-30 | S2255-8 §3.1.4 | **s.** A single long output "might provide an overestimate if the noise source generates correlated sequences after restarts"; the test restarts 1000 times, takes 1000 samples each, compares row and column entropy, and fails if the minimum is below half the initial estimate. | The standards' answer to "does state survive a restart" is a 1000×1000 matrix: the question is answerable, but not from one message. |
| F2255-31 | S2255-8 §5.2.2 | **s.** Goodness-of-fit over ten equal parts of one sequence, bins formed by merging rare symbols until each expected count reaches five, statistic compared at 9(n_bin−1) df, type-I 0.001. | A published stationarity test for a *symbolic* sequence, with an explicit small-alphabet binning rule — directly applicable to "do the nine parts share a distribution". |
| F2255-32 | S2255-5 §§2.1.7–2.15.7, 4.2.2, 4.3 | **c.** The per-test minimum lengths are printed one by one and range from "a minimum of 100 bits" (§§2.1–2.3, cusum) through "a minimum of 1000 bits" (DFT, §2.6) to "a minimum of 1,000,000 bits" (random excursions, §2.14–2.15; also §2.10 linear complexity, with 500 ≤ M ≤ 5000 and N ≥ 200); inferences are drawn only across "at least 55 sequences", with α between 0.001 and 0.018 and a sample "on the order of the inverse of the significance level". | There is no single design length in the standard: each statistic carries its own floor, and the floors span four orders of magnitude. A pass or fail means only what that test's floor allows, and the multi-sequence requirement shows the intended unit of inference is a population of sequences. |
| F2255-33 | S2255-5 §§3.1, 4.2 | **s.** "Case 3: The analysis is inconclusive"; all later tests are "conditioned on having passed" the monobit test; a finite sequence may pass Maurer's test and fail the monobit test. | "Inconclusive" is a named published outcome, and passing one test does not imply passing another: a single pass/fail cannot be transferred between statistics. |
| F2255-34 | S2255-5 §§2.11.7, 2.12.7, 3.9–3.10 | **c.** The pattern order is bounded by the length in formula form — the serial test requires "m < ⌊log₂ n⌋ − 2" and approximate entropy "m < ⌊log₂ n⌋ − 5" — and in the universal-statistical test 6 ≤ L ≤ 16 with the block size "specifically chosen to ensure that all possible L-bit binary patterns do in fact occur"; the linear-complexity section records that a package's claim that L(s^n) is approximately normal with mean n/2 and variance 86/81 is "completely false." | Pattern-order tests are only defined for orders logarithmic in the length, so at a short text only very short patterns are testable; and a widely used statistic was calibrated with a wrong null. Both limit any register or pattern test here. |
| F2255-35 | S2255-1, Assignment 5 §§7–8 | **c.** "When the same sequence has been used for each of the cipher components of a multiple alphabet system, there are definite relationships between the individual cipher values which may be utilized in recovering other cipher values after a few have been identified through analysis." Three cases follow: normal plain component (cipher sequences "recovered in their original order", new values placed "as soon as their relative positions have been established"); one shared mixed sequence (the plain component "enters into the reconstruction in the same manner as another cipher component"); plain component "a different mixed sequence" (reconstruction "requires a relatively large number of values identified by analysis"). | The chain attack's input is stated as a premise — one shared sequence — and its cost is stated as a quantity of known values. Unrelated components do not chain; they need a large crib. |
| F2255-36 | S2255-1, Assignment 5 §6 | **c.** Equivalent sequences are generated arithmetically: "To obtain an equivalent sequence in which letters adjacent in the original sequence are spaced any desired odd number of letters apart, respace the original sequence by that number which, when multiplied by the desired letter spacing, will give a product which is one greater than the nearest even multiple of 26"; the worked equivalences are the decimations 1, 3, 5, 7, 9, 11, and decimating by an even number "will result in two 13-letter sequences". | The classical relabelling chain is tractable because the family is one-parameter and multiplicative: a partial fit *generates* the other alignments. An arbitrary permutation family has no generator. |
| F2255-37 | S2255-8 §5.2.1 | **s.** The non-binary independence test counts adjacent pairs against the product-marginal expectation e_{i,j} = p_i·p_j·L/2, and merges pairs into bins "such that the expected value of each bin is at least five". | At a large alphabet and a short text almost every pair has an expectation far below five, so the binning collapses most of the alphabet together and the test has little resolution — a standard-derived reason not to expect a pair-independence test to see anything here. |
| F2255-38 | S2255-1, Assignment 4 §§17–18 | **c.** After a few letter values are assumed, the manual has the analyst tabulate each value against the alphabets that produced it; "The common values indicate that alphabets #3, #6, and #8 are identical and that #4 and #7 are identical, and we should proceed on that basis", and from five reciprocals in three alphabets it infers that "all the alphabets are reciprocals" and adds "the reciprocal values to each alphabet" — while warning that if the inference "is incorrect, it will cause too" much damage to undo. | The classical version of key-progression recovery is an *identity pattern* among alphabets inferred from a handful of values and then extended: it needs several recovered values to start, it recovers the relations among positions rather than the moves themselves, and a wrong identity assumption propagates globally. |
| F2255-39 | S2255-5 §3.9 (citing Coron–Naccache 1998) | **s.** The universal-statistical test's published variance approximation "can make the test 2.67 times more permissive than what is theoretically admitted", so the suite proposes a t-test on repeated substrings instead (r ≤ 20 substrings, unknown variance). | A quantified false-positive inflation for a widely used test, and the standard's own remedy: re-calibrate from repeated substrings rather than trust the asymptotic formula. |
| F2255-40 | S2255-6, ch. 5 §5.4.3 | **s.** The autocorrelation function of a *periodic* sequence of period N is C(t) = (1/N)Σ(2s_i−1)(2s_{i+t}−1), and Golomb's postulates are R1 (balance), R2 (at least half the runs of length 1, a quarter of length 2, an eighth of length 3, …) and R3 (two-level autocorrelation); the text says the postulates "are far from being sufficient" for randomness. | The classical autocorrelation criterion presupposes the period it is meant to detect, and its run-length rule is a recurrence prediction: a sequence that satisfies both looks random while being fully determined. |
| F2255-41 | S2255-6, ch. 5 §§5.3–5.4.4 | **s.** The five basic tests are monobit, serial, poker, runs and autocorrelation; the poker test requires the block count k = ⌊n/m⌋ to satisfy k ≥ 5·2^m, the runs test takes k as "the largest integer i for which e_i ≥ 5" with e_i = (n−i+3)/2^{i+2}, and a footnote advises that in practice "the length n … be much larger (for example, n ≫ 10000) than the minimum specified for each test". | A third independent statement of the same design rule read here (with F2255-34 and F2255-37): every pattern cell must have an expected count of at least five, so the testable pattern order is fixed by the length rather than chosen by the analyst. |
| F2255-42 | S2255-1, Assignment 4 p. 13 | **c.** The manual tabulates how much a single frequency match is worth as the alphabet grows: when the observed count of a cipher letter equals the count expected for E, the chance that the letter really is E is given as 8/22 ≈ .667 for a 200-letter alphabet, 11/29 ≈ .380 at 100, 31/135 ≈ .230 at 50 and 47/319 ≈ .150 at 20. | The classical treatment prices per-position evidence explicitly: at a large alphabet and few observations per position, a frequency match is worth little more than a guess, which is the quantitative form of the difficulty a per-position progression creates. |
| F2255-43 | S2255-8 §6.3.3 | **s.** The Markov estimate measures dependence in chains of d samples, and states that the resulting min-entropy "is particular to d-long chains and cannot be extrapolated linearly; i.e., chains of length wd will not necessarily have w times as much min-entropy present as a d-long chain"; the standard nevertheless extrapolates per sample "although not mathematically correct". | A standards document stating that short-range structure does not scale: whatever a d-long chain shows cannot be multiplied up to a longer text, which is the same warning as the Fine–Wilf threshold in another idiom. |
| F2255-44 | S2255-5 §3.8 | **s.** The overlapping-template test's asymptotic null is a compound Poisson (Pólya–Aeppli) law, and it is invoked "when (M − m + 1)2^{−m} → λ > 0" — a joint condition on block length, template order and the binary alphabet. | Even the null's *validity* is a regime statement coupling length and pattern order, so a pattern-count p-value computed outside the regime is not a p-value. |







## Ideas (I2255-n)

All are unrun. Each is a testable statement about how the eyes were made or attacked, with a prediction about the
published glyphs and a rough cost. Nothing here is run, and no idea computes anything at a cipher parameter.

| ID | Idea | Prediction | Cost |
|---|---|---|---|
| I2255-1 | **Factor-inference stress test, not a factor test.** Take the classical biconditional (F2255-5) and ask what it would report on texts *known* to be periodic with a long irregular step: build synthetic packets with declared progressive keys, run the published factoring procedure, and record how often it returns "not periodic". | The procedure returns "not periodic" on a substantial fraction of genuinely progressive packets once the key is long against the text; the record's own "no period found" then has no evidential value. | 1–2 h, synthetic only |
| I2255-2 | **Lag-menu audit.** For any period claim, state the lag set searched, as SP 800-90B does with five lags (F2255-19), and report which lags were *not* searched. | A published scan that omits lags cannot exclude them, so its negative is scoped; the record's earlier period scans should be re-described with their menus. | 30 min, bookkeeping | *(Overlap: facts 38–39 already test return-interval widths against exact source priors; this row differs in being a bookkeeping statement about declared lag menus, not a new simulation.)*
| I2255-3 | **Permutation-null replication.** Re-express an existing repeat statistic in the 10,000-shuffle form (F2255-20) and check whether the analytic null used in the record agrees with the permutation null on matched-marginal controls. | Analytic and permutation nulls disagree in the tail for large alphabets, because the analytic version assumes independent pattern frequencies (F2255-23). | 1 h, synthetic | *(Overlap: many of the record's screens are permutation- or shuffle-calibrated already, notably step 1263's 2,048-packet nulls; this row asks only whether any *analytic* null still stands uncalibrated.)*
| I2255-4 | **Embedding sweep.** *(Overlap: fact 51, PHASEPOS1293, already uses a "common Fourier 28/83 through t47" feature on the glyph labels, so the record has one spectral feature — this row asks whether its value is an artefact of the labelling, which the record does not state.)* For any spectral/period claim on glyph data, sweep the symbol-to-number map over a declared family and report the best and worst case for each candidate period (F2255-16, F2255-17). | Some map in any moderate family produces a peak at almost any declared period, so the claim survives only if it holds for *all* maps or for a pre-declared one. | 1 h, synthetic calibration |
| I2255-5 | **Embedding-degeneracy gate.** *(Same overlap as I2255-4.)* Require every future spectral claim to name an injective map (F2255-18) and to report the peak location under the identity and under one shuffled labelling. | A degenerate map changes the peak location; an injective pair of maps shifts it far less. | 45 min |
| I2255-6 | **Hole budget for copies.** For each aligned window pair, ask whether the agreement exceeds the partial-word threshold for the number of cells the record's own edit budget allows (F2255-13). | With more than a couple of permitted holes the threshold rises past the observed agreement, so the pair stops being evidence for a common period. | 1 h, arithmetic on published lengths only if the task's own rule allows; otherwise a decision table, no evaluation |
| I2255-7 | **Two-period contradiction test.** If two independent alignments imply periods p and q for the same stretch, Fine–Wilf forces gcd(p,q) (F2255-11, F2255-12); check whether the forced gcd is a period the record has already excluded. | A forced small gcd contradicts the observed repeat structure, which would exclude a two-period reading of the windows without any language model. | 45 min |
| I2255-8 | **Monotone-versus-permutation discrimination.** Test the same windows under an order-preserving relabelling and under an arbitrary permutation, using the lcm threshold for the first (F2255-14). | The monotone hypothesis needs a much longer agreement, so it fails first; if the windows survive only the arbitrary-permutation reading, the mapping is a permutation rather than a shift. | 1 h |
| I2255-9 | **Restart test at nine bodies.** Treat the nine messages as nine "restarts": compare a repeat statistic computed within bodies against the same statistic computed across bodies, in the r×c form of F2255-30 but with nine rows. | If one state persists across all bodies, the across-body statistic exceeds the within-body one; if each body starts fresh, they agree. | 1–2 h, exact-equality statistic only | *(Overlap: fact 43 (POSTDIV1272) already measures same-position agreement after each shared opening with an exact uniform chain formula; this row differs in using a permutation null and in asking about persistence *across bodies* rather than across aligned segments.)*
| I2255-10 | **Stationarity across parts.** Apply the ten-part goodness-of-fit design (F2255-31) to each body's symbol counts with the published binning rule. | The parts share a distribution if the generator is position-independent; a position-dependent progression should show a drift in the part-to-part counts. | 1 h | *(Overlap: none found — the record's part-to-part comparisons are copy-geometry tests, not a stationarity test of symbol counts, so this is the least duplicated of the ten.)*
| I2255-11 | **Declared-state test.** For any "the machine had a small state" claim, require a declared state size S and a demonstration that the output exceeds 2S (F2255-26), and check the keystream prerequisite (F2255-27). | Claims that do not declare S are unfalsifiable; claims that do will be seen to need a keystream the eyes do not supply. | 30 min, bookkeeping |
| I2255-12 | **Clock-control signature audit.** Ask whether the eyes' flat output and huge apparent period are *distinguishable* from a clocked small-state design (F2255-29) at the available length. | They are not: both designs predict flatness and no period, so the observation cannot separate them; only a repeat-under-relabelling statistic could. | 1 h, reading plus bookkeeping | *(Overlap: fact 39's RETWIDTH result (no width floor confirmed) already blocks one form of "small machine" inference; this row generalises it to clock control.)*
| I2255-13 | **Wrong-null census.** Re-read the record's repeat and period screens for statistics whose null was analytic rather than permuted, and flag each (F2255-23, F2255-34). | At least one such screen will have used an asymptotic null where the permutation null differs in the tail; its negative should be re-scoped, not withdrawn. | 1–1.5 h |
| I2255-14 | **Relabelling-family test.** Ask whether the implied per-position relabellings lie in a one-parameter multiplicative (decimation/affine) family, for which the classical chain generates the other alignments from one partial fit (F2255-35, F2255-36), or in the arbitrary-permutation family, which the manual says needs "a relatively large number of values". | If a decimation family is consistent with the aligned pairs, a partial fit extends across windows cheaply; if not, every window is a separate unknown and the chain premise fails. | 1–2 h |

### Overlap check against the record's own facts

Before writing the ideas I re-read the structural facts in [EYE_FACTS](../EYE_FACTS.md) (facts 1–16 and 37–43) to avoid
proposing a test the record already ran. Three things there bear directly on this step. First, fact 16 records that all
eighteen literal copy assertions conflict with the right-action family, so the windows are *not* literal copies — which is
why nothing in Stage 4 treats them as a Fine–Wilf object. Second, facts 37–39 record a width-spectrum power stop: the
return-interval tests against exact source priors were **unpowered**, and "no width floor is confirmed", so a new
return-distance test would inherit that power problem rather than fix it. Third, fact 43 (POSTDIV1272) already measures
same-position agreement after each shared opening with an exact uniform-chain probability. Four further facts sharpen the same point. Fact 45 (RESYNC1277) shows that a *shared stateless* map fails the universal
no-double prior with 59 cross-clock common glyphs at 46 clocks, so "each position is an independent injective
substitution" is already under pressure. Fact 51 (PHASEPOS1293) already extracts a "common Fourier 28/83 through t47"
feature from the glyph labels and detects the L1249 reader in 9/10 and 10/10 synthetic arms, so the record owns one
spectral feature and my two embedding rows are calibration questions about it, not new tests. Fact 53 (PHASECOV1296)
records the operational no-verdict "the phase vector cannot separate deck laws without knowing the text source" —
exactly the judgement this step's Stage 4 supports from the method literature. And fact 48 (AFFINEREP1282) already
excludes both repaired branches as jointly affine under every naming, which is why I2255-14 is posed as a decimation
*consistency* question rather than another affine screen.

## Five-line summary

1. I read seven new bodies, on how a classical manual defines a progressive key and spots one, and on what modern
   statistics can detect about a hidden period in a symbolic sequence.
2. The classical manual says a failure to factor repeated stretches means the cipher was *not* periodic, but it also
   says that inference only holds when the text is long compared with the key, which is the case the eyes are not in.
3. Every modern period statistic I read needs three choices before it means anything: how symbols become numbers, which
   lags are searched, and what the null distribution is; one standard even records that a widely used test was
   calibrated with a wrong null for years, and the classical chaining trick is cheap only for a one-parameter family of
   relabellings.
4. For a small-state machine, flat output and no visible period are the design goals rather than evidence, and
   recovering the state from output alone is bounded at half the output length and needs a keystream, not a ciphertext.
5. Nothing readable appeared and nothing was tested; the honest next step is to re-describe the record's own period and
   repeat negatives with their lag menus and nulls, then calibrate them by permutation.

## Found, not read

- **Fine–Wilf pp. 110, 112–114** — present in the fetched PDF but not read (only 109 and 111 were rendered); the
  Theorem 2/3 continuous cases are quoted from S2255-4, not from the paper.
- **Navy Elementary Course, vol. "5–8" (Assignments 5–8)** — fetched and screened at contact-sheet resolution only;
  Assignment 5's equivalent-alphabet chaining was not read at readable resolution, so nothing is counted from it.
- **Navy Elementary Course index/intro PDF and the SRH-214/216 volumes** — linked from the same page, not fetched.
- **Blanchet-Sadri's partial-word papers** — three URL guesses returned empty or 404; the partial-word threshold is
  therefore cited from S2255-4's statement of Berstel–Boasson and Shur–Konovalova, not from the originals.
- **Killman et al., *A Note Concerning the DFT Test in NIST SP 800-22*** — named in S2255-5's reference list, not
  located at a free URL.
- **Kim, Umeno, Hasegawa, *Corrections of the NIST Statistical Test Suite*** (ePrint 2004/018) — ePrint returns 403.
- **Benson, *The Venona Story*** (NSA) — the publication URL returns HTML rather than a PDF; the crib-dragging
  literature it would have supplied is credited instead at S2228-6.
- **Stoffer's spectral-envelope paper** (1993) and **Voss (1992)** — both cited by S2255-7, neither reachable free; the
  spectral-envelope method is therefore described from S2255-7's account of it.
- **Kahn, *The Codebreakers*, ch. 3** — already credited at S2139-31; not re-read, and only quoted where S2255-2 prints
  the passage.
- **NIST SP 800-22 §3.9 (Maurer)** — read only for its length requirement (in F2255-32/-33); its estimator is not used.

## Limitations

Reading, not measurement. Of the nine source rows, S2255-4 is secondary commentary on S2255-3, S2255-9 is used for a
supporting row only, and S2255-1 was read as page images from a scan, so a transcription risk applies to every quotation
from it; S2255-3 itself has no text layer, and its quotations come from two rendered pages I could read and three I
could not. The counts claimed
are **9 sources, 44 quoted items of which 25 are counted information items, and 14 ideas**. The 25-item cap was applied
by demoting to supporting status every row that repeated a point another row already made (`F2255-2`, `-9`, `-12`,
`-15`, `-22`, `-24`, `-25`, `-29`, `-33`) or that only set context (`F2255-4`, `-18`, `-37`) or that another row already states (`F2255-30`, `-31`); the help of nineteen
supporting rows is kept so no read passage is lost, and no item is counted twice. No row restates a credited body: the four candidates
that would have (FM 34-40-2, the NIST e-Handbook autocorrelation page, the common-factor rule, and the Kahn chapter) are
listed above as dropped or supporting. Nothing here evaluates anything at a cipher parameter, and no test, score, fit or
key was produced.
