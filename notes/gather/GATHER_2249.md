# Step 2249 · Plaintext scoring and short-text language identification: what published calibration says a read judge can and cannot decide

Reading only, lane 2. Nothing was fitted, decoded, scored or measured on the eyes; no Eye input file was
read, hashed or searched, and no cipher was run. The only arithmetic is on published acceptance criteria
(one χ² cell-count condition and one index-of-coincidence condition), and it is labelled **arithmetic**.
Two public texts were converted with a locally installed OCR package because their PDFs carry no text
layer; both are journal or conference papers, and the conversions stay in ignored `generated/`.

Clock started with `date -u` at **2026-12-02 07:49:24 UTC**. Final counts: **8 new sources, 25 information
items, 5 ideas**; eight further bodies named by the task or met in it are already credited in the record and
earn no source, and five named works were not obtained (two lending-only, two paywalled, one with no public
copy found). Reading and writing minutes are split at the end.

## Answer in brief

**The record's decide-the-read question has a published answer, and the answer is that the easy null is not
the interesting one.** Published scoring calibration is overwhelmingly calibration against **uniform
noise**. On that null the classical statistics are excellent and their length requirement is modest: at
strings of 1,024 characters Ganesan and Sherman's five statistics all reached **perfect power** at every
critical level from 0.1 to 0.0001, and by 64 characters the likelihood-ratio statistic is already above
0.999 at 0.1 (F2249-4). Our decode is 1,027 glyphs, so *"is this uniform noise?"* is a question a 1994 statistic
answers without difficulty. That is not the question the record needs answered. The record's null is a
**word salad that keeps the letter frequencies and the no-double rule** — a structured non-prose string —
and no source read here publishes a power curve against that null at any length. The only measurement at our
length is the record's own, and it is not encouraging: 30/32 real English controls kept, but 14/32 and 13/32
word-chain salads also accepted (`notes/SALAD_JUDGE_20261105.md`).

**At short lengths the ordering of the statistics reverses, and the index of coincidence is the weakest, not
the strongest.** Ganesan and Sherman measure, for English against uniform noise, a power at 16 characters
and critical level 0.1 of **0.0477 for the IC** against **0.9350 for χ²**, **0.9009 for the Sinkov/log-
likelihood statistic** and **0.9462 for the likelihood-ratio ML** (F2249-3). At 32 characters the IC is
still only **0.3168** at 0.1 while ML is **0.9991**. The IC only becomes usable when its Poisson/normal
approximation is licensed, which at a 27-letter alphabet requires **N ≥ 86 bigrams**, and the authors say in
terms that they "do not recommend using a standard normal interpretation of IC* for short strings"
(F2249-6). So a judge built on coincidence counting is the one that fails first, exactly where the record's
salad contrast lives.

**The published length curves for language identification are much more pessimistic than the cryptanalytic
ones, and they are the right comparator for a short decode.** Cavnar and Trenkle get 92.9% over fourteen USENET language groups
at a **≤300-character** article with a 100-entry profile and 98.6% at 300 entries (F2249-7); they never test
below 300 characters. Vatanen, Väyrynen and Virpioja, working at 281 languages on the UDHR, drop
to **62.8% for 5–9 characters** and **77.8% averaged over 5–21 characters** with the best smoothing, and
**52.0% / 70.6%** with Laplace (F2249-9). The survey figure for 5–9 characters over 281 languages is the same
62.8%, for 10 characters over 27 languages 72%, and for **35 characters over 285 languages a 95% F-score**
(F2249-10). Finnish in the Vatanen table is one of the better-served languages — precision 80.2% (short) and
91.7% (all), recall 83.1% and 92.5% — while the commercial API on the same rows scores 42.8/61.8 and
28.8/56.9 (F2249-11). Short-text language identification is, in that paper's own words, "not a solved
problem".

**Three failure modes are published with numbers, and each one maps onto a way the record's judges have
already failed.** (i) *Smoothing*: additive smoothing peaks at 3-grams and then collapses, and the smoothing choice alone
moves short-length accuracy from 52.0% to 62.8% (F2249-9); Jurafsky and Martin show add-one moving a single count
from 608 to 238 and a discount from 0.39 to 0.10 — "too much probability mass is moved to all the zeros"
(F2249-14). (ii) *Open versus closed set*: constraining TextCat to five languages gives 0.90, while the same
tool unconstrained gives **0.654**, and a forced-choice classifier with no "unknown" output "may be
arbitrary and unpredictable" on unseen input (F2249-12, F2249-13). (iii) *Book and domain*: Baldwin and Lui
find Fµ grows pseudo-logarithmically with document length, but also that their cleanest long-document set
gets **worse** as documents get longer because long documents are contaminated (F2249-8), and the survey
records that thresholds and results "do not trivially generalize across domains" (F2249-13).

**Two classical null calibrations do not survive our parameter values, and one does.** *Arithmetic* on
published criteria: the χ² rule that every expected cell count be at least 5, at an 83-symbol alphabet,
needs about **34,445 bigrams** (5 × 83²), which is 33.5 times our 1,027-glyph decode — so the standard χ²
significance test is simply not licensed here, and any p-value quoted from it would be an extrapolation.
The IC's normal approximation needs μ = N(N−1)/(2·83²) ≥ 5, i.e. **N ≥ 263**, which 1,027 clears; so the
IC null is available, but only for the hypothesis it was calibrated against (uniform noise), not for a
frequency-matched salad (F2249-25). The 27-letter numbers in the sources (86 and 61) are the same formulas
at m = 27 and must not be quoted for 83.

**What a judge for a 1,027-glyph decode would have to demonstrate.** From the sources read: (1) an explicit
**reject** output with a threshold calibrated on held-out material, not a forced choice among candidates
(F2249-13, F2249-20); (2) **power measured at the actual length and the actual alphabet**, with the
statistic's approximation condition checked rather than assumed (F2249-2, F2249-6, F2249-25); (3) a null
that is **structured non-prose matched on letter frequencies and on repeats**, not uniform noise, because
that is the only null on which the published curves are silent (F2249-2, F2249-3); (4) a **held-out corpus
split with the threshold fixed before the test string is seen**, since perplexity is only comparable at
fixed vocabulary and improves "artificially" if the test set is reused (F2249-14, F2249-15); (5) a stated
**asymmetry** between the cost of accepting a salad and the cost of rejecting real prose, because the choice
of which error to minimise changes which of the two hypothesis tests is appropriate (F2249-5); and (6) a
**length ladder** showing where its decision stabilises, since every short-text source here reports accuracy
still climbing at the top of its range (F2249-7, F2249-9, F2249-10).

### Family-by-family calibration status

The task asked which scoring families have published calibration, failure modes and length requirements. The
short answer, family by family, from the sources read:

