# Step 2249 · Plaintext scoring and short-text language identification: what published calibration says a read judge can and cannot decide

Reading only, lane 2. Nothing was fitted, decoded, scored or measured on the eyes; no Eye input file was
read, hashed or searched, and no cipher was run. The only arithmetic is on published acceptance criteria
(one χ² cell-count condition and one index-of-coincidence condition), and it is labelled **arithmetic**.
Two public texts were converted with a locally installed OCR package because their PDFs carry no text
layer; both are journal or conference papers, and the conversions stay in ignored `generated/`.

Clock started with `date -u` at **2026-12-02 07:49:24 UTC**; the run was then continued in a second session
from **08:32:17** to the end, which added **seven bodies and nine items** (everything from S2249-9 on, and the
second Stage-5 section). Final counts for the whole step: **18 new sources, 37 information items, 8 ideas**;
nine further bodies named by the task or met in it are already credited in the record and earn no source, and
seven named works were not obtained (two lending-only, two paywalled, two with no public copy found, one
technical report with no accessible copy). The item count, **37**, is above the guide's "about 25": the first
session counted 25 and the continuation's ten new bodies added twelve rows, each one point from one
passage. If a reviewer wants the guide honoured, the least load-bearing four are F2249-17, -19, -22 and -30,
all drawn from bodies read for other rows. Reading and writing minutes are split at the end.