| Family | Published calibration against a null? | Length requirement stated | Published failure mode |
| --- | --- | --- | --- |
| Index of coincidence | **yes, but only vs uniform noise** (Poisson/normal form, Good via Ganesan–Sherman) | N ≥ 86 bigrams at m = 27 for the normal form; N ≪ m²/12 for the Poisson form | power 0.0477 at n = 16, 0.3168 at n = 32; collapses to 0.0001 at 10% character noise (F2249-3, F2249-4, F2249-6) |
| χ² goodness of fit | **yes, vs a known base model**; empirically the normalisation is wrong outside 128–1024 | expected count ≥5 per cell — about 34,445 bigrams at m = 83 (F2249-25) | means leave [−5,5] outside 128–1024 even on the base language; "use experimentally-determined thresholds" (F2249-24) |
| Character n-gram log-likelihood with smoothing | **no null calibration published**; accuracy and power curves only | 5–9 chars 62.8%, 5–21 chars 77.8% at 281 languages; 95% F at 35 chars at 285 languages | additive smoothing collapses beyond 3-grams; smoothing choice worth 10 points (F2249-9, F2249-10, F2249-14) |
| Word-list / dictionary coverage | **no false-positive rate published**; used as a hard prune in practice | requires word boundaries, which "are not language-independent tasks" (F2249-23) | the record's own OOV ceiling accepted 512/512 nulls (Stage 0) |
| Hidden Markov / confidence accumulators | **yes, an explicit accept rule with a fitted threshold** (Elworthy) | decisions usually within ~10 words; accuracy 71.6% ungated vs 94.2% gated at one token, with abstention (F2249-20) | threshold chosen empirically, "no sounder theoretical basis" (F2249-20) |
| Annealing / beam objective over an LM | **no**; only recovery error against known solutions | 4.1% SER at 32 letters with a 6-gram vs 38.3% for exact 3-gram; failure near 2 observations per symbol | reported on solved ciphers only; no null in which a correctly-scoring non-message is accepted (Stage 4) |

## Stage 0 · What the judge is being asked to do, and where lane 1's corner starts

The record holds 1,027 body glyphs in nine bodies of 98, 102, 117, 101, 136, 123, 118, 119 and 113
characters (`EYE_FACTS` 1), and after the framing glyph is removed the coordinates are zero-based in that
1,027-cell frame (`EYE_FACTS`, header). A judge for a decode would be asked one question and two sub-
questions: *given a candidate 1,027-glyph plaintext, is it a message in English or Finnish at all*, and if
so, *is it this language rather than the other*, and *what is the probability that a string of the same
statistics but no message would be accepted?* The record does not currently have such a judge: seven
calibration attempts end in `READABILITY_FAILS`, `A30_RULE_FAILS` or a refusal to adopt, and the Finnish grid
is degenerate rather than mis-tuned — all 54 eligible points of 1,134 give the same acceptance vector
(`GATHER_2242`, F2242-26/-27). Later gates sidestep the clause by grading their nulls as *keyless* rather
than *unreadable* (F2242-26), so "no readable text appeared" in those rows is a structural statement, not a
readability measurement. `GATHER_2246` sharpens the contrast in a different direction: it settles which
per-letter *rules* survive ("nothing readable appeared, because nothing was decrypted") and never asks how a
surviving rule's output would be recognised as text if one appeared. So the contrast is real but unmeasured:
the record knows what a salad would be made of, and not how to tell one from a message.

Two scalar fields in the receipts put a number on that gap, without opening any Eye input. The 1042 judge
closes with `adoption False`, `status LOW_POWER_EN_FI_UNRESOLVED`, `eye_access 0` and `heldout_scores 0`
(`results/salad_judge_1042_20261105/CLOSE1042.json`). The Finnish v4 diagnostics record
`all_eligible_acceptance_vectors_identical True` and, for the best grid *even with natural text disregarded*,
**65 word-salad strings accepted against 0 of the natural classes** attempted, with
`mandatory_nulls_pass False` (`results/finnish_readability_v4_20261102/DIAGNOSTICS.json`). A judge whose
only non-degenerate setting accepts salads and rejects prose is not a mis-tuned judge; it is a judge whose
feature family does not separate the two classes, which is exactly the distinction F2249-24 draws between an
empirical threshold and an asymptotic one.

The one judge in the record that specified an operating point at all did so in the form this step's sources
recommend: a frozen 4-gram log-probability floor plus an out-of-vocabulary character ceiling, thresholds set
as the envelope of 384 real calibration packets, and a mandatory held-out test of **≤1% false rejection
(≤5/512) with ≤1/512 false acceptance** (`results/small_key_gate_20261102/READABILITY.md`). It then failed,
and the receipt shows *why* in a way the summary "READABILITY_FAILS" hides: at 27 letters, REAL packets were
rejected **3/512 (0.59%)**, which passes, while NONE packets were accepted **512/512**, which is the maximum
possible failure; and the two classes' feature ranges overlap almost completely — 4-gram score REAL
[−2264.93, −1551.70] against NONE [−1687.35, −1430.00], OOV characters REAL 286–661 (median 473) against NONE
284–625 (median 471) (`results/small_key_gate_20261102/HELDOUT.json`). The null scores *higher* than the
bottom of the real distribution. That is the published-sounding operating point and the published-looking
features producing a degenerate operating characteristic — the exact situation F2249-8 and F2249-9 predict
for a 1,027-character, 27-symbol problem.

The record's newest judge supplies the number the literature does not, and it is worth stating exactly
because it is measured at our length. Step 1042 scored single 110-, 300- and 1,027-character strings against
seven salad families — internal word shuffle, empirical word bigram and trigram chains, a character order-5
table, a beam search on that table, mixed word lists and numerals, and permuted sentence units
(`notes/SALAD_JUDGE_20261105.md`). At 1,027 characters its selected English rule retains **30/32** real
controls while accepting **14/32 word-bigram and 13/32 word-trigram salads**; the Finnish rule retains
**10/32** real controls and accepts 2/32 of each word-Markov class. So the record's own best operating point
is roughly **94% true accept at 41–44% false accept** in English, and a rule that rejects two thirds of real
Finnish. Against a 1% false-accept requirement that is a factor of forty away, which is the gap the ideas
below are aimed at.

The boundary with lane 1 is the difference between a **feature** and a **threshold**. Lane 1's corner is the
Finnish letter, digraph and geminate frequency table: the numbers p(ä), p(ai), p(kk) and their English
counterparts. This step does not compile, estimate or quote any such frequency, and it deliberately does not
use the Eye glyph histogram. What it reads is the layer above: given a frequency table, a no-double
constraint and a length, what accept/reject performance has been *published* for the statistics that consume
them, at what length, and against which null. A judge is therefore a claim of the form "at n = 1,027 and
m = 83, statistic T separates prose from null N with false-accept rate α and power 1−β", and every one of
those five symbols has to be supplied by a source or measured. Lane 1 can supply the frequency table; this
step's sources supply what is known about T, n, α and β; neither supplies N for the record's salad, which is
the gap the answer above names.

## Stage 1 · The classical statistical half is already in the record

The three named classical works are, in this record, either read or unobtainable:

* **Friedman, *The Index of Coincidence and Its Applications in Cryptanalysis*** is already a credited body
  at **S2214-14**, read from the Aegean 1987 printing of the 1922/1935 text, and its length statements are
  already extracted: 26 letters do not all appear in a monoalphabet "until the total number of letters is
  about 500", a 125-letter message is "sufficiently long to give reliable information", and a worked
  alignment gives 86 coincidences of 1,253 possible (index .068) against an expected .060 (F2214-29, -30).
  This step re-opened the work in the War Department printing (archive.org `41761039080018`, the 1928
  revision of the 1922 paper) only to check the modern constants, and found the already-quoted index
  definition — Friedman's index is a signed fit measure, not the modern probability — so it earns no source
  and no new item. The familiar .038/.066 pair appears in the same body as the ratio of actual to possible
  coincidences for an incorrect and a correct assumption; it is a restatement of F2214-28's definition, not
  a new calibration, and is not counted.
* **Sinkov, *Elementary Cryptanalysis*** is **not obtainable**. This is the third attempt in the record:
  GATHER_2136 logged the JSTOR chapter as inaccessible and the "PDF" as a contents sheet, GATHER_2139 and
  GATHER_2214 repeat the failure, and this step confirms two Internet Archive copies
  (`elementarycrypta0000unse`, `elementarycrypta0000hele`) are `access-restricted-item: true`. What Sinkov
  *says* about the statistic that carries his name is nevertheless recovered second-hand, and precisely,
  from a body that is read: Ganesan and Sherman state that Sinkov "neither explains the theoretical
  underpinnings of this intuitive statistic, characterizes its distribution, nor gives a decision
  procedure", does not explain how the distribution changes with length, and advises only to pick the
  highest score (F2249-1, quoting the 1993 guide's §2 — already credited as S2158-32, so the quotation is
  background and is not counted either).
* **Beker and Piper, *Cipher Systems*** is likewise unobtainable: the Internet Archive copy
  (`ciphersystems0000unse`) is lending-only. Its role is recorded only second-hand — it supplies the English
  bigram table Baldwin and Sherman used and a formula for estimating period from the IC (both noted in
  F2249-1's source). No statistic from it is quoted here.

The consequence for Stage 1 is therefore a statement of scope, not of mathematics: **the classical
statistics this step was sent to read have a published calibration, and that calibration is for the wrong
null.** Friedman's index and the χ²/IC family were built to answer "one alphabet or several" and "text or
random", not "text or frequency-matched salad". Their length statements (500 letters for a full monoalphabet,
125 for one alignment, 86 bigrams for the IC normal approximation at m = 27) are real and are quoted above,
but none of them is a false-positive rate against structured non-prose.

## Stage 2 · The cipher-scoring half is also already in the record

Ganesan and Sherman's 1993 guide is **S2158-32** (read, §§3–5 and 7–9) and the named homophonic paper,
Dhavare, Low and Stamp, is **S2136-17** (read, §4 and Figs. 13–16); Nuhn, Schamper and Ney 2013 and 2014 are
**S2151-3** and **S2151-4**, Ravi and Knight 2011 is **S2151-1**, and Kambhatla's 2018 neural-LM paper is
already counted at **S2132-39**. So Stage 2's named supply adds **one** new body: the *companion empirical
paper* to the 1993 guide, which the guide itself cites as "in preparation" and which is the only source here
that publishes power curves for these statistics at many lengths.

That paper is the load-bearing source of this step (S2249-1). Its design is what makes it usable as a
calibration: nine "languages" (four samples of real American English, two 1st-order Markov simulations of
them, uniform noise, a 0th-order letter model, and a repeating "er"), strings at lengths 2, 4, 8, …, 131,072
(2^1…2^17), **10,000 strings per length** for the power calculations, and a second experiment at fixed
lengths 16, 128 and 1,024 with 0–100% character substitution in 5% steps. Two things follow that no other
source here supplies. First, the **crossover**: χ², S and ML are already strong at 16 characters while the IC
is useless (F2249-3). Second, the **saturation**: by 1,024 characters every statistic is perfect against
uniform noise at every level tested (F2249-4), so above roughly a thousand characters the choice of
statistic stops mattering *for that null* — which is the opposite of what a reader might expect, and it is
why the record's problem cannot be "we need a better statistic".

The **missing** calibration is equally important and is stated plainly by its absence: the paper reports
power for 0th-order BCa against 1st-order BCa (i.e. exactly the "frequency-matched salad" contrast) by
reference to **Figure 16 and Table 4 of its technical report**, not in the journal text. The numbers for the
one null that matters are therefore *published elsewhere and not obtained here*; the sentence introducing
them is cut by the page break in the scan and the OCR continues into a different table. The tables are in
**Technical Report TR CS-93-03, UMBC, 28 September 1993, 48 pp** (preliminary version CS-TR-3036 /
UMIACS-TR-93-16, UMD, July 1993), neither of which this step could obtain: the author's public paper
directory does not carry them and the university repository search endpoint returned no record. That is a
genuine external gap, recorded rather than papered over, and it is the single most useful retrieval a later
step could make on this axis, because it is the only published power table against a *frequency-matched*
null.

## Stage 3 · Short-text language identification: the real length curves

This is where the new material is. Four bodies, one clear shape.

**The ceiling at 300 characters and above.** Cavnar and Trenkle's out-of-place method (n-grams of length 1–5,
top-ranked profile, sum of rank displacements) is the ancestor of most of the rest. Their language test uses
3,713 Usenet samples from fourteen language groups, 3,478 of them classified, split at **300 characters**: 1,421 at or below, 2,058 above.
Overall accuracy at profile lengths 100/200/300/400 is **92.9 / 97.6 / 98.6 / 98.3** for the short bin and
**97.2 / 99.5 / 99.8 / 99.8** for the long bin (F2249-7). Their own reading of this is deflating: the method
"works a little better for longer articles, but not quite as much as we expected", and adding profile
entries can *reduce* accuracy when an article carries a second language in its signature block. They never
test below 300 characters, so their curve says nothing about 5–50 glyphs.

**Below 300 characters the floor drops fast.** Vatanen et al. take 281 UDHR documents (median 11,095
characters), cut test strings of 5–21 characters *at arbitrary positions, not at word boundaries* — which is
the closest published analogue to a glyph decode with no spaces — and report 10-fold cross-validation with a
separate held-out part for parameter choice. Best results: absolute discounting with 5-grams, **62.8% for
5–9 characters** and **77.8% over 5–21**; the Cavnar–Trenkle ranking method 60.6 / 76.3; **Laplace 52.0 /
70.6** (F2249-9). The per-language table makes the same point in Finnish: precision 80.2% short / 91.7% all,
recall 83.1% / 92.5%, against a commercial API's 42.8 / 61.8 and 28.8 / 56.9 on the same rows (F2249-11).