**Continuation session.** The first session stopped at 42 minutes of measured span (34 reading, 10 writing)
because the sources it was sent to read either already had a row or could not be obtained; the continuation
re-opened that supply instead of rehearsing it: two archive.org copies of Sinkov and Beker–Piper were
re-checked and are still lending-only, CiteSeerX and the Wayback Machine hold no copy of Sibun–Reynar, and
the University of Pretoria repository returned no record for Botha–Barnard. It then took bodies the
first session had *not* tried — Jauhiainen–Lindén–Jauhiainen 2017 (a 285-language length sweep, the largest
published length curve in this record) and van der Goot 2025 (an input-size benchmark), plus the
Voynich-gibberish experiment (Gaskell–Bowern 2023), which is the only published *human-produced structured
non-prose* control anywhere in this literature, and Hughes et al. 2006 on why published accuracies do not
line up. Three later bodies were added on the same principle: Dunning 1993 (the published calibration of the
χ²/log-likelihood family, which is the statistic the record's own judge arithmetic leans on), Sibun and Spitz
1994 (the closest published analogue to scoring in an alphabet whose letters are not identified), and
Fast-DetectGPT 2024 (the only body here that reports recall at a fixed false-positive rate *and* a length
sweep). The changes are marked **[cont.]** below.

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

### [cont.] Which families actually have a *human-gibberish* control, and which do not

The family table below was written before the continuation, so one row needs qualifying rather than
contradicting. Gaskell and Bowern's 42 variables are not an arbitrary list: they include **DEFLATE
compression** (information content), **2nd-order conditional character entropy**, the **proportions of
repeated and tripled characters and words** (the repeat/no-double family), **unique 1-, 2- and 3-gram and word
counts**, **character and word position bias**, **word-length distributions and their autocorrelation**,
Levenshtein word-change statistics, and a **Zipf-fit statistic**
([S2249-11, Table 1](https://ceur-ws.org/Vol-3313/paper4.pdf)). Human gibberish matched meaningful text on
**every one of them**. So the families with a published human-non-prose control are: compression, conditional
entropy, repeats, vocabulary richness, position bias and Zipf — and the answer is the same for all six. The
families still without such a control are the ones this step's earlier sources cover only against uniform
noise or only as accuracy curves: index of coincidence, χ² bigram tests, smoothed n-gram log-likelihood with
a threshold, and word-list coverage.

### [cont.] Where the published length curves actually stop, and the null nobody builds

Two things the first pass could not say, both now measured by a source.

**The best length curve in the literature has a long tail, and its top rung is 150 characters.** Jauhiainen,
Lindén and Jauhiainen evaluate seven identifiers over **285 languages** on an out-of-domain test set, with
random strings of **19 lengths from 5 to 150 characters** and 1,000 samples per language and length — about
5.4 million samples (F2249-26). Their HeLI method reaches **F1 99.5 at 60 characters**, Brown's at 90, and
Vatanen's only above 100; below 20 characters the *older* VariKN toolkit beats it (F2249-26). That is the
optimistic end, at 285 languages, in a method tuned on Finnish. The same paper's Table 2 is the pessimistic
end and it is the useful one: for **Danish, T. Enets, Tumbuka and Votic the method needs all 150 characters**
to reach 100% recall, and dashes in that table mean *not even at 150* (F2249-27). So "a language can be
named at 25–35 characters" is a statement about the median language, not about any particular one — and a
1,027-glyph decode is a single language, not a median.

**Nobody in this literature has published a scored null against human-produced meaningless text; the one
place it exists is the Voynich control, and it goes the wrong way.** Gaskell and Bowern asked **42
volunteers** to fill three pages with fake text that "most observers would not be able to distinguish… from a
real language", transcribed the result and computed **42 statistics** on every document, alongside 75
meaningful texts (F2249-29). The gibberish **matched the meaningful texts on every one of the 42 statistics**
(36 "probable", 6 "plausible"); only the *means* differed (p < 0.05), and a random forest nonetheless placed
all five Voynich transcriptions nearer the gibberish class, "albeit with low confidence" (F2249-29). Their
null is the closest published thing to the record's word salad and it is *harder* than a shuffle: it is
imitated text, made by people, keeping word-shape and word-length structure. That is F2249-2's missing
experiment, done in another field, with a negative result.

The corresponding methodological point is why these numbers cannot simply be imported: Hughes et al. record
that "there is no common data set on which evaluations can be based", that most studies use "small ad-hoc
collections" that are not shared, and that Gold framed the task in 1967 as a **closed-class** choice among
named languages with randomly drawn strings (F2249-31) — the same framing that makes every published
accuracy a number about "which of these 285 languages", never about "is this a message".

### Family-by-family calibration status

The task asked which scoring families have published calibration, failure modes and length requirements. The
short answer, family by family, from the sources read:

| Family | Published calibration against a null? | Length requirement stated | Published failure mode |
| --- | --- | --- | --- |
| Index of coincidence | **yes, but only vs uniform noise** (Poisson/normal form, Good via Ganesan–Sherman) | N ≥ 86 bigrams at m = 27 for the normal form; N ≪ m²/12 for the Poisson form | power 0.0477 at n = 16, 0.3168 at n = 32; collapses to 0.0001 at 10% character noise (F2249-3, F2249-4, F2249-6) |
| χ² goodness of fit | **yes, vs a known base model**; empirically the normalisation is wrong outside 128–1024 | expected count ≥5 per cell — about 34,445 bigrams at m = 83 (F2249-25) | means leave [−5,5] outside 128–1024 even on the base language; "use experimentally-determined thresholds" (F2249-24) |
| Character n-gram log-likelihood with smoothing | **no null calibration published**; accuracy and power curves only | 5–9 chars 62.8%, 5–21 chars 77.8% at 281 languages; 95% F at 35 chars at 285 languages; **F1 99.5 at 60 chars but 150 chars for the hardest languages** (F2249-26/-27) | additive smoothing collapses beyond 3-grams; smoothing choice worth 10 points (F2249-9, F2249-10, F2249-14) |
| Word-list / dictionary coverage | **no false-positive rate published**; used as a hard prune in practice | requires word boundaries, which "are not language-independent tasks" (F2249-23); where boundaries exist, HeLI's own word models bought extra F1 and speed (S2249-9, §4.2, background) | the record's own OOV ceiling accepted 512/512 nulls (Stage 0) |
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

## Stage 3 [cont.] · The input-size benchmark, and one statistic whose length bias is published

**A 2025 benchmark says 100 characters is enough and 10 is not, for a different task than ours.** van der
Goot varies three dimensions at once — 10, 100 or 1,000 characters per instance, 10/100/1,000 instances per
language, 10/100/1,000 languages — trains 81 models per architecture (TextCat, naive Bayes, fastText, LSTM,
a pre-trained model) over three seeds, and reports that "the only clear breakdown happens at 10 utterances or
characters per language", while "having access to 100 characters performs on-par for 1,000 characters"
(F2249-28). Their headline deliverable is a **94.41%** multi-domain model over **2,034 languages**, and their
size comparison is the striking part: TextCat "obtains 94.5% of the performance of GLOT500, with only 0.01%
of the weights" (F2249-28). The caution they attach is the one that matters here: **cross-domain is the
hardest axis** of all those they swept, and they recommend that any use report "a quantitative and
qualitative analysis of its output (regardless of reported in-domain scores)".

**How the best published identifier actually scores a string, and why its word half dies without spaces.**
HeLI-OTS scores **words first**, then character n-grams from length six down to one; a word present in a
language's model scores the negative logarithm of its relative frequency, a word missing from a language is
charged a fixed penalty of **7.0**, and only when a word is absent everywhere does the method back off to
6-grams and shorter ([S2249-17, §3.1–3.2](https://aclanthology.org/2022.lrec-1.416.pdf)). Words are delimited
by converting "all other characters" to spaces. A 1,027-glyph decode with no separators is therefore **one
word**, is in no model, and drops straight to the character back-off — so the word half of the state of the
art is not merely weakened by the missing segmentation, it is switched off, which is the concrete form of
F2249-23.

**The one statistic whose sampling error against text length is published, in bits, is conditional character
entropy.** This is a further section (§4.2) of a body the record already credits as **S2137-13**
(Lindemann–Bowern 2020), so it earns no source and no numbered item; it is quoted because it is the only
place in this literature where the *length requirement* of a text-likeness statistic is given as a bias and
a standard deviation rather than an accuracy curve. Sampling the 1.88-million-word English Wikipedia text at
window sizes from 50 to 500,000 words, 1,000 draws per size: at **50 words** the mean h2 is **2.62** against
the text's overall **3.45**, with standard deviation **0.13** and a range of **1.6–3.9**; at **10,000 words**
the mean is 3.38, the standard deviation 0.039, and 95% of samples lie within 0.078 bits of it. Their
conclusion is that "for documents of around 10,000 words we should therefore reasonably expect h2 to be
accurate to about one-tenth of a bit". The Voynich halves behave the same way (standard deviation 0.14 and
0.15 at 50 words, 0.047 and 0.067 at 5,000).

That is the sharpest length statement in the step, and it is aimed at the record's own arithmetic: the
word-cap work divides a description length by `log2(41) − H` with an empirical conditional entropy H
(`notes/WORD_CAP_REDTEAM_20261101.md`), and it already warns that "in-sample finite-book H1 can overstate
predictability". The published numbers put a size on that warning: at a few hundred words the plug-in
estimate is biased **low** by a fraction of a bit and scatters by more than a tenth, and it converges only
near ten thousand words. A 1,027-glyph decode is somewhere between those windows, in a band the published
figure does not cover.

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

## Stage 5 [cont.] · What the four continuation bodies change about "trusted"

Three sentences carry the change. **(i) Length is not the binding constraint for *choosing* a language at
1,027 glyphs; it is the binding constraint for *entropy-like statistics*.** Every published accuracy curve
here is still climbing at its top rung, but 1,027 characters sits above the top rung of the short-text work
(60–150 characters) and inside the flat part of the 2025 input-size benchmark, where 100 characters already
matches 1,000; the statistic with a published sampling theory, h2, is the exception, and at a few hundred
words it is biased and scattering. **(ii) The binding constraint is the null, and the one field that built
the right null got a negative answer.** Gaskell and Bowern's human gibberish reproduces meaningful text on
all 42 statistics tested, which is exactly the failure the record's 512/512 acceptance of NONE packets shows,
obtained from a different direction and with the same conclusion: these statistics do not separate imitation
from language at document scale. **(iii) Every number above is a closed-class number.** From Gold's 1967
framing through the 2025 benchmark, the task is "which of these languages", never "is this a message", so a
judge quoted from this literature is quoted for the wrong question unless it supplies its own reject
threshold and its own null — which is what I2249-1, I2249-3 and the new I2249-6 ask for.

The source that built the right null says it in the terms this step needed: "Much VMS research to date has
implicitly used the null model of pure randomness, effectively arguing that, because the VMS is less random
than rolling dice, it must be meaningful. We propose that a more appropriate null model is that the VMS was
generated by intuitive gibberish such as that produced here" ([S2249-11, §4](https://ceur-ws.org/Vol-3313/paper4.pdf)).
Substitute "the Eyes" for "the VMS" and "the record's shuffle nulls" for "rolling dice" and the sentence
describes this record's judge problem exactly.

**Three later bodies put detail on each sentence.** For (i) and the χ² family, Dunning's 1993 paper is the
published calibration the record has been quoting from textbooks: the normal approximation to the binomial
overestimates significance by **a factor of 40** at np = 0.1 with n = 100 and by **about 4 × 10²⁰** at
np = 0.01, the log-likelihood ratio is the statistic that survives because its asymptotics are χ², and it
matches Pearson's X² only when **np(1−p) ≳ 5** (F2249-32). The error direction is the dangerous one: too few
counts make a p-value **too small**, so a judge quoting one is biased towards "significant". For (ii) and the
null, the nearest published analogue to *our* scoring situation is actually Sibun and Spitz: they discard
letter identity entirely, keep only abstract character-shape classes and 23 most-frequent word-shape
tokens, and still name the language of **755 one-page documents in 23 languages including Finnish** at
"better than 90%" overall, 75–100% per language, with the errors concentrated **within families**
(F2249-33) — evidence that identity-free symbol classes carry plenty of signal at page length, and that the
hard confusions are between related languages, not between English and Finnish. For (iii) and the reporting
standard, a 2024 detector publishes exactly the pair of numbers the record's judge lacks — **87% recall at a
1% false-positive rate**, 98% at 10% — together with a truncation sweep in which a competing detector's
accuracy *falls* past about 90 words (F2249-34), which is a published counterexample to "longer is always
better" for likelihood-based scoring.

One shared-task report gives the same ordering from the opposite side, as background rather than as a
counted row: with sentences of **at least 20 tokens** over 13 *closely related* languages and varieties, the
best system of the 2014 Discriminating-Similar-Languages task reached **95.7%**
([Zampieri, Tan, Ljubešić and Tiedemann, *A Report on the DSL Shared Task 2014*, VarDial 2014](https://aclanthology.org/W14-5307.pdf), §1),
while one of the strongest participants reports per-variety F-scores of **0.575 for British and 0.761 for
American English** and 0.909–0.941 across Bosnian/Croatian/Serbian
([Porta and Sancho, *Using Maximum Entropy Models…*, VarDial 2014, Table 1](https://aclanthology.org/W14-5314.pdf)).
Length and candidate-set size are not the only axes: **language distance** is a third, and on that axis
English against Finnish is the easiest pair the record could have been given.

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
| S2249-9 | [Jauhiainen, Lindén and Jauhiainen, *Evaluation of language identification methods using 285 languages*, NoDaLiDa 2017](https://aclanthology.org/W17-0221.pdf) · [local copy](results/gather_2249_20261202/SOURCES.md) | full text, §3 (test-set construction), §4.1–4.2, Figs. 1–4, Tables 1–2 | Seven identifiers over 285 languages, out-of-domain test set, 19 lengths 5–150 characters, 1,000 random samples per language-length (~5.4 M samples), 30-character overlap removed from training; F1 and recall by length; per-method characters-to-100%-recall tables; word-model and smoothing ablations. |
| S2249-10 | [van der Goot, *Identifying Open Challenges in Language Identification*, ACL 2025](https://aclanthology.org/2025.acl-long.891.pdf) | full text, §1, §4.1–4.2, §5.1, §7, Fig. 2, Tables 2–3 | Benchmark over five architectures (TextCat, naive Bayes, fastText, LSTM, GLOT500) varying characters per instance (10/100/1,000), instances per language and number of languages, 81 models per architecture × 3 seeds; per-dimension accuracy; a 2,034-language model at 94.41%. |
| S2249-11 | [Gaskell and Bowern, *Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text*, CEUR Vol-3313 (2022/2023)](https://ceur-ws.org/Vol-3313/paper4.pdf) · [data](https://github.com/danielgaskell/voynich) | full text, §2 (recruitment and protocol), §2.1 (42 variables), §3 (results), Fig. 1–3 | 42 volunteers writing 1–3 pages of invented meaningless text with no algorithm; 75-document meaningful corpus (5.6 M words); 42 statistics per document; random-forest classification; 200-word normalisation. |
| S2249-12 | [Hughes, Baldwin, Bird, Nicholson and MacKinlay, *Reconsidering Language Identification for Written Language Resources*, LREC 2006](https://aclanthology.org/L06-1274.pdf) | full text, §2–3 | Survey of written-LI methods, explicitly modelled on Sibun–Reynar; states the missing-benchmark problem and restates Gold's 1967 closed-class formulation. |
| S2249-13 | [Dunning, *Accurate Methods for the Statistics of Surprise and Coincidence*, Computational Linguistics 19(1), 1993](https://aclanthology.org/J93-1003.pdf) | full text, §2–3, Table 1, Figs. 2–4 | Why the normal approximation fails for rare events (with error factors), the log-likelihood ratio's χ² asymptotics, its agreement with Pearson's X² when np(1−p) ≳ 5, and a figure of the divergence between them. |
| S2249-14 | [Sibun and Spitz, *Language Determination: Natural Language Processing from Scanned Document Images*, ANLP 1994](https://aclanthology.org/A94-1003.pdf) | full text, §3–4.2, Figs. 4–8 | 23 languages including Finnish, Hungarian, Turkish, Swahili, Vietnamese; 755 one-page documents; word-shape tokens (abstract character classes, no letter identity); stepwise discriminant analysis; accuracy per language and a confusion matrix. |
| S2249-15 | [Bao, Zhao, Teng, Yang and Zhang, *Fast-DetectGPT: Efficient Zero-Shot Detection of Machine-Generated Text via Conditional Probability Curvature*, ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/6b8c6f846c3575e1d1ad496abea28826-Paper-Conference.pdf) | full text, §4–5, Figs. 3–4 | Explicit ROC operating points (recall at fixed false-positive rates) and a passage-truncation sweep (AUROC versus target number of words) for four detectors. |
| S2249-16 | [Eder, *Does Size Matter? Authorship Attribution, Small Samples, Big Problem*, Digital Humanities 2010 (abstract and figures of the 2015 DSH paper)](https://dh2010.cch.kcl.ac.uk/academic-programme/abstracts/papers/pdf/ab-744.pdf) | full text of the 4-page DH2010 abstract, Experiments I–III and Figs. 1–3 | Controlled sampling experiment (500, 600, …, 20,000 words, repeated excerpts, Delta on 200 most frequent words) over English, Polish, German, Hungarian and French novels, English and Latin poetry, Latin prose and Greek epic; the minimum sample at which attribution stabilises, per corpus. |
| S2249-17 | [Jauhiainen, Jauhiainen and Lindén, *HeLI-OTS, Off-the-shelf Language Identifier for Text*, LREC 2022](https://aclanthology.org/2022.lrec-1.416.pdf) | full text, §2–3 (method), §4 (package), §5.1–5.2 (evaluation), Table 4 | The released identifier: 200 languages, seven feature files per language at 10,000 features each, ~1,900–2,000 sentences/second on one core; results on two test sets against fastText; notes on dialectal Finnish. |
| S2249-18 | [Jauhiainen and Lindén, *Improving Language Coverage on HeLI-OTS*, SIGUL 2024](https://aclanthology.org/2024.sigul-1.15.pdf) | full text, §1–3 (undetermined handling), Table 1, per-language sections | How the released identifier outputs "und": no letters from any modelled alphabet, or a confidence score below a per-language threshold, where the confidence score is the margin between the best and second-best language scores; measured rejection volumes on unseen corpora. |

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
| F2249-26 | [S2249-9, §3, §4.2, Figs. 3–4](https://aclanthology.org/W17-0221.pdf) | 285 languages, test strings of **19 lengths from 5 to 150 characters**, 1,000 samples per language and length (~5.4 M), out-of-domain, with 30-character test/training overlaps removed. HeLI reaches **F1 99.5 at 60 characters**; Brown's method at **90**; Vatanen's at **more than 100**; VariKN beats HeLI at **20 characters or less**. | The largest published length curve in the record, and it says a language is nameable with 60 characters *when the candidate set is 285 and the method is tuned on that test bed*. It also says the ordering of methods reverses at the short end, so "the best method" is length-dependent. |
| F2249-27 | [S2249-9, Table 2 and §4.2](https://aclanthology.org/W17-0221.pdf) | The per-language tail: **Danish, T. Enets, Tumbuka and Votic need 150 characters** for 100% recall, and a dash means not even at 150 (Votic needs 100 by Cavnar–Trenkle, none by LIGA). The paper adds that without its **word** language models F1 drops and the identifier is much slower, and that Lidstone 1e-4 nearly matches its penalty setting. | A 1,027-glyph decode is one language, not the median of 285; the same method that names most languages in 60 characters needs the whole 150 for others. Whatever length threshold a judge adopts must be justified for *English or Finnish*, not for the average. |
| F2249-28 | [S2249-10, §4.1, §5.1, §7](https://aclanthology.org/2025.acl-long.891.pdf) | Three dimensional sweep (10/100/1,000 characters per instance × 10/100/1,000 instances × 10/100/1,000 languages; 81 models per architecture, 3 seeds). "The only clear breakdown happens at 10 utterances or characters per language"; 100 characters "performs on-par for 1,000"; **1,000 instances at 100 characters is enough** for high performance; a 2,034-language model reaches **94.41%**; TextCat reaches **94.5% of GLOT500's** performance with **0.01%** of the weights. Cross-domain is the hardest axis, and they recommend reporting qualitative as well as quantitative output. | At 1,027 characters our decode is *past* the length at which this benchmark saturates, so length is not what would make a judge fail. What it cannot buy is out-of-domain robustness, and the decode is maximally out-of-domain. Its error analysis is the useful half for us: **96.7% of all misclassifications pair languages in the same script and 67.1% in the same language family**, and even the best model is weakest on English (precision 82.75, recall 87.80 at 2,034 languages) — so the residual errors are neighbour confusions, not collapses, which is the regime English-versus-Finnish sits far outside. |
| F2249-29 | [S2249-11, §2, §3, Figs. 1–3](https://ceur-ws.org/Vol-3313/paper4.pdf) | 42 volunteers produced 1–3 pages of invented meaningless text under an instruction to look like a language they did not know; 42 statistics computed per document against 75 meaningful documents. Gibberish replicates meaningful text "across every variable tested (36 probable, 6 plausible)"; means differ (p < 0.05); a random forest put all five Voynich transcriptions closer to gibberish "albeit with low confidence"; the most discriminative variables are character/word position bias, compression, repeated words and characters, and word-length autocorrelation. | This is the published version of the record's salad null, made by people rather than by shuffling, and it **passes as language on all 42 statistics**. It is the strongest available support for I2249-1's premise and the reason a 1% false-accept target on imitated text is not obviously reachable. Two details sharpen it: Figure 1's second column is exactly a false-accept measure at the 90% level ("probability that a gibberish sample falls within the 5–95% quantiles of meaningful text"), and the authors note that "a majority of participants maintained an English-like sense of vowel usage, yielding text that could subjectively be considered pronounceable" — so a pronounceability check, a favourite quick test, does **not** separate human gibberish from prose. |
| F2249-30 | [S2249-11, §2, Abstract](https://ceur-ws.org/Vol-3313/paper4.pdf) | Length control: all variables are computed on **randomised 200-word excerpts, averaged over 100 iterations**, precisely "to neutralize the effects of sample length"; and the authors state their own limit — "our writing samples are too short to test whether the higher-level structure of VMS pages and quires could also be produced by gibberish". | A 200-word unit is the only published scale at which imitated text has been scored, and 1,027 glyphs is roughly that size. Their explicit refusal to generalise above page level is the same refusal a 1,027-glyph judge owes. |
| F2249-31 | [S2249-12, §2–3](https://aclanthology.org/L06-1274.pdf) | "There is no common data set on which evaluations can be based"; most work uses "small ad-hoc collections" that are not shared; and the field's founding formulation (Gold 1967) is a **closed-class** choice among named languages from randomly drawn strings. | Published accuracies are not comparable across papers, and none of them answers an open-class "is this text at all" question. A judge must be calibrated on its own corpora, which is what I2249-3 and I2249-4 |
| F2249-32 | [S2249-13, §2, Table 1, §3](https://aclanthology.org/J93-1003.pdf) | The normal approximation to the binomial "does not even approximate" it in the rare-event regime: for np = 0.1 and n = 100 using the normal distribution "overestimates the significance of one or more occurrences by a factor of 40", and for np = 0.01 "by about 4 × 10²⁰". The fix is the log-likelihood ratio, which is asymptotically χ², and which matches Pearson's X² only when np(1−p) is "more than roughly 5"; at p = 0.01 the two statistics diverge sharply in exactly the case that matters for text (a large reference corpus against a small one). | This is the published basis for the expected-count rule used arithmetically at F2249-25, and it fixes the *direction* of the error: too-small counts make a χ² p-value **too small**, so a judge quoting one is biased towards "significant". At m = 83 and n = 1,027 the χ² family is 33× short of the count rule, exactly the regime the paper shows is invalid. |
| F2249-33 | [S2249-14, §4.2, Figs. 6–8](https://aclanthology.org/A94-1003.pdf) | With **abstract character shape classes** ("no alphabetical information", a handful of classes aggregated into word-shape tokens) and 23 discriminating tokens, stepwise discriminant analysis over 755 one-page documents in **23 languages including Finnish and Hungarian** gives "better than 90%" overall and 75–100% per language, with a 44% outlier for Czech/Slovak; the errors concentrate **within families** (nine of ten Romance errors inside Romance, the single Afrikaans error into Dutch). | The closest published analogue to scoring a decode in an unknown alphabet: *identity-free* symbol classes, most-frequent-symbol profiles, a whole page of text. It says such a representation is enough to name a language at page length, and that the confusions are between related languages — good news for English versus Finnish, which are unrelated, and a warning that Finnish against Hungarian is the hard pair if both are ever considered. |
| F2249-34 | [S2249-15, §5, Figs. 3–4](https://proceedings.iclr.cc/paper_files/paper/2024/file/6b8c6f846c3575e1d1ad496abea28826-Paper-Conference.pdf) | A likelihood-based detector reports its operating point the way a judge should: **87% recall at a 1% false-positive rate**, 98% recall at 10%, and 89% recall at under 10% FPR on a harder condition. The truncation sweep shows **non-monotonic** behaviour: one detector peaks and then *declines* past about 90 words, supervised detectors decline as passages lengthen, and only the proposed one rises monotonically with length. | This is the reporting template the record's judge lacks: two error rates at a stated threshold, plus a length sweep. It also gives a published counterexample to "longer is always better", which matters because the nine bodies have different lengths (98–136 glyphs) and any body-level comparison assumes monotonicity. |
| F2249-35 | [S2249-16, Experiment I, Figs. 1–2](https://dh2010.cch.kcl.ac.uk/academic-programme/abstracts/papers/pdf/ab-744.pdf) | In a controlled length sweep of a word-frequency (Delta) classifier, "samples shorter than 5000 words provide a poor 'guessing'" and "below the size of 3000 words, the obtained results are simply disastrous"; the critical point lay between **5,000 and 10,000 words** for most corpora, 3,500 for the two poetic corpora and 2,500 for Latin prose, with no significant difference between inflected and non-inflected languages. | The word-frequency family — the one a dictionary or word-list judge would use — has a published floor of thousands of words. A 1,027-glyph decode is roughly **200 words**, ten to twenty-five times below that floor, so any word-level judge on the Eyes must either supply a segmentation and accept the multiple-comparison cost (I2249-8) or not use this family at all. |
| F2249-36 | [S2249-17, §3, §5.2, Table 4](https://aclanthology.org/2022.lrec-1.416.pdf) | The Finnish-built identifier, evaluated on 1,074,939 sentences over 110 languages, scores **micro F1 0.993 against fastText's 0.822** but **macro F1 only 0.699 against 0.536** — "fastText makes an error with every fifth sentence and HeLI-OTS just once in a hundred" — while macro shows roughly a third of the languages poorly served (worst: Palatine German recall 0.0001, Central Bikol F 0.017, Sardinian recall 0.016). The paper also records that **dialectal Finnish was identified as Livvi-Karelian** until ten dialect models were added, and that at 100 characters the method has "eight times fewer recall errors and five times fewer precision errors" than the second-best method. | Two lessons for a judge: an aggregate score hides per-language collapse, so an English/Finnish verdict must report the **per-language** rate, not the average; and Finnish's nearest neighbour is a related language (Livvi-Karelian), so a Finnish misjudgement will look like a language confusion rather than like noise — which is why a "neither" option (F2249-13) cannot be replaced by "pick the closer of two". |
| F2249-37 | [S2249-18, §1–3 and Table 1](https://aclanthology.org/2024.sigul-1.15.pdf) | A production identifier's reject rule is exactly the mechanism F2249-20 recommends: the confidence score is the **difference between the best and second-best language scores**, and a text is tagged **"und"** when that margin falls below a per-language threshold (or when it contains no letters of any modelled alphabet). The measured cost is large and honest: of 142,628 Aymara lines, **74,953 stayed undetermined** and 26,096 were labelled Quechua; other languages show similar bleeding to geographic neighbours. | A published accept/reject rule with real numbers, and the second independent confirmation that the reject option costs coverage: most of an out-of-domain corpus is refused, not classified. A judge for the Eyes that never says "und" is missing the only published mechanism that keeps its false-accept rate down. |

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
| I2249-6 | **HUMANNULL** — replace the shuffle null with published *human-produced* meaningless text: the 42 transcribed gibberish documents of Gaskell–Bowern are public data (no login), can be cut to 1,027 characters and rank-mapped onto the 83-glyph alphabet, and give the judge a null that keeps word shape and word-length structure. | F2249-29, F2249-30 | Score 42 gibberish documents × 10 windows of 1,027 characters and the same number of real English and Finnish windows of the same length with the record's best existing judge; report false-accept on imitated text against the shuffle-null floor and a frequency-only baseline. | A frequency-only or OOV-ceiling judge accepts imitated text at essentially the real-text rate (≥90%), so the record's nulls have been measuring the wrong difficulty; only the positional-bias statistics that Gaskell–Bowern rank highest will separate the two classes at this length. | 2–3 h |
| I2249-7 | **ENTROPYBIAS** — put a number on the record's own warning that "in-sample finite-book H1 can overstate predictability", by measuring the plug-in h2/H1 bias at exactly 1,027 units on public English and Finnish. | F2249-26 to F2249-30, cited §4.2 of S2137-13, `notes/WORD_CAP_REDTEAM_20261101.md` | Sample public English and Finnish at window sizes 200, 500, 1,027 and 10,000 characters (and word units), 1,000 draws each; report mean bias and standard deviation of the plug-in conditional entropy; then recompute `log2(41) − H` and the word-cap unicity figure with the corrected H. | The bias at 1,027 characters is 0.2–0.8 bits low, so the unicity and cap arithmetic built on `log2(41) − H` is optimistic by several percent, and the scatter at that length is larger than the between-book difference the record treats as meaningful. | 1.5–2 h |
| I2249-8 | **SEGJOINT** — test whether the word-list family can be used at all without a segmentation, by scoring language and word boundaries jointly and measuring how much the extra freedom inflates false accepts. | F2249-23, F2249-27 | Build a joint scorer over {English, Finnish, neither} × segmentations of a 1,027-glyph string, with the segmentation prior fixed on held-out books; compare false-accept on matched salads against the same scorer with word boundaries supplied. | The joint search accepts a large multiple of the supplied-boundary false-accept rate, because a 1,027-glyph string has astronomically many segmentations and each is a fresh chance to fit; so "no segmentation" is not a technicality but a power loss that must be paid for. | 3 h |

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
| Lindemann and Bowern, *Character Entropy in Modern and Historical Texts* (2020) | **S2137-13** (read at §§3.1.2 and 4.6.2) | **§4.2**, the entropy-variance-versus-document-length experiment (50-word windows: mean 2.62 against 3.45, sd 0.13; 10,000-word windows: sd 0.039) | body already credited, so the **only published length requirement in bits for a text-likeness statistic** is quoted as background and is not counted as a source or an item; it is the sharpest number in the step and the one most worth a lane-1-independent follow-up (I2249-7) |

Two things worth recording about the duplicate check. First, **none** of the five families the task names
(Cavnar–Trenkle, Vatanen, Jauhiainen, Baldwin–Lui, Jurafsky–Martin) appeared anywhere in the record before
this step: `cavnar`, `vatanen`, `jauhiainen`, `elworthy` and `perplexity` all return zero note-filename hits,
and `perplexity` appears once, in an unrelated CIPHERTEXT-scoring note. (The continuation re-ran the same
check for its four new bodies: `van der Goot`, `Gaskell`, `Hughes` and `HeLI` return zero hits in
`notes/gather/` or `notes/`, and `Lindemann`/`Voynich` return only the already-credited S2137-12/-13.) Second,
the word `sinkov` appears in nine gather notes and in every case refers to an *access failure*, not a
reading — which is why F2249-1's second-hand quotation of the Sinkov critique is the record's first actual
statement of what that statistic does not have.

## Found, not read

| Work | Why it is here | What the record can say |
| --- | --- | --- |
| Sinkov, *Elementary Cryptanalysis: A Mathematical Approach*, statistics chapters | Internet Archive copies `elementarycrypta0000unse` and `elementarycrypta0000hele` are `access-restricted-item: true`; JSTOR chapter access-limited (third attempt in the record) | Only the second-hand critique at F2249-1. No length statement from Sinkov is quoted. |
| Beker and Piper, *Cipher Systems: The Protection of Communications*, statistical chapters | Internet Archive copy `ciphersystems0000unse` is lending-only; no open copy found | Only the second-hand roles at F2249-1 (bigram table used by Baldwin and Sherman; period-from-IC formula). |
| Sibun and Reynar, *Language Identification: Examining the Issues* (SDAIR-96) | no public copy located — and re-checked in the continuation: the CiteSeerX record `10.1.1.52.4524` serves only an HTML shell, the Wayback Machine reports "has not archived that URL" for that DOI, and the SDAIR proceedings are not open | F2249-21's 2012 restatement that this paper reports the length effect, and Elworthy's summary that the relative-entropy approach is "capable of over 90% accuracy for most languages" with confusions among Croatian, Serbian and Slovenian. No number is attributed to it directly. |
| Botha and Barnard (2012), *Factors that affect the accuracy of text-based language identification* (Computer Speech and Language) | Elsevier paywall, and a continuation query to the University of Pretoria repository (`repository.up.ac.za`) returned no record; the same-titled 2007 conference paper and the 2008 thesis were not obtained | The survey's description at F2249-12 only. |
| Ganesan and Sherman, *Statistical techniques for language recognition: an empirical study using real and simulated English*, Technical Report TR CS-93-03 (UMBC, 28 Sept 1993, 48 pp); also cited by the authors as CS-TR-3036/UMIACS-TR-93-16 (UMD, July 1993) and, in one self-citation, as **TR CS-93-02** (UMBC) | re-checked in the continuation: Sherman's UMBC page (`cisa.umbc.edu`) hosts only the two journal PDFs (`ShermanCryptologia93.pdf`, `ShermanCryptologia94.pdf`), the MD-SOAR items are those same two journal versions, and the DSpace discover endpoint 404s; no copy of the report itself is reachable | Only its existence and the fact that it carries **Figure 16 and Table 4**, the 0th-order-versus-1st-order power table the Cryptologia version defers to. Its numbers are not quoted. |
| Forsyth and Savi-Naini (1993), *Automated cryptanalysis of substitution ciphers* | DOI only (10.1080/0161-119391868033), no open body after a Web of Science/Crossref sweep; the 1986/1987 predecessors are equally closed | Nothing beyond the citation. The named Stage 2 slot is covered by the already-credited Nuhn and Dhavare bodies. |

| Dunning, *Statistical Identification of Language* (CRL memo MCCS 94-273, NMSU, 1994) | the CiteSeerX and Semantic Scholar copies return empty objects or HTML shells, and no other open copy was located. Its length statement — works "moderately well" at 10 characters and "very well" at 50 or more — is therefore known here only from a bibliographic abstract, not from the body, and is **not counted**; the same applies to its additive-smoothing variant of the likelihood-ratio statistic | Nothing quotable from the body. The statistic itself is covered from a body that is read (S2249-1's ML/S results) |

A link collected but not opened earns nothing and is deliberately absent from this table.

## Timing

Two sessions, `date -u` samples behind the split.

**Session 1 (07:49:24–08:33).** Stage 0 record reads and the duplicate greps 07:49–07:58 (9 min reading);
source retrieval, the two OCR conversions and reading of the eight bodies 07:58–08:12 (14 min, mixed retrieval
and reading); first draft 08:12–08:17 (5 min writing); verification of every quoted number against the PDFs,
the survey and the record's judge receipts 08:17–08:28 (11 min reading); receipts, pending rows, corrections
and commit 08:28–08:33 (5 min writing). Span **44 minutes: 34 reading, 10 writing.**

**Session 2 (08:32:17–08:58).** Re-reading the session-1 note and receipts and re-checking the archive.org,
CiteSeerX, Wayback and repository routes for the unobtainable works, 08:32–08:40 (8 min reading); retrieval
and reading of ten new bodies in three blocks — Jauhiainen et al. 2017, van der Goot 2025, Gaskell–Bowern,
Hughes et al. 2006 and the credited entropy §4.2 at 08:36–08:46 (10 min); Dunning 1993, Sibun–Spitz 1994,
Fast-DetectGPT and Eder 2010 at 08:46–08:52 (6 min); HeLI-OTS 2022, SIGUL 2024 and the DSL background at
08:52–08:57 (5 min) — with note edits, cross-checks, link checks and receipts interleaved as writing
(about 20 minutes of writing between 08:44 and 08:58). Span **26 minutes: about 25 reading, 20 writing
overlapped**, i.e. the session was short and dense rather than long.

**Whole step: 67 minutes of measured span — roughly 52 minutes reading sources and 22 minutes writing, with
about 7 minutes of the two overlapping in session 2.** That is well under the 110-minute reading target the continuation set,
and the shortfall is supply, not padding: of the bodies the task named, two were already credited (a further
section earns no source) and seven could not be obtained at all — Sinkov, Beker–Piper, Sibun–Reynar, Dunning's
1994 memo, Botha–Barnard, Forsyth–Savi-Naini, and the Ganesan–Sherman technical report that carries the only
published power table against a frequency-matched null. The ten follow-on bodies read here are what the
remaining supply contained; reading further would have meant unicity-distance or redundancy theory, which
this task reserves for the next lane-2 step.

The deliverables are this note, the compact receipts under `results/gather_2249_20261202/`, and the pending
ledger rows for lane 1.