**The survey numbers, which are the ones to quote for a 1,027-glyph string.** Jauhiainen, Lui, Zampieri,
Baldwin and Lindén collect the field: 62.8% at 5–9 characters over 281 languages (Vatanen), 72% at 10
characters over 27 languages (Russell and Lapalme), **95% F-score at 35 characters over 285 languages** for
the out-of-place method, which was nevertheless only fourth best once documents exceed 20 characters
(F2249-10). They also cite Mandl et al.: four different classifiers, all "substantially lower accuracy" at
25 characters than at 125 (F2249-10). For training, the common figure is ~50 KB per language with plateaus
between 100 KB and 1 MB, and Baldwin and Lui's breakdown shows that below 100 KB some languages are near
perfect and others very poor (F2249-12).

**Length helps monotonically, but not for the reason one wants.** Baldwin and Lui's WIKIPEDIA curve is
"pseudo-logarithmic" in document length and they conclude that performance on short documents is what
dominates the ranking of methods; but their EUROGOV curve *declines* with length because longer documents
are the ones contaminated by tables, numbers and a second language (F2249-8). The survey draws the matching
caution: results "do not trivially generalize across domains", and the UDHR and bible corpora used for the
short-text work are "relatively grammatical and well-formed" (F2249-13). A 1,027-glyph string is 300 times
shorter than the shortest document in the first dataset and 30 times longer than the shortest string in the
second; nothing in these curves was measured in that band.

## Stage 4 · Modern language-model scoring: what a held-out calibration looks like

Jurafsky and Martin give the reference form: train on 38 million words of Wall Street Journal, test on a
held-out 1.5 million-word set, and report perplexity **962 / 170 / 109** for unigram / bigram / trigram
(F2249-16). Three cautions in the same chapter matter more than the numbers. Perplexity "is only comparable
if they use identical vocabularies"; an improvement in perplexity "does not guarantee" an improvement on a
real task; and the test set should be run "once, or a very few number of times", because repeated tuning on
it is data contamination (F2249-15). The smoothing section gives a concrete failure: add-one moves the count
of "want to" from 608 to 238 and its discount from 0.39 to 0.10, "because too much probability mass is moved
to all the zeros", and add-k "still doesn't work well for language modeling" (F2249-14). For a per-letter
model over 83 symbols the number of unseen n-grams is vastly larger than for words, so this is the failure
mode most likely to bite a 1,027-glyph scorer.

**The worked example of scoring a decode with a held-out model is Nuhn et al. 2013 (already credited,
S2151-3), and its length curve is the one number this step wished to add and cannot count.** Their Figure 3
sweeps 1:1 substitution ciphers of 2, 4, 8, 16, 32, 64, 128 and 256 letters, 50 ciphers per length with 95%
confidence bars, and the text reports **4.1% symbol error at 32 letters** for a 6-gram beam search against
**38.3%** for an exact 3-gram solution (Nuhn et al. 2013, §6.1 and Fig. 3). That is a *recovery* curve, not a
*judging* curve: the score is used to rank hypotheses, and the paper reports no null in which a
correct-scoring non-message is accepted. The 2014 homophonic paper (also already credited, S2151-4) gives
the boundary in a different currency: Zodiac-408 has 408 positions and 54 types (7.55 observations per
symbol) and is solved; Beale part 2 has 762 positions and 182 types (4.18 per symbol) and is solved only
approximately (error below 5.4%, the truth pruned at 35 assignments); Beale parts 1 and 3, at 1.74 and 2.34
observations per symbol, produce "no reasonable decipherments". So the published failure boundary for
scoring-based recovery is around **two observations per symbol**, and our 1,027 glyphs over 83 symbols sit at
**12.4** — comfortably inside the regime where scoring works, which again says the difficulty is the null,
not the search.

## Stage 5 · Followed reference: an explicit confidence-based accept call

The most useful follow-on from Stages 3–4 is Elworthy's confidence-limit identifier, because it is the only
source here that publishes an *accept rule* rather than a ranking. Each token contributes a log-probability
to a per-language accumulator carrying a base value and a low/high range; the system decides when the leader
clears a fixed activation threshold **and** its lower bound exceeds the runner-up's upper bound, and
otherwise it can return a set of still-possible languages or nothing (F2249-20). The numbers show the
trade-off rather than a free lunch. Over **18 languages**, with 200 tokens of training data, the ungated
setting (threshold 0) gives accuracy **71.6 / 72.7 / 69.6 / 72.0 / 71.4%** on test files of 1, 5, 10, 20 and
all tokens, and is decisive on 88.0–100% of files. Raising the threshold to 14 lifts accuracy to
**94.2 / 99.6 / 99.1 / 100 / 98.2%** but drops decisiveness at one token to **49.8%**; threshold 10 sits
between, at 92.9% accuracy and 66.0% decisiveness on one token. Convergence "usually happens within about
10 words", with a longest run of 153 shape tokens, and the two activation thresholds (14 for shape tokens,
22 for words) were chosen by experiment — the author notes it would be better "to put this aspect of the
procedure on a sounder theoretical basis". The lesson for a judge is direct: a *more* trustworthy accept
call is bought by *refusing to call*, and the price is paid almost entirely at short input, which is exactly
where a truncated decode would sit.

## Sources

Every row was opened and read in this step. "Read" names the sections actually read. Nothing is counted
from a search-result snippet.

| ID | Source | Read | What the body reports |
| --- | --- | --- | --- |
| S2249-1 | [Ganesan and Sherman, *Statistical Techniques for Language Recognition: An Empirical Study Using Real and Simulated English*, Cryptologia 1994 (author revision 1994-06-30), 21 pp.](https://mdsoar.org/handle/11603/12834) · [DOI 10.13016/m2y6pw-pf7r](https://doi.org/10.13016/m2y6pw-pf7r) | full text (scanned; OCR), §§2–5, Tables 1–4, Figs. 1–15 | Five statistics (χ², ML, IND, S, IC) on nine "languages": four real English samples, two 1st-order simulations, uniform noise, a 0th-order letter model, "er" repeated. Lengths 2^1…2^17, 10,000 strings per length for power; second experiment at 16/128/1,024 characters with 0–100% character noise. Power tables at four critical levels. |
| S2249-2 | [Cavnar and Trenkle, *N-gram-based text categorization*, SDAIR-94](https://www.let.rug.nl/vannoord/TextCat/textcat.pdf) | full text, §§2–4, Tables 1–3 | Rank-profile ("out-of-place") distance over n-grams of length 1–5; 13-language Usenet test, 3,713 samples (3,478 classified), split at 300 characters, profile lengths 100–400. |
| S2249-3 | [Vatanen, Väyrynen and Virpioja, *Language Identification of Short Text Segments with N-gram Models*, LREC 2010](http://www.lrec-conf.org/proceedings/lrec2010/pdf/279_Paper.pdf) | full text, §§3–4, Tables 1–3 | 281 UDHR languages; test strings of 5–21 characters cut at arbitrary positions; 10-fold CV with a held-out part for parameter choice; naive-Bayes n-gram models with four smoothing families against the Cavnar–Trenkle ranking method; 50-language subset compared with a commercial API. |
| S2249-4 | [Jauhiainen, Lui, Zampieri, Baldwin and Lindén, *Automatic Language Identification in Texts: A Survey*, JAIR 67 (2019)](https://jair.org/index.php/jair/article/download/11675/26513) | §§5–7, §10.7, §10.10 | The field's length results collected in one place, with per-language and per-corpus caveats; training-data quantities; open-set/unknown-language handling. |
| S2249-5 | [Baldwin and Lui, *Language Identification: The Long and the Short of the Matter*, NAACL 2010](https://aclanthology.org/N10-1027.pdf) | full text, §§4–7, Figs. 2–3 | 42 classifiers (7 models × 2 tokenisations × 3 n-gram orders) over 10, 60 and 67 languages; Fµ by document-length bin; the EUORGOV reversal at long lengths. |
| S2249-6 | [Jurafsky and Martin, *Speech and Language Processing*, 3rd ed., ch. 3 (n-gram language models)](https://web.stanford.edu/~jurafsky/slp3/3.pdf) | §§3.2–3.7 | Training/dev/test discipline, perplexity, smoothing and interpolation, add-one's failure, perplexity's relation to cross-entropy. |
| S2249-7 | [Elworthy, *Language Identification With Confidence Limits*, arXiv cs/9907010 (1999)](https://arxiv.org/abs/cs/9907010) | full text, §§2–3, Tables 1–3 | Per-token log-probability accumulators with confidence ranges; explicit accept rule; 18 languages; accuracy and decisiveness by test-file length. |
| S2249-8 | [Lui and Baldwin, *langid.py: An Off-the-shelf Language Identification Tool*, ACL 2012 demo](https://aclanthology.org/P12-3005.pdf) | full text, §§3–5, Tables 1–3 | 97-language model; open-set versus constrained evaluation on two Twitter sets; the explicit statement that accuracy falls with input length. |

## Information

The comparison column relates each quoted result to the published Eye framing (1,027 glyphs, 83 observed
glyphs, no adjacent repeats, nine bodies with shared openings). Quoted numbers belong to their sources.

| ID | Source and locus | What the source establishes | Comparison to the record |
| --- | --- | --- | --- |
| F2249-1 | [S2249-1, §2](https://mdsoar.org/handle/11603/12834) | Sinkov's unigram score is a log-weight with **no stated distribution, no decision rule and no length law**; its bigram form is the log-likelihood of the base language and is a most-powerful test only for one known chain against uniform noise. The authors' own justification for their empirical paper is that asymptotic theory "says little, if anything, about the performance of test statistics on short strings (e.g. 4 to 100 characters) drawn from natural languages". | The classical cryptanalytic score the record would reach for first has never had a published accept/reject calibration. A judge cannot inherit one. |
| F2249-2 | [S2249-1, §3.3–3.4](https://mdsoar.org/handle/11603/12834) | Experiment 1 draws 10,000 strings at each length 2^1…2^17 from each of nine languages; Experiment 2 uses fixed lengths 16, 128 and 1,024 with independent character substitution at 0–100% in 5% steps. Power is estimated from those 10,000 draws, not from asymptotics. | Gives the sample sizes behind every number below; no comparable published design exists for a frequency-matched salad null. |
| F2249-3 | [S2249-1, Table 2, §4.1](https://mdsoar.org/handle/11603/12834) | Power to separate real English from **uniform noise**, n = 16, levels 0.1/0.01/0.001/0.0001: **χ² 0.9350/0.9183/0.9042/0.8914**; **ML 0.9462/0.8509/0.7338/0.6110**; **S 0.9009/0.8214/0.7433/0.6677**; **IND 0.3834/0.0839/0.0150/0.0024**; **IC 0.0477/0.0000/0.0000/0.0000**; ln Λ 0.7452/0.5790/0.5333/0.4536. | At 16 characters the coincidence statistic is barely above its nominal level while the other four work. Any judge that reads "flat histogram ⇒ not English" at short length is using the weakest available test. |
| F2249-4 | [S2249-1, Table 2 and §4.1](https://mdsoar.org/handle/11603/12834) | Same test at n = 32: ML 0.9991/0.9940/0.9804/0.9549; **IC only 0.3168/0.0002/0.0000/0.0000**. At n = 64 the likelihood statistics are 0.999 or better at every level. And "for each critical level and for all sufficiently long strings (n ≥ 1024), all statistics performed indistinguishably with perfect power." | Saturation: at our length, *against this null*, the statistic choice does not matter. The record's failure cannot be fixed by a better statistic. |
| F2249-5 | [S2249-1, §3.4, §4.3–4.4](https://mdsoar.org/handle/11603/12834) | With 10,000 draws per cell the paper reports observed power for two **opposite** questions, "English against noise" and "noise against English", and states that which test is appropriate depends on the application: a cryptanalyst recognising valid plaintext "will set the threshold on the basis of minimizing the chance of overlooking valid plaintext", while for the reverse problem "the cryptanalyst will pick a critical level that achieves a desired power". It adds that the choice "cannot be decided" from the power curves alone and depends on "the cryptanalyst's degree of belief". | Accept and reject are not symmetric. A judge quoted without its error asymmetry is not a judge. |
| F2249-6 | [S2249-1, §2 and §4.2](https://mdsoar.org/handle/11603/12834) | The IC's normal interpretation needs μ = N(N−1)/(2m²) ≥ 5 — at m = 27 that is **N ≥ 86 bigrams** — and the authors "do not recommend using a standard normal interpretation of IC* for short strings". The Poisson form is licensed only when N ≪ m²/12 ≈ 61 at m = 27. With 10% character noise at n = 128, the IC's power at level 0.0001 falls to **0.0001** while S stays at **0.9672**. | Noise destroys the IC first. A decode with transcription uncertainty cannot be graded by coincidence alone. |
| F2249-7 | [S2249-2, §4.1–4.2, Table 2](https://www.let.rug.nl/vannoord/TextCat/textcat.pdf) | 3,713 samples from fourteen USENET language groups, 3,478 classified, split at 300 characters (1,421 short, 2,058 long). Overall percent correct at profile lengths 100/200/300/400: **≤300 chars 92.9 / 97.6 / 98.6 / 98.3**; **>300 chars 97.2 / 99.5 / 99.8 / 99.8**. The authors' reading: "works a little better for longer articles, but not quite as much as we expected", and more profile entries can *lower* accuracy when a sample carries a second language. | A 300-character floor with 92.9% at the smallest profile. This is the best published performance at anything near our length, and it is a small closed set of Western European languages. |
| F2249-8 | [S2249-5, §7.3, Figs. 2–3](https://aclanthology.org/N10-1027.pdf) | 42 classifiers, 10-fold stratified CV. Fµ grows "pseudo-logarithmically" with test-document size on WIKIPEDIA, and short documents are "the dominating factor in the overall ranking of the different methods". But on EUROGOV, whose documents average 17,460 bytes, "Fµ drops off as the test documents get longer", attributed to contamination by second languages and extra-linguistic data. | Length is not monotonically good: past a point, contamination costs more than evidence gains. Our nine bodies share openings, which is a structural contamination of the same kind. |
| F2249-9 | [S2249-3, §3–4, Table 2](http://www.lrec-conf.org/proceedings/lrec2010/pdf/279_Paper.pdf) | 281 languages; test strings 5–21 characters cut at arbitrary positions; accuracy for short (5,7,9) and all lengths: **absolute discounting, 5-grams 62.8 / 77.8**; Katz 62.1 / 77.4; KN 60.2 / 76.9; modified KN 59.8 / 76.6; Cavnar–Trenkle ranking 60.6 / 76.3; **Lidstone 53.7 / 71.0**; **Laplace 52.0 / 70.6**. Additive smoothing "peaks at n = 3 and drops dramatically with longer n-grams". | A ten-point swing from the smoothing choice alone, at exactly the lengths where a salad would be judged. "Not a solved problem" is the paper's own conclusion for short text. |
| F2249-10 | [S2249-4, §6.6, §7.2, §10.7](https://jair.org/index.php/jair/article/download/11675/26513) | Collected length results: **62.8% at 5–9 characters over 281 languages** (Vatanen); **72% at 10 characters over 27 languages** (Russell and Lapalme); **95% F-score at 35 characters over 285 languages** for out-of-place, which is nevertheless fourth best once documents exceed 20 characters; Mandl et al.'s four classifiers all "substantially lower accuracy" at **25 characters than at 125**; and, at the other end, **99.8% average recall for 50-character sequences over 10 languages** (choosing among 13) once character 1–6-grams are combined with word features. | Two independent primary reports put a usable answer at 25–35 characters *for language choice among a fixed set*, which is a different question from "is this a message at all". The 50-character result shows the same length giving 99.8% or 62.8% depending on language count and on whether word features are available, so no single length threshold is meaningful without those two qualifiers. |
| F2249-11 | [S2249-3, Table 3](http://www.lrec-conf.org/proceedings/lrec2010/pdf/279_Paper.pdf) | Finnish row, columns P(short)/P(all)/R(short)/R(all): **80.2 / 91.7 / 83.1 / 92.5** for absolute discounting, against **42.8 / 61.8 / 28.8 / 56.9** for the commercial API on the same 50-language subset. | Finnish is among the well-served languages at 5–21 characters; the same table shows others far below. No Finnish frequency table is compiled or used here. |
| F2249-12 | [S2249-4, §7.2, §10.7](https://jair.org/index.php/jair/article/download/11675/26513) | Training-data guidance: ~50 KB per language is common, most learning curves "plateau somewhere around 100KB to 1MB", and below 100 KB "there are some languages where classification accuracy is near perfect, whereas there are others where it is very poor". The short-text systems were tested in a single domain each (bible, UDHR), and "LI results do not trivially generalize across domains"; UDHR and bible text is "relatively grammatical and well-formed". | A 1,027-glyph decode is one short, non-grammatical sample from an unknown domain. Nothing here licenses importing a UDHR-calibrated threshold. |
| F2249-13 | [S2249-4, §10.10](https://jair.org/index.php/jair/article/download/11675/26513) | Open-set problem: "classifiers without an 'unknown' facility are forced to pick a language for each document, and in the case of unseen languages, the choice may be arbitrary and unpredictable". Thresholding (global, per-language, or top-N comparison) is the standard fix; one-class SVMs reach F = 98.9 discriminating 10 languages. | A judge must be able to say "not a message". A forced choice among English and Finnish will always return one of them, however bad the input. |
| F2249-14 | [S2249-6, §3.6](https://web.stanford.edu/~jurafsky/slp3/3.pdf) | Add-one smoothing moves the bigram "want to" from 608 to 238 occurrences and its discount from 0.39 to 0.10, because "too much probability mass is moved to all the zeros"; add-k "still doesn't work well for language modeling", citing Gale and Church. | With 83 symbols the zero-probability mass is far larger than for a word vocabulary, so an unsmoothed or add-one per-letter LM will misprice exactly the rare transitions a decode needs. |
| F2249-15 | [S2249-6, §3.2–3.3](https://web.stanford.edu/~jurafsky/slp3/3.pdf) | Train on 38M words, test on a held-out 1.5M words; `perplexity 962 / 170 / 109` for unigram / bigram / trigram. "The perplexity of two language models is only comparable if they use identical vocabularies." An intrinsic perplexity gain "does not guarantee" an extrinsic gain. The model should be run on the test set "once, or a very few number of times", because repeated tuning is data contamination. | A held-out-book calibration is the minimum discipline; a threshold tuned by looking at the decode is contamination by the same definition. |
| F2249-16 | [S2249-6, §3.7](https://web.stanford.edu/~jurafsky/slp3/3.pdf) | Perplexity is 2^H where H is the per-token cross-entropy rate, so an LM score is a per-token bit cost and is comparable across models only at a fixed tokenisation and vocabulary. | Any claim that one decode "scores better than real text" must state the token unit — glyph, letter or word — or the comparison is meaningless. |
| F2249-17 | [S2249-1, §4.2, Fig. 12](https://mdsoar.org/handle/11603/12834) | At n = 1,024 with added character noise, the standard-deviation bars for S "first overlap at 65% added noise, whereas those for IC* first overlap at 80%"; at n = 128 and level 0.01, ML's power stays above 0.8 through 40% noise, exceeds 0.99 for 0–15%, and every statistic is below 0.5 for 70–100%. | Published noise tolerance, expressed as a fraction of characters corrupted. A decode with more than one character in six wrong is past the point where these tests separate anything. |
| F2249-18 | [S2249-1, §4.4](https://mdsoar.org/handle/11603/12834) | Cross-checks against practice are "pessimistic": Baldwin and Sherman's rule (|Ŝ| > 4 on about ten independent bigrams, a nominal level below 0.0001) worked "very well" in practice while the measured power of S at n = 8 and level 0.001 is 0.5256; Davies and Ganesan's password checker accepted 96.26% of random strings as noise while rejecting only 12.29% of English words. | Two real deployments calibrated on far less data than a 1,027-glyph decode, with thresholds set by experience rather than by a published power curve. |
| F2249-19 | [S2249-1, §4.4](https://mdsoar.org/handle/11603/12834) | For n < 128 the four real-English samples have "similar means for all statistics"; only for longer strings could the statistics distinguish them "on the basis of their means". | At our length the statistics can tell prose from noise but not one book from another; a per-book threshold is therefore not identifiable from the decode alone. |
| F2249-20 | [S2249-7, §2, §3, Tables 1–2](https://arxiv.org/abs/cs/9907010) | The decision rule: leader's accumulator must clear a fixed **activation threshold** and its **lower** confidence bound must exceed the runner-up's **upper** bound; otherwise the system continues, or returns the set of still-possible languages. Over **18 languages** with 200 training tokens, accuracy/decisiveness at 1, 5, 10, 20 and all test tokens is **71.6/72.7/69.6/72.0/71.4%** and 88.0/99.3/100/99.8/96.8% at threshold 0; **94.2/99.6/99.1/100/98.2%** and **49.8**/98.9/99.6/99.8/87.0% at threshold 14; 92.9/98.4/98.4/98.2/97.0% and 66.0/98.9/99.6/99.8/91.1% at threshold 10. Convergence usually within ~10 words (longest 153 shape tokens); thresholds 14 and 22 chosen experimentally. | The one published accept rule here, and it quantifies the cost: +22.6 accuracy points at one token costs 38.2 points of decisiveness. An abstaining judge is not free. |
| F2249-21 | [S2249-8, §5.3](https://aclanthology.org/P12-3005.pdf) | "The size of the input text is known to play a significant role in the accuracy of automatic language identification, with accuracy decreasing on shorter input documents (Cavnar and Trenkle, 1994; Sibun and Reynar, 1996; Baldwin and Lui, 2010)." | A 2012 restatement that all three primary length studies agree; it also names Sibun and Reynar as one of them, which is the closest this step can get to that body's numbers. |
| F2249-22 | [S2249-8, §5.3](https://aclanthology.org/P12-3005.pdf) | Constraining TextCat to the five languages actually present gives "overall accuracy of 0.90"; the same tool unconstrained scores **0.654**. The 97-language `langid.py` scores **0.94** on one Twitter set (6 languages) and **0.89** on the other (5 languages). | The single largest published accuracy term here is not length but candidate-set size: 0.90 → 0.654 from removing the constraint. A two-language judge is the easy case; "English, Finnish, or neither" is not. |
| F2249-23 | [S2249-4, §10.6](https://jair.org/index.php/jair/article/download/11675/26513) | Word-level and sentence-level tokenisation "are not language-independent tasks, and for some languages are substantially harder than others"; the word-level work reviewed "assumed that word tokenization can be carried out on the basis of whitespace". Dictionary and stop-word features inherit that assumption. | A 1,027-glyph decode with no separators cannot use the word-list or dictionary-coverage family at all unless a segmentation is assumed, and the assumption is itself part of the hypothesis being tested. Character n-grams and per-letter models are the only families here that do not need it. |
| F2249-24 | [S2249-1, §4.1](https://mdsoar.org/handle/11603/12834) | The normalized χ² is not usable as a standard normal even on its **own base language**: "the observed means of σχ² on BCa lie in the interval [−5,5] only for string lengths 128 ≤ n ≤ 1024", and "for long strings, the values of σχ² diverge for all languages"; the authors conclude it is "important to use experimentally-determined thresholds". | A χ²-based judge would be miscalibrated at 1,027 glyphs by the source's own measurement — just outside the window where the normalization held — and the recommended remedy is an empirical threshold from a matched simulation, not a table. |
| F2249-25 | **arithmetic** on [S2249-1, §2](https://mdsoar.org/handle/11603/12834) and [S2249-1, §4.2](https://mdsoar.org/handle/11603/12834) | The χ² condition that every expected cell count be ≥ 5, at m = 83, requires about 5·83² = **34,445** bigrams; the IC normal condition N(N−1) ≥ 10·83² gives **N ≥ 263** bigrams, and the Poisson form's N ≪ 83²/12 ≈ 574 condition is *not* satisfied at N = 1,026. | At 1,027 glyphs the χ² significance test is off by a factor 33 in length and cannot be used; the IC normal null is available (μ ≈ 76) but only for uniform noise. The 27-letter thresholds (86 and 61) do not transfer to 83. |

## Ideas

None of these was run. Each carries a prediction about a record claim and a rough cost; the prediction is
about published numbers or about the published glyphs, not about a fitted key.

| ID | Idea | Basis | Test design (not run) | Prediction | Cost |
| --- | --- | --- | --- | --- | --- |
| I2249-1 | **SALADNULL** — build the null the literature omits: a 0th-order generator with the exact 1,027-glyph histogram and the no-double rule enforced, plus a stronger 1st-order generator whose bigram table is the Eye's own. | F2249-3, F2249-22 | Generate 10,000 matched salads and 10,000 real-prose strings of 1,027 letters; compute χ², ML, S, IC and a smoothed 3-gram log-likelihood; report the ROC and the false-accept rate at 1% false-reject. | IC false-accepts ≥ 50% of frequency-matched salads; the 3-gram LM false-accepts < 5% only if its book-to-book threshold spread is smaller than the prose/salad gap. | 3–5 h |
| I2249-2 | **CELLCHECK** — decide, by simulation rather than by the asymptotic rule, whether any of the five classical statistics has a valid null at m = 83 and n = 1,027. | F2249-25 | Simulate the null distribution of each statistic under I2249-1's generators; compare the empirical 95th percentile with the χ²/IC asymptotic value; report the ratio. | The χ² asymptotic p-value is anti-conservative by at least an order of magnitude at m = 83, so any published p-value quoted from it is too small. | 2–4 h |
| I2249-3 | **REJECTTEST** — give the judge a third answer, "neither English nor Finnish", with per-language thresholds set on held-out books, and measure both error rates. | F2249-13, F2249-20 | Train on books A, set thresholds on books B, evaluate on books C plus 10,000 matched salads; report false-reject on prose and false-accept on salad separately. | No scalar threshold reaches 1% false-accept on matched salads without rejecting ≥ 10% of real prose; a confidence-based rule (Elworthy's) does better on false-reject but calls late. | 4–6 h |
| I2249-4 | **BOOKSPREAD** — measure whether the book, not the readability, dominates the score. | F2249-8, F2249-19 | Cross-validate a 3-gram LM over ten public books in each language; report the distribution of perplexity at 1,027 letters within a book and between books, and compare with the salad distribution. | The between-book spread of the true-prose score exceeds the prose/salad gap, so a single global threshold cannot be both sensitive and specific; the judge needs per-book normalisation. | 2–3 h |
| I2249-5 | **LADDER** — measure where the judge's decision stabilises as the decode is truncated. | F2249-10, F2249-3, F2249-4 | Run the best judge on truncations at 32, 64, 128, 256, 512 and 1,027 glyphs and report the accept/reject decision and its margin at each rung. | Below ~300 glyphs no statistic separates matched salads at a 1% false-accept rate; the decision becomes stable only above ~600. | 2 h |

## Duplicates and already-covered rows (no credit)

Checked against `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md` and all 118 files under
`notes/gather/`. Grep terms and hit counts are in `results/gather_2249_20261202/GREPS.md`.

| Body | Existing row | What this step re-read | Why no credit |
| --- | --- | --- | --- |
| Friedman, *The Index of Coincidence and Its Applications in Cryptanalysis* | **S2214-14** (F2214-28/-29/-30) | the index definition, the 500-letter and 125-letter length statements, the .068/.060 worked alignment, and the .038/.066 coincidence ratios | body already credited; a further section earns no source |
| Ganesan and Sherman, *Statistical Techniques for Language Recognition: An Introduction and Guide for Cryptanalysts* (1993) | **S2158-32** (F2158-44/-45) | §2's critique of Sinkov's statistic and §8.1's short-string advice | body already credited; the Sinkov critique is quoted as background only |
| Dhavare, Low and Stamp (2013), homophonic cryptanalysis | **S2136-17** | §4, Figs. 13–16 (type count versus text length) | body already credited |
| Nuhn, Schamper and Ney (2013), beam search | **S2151-3** | §6.1 and Fig. 3 (SER versus cipher length, 50 ciphers per length) | body already credited; the 4.1%/38.3% figure at length 32 is new to the ledger but not counted |
| Nuhn, Schamper and Ney (2014), improved homophonic decipherment | **S2151-4** | §6 (Beale 1/3 at 1.74 and 2.34 observations per symbol, no decipherment) | body already credited |
| Ravi and Knight (2011), Bayesian homophonic inference | **S2151-1** | Fig. 2's accuracy figures | body already credited |
| Kambhatla, Mansouri Bigvand and Sarkar (2018), neural-LM decipherment | **S2132-39** | Tables 2–3 (beam-size and length sweeps) | already counted at 2132 |
| Kullback, *Statistical Methods in Cryptanalysis* | **S2132-30** | the coincidence baseline | body already credited |

Two things worth recording about the duplicate check. First, **none** of the five families the task names
(Cavnar–Trenkle, Vatanen, Jauhiainen, Baldwin–Lui, Jurafsky–Martin) appears anywhere in the record: `cavnar`,
`vatanen`, `jauhiainen`, `elworthy` and `perplexity` all return zero filename hits, and `perplexity` appears
once, in an unrelated CIPHERTEXT-scoring note. Second, the word `sinkov` appears in nine gather notes and in
every case refers to an *access failure*, not a reading — which is why F2249-1's second-hand quotation of the
Sinkov critique is the record's first actual statement of what that statistic does not have.

## Found, not read

| Work | Why it is here | What the record can say |
| --- | --- | --- |
| Sinkov, *Elementary Cryptanalysis: A Mathematical Approach*, statistics chapters | Internet Archive copies `elementarycrypta0000unse` and `elementarycrypta0000hele` are `access-restricted-item: true`; JSTOR chapter access-limited (third attempt in the record) | Only the second-hand critique at F2249-1. No length statement from Sinkov is quoted. |
| Beker and Piper, *Cipher Systems: The Protection of Communications*, statistical chapters | Internet Archive copy `ciphersystems0000unse` is lending-only; no open copy found | Only the second-hand roles at F2249-1 (bigram table used by Baldwin and Sherman; period-from-IC formula). |
| Sibun and Reynar, *Language Identification: Examining the Issues* (SDAIR-96) | no public copy located: no OpenAlex record, no CiteSeerX copy, no repository or archive.org capture; publisher proceedings not open | F2249-21's 2012 restatement that this paper reports the length effect, and Elworthy's summary that the relative-entropy approach is "capable of over 90% accuracy for most languages" with confusions among Croatian, Serbian and Slovenian. No number is attributed to it directly. |
| Botha and Barnard (2012), *Factors that affect the accuracy of text-based language identification* (Computer Speech and Language) | Elsevier paywall; the same-titled 2007 conference paper and the 2008 thesis were not obtained | The survey's description at F2249-12 only. |
| Ganesan and Sherman, *Statistical techniques for language recognition: an empirical study using real and simulated English*, Technical Report TR CS-93-03 (UMBC, 28 Sept 1993, 48 pp) and CS-TR-3036/UMIACS-TR-93-16 (UMD, July 1993) | not in the author's public paper directory; repository search endpoints returned no record | Only its existence and the fact that it carries **Figure 16 and Table 4**, the 0th-order-versus-1st-order power table the Cryptologia version defers to. Its numbers are not quoted. |
| Forsyth and Savi-Naini (1993), *Automated cryptanalysis of substitution ciphers* | DOI only (10.1080/0161-119391868033), no open body; the 1986/1987 predecessors are equally closed | Nothing beyond the citation. The named Stage 2 slot is covered by the already-credited Nuhn and Dhavare bodies. |

A link collected but not opened earns nothing and is deliberately absent from this table.

## Timing

`date -u` samples behind the split: start **07:49:24**; Stage 0 record reads and the duplicate greps
**07:49–07:58** (9 min reading); source retrieval, the two OCR conversions and reading of the eight bodies
**07:58–08:12** (14 min, mixed retrieval and reading); first draft of this note **08:12–08:17** (5 min
writing); verification of every quoted number against the PDFs, the survey and the record's judge receipts
**08:17–08:28** (11 min reading); receipts, pending rows, corrections and the commit **08:28–08:33** (5 min
writing). Total measured span **44 minutes**: about **34 minutes reading and 10 minutes writing**.

That is well short of the 120-minute reading floor in the task. The shortfall is a supply failure and is
recorded rather than padded: of the sixteen bodies the task named, two were already-credited bodies whose
further sections earn no source (Friedman, the 1993 Ganesan–Sherman guide) and five could not be obtained at
all (Sinkov, Beker–Piper, Sibun–Reynar, Botha–Barnard, Forsyth–Savi-Naini), so the new material was eight
bodies rather than the fifteen or so the floor assumes. Reading was not extended with unicity, redundancy or
unrelated literature, because the task reserves unicity and redundancy for the next lane-2 step.

The deliverables are this note, the compact receipts under `results/gather_2249_20261202/`, and the pending
ledger rows for lane 1.
