# Step 2249 · Plaintext scoring and short-text language identification: what published calibration says a read judge can and cannot decide

Reading only, lane 2. Nothing was fitted, decoded, scored or measured on the eyes; no Eye input file was
read, hashed or searched, and no cipher was run. The only arithmetic is on published acceptance criteria
(one χ² cell-count condition and one index-of-coincidence condition), on one trial-ratio, on one binomial
bound and on one n-gram table size, and each is labelled **arithmetic**.
Two public texts were converted with a locally installed OCR package because their PDFs carry no text
layer; both are journal or conference papers, and the conversions stay in ignored `generated/`.

Clock started with `date -u` at **2026-12-02 07:49:24 UTC**, continued in a second session from **08:32:17**,
continued again from **08:56:48**, and a fourth from **09:18:41**; the second session added **seven bodies and
nine items**, the third added **ten bodies and nine items** (S2249-19 to -28, §"Stage 5 [cont. 2]", and
I2249-9/-10/-11), and the fourth added **three bodies and four items** (S2249-29 to -31, §"Stage 5 [cont. 3]",
F2249-47 to -50, I2249-12/-13), and a fifth, from **09:26:42**, added **three bodies, four items and two ideas**
(S2249-32 to -34, §"Stage 3 [cont. 4]", F2249-51 to -54, I2249-14/-15). Final counts for
the whole step: **34 new sources, 54 information items, 15 ideas**;
twelve further bodies named by the task or met in it are already credited in the record and earn no source, and
seven named works were not obtained (two lending-only, two paywalled, two with no public copy found, one
technical report with no accessible copy). The item count, **54**, is far above the guide's "about 25": the first
session counted 25, the second added twelve rows, the third nine, the fourth four and the fifth four, each one
point from one passage. (The committed header said 46, which double-counted nothing but simply omitted the
fourth session's four rows; corrected here.) The note
keeps them all because the question the step was asked has no single published answer and every row is a
different failure mode. A reviewer who wants the guide honoured should cut the ten least load-bearing:
F2249-17, -19, -22, -30, -33, -35, -41, -43, -44 and -45 — each drawn from a body read for other reasons or, in
the last three cases, taken as a methodological rule from another field rather than as a measurement of text.
(F2249-46 is kept despite being from another field, because it is the only worked case of the record's own
situation.) Reading and writing
minutes are split at the end.

**Fifth session.** The step's named supply was exhausted by the fourth session and lane 2's next unvisited
item is unicity distance, which this task reserves for another step, so this session followed the third
instruction — the most promising reference met so far — and read the one *recent* length-versus-accuracy
evaluation that includes Finnish, which the task's Stage 3 asked for literally and no earlier session had
found: Toftrup et al. 2021, who reproduce Apple's bi-LSTM character identifier at a fixed **10-character**
rung over 20 Latin-script languages including Finnish and Estonian, with Apple's own 2019 body as the second
source (§"Stage 3 [cont. 4]"). Its lesson is that at a fixed short length the accuracy is set by the
**candidate set and the script**, not by the length: 86.9–91.4% over 20 European languages at ten characters
against 62.8% over 281 languages at 5–9 characters. The third body is a 2022 evaluation of the same Finnish
identifier on two real Finnish corpora, which supplies the step's only measured **reject-class recall** — the
number a "not a message" call stands on — and the letter-level mechanism by which Finnish is confused. Three
bodies, four items, two ideas, no arithmetic beyond one ratio.

**Fourth session.** It set out to fill the one hole the family table below marks as unpublishable — the
word-list family has "no false-positive rate published", and the frequency family has "α and power only
against uniform noise" — and it found that the hole is partly filled, in a corner of the literature the earlier
sessions never reached. Pommerening's lecture notes reproduce Friedman's 1918 most-frequent-letters test as an
explicit decision procedure with α, power and *predictive value* at two stated lengths (§"Stage 5 [cont. 3]"),
which is the only plaintext judge in this whole note that states a false-accept rate at a length shorter than
the decode rather than longer. Two gibberish-detection bodies — a 2026 rule-ensemble benchmark and the 2018
Nostril tool — supply measured false-positive rates for the word-list and 4-gram families, and both say in
terms that their negatives are the easy kind. Four items, two ideas, no arithmetic beyond one ratio.

**Third session.** The second session's own note set a 110-minute reading target and stopped at 52 minutes
because the task's named supply was exhausted — every named body was credited, read, or unobtainable. This
session therefore took the step's *next* instruction, "follow the most promising references met", and read the
one thing the whole note was missing: how published detection work *calibrates* a score into a decision
(the log-likelihood-ratio cost and its decomposition, reliability diagrams, open-set rejection, conformal
coverage) and how well a *human reader* does at the same task, plus the one standards document that states
sequence-length and sample-size rules numerically, plus the one worked case of a fixed text yielding a
"significant" message. Ten bodies, marked **[cont. 2]**. No new arithmetic beyond
one ratio and one binomial bound, both labelled as arithmetic.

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

**The one plaintext judge in this literature that publishes both error rates at *ten letters* is a frequency
test, and its lesson is arithmetic rather than statistical. [cont. 3]** Friedman's most-frequent-letters test
reaches 67% power at a 2.4% false-accept rate on ten-letter English strings and 90% power at 1.9% on twenty,
and it was checked against 2,000 real ten-letter chunks at 68% observed (F2249-47, F2249-48). Read as evidence
about the record, it says two things. First, *the frequency family is already calibrated far below our length*,
so a judge that "needs more text" is using an n-gram likelihood, not a histogram. Second, and worse for the
record: at those rates **one accepted ten-letter string in four is random**, because a small α against a large
pool of nulls still yields bad posterior odds — which is the base-rate trap no amount of threshold tuning
escapes, and the same trap the record's 65-accepted-salads result shows from the other side.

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

**[cont. 3]** An eighth requirement comes from the only body here that publishes a plaintext judge as a
decision procedure: the judge must report its **predictive value** at the prevalence it will actually be used
at, not only α and β, because a 2.4% false-accept rate against a large null population still makes one in four
accepted strings random (F2249-47). Alongside it, a **frequency-family statistic cannot in principle clear the
record's own null**: the MFL test is a function of the letter histogram, and a null matched on that histogram
therefore returns its nominal α (I2249-12).

**[cont. 2]** A seventh requirement was added by the third session and is the one the record can act on
immediately: the judge must emit a **log-likelihood ratio**, be scored as **Cllr against the 1.0 reference** and
be split into discrimination and calibration loss, so that "the threshold is wrong" and "the score does not
rank" are different diagnoses (F2249-42). Alongside it: a **reliability diagram** on held-out material, because
a more accurate scorer is often a worse-calibrated one (F2249-39); a **mismatched** held-out set, because the
in-domain winner can lose out-of-domain (F2249-40); a negative class of **structured non-prose**, because
other-language negatives give open-set figures five orders of magnitude better (F2249-41); a **stated α with
about a hundred null strings, preferably a thousand** (F2249-44); and no substitution of a **human reading** for
a calibrated test, because the closest published human-detection task is at chance with near-zero agreement
(F2249-38).

**[cont. 4]** Two numbers close the length question. At a fixed **10-character** rung over 20 Latin-script
languages that include Finnish and Estonian, the best published model reaches **86.9% and 91.4%** acc@1 (96.1%
and 98.1% acc@3), against 61.7% and 53.5% for langid.py on the same strings; the production system behind it
reports that it gains **nothing beyond 50 characters** (F2249-51, F2249-52). So for a *closed* two-language
choice the length a judge needs is tens of characters, not a thousand, and the earlier "25–35 characters" rule
was a statement about 285 languages rather than about text. The correction to the record's plan is that extra
length past ~50 glyphs buys language identity only in the hard, many-language case. What no length buys is the
**reject** direction: the published reject class on real Finnish corpora has recall **28.7–34.2%** at ~99–100%
precision (F2249-53), i.e. it declines to name only a third of the strings a human annotator also could not
name — which is the honest benchmark for a judge that must say "this is not a message". One record cross-link
follows: the strongest public claim that the plaintext carries "no natural-language structure" is argued from a
sliding-window coincidence index (`GATHER_2233`, F2233-16's second bullet), and the coincidence statistic is the
one whose published power at short lengths is worst of five (F2249-3, F2249-4, F2249-6). Uniformity of a *window*
and unreadability of a *message* are different quantities, and no published IC calibration speaks to the
second.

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

### [cont. 4] At a fixed short length, the candidate set decides the accuracy — and the reject class has a published recall

**The 10-character rung exists, includes Finnish, and is very good.** Toftrup, Sørensen, Ciosici and Assent
reproduce Apple's bi-LSTM character identifier on openly available data and evaluate at exactly **10
characters** over **20 Latin-script languages that include Finnish, Estonian and Hungarian** — i.e. two of
Finnish's three nearest neighbours in the Latin alphabet (F2249-51). The best model reaches **86.93% acc@1 on
Universal Dependencies and 91.37% on OpenSubtitles**, against **61.73% / 53.47% for langid.py** and **70.45% /
67.73% for pre-trained FastText** on the same strings and the same 20-language constraint; acc@3 is **96.07%
and 98.14%**, so the errors are concentrated in the top-three neighbours (F2249-51). Apple's own body states
the operating point it was built for — K = 20 Latin-script languages, a character inventory of about **250**,
a **10-character** Latin test and a 5-character Hanzi test — and one length claim: "we didn't gain any
additional accuracy beyond the first **50** characters of a sequence" (F2249-52).

Two consequences the earlier sessions could not state. First, **62.8% at 5–9 characters (F2249-9) and 91.4% at
10 characters (F2249-51) are not a contradiction**: they differ in candidate set (281 languages including
non-Latin scripts versus 20 Latin ones), in training domain, and in whether the model was trained on the same
distribution it is tested on. So "a language can be named at N characters" is meaningless without the candidate
set, which is exactly what F2249-10 said from the other direction. Second, **the errors are neighbour
confusions, not collapses**: the paper names three confusion clusters — Romance (ca/es/fr/it/pt/ro), West
Germanic (de/en/nl) and Danish/Norwegian/Swedish — and **Finnish, Estonian and Hungarian fall inside none of
them**, so a Finnish-versus-English choice is the favourable regime, provided both languages are in the
candidate set and the input really is in one of them. Neither body tests a
"neither" class; both are closed-set (F2249-51, F2249-52).

**The reject class, measured.** The third body evaluates the Finnish-built identifier on two real Finnish
corpora with a manually annotated "unknown" class — sentences that are only proper names, or only numbers, or
too OCR-damaged to judge (F2249-53). Against 1,683 and 149 such sentences the identifier's unknown-class recall
is **28.70% (NLF) and 34.23% (Suomi24)** at precision **99.18% and 100%**: it is right when it says "unknown",
and it says "unknown" for **under a third** of the strings a human could not assign a language to. Those are
**development-set** figures; on the held-out test sets the paper reports only a micro F1 of **87.11 (NLF) and
97.60 (Suomi24)**. On the development runs Finnish itself scores recall 88.71 → 91.35 (F1 92.86 → 93.34)
without and with dialect models on NLF, and 95.95 → 98.27 on Suomi24; German, with 43 sentences, gets
**precision 45.59%** (F2249-53). The Finnish errors
carry the mechanism: of 75 misidentified Finnish sentences, **8 went to Karelian, 6 to Ingrian and 5 to
Estonian**, and the Ingrian model's training corpus is 582 words, so a single shared word ("sinne") is enough
to over-score it (F2249-54). The same section records a transcription mechanism that matters for a decode: OCR
had inserted **extra spaces inside words**, and a word-tokenised scorer "gives each word equal value", so split
words become spurious tokens and pull the verdict (F2249-54).

Read against the record, the reject-class number is the one to carry: the record's "we looked and it is not
text" is a reject call, and the published reject option on the closest corpus catches about a third of what a
human annotator could not name. A judge that says "neither English nor Finnish" therefore needs its own reject
recall measured, not its precision quoted. The record's own two arms already show the trade it is buying:
the selected English rule keeps 30/32 real 1,027-character windows but accepts 14/32 word-bigram and 13/32
word-trigram salads, while its Finnish rule accepts only 2/32 salads **and keeps only 10/32 real windows** (the
record adopted neither arm: the step's own verdict is `LOW_POWER` for English and `FI_UNRESOLVED` for Finnish)
(`notes/SALAD_JUDGE_20261105.md`; those are pilot rates with thresholds fitted on calibration data, so both
arms are optimistic) — buying a salad-acceptance rate six times lower by giving up two thirds of the real texts
it should keep. That is the same trade F2249-49 publishes in the other direction (a 0.3%-FPR
detector at recall 0.822 against 6.8% at 0.991), and the reason a single "our judge is strict" claim is not a
measurement.

### Family-by-family calibration status

The task asked which scoring families have published calibration, failure modes and length requirements. The
short answer, family by family, from the sources read:

| Family | Published calibration against a null? | Length requirement stated | Published failure mode |
| --- | --- | --- | --- |
| Index of coincidence | **yes, but only vs uniform noise** (Poisson/normal form, Good via Ganesan–Sherman) | N ≥ 86 bigrams at m = 27 for the normal form; N ≪ m²/12 for the Poisson form | power 0.0477 at n = 16, 0.3168 at n = 32; collapses to 0.0001 at 10% character noise (F2249-3, F2249-4, F2249-6) |
| Most-frequent-letters test (Friedman 1918) **[cont. 3]** | **yes, and it is two-sided**: α, power and predictive value published, **against uniform random letters only** | α/power stated at **10 letters** (67% at α 2.4%) and **20 letters** (90% at α 1.9%) for English, German, French; checked empirically on 2,000 real chunks (68% observed) | not a failure but a **base-rate** effect: at a 2.4% α one accepted ten-letter string in four is random (F2249-47, F2249-48) |
| χ² goodness of fit | **yes, vs a known base model**; empirically the normalisation is wrong outside 128–1024 | expected count ≥5 per cell — about 34,445 bigrams at m = 83 (F2249-25) | means leave [−5,5] outside 128–1024 even on the base language; "use experimentally-determined thresholds" (F2249-24) |
| Character n-gram log-likelihood with smoothing | **no null calibration published**; accuracy and power curves only | 5–9 chars 62.8%, 5–21 chars 77.8% at 281 languages; 95% F at 35 chars at 285 languages; **F1 99.5 at 60 chars but 150 chars for the hardest languages** (F2249-26/-27); **10 chars 86.9%/91.4% over 20 Latin languages including Finnish**, with Apple's own saturation at 50 chars (F2249-51, F2249-52) | additive smoothing collapses beyond 3-grams; smoothing choice worth 10 points (F2249-9, F2249-10, F2249-14) |
| Word-list / dictionary coverage | **now partly published**: 4–7% false-accept at ~99% recall against *random strings*, and 20.5% of **hand-written** junk accepted **[cont. 3]** | requires word boundaries, which "are not language-independent tasks" (F2249-23); where boundaries exist, HeLI's own word models bought extra F1 and speed (S2249-9, §4.2, background) | the record's own OOV ceiling accepted 512/512 nulls (Stage 0); the benchmark authors call random strings "easier than real junk" (F2249-49, F2249-50) |
| Hidden Markov / confidence accumulators | **yes, an explicit accept rule with a fitted threshold** (Elworthy) | decisions usually within ~10 words; accuracy 71.6% ungated vs 94.2% gated at one token, with abstention (F2249-20) | threshold chosen empirically, "no sounder theoretical basis" (F2249-20); and the reject option's **recall** on real Finnish corpora is 28.7–34.2% at ~99–100% precision, i.e. it refuses only a third of strings a human could not assign (F2249-53) |
| Annealing / beam objective over an LM | **no**; only recovery error against known solutions | 4.1% SER at 32 letters with a 6-gram vs 38.3% for exact 3-gram; failure near 2 observations per symbol | reported on solved ciphers only; no null in which a correctly-scoring non-message is accepted (Stage 4) |
| LLR + Cllr with a discrimination/calibration split **[cont. 2]** | **yes, and it is the reference-anchored kind**: Cllr = 1 for a detector that ignores its input, so "better than nothing" is a number, and PAV splits the loss into ranking and threshold parts | no length law; the requirement is a held-out set of both classes and enough trials that the DET tails are not ragged | the *in-domain* best calibration can lose out-of-domain (Cllr .126 → .376 on mismatched data), and a high-accuracy scorer can be badly calibrated by construction (ECE 16.53% at 3.02% for the smaller model) (F2249-39, F2249-40, F2249-42) |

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


> Note on the task's Stage 0 signposts, checked in the fifth session: `GATHER_2246` is the Latin-square /
> permutation-polynomial note (it corrects the low-bidegree picture and does **not** contain a word-salad
> passage), and the word-salad contrast lives at `GATHER_2233` F2233-16 (a published decode rendered as "a word
> salad with islands", against a difference stream fixed before any language claim) and in
> `notes/SALAD_JUDGE_20261105.md`. `GATHER_2242`'s readability section is the missing-judge statement, as the
> task says. No item here is counted from the two record files; they are background.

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

## Stage 5 [cont. 2] · The judge as a likelihood ratio, and the reader as an unmeasured instrument

The task's named supply is exhausted — of the eleven works it names, four were already credited in the record
(Friedman, the 1993 guide, Dhavare et al. and the annealing family), five could not be obtained, and the rest
are read above. So this session followed the note's own two open questions, and both turned
out to have a published literature the record had never touched. Checked against `notes/` and `notes/gather/`
first: `expected calibration`, `temperature scaling`, `risk-coverage`, `human detection` and `open set` return
zero note hits (`GREPS.md`).

**(a) A score is not a probability, and a more accurate scorer is often a worse-calibrated one.** Guo et al.
measure calibration directly as the expected gap between a model's stated confidence and its accuracy (ECE,
binned, weighted) and find that the gap *grows* with capacity: on CIFAR-100 a 110-layer ResNet is the more
accurate of the two models and its **ECE is 16.53%** against **3.02% for a 5-layer LeNet**, and a single
temperature parameter brings the ResNet to **1.26%** on the same scores (F2249-39). The mechanism they give is
exactly the one that threatens a per-letter judge fitted on a short text: "after the model is able to correctly
classify (almost) all training samples, NLL can be further minimized by increasing the confidence of
predictions", so extra capacity lowers the training loss by making the score *sharper*, not better. On the
image-classification side of the same table, uncalibrated ECE 9.19% falls to **1.85%** under temperature
scaling.

**(b) The decision-theoretic form the record's judge lacks is a log-likelihood ratio with a two-part cost.**
van Leeuwen and Brümmer introduce the measure the speech field uses for exactly this: Cllr integrates the
detection cost over *all* thresholds, has a closed form, and is calibrated so that a detector which ignores its
input and always outputs "no evidence" scores exactly **Cllr = 1**, i.e. zero bits extracted; a badly calibrated
detector **exceeds 1** and is "detrimental to use" against that reference (F2249-42). Their decomposition,
obtained by isotonic regression (PAV) on the scores, splits Cllr additively into a **discrimination loss** (the
best achievable if the threshold were set correctly) and a **calibration loss** (the part that a monotone
rescaling could remove), and their worked example is the point: a fused system has "much better discrimination
power than the single system" while "the calibration error is roughly the same", and restricting trials to
English moves discrimination more than calibration. Two numbers follow for any judge: *is it better than
nothing at all* (Cllr < 1), and *is its failure a ranking failure or a threshold failure*.

**(c) The calibration method that wins in-domain loses out-of-domain, and the difference is large.** McLaren et
al. compare multi-class and binary calibration objectives on the same detector scores, and report the cost of
the choice at 10-second test segments: on matched LRE09 the two are nearly tied (**Cllr .133 / EER 3.3%** for
multi-class against **.126 / 3.3%** for binary calibration on the seen-language subset), but on the mismatched
BABEL set the ranking reverses — multi-class **.313 / 8.1%**, binary **.376 / 9.9%** — and their text says
plainly that the method which gained in-domain "did not maintain its gain" on the held-out condition (F2249-40).
How the out-of-set class is *modelled* is worth the same order of magnitude: on LRE09, giving the reject class
its own model gives Cllr .184 / 4.3%, pooling it .211 / 4.8%, and ignoring it .225 / 5.2%. Their reason for
using Cllr is itself the recommendation this note needs: it measures "both discriminative power and calibration
performance, thus avoiding the need to define cost parameters and a detection threshold for a particular
application" — which is what lets a judge be quoted before anyone knows which error the reader cares about.

**(d) Published open-set false-positive rates are measured against *other natural languages*, which is the easy
negative.** The one open-set text identifier read here (one-class SVM per language on hashed character 4-grams,
ν = 0.05, ten languages from several writing systems, sentence-level) reports average **precision 1.000, recall
0.980, F1 0.989** against **288,000 negative sentences** per language model, English at .998/.975/.986
(F2249-41). Taken at face value that is a false-accept rate of about one in a hundred thousand at sentence length,
which contradicts every pessimistic number above — and the reason is the negative class. The negatives are
sentences in the nine other languages, several in different scripts; a uniform-noise or a frequency-matched
salad is a harder negative than another language, and the paper's own framing is "does this text belong to
language L", not "is this text at all". *Arithmetic* on its own table: 3,200 positives against 288,000
negatives is a 1:90 ratio, so a precision of 1.000 is consistent with a false-accept rate anywhere below about
10⁻⁵ (the 95% bound for zero events in 288,000 is 3/288,000 = 1.04 × 10⁻⁵) and says nothing about a balanced test.

**(e) A human reading is an instrument with a published measurement, and the measurement is chance.** Clark et
al. asked crowd evaluators to say whether a ≥100-word text was human- or machine-written, in three domains, with
780 and 1,170 approved participants in the two experiments. The result: **57.9%** correct against GPT-2 text and
**49.9%** against GPT-3 text, where chance is 50% and the second figure is not distinguishable from it
(t = −0.09, p = 0.93); agreement between evaluators is **Krippendorff's α between 0.00 and 0.10**, and the F1
for spotting the machine text is 0.40–0.60 (F2249-38). Three training interventions — examples, comparison,
and a combination — produced no reliable gain, with α ≤ 0.11 afterwards, and the free-text reasons evaluators
gave "often contradicted each other", formality and errors being cited to justify both verdicts.

**(f) An absolute score is meaningless even when the ordering is fine, and this is measured on noise.** The
detection baseline that the "is this anomalous" literature still uses is the maximum softmax probability, and
its authors report the number that should be read next to the record's 512/512: random Gaussian noise fed to an
MNIST classifier receives a predicted-class probability of **91%**. Their conclusion is precise and separates the
two claims the record keeps merging: the probability "has a poor direct correspondence to confidence" *viewed in
isolation*, yet the probability of incorrect and out-of-distribution examples is nonetheless *lower* than for
correct examples, so "capturing prediction probability statistics about correct or in-sample examples is often
sufficient" for detection (S2249-24, background: supporting F2249-39, no separate item). The same paper's metric
warning applies to every AUROC the record might quote: AUROC ignores base rates, and AUPR depends on which class
is called positive.

**(g) The only way to a *guaranteed* false-accept rate is conformal, and its one assumption is the one a decode
breaks.** Split conformal prediction turns any score into a set with the guarantee P(Y ∈ C(X)) ≥ 1 − α, valid
for "any (possibly uninformative) score function" and any distribution, provided calibration and test points are
**i.i.d./exchangeable** (F2249-43). The authors are explicit that the guarantee is *marginal* — averaged over the
calibration draw, not conditional on the input — that a calibration set of **n = 1000 is sufficient for most
purposes** for stability, and that with a useless score the sets simply become "a random sample of the label
space, where that random sample is large enough to provide valid marginal coverage". A judge built this way
would have a real, checkable α; but a 1,027-glyph decode is a single string drawn from no distribution that the
calibration books share, so the exchangeability premise fails and only the *reject* direction — salad in, "not
text" out, where the salad generator matches the calibration nulls — keeps its guarantee.

**(h) The standards literature states the length and sample-size rules in exactly the currency the record
needs, and its numbers are harsher than anything above.** NIST's random-bit battery fixes α per test and says
the *number of sequences* must be on the order of 1/α — "for a level of 0.001, a sample should have at least
1000 sequences" — because with 100 sequences "it would be rare to observe a rejection" and the wrong conclusion
follows; it also gives per-test minimum sequence lengths that range from **100 bits** (frequency, runs) through
**1,000 bits** to **38,912** (the overlapping-template test), and expects the *distribution* of p-values across
sequences to be uniform, not merely the pass proportion to exceed p̂ ± 3σ (F2249-44). Two consequences for a
judge at 1,027 glyphs: 1,027 clears the small tests and cannot reach the large ones, and a false-accept target of
1% requires about a hundred independent null strings and preferably a thousand — the record's 512-packet nulls
are just adequate, and its single-decode accept call is not a sample at all.

**(i) The one place a length-versus-false-positive pair is published as a formula is watermark detection, and
its failure mode is entropy.** A detector that looks for a generator's list rule tests H₀ = "written with no
knowledge of the rule" with a one-proportion z-test, z = 2(|s|_G − T/2)/√T, and at a threshold of z > 4 the
false-positive rate is the one-sided p-value **3 × 10⁻⁵**, reached by "any watermarked sequence with 16 or more
tokens" in the ideal case; at 128 tokens the published sensitivity is **98.4%** (99.6% with beam search), and the
paper names the failures: "low-entropy (undetectable) sequences", typically memorised text (F2249-45). Two
lessons transfer, one favourable and one not. Favourable: a judge *can* be given a closed-form operating point at
our length if the alternative is a known generative rule, which is exactly what the record's rule families are.
Unfavourable: the power of a likelihood-based detector falls where the text is most predictable, so a decode of
repetitive or formulaic prose is the hardest case, not the easiest — the same finding as F2249-34's
non-monotonic truncation curve, from a different field.

**Arithmetic on the n-gram family at m = 83, which the sources' 27-letter examples hide.** The number of cells
is 83² = **6,889** bigrams, 83³ = **571,787** trigrams and 83⁴ = **47,458,321** four-grams. A 1,027-glyph string
supplies at most 1,026 bigram, 1,025 trigram and 1,024 four-gram *observations*, so the share of each table that
can possibly be seen is 14.9%, **0.18%** and **0.0022%** — and the no-adjacent-repeats property means the bigram
figure cannot exceed 1,026. At a 27-letter alphabet the same counts are 729, 19,683 and 531,441, i.e. 141% (more
observations than cells), 5.2% and 0.19%. So the reachable share of the trigram table is about **29 times
smaller** at 83 than at 27, and of the four-gram table about **87 times** smaller. The smoothing collapse
F2249-9 and F2249-14 measure is therefore not a tuning accident at our parameters, and the add-one failure ("too
much probability mass is moved to all the zeros") is correspondingly worse. This is arithmetic on published
table sizes and the published 1,027-glyph count, not a measurement.

**(j) The one worked case of a "significant message" found in a fixed text, and how it was settled.** McKay,
Bar-Natan, Bar-Hillel and Kalai re-examined the equidistant-letter-sequence claim on the 78,064 letters of
Genesis and settled it without any new statistic: they wrote a rival word list for the same 32 rabbis (83
appellations kept, 20 deleted, 29 added, each change defensible), and that list produces a "significance level
of **one in a million**" in the first 78,064 letters of a Hebrew translation of *War and Peace* while producing
"an uninteresting result in Genesis" (F2249-46). Their own permutation test confirms the scale of the original
figure rather than disputing it — ranks of **5 × 10⁻⁶** and **4 × 10⁻⁶** with one million permutations,
**1.9 × 10⁻⁶** and **6.8 × 10⁻⁷** with two hundred million — so the lesson is not "the p-value was wrong" but
"the p-value was measuring the search, not the text": their conclusion is that the solution "lies in considering,
not fitting of the tests to the data, but **fitting of the data to the tests**", and their decisive evidence is
that an independent re-enactment "produced results in line with random chance". Two things transfer to a
1,027-glyph judge. First, the control that decided it was *a different text of the same length under the same
rule*, which is a null this record has never run at scale. Second, the freedom that produced the result was a
list "more than twice as large as the set actually used" — a countable number of free choices, not a subtle
statistical error, and the record's rule families (551,286 non-translation affine rules, the 83! gauge, the
per-letter swaps) carry far more of them.

**What this adds to the answer in brief.** The earlier sections said a judge needs a reject option, a matched
null and a length ladder. These ten bodies say what the *output* has to be and how to score it: a
log-likelihood ratio, reported as Cllr against an uninformative reference of 1, decomposed into discrimination
and calibration (F2249-42), with a reliability diagram or ECE attached because a high-accuracy scorer can be
badly calibrated by construction (F2249-39), recalibrated on a *mismatched* held-out set because the in-domain
winner can lose out-of-domain (F2249-40), tested against a negative class that is structured non-prose rather
than another language (F2249-41), and not replaced by a human reading, because the closest published
human-detection task sits at chance with near-zero agreement (F2249-38). In the record's own currency: the 1042
judge that accepts 13–14 of 32 salads while keeping 30 of 32 real controls would, on a balanced mix, have a Cllr
above the reference 1, and its published symptom — null scores *above* the bottom of the real distribution — is
a calibration loss, not a discrimination loss, which is why re-tuning its threshold has never fixed it.

## Stage 5 [cont. 3] · The one published plaintext judge with α, power and a base rate, at ten letters

The frequency family has had a published accept/reject calibration since 1918, and nobody in this step's other
twenty-eight bodies quoted it. Friedman's most-frequent-letters test takes the ten most frequent letters of the
target language (ETOANIRSHD for English, 73.9% of running text against 10/26 ≈ 38.5% of random text), scores a
candidate string by how many of those letters it contains, and decides "probably random" or "possibly text"
against a threshold T (F2249-47).

**At ten letters the test is a real decision procedure and the numbers are joint, not one-sided.** With T = 4
on English, 2.4% of true plaintexts are missed, **67.1% of random strings are discarded and 32.9% are kept**,
and the power is therefore ≈67% at α = 2.4%. The predictive values are the part no other source here supplies:
of 1,000 English and 1,000 random ten-letter strings, the "random" decision is right 671 times out of 695
(**96.5%**) and the "English" decision is right 976 times out of 1,305 (**75%**), so **one in four accepted
ten-letter strings is random** despite a 2.4% α (F2249-47). German (T = 4, α 1.9%, power 67%, predictive 75%)
and French (T = 5, α 3.9%, power 86%, predictive 87%) show the threshold moving with the letter set — a Finnish
judge would need its own T, which is the one place this note touches lane 1's table without quoting it.

**At twenty letters the same procedure is close to decisive.** English: T = 10, α = 1.9%, power **90%**,
predictive value **91%**; German T = 11, α = 4.0%, power 96%; French T = 12, α = 4.1%, power 98.5%
(F2249-47). So the frequency family, judged on its own published numbers, goes from "one accepted text in four
is noise" at ten letters to "one in eleven" at twenty — and our decode is 1,027.

**And the source checks its own approximation against real text, which almost nothing else here does.** The
power figures assume independent letters; the author says the assumption "is clearly false for natural
languages", then tests it: 2,000 ten-letter chunks cut from a 20,000-letter Gutenberg extract of *Kim* give an
observed power of **68% against the predicted 67%** and a predictive value of 75% against 75%, with the random
chunks matching their predicted distribution (F2249-48). The reason it survives is structural and worth
carrying: the statistic is a **sum of ten indicator counts**, so its sampling distribution depends only on the
letter frequencies being right, not on their order — the independence assumption is much weaker than the one an
n-gram likelihood makes. In the record's terms: a histogram-level judge is *robust* where the record's null is
*matched*, which is the worst possible pairing, and the n-gram judge is fragile in the way add-one smoothing
shows and also matched-dead. This is why I2249-12 predicts the MFL family's power against a frequency-matched
null collapses to its nominal α.

**Both gibberish-detection bodies supply the false-positive rate the family table was missing, and both attach
the same caveat.** A 2026 benchmark of a dependency-free rule ensemble (word lookup + log-likelihood ratio +
cross-parsing with Fisher voting) scores 5,971 English tweets against 4,000 random strings: the shipped
`english_fusion` profile reaches precision 0.906, recall 0.991 at a **false-positive rate of 6.8%**, a
character-Markov baseline reaches FPR 0.3% at recall 0.822, a language identifier used as a junk filter reaches
FPR 9.4% at recall 0.994, and weights learned on a 20% sample with Optuna move the tuned configuration to
precision 0.941, recall 0.967 at **FPR 4.0%** on the held-out 80% (F2249-49). The authors' own limits are the
useful part: their junk is "random lower-case strings, which are easier than real junk"; the survey-junk set has
"no clean rows, so it measures only the capture rate … it says nothing about false positives"; long documents
are not measured; and 26.4% of the "clean" tweets are mojibake that their encoding checks flag (F2249-49). So a
state-of-practice word-lookup ensemble sits at **4–7% false-accept at ~99% recall against random strings**,
which is forty to seventy times the record's 1% target and still measured against the easy null.

**The 4-gram nonsense tool publishes the one number that answers "can a filter separate human junk" — and it is
20%.** Nostril scores strings by a TF-IDF weighting over letter 4-grams with parameters tuned to *reduce* false
positives, and on 997,636 machine-generated random strings it is 91.70% accurate (82,754 missed, i.e. 8.3% false
negatives), on 2,540 real identifiers 99.76%, on the 218,752-word dictionary 99.96% — but on **1,000
hand-written random strings it is 79.50% (205 missed, 20.5% accepted as meaningful)** (F2249-50). The author's
explanation is the same finding as F2249-29 from a different direction: a person told to type junk on a QWERTY
keyboard produces home-row letters, which are common in English, so hand-made junk carries the statistics of real
words. That is the second published measurement, after Gaskell–Bowern, of human-produced non-text escaping a
text-likeness filter, and its magnitude — one string in five — is the scale a 1,027-glyph human-or-machine salad
should be expected to sit at.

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
| S2249-19 | [Clark, August, Serrano, Haduong, Gururangan and Smith, *All That's "Human" Is Not Gold: Evaluating Human Evaluation of Generated Text*, ACL 2021](https://arxiv.org/pdf/2107.00061) | full text (16 pp), §§2.2–2.4, §3.2–3.3, Table 1 | Crowd evaluation of 100-word-or-longer texts in three domains (stories, news, recipes); 780 (§2) and 1,170 (§3) approved participants; human-versus-GPT-2 and human-versus-GPT-3 discrimination; Krippendorff's α; three training interventions; free-text reason analysis |
| S2249-20 | [Guo, Pleiss, Sun and Weinberger, *On Calibration of Modern Neural Networks*, ICML 2017](https://arxiv.org/pdf/1706.04599) | full text (14 pp), §2–3, Table 1, Fig. 1–2 | ECE/MCE definitions and reliability diagrams; the capacity-versus-calibration experiment on CIFAR-100; the training-dynamics argument; temperature, vector and matrix scaling compared on six datasets |
| S2249-21 | [McLaren, Ferrer, Castan and Lawson, *Calibration Approaches for Language Detection*, Interspeech 2017](https://www.isca-archive.org/interspeech_2017/mclaren17_interspeech.pdf) | full text (5 pp), §2–3 definitions, §5.1–5.2, Tables 1–2 | Multi-class versus binary calibration objectives for language detection LLRs; Cllr and EER on LRE09 Deployment and on mismatched BABEL, 10-second segments; the cost of how the out-of-set class is modelled |
| S2249-22 | [Malmasi, *Open-Set Language Identification*, arXiv:1707.04817 (2017)](https://arxiv.org/pdf/1707.04817) | full text (10 pp), §2.1, §4–6, Table 2 | One-class SVM per language on hashed character 4-grams; ten languages from several writing systems; 32k sentences per language; sentence-level test of 3,200 positives against 288,000 negatives per model; per-language precision/recall/F1 |
| S2249-23 | [van Leeuwen and Brümmer, *An Introduction to Application-Independent Evaluation of Speaker Recognition Systems*, in Speaker Classification I (LNCS), 2007](https://lands.cls.ru.nl/literature/leeuwen.2007.12.pdf) | full text (27 pp), §3.1–3.4, Fig. 1–3, §3.6, Fig. 5–6 | The LLR form of a detection score, Cllr and its closed form, the uninformative reference detector, the PAV/isotonic discrimination-versus-calibration decomposition, DET and APE curves, the sample-size and 1:10 trial-ratio caveats |
| S2249-24 | [Hendrycks and Gimpel, *A Baseline for Detecting Misclassified and Out-of-Distribution Examples in Neural Networks*, ICLR 2017](https://arxiv.org/pdf/1610.02136) | full text (12 pp), §1–2 (metrics), §3 | Maximum softmax probability as an anomaly score; the 91% confidence on Gaussian noise; the AUROC/AUPR base-rate argument; the in-distribution versus out-of-distribution score comparison. **Background: quoted, not counted** (`notes/gather` has no prior row for it, but its one point is a supporting instance of F2249-39). |
| S2249-25 | [Angelopoulos and Bates, *A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification*, arXiv:2107.07511 (2022)](https://arxiv.org/pdf/2107.07511) | ch. 1–2 (split conformal), §2.1 (score functions), §4.4 (calibration-set size), selected appendices | The coverage guarantee and its assumptions, marginal versus conditional coverage, the score-function-independence result, calibration-set size and the Beta coverage distribution, exchangeability as the single premise |
| S2249-26 | [NIST, *A Statistical Test Suite for Random and Pseudorandom Number Generators for Cryptographic Applications*, SP 800-22 Rev. 1a (2010)](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-22r1a.pdf) | §2 (test descriptions and minimum lengths), §4.2 (proportion of sequences, p-value uniformity), §5 (interpretation and recommendations) | Per-test minimum sequence lengths (100, 1,000 … 38,912 bits), α guidance (0.001–0.018), the rule that the number of sequences should be ~1/α, the pass-proportion interval p̂ ± 3σ, and the p-value-uniformity check |
| S2249-27 | [Kirchenbauer, Geiping, Wen, Katz, Miers and Goldstein, *A Watermark for Large Language Models*, ICML 2023](https://arxiv.org/pdf/2301.10226) | full text (13 pp), §1–2, §4.1 (hard watermark), §6 (sensitivity), Table 1 | A one-proportion z-test against H₀ = "no knowledge of the red-list rule"; the z > 4 threshold and its 3 × 10⁻⁵ one-sided p-value; the minimum detecting length (16 tokens ideal, 128 tokens practical at 98.4%); the type-II analysis and its low-entropy failure cases |
| S2249-28 | [McKay, Bar-Natan, Bar-Hillel and Kalai, *Solving the Bible Code Puzzle*, Statistical Science 14(2), 1999](https://users.cecs.anu.edu.au/~bdm/dilugim/StatSci/StatSci.pdf) | full text (45 pp), §1 (ELS definition), §2 (permutation test), §6 (War and Peace), §12 (conclusions) | The equidistant-letter-sequence experiment on the 78,064 letters of Genesis; WRR's permutation ranks and their refinement with 200 million permutations; the rival appellation list and its one-in-a-million result in War and Peace; the "fitting of the data to the tests" diagnosis; the independent re-enactment at chance |

| S2249-29 | [Pommerening, *Language Statistics*, ch. 1: "Recognizing Plaintext: Friedman's Most-Frequent-Letters Test" (lecture notes, Univ. Mainz; 89-pp PDF hosted by the 4el.ch cryptography library)](https://www.4el.ch/crypto/bibliotheque/PDF/Pommerening.pdf) | ch. 1 in full: §"Friedman's Procedure", §"The distribution of MFL scores", §"A statistical decision procedure", Tables 1–4, §2 "Empirical results", Tables 5–6, Figs. 1–2 | Friedman's 1918 MFL test (Riverbank Publication No. 16) as a decision procedure: the ten-letter subset and its coverage, the binomial model for random strings, thresholds with α and power at r = 10 and r = 20 for English, German and French, predictive values, and an empirical check on 2,000 ten-letter chunks of a Gutenberg text against 2,000 random chunks |
| S2249-30 | [*How Much Junk Do Rules Catch? Evaluating and Tuning pygarble, a Dependency-Free Gibberish Screener, on Survey Responses and Social-Media Text*, preprint, Zenodo, 2026-10-12](https://doi.org/10.5281/zenodo.23312785) · [benchmark page with the full tables](https://brightertiger.github.io/pygarble/benchmarks.html) | abstract and the benchmark page's methods, both results tables, the "What this shows" section, the held-out and five-draw tables, and the dataset-limits section | A 32-strategy rule ensemble (word lookup, log-likelihood ratio, cross-parsing, Markov, mojibake, control characters) against two public English short-text sets: 3,513 survey junk rows (capture only) and 5,971 tweets against 4,000 random strings (precision, recall, FPR), plus Optuna-tuned weights on a 20% split scored on the held-out 80% |
| S2249-31 | [Hill, *Nostril: A nonsense string evaluator written in Python*, JOSS 3(25):596, 2018](https://joss.theoj.org/papers/10.21105/joss.00596.pdf) · [project README with the result tables](https://github.com/casics/nostril/blob/master/README.md) | the 2-page paper in full (design, training set, tuning objective) and the README's four result tables and its "vexing result" note | A TF-IDF score over letter 4-grams, parameters tuned by NSGA-II to reduce false positives, trained on concatenated real words and millions of synthetic strings; measured on the system dictionary, 2,540 identifiers, 997,636 machine-generated random strings and 1,000 hand-written random strings |
| S2249-32 | [Toftrup, Sørensen, Ciosici and Assent, *A reproduction of Apple's bi-directional LSTM models for language identification in short strings*, EACL 2021 Student Research Workshop, pp. 36–42](https://aclanthology.org/2021.eacl-srw.6.pdf) · [code](https://github.com/AU-DIS/LSTM_langid) | full text (7 pp), §§3–5.4, Tables 1–2, Figs. 2–5 | A reproduction of Apple's character bi-LSTM identifier on OpenSubtitles and Universal Dependencies, evaluated at **10-character** strings over **20 Latin-script languages including Finnish, Estonian and Hungarian**; acc@1/acc@3/acc@5 against langid.py and pre-trained and re-trained fastText; confusion matrices by language family; storage footprints |
| S2249-33 | [Apple Machine Learning Research, *Language Identification from Very Short Strings* (2019-07-24)](https://machinelearning.apple.com/research/language-identification-from-very-short-strings) | the article in full: architecture section, the K = 20 / M ≈ 250 statement, the 10- and 5-character evaluation, the 50-character saturation sentence, storage figures | The industry body behind S2249-32: one bi-LSTM per script, 20 Latin-script languages, ~250-character inventory, 10-character Latin and 5-character Hanzi confusion matrices, error reductions of 15–60%, and the only stated length ceiling ("no additional accuracy beyond the first 50 characters") |
| S2249-34 | [Jauhiainen, Piitulainen, Axelson and Lindén, *Language Identification as part of the Text Corpus Creation Pipeline at the Language Bank of Finland*, CLARIN annual proceedings (2022)](https://helda.helsinki.fi/server/api/core/bitstreams/bf13d4b7-ec84-4467-aff3-a0210c3da9bf/content) | full text (10 pp), §1–2 (corpora), §3 (annotation protocol, Tables 1–3), §4 (Tables 4–5, development sets, and the test-set micro F1), §5 (error analysis), §6 | HeLI-OTS on two manually annotated Finnish corpora (National Library newspaper OCR starting 1820; Suomi24 forum text 2001–2017): per-language recall/precision/F1 with and without dialect models on the **development** sets, an explicit **"unknown" (undeterminable) class**, test micro F1 87.11/97.60, and a letter-level error analysis naming Karelian, Ingrian and Estonian as Finnish's confusions |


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
| F2249-38 | [S2249-19, Table 1, §2.4, §3.2](https://arxiv.org/pdf/2107.00061) | Evaluators choosing between human and machine text of ≥100 words were correct **57.9%** of the time against GPT-2 text and **49.9%** against GPT-3 text (chance 50%; t = −0.09, p = 0.93 for the latter), with per-domain GPT-3 accuracy 0.48/0.51/0.50, F1 at spotting the machine text 0.40–0.60, **Krippendorff's α 0.00–0.10**, and no reliable gain from any of three training interventions (α ≤ 0.11 after). Free-text justifications "often contradicted each other", citing the same features for both verdicts. | The record's fallback position — "a reader looked at it and it is not text" — has a published measurement on the closest analogue, and the measurement is chance with near-zero agreement. A judgement that "the continuation is not readable" is therefore not evidence about the plaintext unless the reader is calibrated on the same null; which is what I2249-9 asks for. |
| F2249-39 | [S2249-20, §1, §3, Fig. 2, Table 1](https://arxiv.org/pdf/1706.04599) | Calibration is measured as the weighted gap between confidence and accuracy (ECE, 15 bins). On CIFAR-100 the **more accurate** 110-layer ResNet has **ECE 16.53%** against **3.02%** for a 5-layer LeNet, and one temperature parameter cuts the ResNet to **1.26%** on the same scores; on the image side, an uncalibrated 9.19% falls to **1.85%**. The stated mechanism: once training samples are classified correctly, "NLL can be further minimized by increasing the confidence of predictions", so capacity buys sharpness rather than correctness. | A judge can rank well and report nonsense confidences, and the two failures are independent. Any "the score is X, so the decode is probably text" step needs a reliability diagram on held-out material at the record's own length; the record has never produced one, and its 512/512 NONE acceptance is the signature of a score whose scale, not whose ordering, is wrong. |
| F2249-40 | [S2249-21, Table 1, Table 2, §5.1–5.2](https://www.isca-archive.org/interspeech_2017/mclaren17_interspeech.pdf) | Same scores, two calibration objectives: on matched LRE09 (seen languages) multi-class **Cllr .133 / EER 3.3%** against binary **.126 / 3.3%**, a near-tie; on mismatched BABEL, multi-class **.313 / 8.1%** against binary **.376 / 9.9%**, a reversal, and the authors state the in-domain gain "did not maintain" on the held-out condition. Modelling the reject class separately is worth the same order: LRE09 out-of-set model individual **.184 / 4.3%**, pooled **.211 / 4.8%**, ignored **.225 / 5.2%**. Cllr is preferred precisely because it measures "discriminative power and calibration performance" without fixing a threshold. | For a 1,027-glyph decode every calibration set is mismatched — the decode is not a book, not a UDHR page and not a 10-second segment. A judge tuned on natural prose and quoted on a decode is in the BABEL column, not the LRE09 one, and the published penalty for that move is about +0.06 to +0.15 Cllr. |
| F2249-41 | [S2249-22, §2.1, §4–5, Table 2](https://arxiv.org/pdf/1707.04817) | A one-class SVM per language (linear kernel, ν = 0.05, character 4-grams hashed to 2^18 with MurmurHash3), trained on 28,800 sentences of one language and tested at sentence level against 3,200 positives plus **288,000** negatives from nine other languages in several writing systems, gives average **P 1.000 / R 0.980 / F1 0.989**; English .998/.975/.986. | The strongest published open-set false-accept figure in this note, and it is measured against *other natural languages*, i.e. the easy negative. **Arithmetic** on its own design: 3,200 against 288,000 is a 1:90 ratio, so precision 1.000 only bounds the false-accept rate below ~3 × 10⁻⁵ *for that negative class*, and nothing in the paper tests a shuffled or frequency-matched non-language. |
| F2249-42 | [S2249-23, §3.1–3.4, Figs. 1–3, §3.6](https://lands.cls.ru.nl/literature/leeuwen.2007.12.pdf) | A detection score is treated as a **log-likelihood ratio**, and its quality as Cllr, the detection cost integrated over every threshold, which has a closed form. The scale is fixed so that a detector ignoring its input scores **Cllr = 1** (zero bits extracted); 1 − Cllr is the information the detector extracts; a badly calibrated detector "can do worse than this", exceeding 1 and being "detrimental to use". Isotonic regression (PAV) on the scores splits Cllr additively into **discrimination loss** and **calibration loss**, and the worked comparison shows a fused system with much better discrimination and roughly the same calibration error, while restricting trials to one language moves discrimination more than calibration. Trial ratios of 1:10 and the raggedness of DET tails at low error counts are both flagged. | This is the missing output format and the missing scorecard in one: a judge should emit an LLR, be reported as Cllr against the 1.0 reference, and say whether its failure is ranking or threshold. The record's best judge — 30/32 real kept, 13–14/32 salads accepted — is above the reference on a balanced mix, and its symptom (null scores above the bottom of the real range) is a calibration loss, which is why threshold re-tuning has never fixed it. |
| F2249-43 | [S2249-25, ch. 1–2, §2.1, §4.4](https://arxiv.org/pdf/2107.07511) | Split conformal prediction gives sets with **P(Y ∈ C(X)) ≥ 1 − α** for *any* score function and any distribution, but only under i.i.d./exchangeability of calibration and test points; the guarantee is **marginal** (averaged over the calibration draw) and not conditional; usefulness is "primarily determined by the score function", and a useless score yields "a random sample of the label space, where that random sample is large enough to provide valid marginal coverage"; **n = 1000** calibration points is "sufficient for most purposes" for stability, with coverage itself a Beta-distributed random variable at finite n. | The rigorous form of the record's 1%-false-accept target: it needs a calibration set of nulls *and* real texts, a stated α, and a check of exchangeability. A decode is exchangeable with no book, so only the reject direction (salad → "not text") inherits the guarantee, which sharpens I2249-3 rather than replacing it. |
| F2249-44 | [S2249-26, §2, §4.2, §5](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-22r1a.pdf) | Per-test minimum sequence lengths run from **100 bits** (frequency, runs) and **1,000 bits** to **38,912 bits** (overlapping template); α is to be fixed in **[0.001, 0.018]**; the *number of sequences* must be "on the order of the inverse of the significance level (α⁻¹)" — "for a level of 0.001, a sample should have at least 1000 sequences" — because with only 100 sequences "it would be rare to observe a rejection" and the wrong conclusion "may be drawn"; acceptance is judged by the pass proportion lying within **p̂ ± 3σ** (e.g. .99 ± .0094 at m = 1000) **and** by the p-values being uniform across sequences. | The standard's own arithmetic says a 1% false-accept claim needs ~100 independent null strings and preferably ~1,000, and that a test whose minimum length exceeds the text simply cannot be applied. The record's 512 null packets meet the sample rule; its per-decode accept call has a sample size of one, which no published battery would accept as a verdict. |
| F2249-45 | [S2249-27, §4.1, §6, Table 1](https://arxiv.org/pdf/2301.10226) | With T tokens, the detector's statistic is z = 2(|s|_G − T/2)/√T under the null "written without knowledge of the rule"; rejecting at **z > 4** has a false-positive rate of **3 × 10⁻⁵** and is reached by any sequence of **16 or more** tokens in the ideal case, while at **128 tokens** the measured sensitivity is **98.4%** (99.6% under beam search). The stated failure mode is "low-entropy (undetectable) sequences", usually memorised human text, with 100% detection on the 375/500 generations above the 25th entropy percentile. | The only closed-form length/α pair in this note: at our length the operating point is not the problem — if the alternative is a *known* generative rule, a 1,027-glyph string is 8× the 128-token rung. But the paper also publishes the counter-intuitive part: power collapses where the text is predictable, so a repetitive decode is the hard case. **Arithmetic**: 1,027 glyphs against 128 tokens is a ratio of about 8. |
| F2249-46 | [S2249-28, §2, §6, §12](https://users.cecs.anu.edu.au/~bdm/dilugim/StatSci/StatSci.pdf) | In a 78,064-letter text, an equally defensible rival word list (83 appellations kept, 20 deleted, 29 added) yields a "significance level of one in a million" in a Hebrew *War and Peace* and "an uninteresting result in Genesis"; the original permutation ranks are 5 × 10⁻⁶ and 4 × 10⁻⁶, refined to 1.9 × 10⁻⁶ and 6.8 × 10⁻⁷ with 2 × 10⁸ permutations, so the statistic was not miscalculated; the resolution is "not fitting of the tests to the data, but fitting of the data to the tests", and an independent re-enactment gave "results in line with random chance". | The canonical worked case of the record's exact situation — a fixed text, a large rule space, a striking "significance" — and the standard that settled it: a matched different text of the same length under the same rule, plus a count of free choices. The record has neither, and its rule families carry far more freedom than a doubled word list. Scale caveat: 78,064 letters is 76 times a 1,027-glyph decode, so the published one-in-a-million is not a number the record can quote at its own length. |

| F2249-47 | [S2249-29, ch. 1, Tables 2–4, §"A statistical decision procedure"](https://www.4el.ch/crypto/bibliotheque/PDF/Pommerening.pdf) | The MFL test: the ten most frequent letters are ETOANIRSHD for English, "73.9% of an average English text but only 10/26 ≈ 38.5% of a random text"; score = cumulative frequency of those letters in the candidate; decide against T. English r = 10: T = 4, **miss 2.4% of plaintexts, keep 32.9% of random strings**, power ≈67% at α 2.4%; predictive value **96.5% for "random" (671/695)** and **75% for "English" (976/1305)**, i.e. "one out of four selected texts will be random". German r = 10: T = 4, α 1.9%, power 67%, predictive 75%; French T = 5, α 3.9%, power 86%, predictive 87%. r = 20: English T = 10, α 1.9%, power **90%**, predictive **91%** (981/1081); German T = 11, α 4.0%, 96%; French T = 12, α 4.1%, 98.5%. The author names the choice: "she wants to bound the number of missed true plaintexts at a very low level—a missed plaintext renders the complete cryptanalysis obsolete". | The one plaintext judge in the record's literature with **both** error rates published at lengths *shorter* than the decode, and the only one that reports the base-rate consequence. Two transferable facts: the family is decisively calibrated against uniform random letters at 10–20 letters, so length is not what limits it at 1,027; and the threshold T moves with the letter set (4 / 4 / 5 at r = 10), so a Finnish T cannot be borrowed. |
| F2249-48 | [S2249-29, ch. 1 §2, Tables 5–6, Figs. 1–2](https://www.4el.ch/crypto/bibliotheque/PDF/Pommerening.pdf) | The power calculation assumes independent letters and the author states "this assumption is clearly false for natural languages", so he tests it: 2,000 ten-letter chunks cut from a 20,000-letter Gutenberg extract of Kipling's *Kim*, scored with a published Perl script, give **observed power 68% against the predicted 67%** and predictive value 75% against 75%; 2,000 random chunks match their predicted distribution. The same check is repeated for German and French. | The only body here that validates a text-likeness statistic's *theoretical* power against real text at the length it claims, and the validation holds. The reason is structural: the statistic is a sum of ten indicator counts, so it depends on the histogram and not on order — which is exactly why a **frequency-matched** null leaves it no power (I2249-12), while the n-gram family both fails the same null and also suffers the smoothing fragility of F2249-9/F2249-14. |
| F2249-49 | [S2249-30, methods, both results tables, "What this shows", dataset limits](https://brightertiger.github.io/pygarble/benchmarks.html) | A rule ensemble including **word lookup**, log-likelihood ratio and cross-parsing, at shipped defaults against 5,971 English tweets and 4,000 random strings: `english_fusion` precision **0.906**, recall **0.991**, **FPR 0.068**; the default `english` profile precision 0.656 at FPR 0.332; a character-Markov detector precision 0.995, recall 0.822 at **FPR 0.003**; a language identifier used as a junk filter 0.876/0.994 at FPR 0.094. Optuna weights from a 20% sample give precision 0.941, recall 0.967 at **FPR 0.040** on the held-out 80% (five draws: 0.930 ± .016, 0.976 ± .023, 0.049 ± .012). The authors' limits: "Its only junk is random lower-case strings, which are easier than real junk"; the survey-junk set has "no clean rows, so it measures only the capture rate … it says nothing about false positives"; "Long documents are not measured"; 26.4% of the clean tweets are mojibake. | The published false-positive rate the family table was missing, and its size: **4–7% at ~99% recall**, forty to seventy times the record's 1% target, obtained on negatives the authors themselves call easy. It also shows the trade-off is not free: the detector that reaches FPR 0.3% loses 17 recall points. **Arithmetic** on its own table: with 4,000 junk against 5,971 clean the junk prior is 0.40, so precision 0.906 is consistent with a false-accept rate near 0.07 and cannot be read as a false-accept rate below 0.05. |
| F2249-50 | [S2249-31, paper §"Design" and README result tables](https://github.com/casics/nostril/blob/master/README.md) | Letter 4-gram TF-IDF, parameters tuned by NSGA-II explicitly "to reduce false positives": 99.96% on the 218,752-word system dictionary (89 flagged), 99.76% on 2,540 real identifiers, **91.70% on 997,636 machine-generated random strings** (82,754 missed), but **79.50% on 1,000 hand-written random strings** (205 missed, i.e. 20.5% judged meaningful). The author's diagnosis: people told to type junk "are likely to use a lot of characters from the home row (a-s-d-f-g-h-j-k-l), and those actually turn out to be rather common in English words", so what looks random "actually not that random". Also states the tool "does not perform well on very short text" and enforces a 6-character floor. | The second published measurement of **human-produced** non-text passing a text-likeness filter, and the sharper one because it is a purpose-built filter tuned on the right side of the trade-off: one string in five gets through. It is the same finding as F2249-29 at a different scale and with a mechanism — human junk inherits word statistics — which is the strongest published support for treating the record's salad family as strictly harder than any null the classical statistics were calibrated on. |
| F2249-51 | [S2249-32, §4–5.3, Tables 1–2, Figs. 3–5](https://aclanthology.org/2021.eacl-srw.6.pdf) | At a fixed **10-character** test rung over **20 Latin-script languages including Finnish, Estonian and Hungarian**, five-fold CV: bi-LSTM **acc@1 86.93 / acc@3 96.07 / acc@5 97.78** on Universal Dependencies and **91.37 / 98.14 / 98.93** on OpenSubtitles; pre-trained fastText 70.45 and 67.73; re-trained fastText 77.92 and 84.13; **langid.py 61.73 and 53.47**. The authors' reading is that the large acc@1→acc@3 jump "might be a symptom of confusion of related languages", and their confusion matrices show three clusters — Romance, West Germanic, and Danish/Norwegian/Swedish — with no collapse outside them. Limit worth stating plainly: this is **one rung, not a curve** — the setup trims samples to 50 characters and evaluates at 10, and no per-length table is reported — so it bounds what ten characters buy without giving a length law. | The one published recent evaluation *at a short rung* that contains Finnish, and it contradicts the impression left by F2249-9: ten characters give 87–91% when the candidate set is 20 European languages in one script, and 63% when it is 281 languages in many scripts. So the record's judge cannot adopt "a language is nameable at N characters" without naming its candidate set, its script and whether the test string is genuinely in one of the candidates. English-versus-Finnish is not a neighbour pair, so this is the favourable regime. |
| F2249-52 | [S2249-33, architecture and results sections](https://machinelearning.apple.com/research/language-identification-from-very-short-strings) | The production system's own statement of scope: **K = 20 Latin-script languages**, a character inventory of about **M = 250**, separate networks per script because "mixing scripts … resulted in higher confusability", evaluation at **10 characters** (Latin) and **5 characters** (Hanzi/Kana), error reductions of 15–60% over the previous n-gram model, and one length ceiling: "we didn't gain any additional accuracy beyond the first **50** characters of a sequence". It also states the regime it was built for: for "short strings of only **10–50** characters, past n-gram approaches based on cumulative frequency addition tend to fall short". | A published 50-character saturation for a closed 20-language Latin task: past 50 characters more text buys nothing *for language choice*, which is the opposite of what the record's judges have assumed ("read more, then decide"). Per-language accuracies are only in figures, so no Finnish number is quoted from this body. |
| F2249-53 | [S2249-34, §3–4, Tables 1–5](https://helda.helsinki.fi/server/api/core/bitstreams/bf13d4b7-ec84-4467-aff3-a0210c3da9bf/content) | On manually annotated real Finnish text the identifier's **"unknown" (undeterminable) class** — strings that are only proper names, only numbers, or too damaged to judge — has recall **28.70%** with precision **99.18%** on the National Library newspaper set (1,683 development sentences annotated unknown) and recall **34.23%** with precision **100%** on Suomi24 (149 development sentences). Finnish itself: recall 88.71 / F1 92.86 rising to 91.35 / 93.34 with dialect models on the newspaper development set, and 95.95 / 97.77 rising to 98.27 / 98.75 on Suomi24; German, on 43 sentences, has **precision 45.59%**. Held-out test micro F1, with the dialect models: **87.11 (NLF) and 97.60 (Suomi24)**; per-language test figures are not tabulated. | The closest published measurement of the *reject* direction on Finnish: the reject option is precise and has poor recall — it declines to name about two-thirds of the strings a human annotator also could not name. That is the mirror image of the record's problem, where the judge accepts salads at 13–14 of 32, and it says a "neither" answer is cheap to make safe and expensive to make sensitive. |
| F2249-54 | [S2249-34, §5–6](https://helda.helsinki.fi/server/api/core/bitstreams/bf13d4b7-ec84-4467-aff3-a0210c3da9bf/content) | The confusion mechanism, named: of **75** misidentified Finnish sentences, **8** became Karelian, **6** Ingrian and **5** Estonian, several of them well-formed Finnish ("Ei eletä.", "Kolmestihan se sinne kaislikkoon lensi."), because the Ingrian training corpus holds only **582 words** and "any word seen in the Ingrian training corpus is also heavily scored". Separately, **OCR had inserted extra spaces inside words**, and because the scorer "uses spaces in word tokenization and gives each word equal value", split words are treated as words and pull the verdict; the authors propose ignoring spacing entirely. | Two transferable failure modes for a decode judge: a very small reference sample can make a single shared token decisive, and any score that weights *tokens* is corrupted by a segmentation that is wrong — which is exactly the position of a 1,027-glyph decode with no word boundaries. It also fixes Finnish's nearest confusions as Karelian/Ingrian/Estonian, not English. |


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
| I2249-9 | **CLLRAUDIT [cont. 2]** — recast the record's best readability judge as a log-likelihood ratio and report Cllr, split into discrimination and calibration loss, instead of an accept/reject count. | F2249-39, F2249-40, F2249-42 | Take the frozen 4-gram and OOV judge (`results/small_key_gate_20261102/`), map its score to an LLR by isotonic regression on a *development* half of the 384 real packets and the 512 NONE packets, then evaluate on the held-out half plus matched salads; report Cllr, Cllr − Cllr_min, and ECE, on a 50/50 and a 1:10 mix. | Cllr > 1 on the 50/50 mix — i.e. the judge is worse than saying nothing — and the decomposition puts most of the excess in the calibration term, not the discrimination term; so no threshold move can rescue it and only a new feature family can. | 2–3 h |
| I2249-10 | **EASYNEG [cont. 2]** — move the null from "other natural languages" to "structured non-prose" in the record's own reject test, following Malmasi's design with a harder negative class. | F2249-41, F2249-23 | Score 1,027-glyph strings from four negative classes: nine other natural languages (including Livvi-Karelian, Estonian, Hungarian, German), frequency-matched no-double salads, Gaskell–Bowern gibberish cut to length, and real English/Finnish windows; report precision, recall and the false-accept rate for each negative class separately at the same operating point. | The other-language false-accept rate is at least an order of magnitude lower than the salad rate, so the published open-set figures (1.000 precision over 288,000 negatives) are reproduced only for the easy class and the record's judge has been failing on the hard one. | 2 h |
| I2249-11 | **CONFBATTERY [cont. 2]** — build the judge as a split-conformal reject test with a stated α, then *test its own coverage* on a held-out batch, following the standard battery's two-part acceptance rule rather than a single pass proportion. | F2249-43, F2249-44 | Calibrate on 1,000 null strings (500 matched salads, 500 real prose windows of 1,027 glyphs), form the conformal p-value for a 1,027-glyph query, and check both the pass proportion (p̂ ± 3σ) and the uniformity of p-values across 200 held-out queries; repeat with the calibration and query sets swapped between books and between salad families. | Marginal coverage holds for the salad direction (≈1 − α within the binomial band) but fails for the book-held-out direction, so the test certifies "not a salad" without certifying "is text" — and the p-value histogram shows a spike at 1 for the salads, which is the published signature of an uninformative score rather than a good one. | 2–3 h |
| I2249-12 | **MFLCALIB [cont. 3]** — take the one plaintext judge with published α and power (Friedman's most-frequent-letters test) and measure its power at 1,027 letters against a **frequency-matched** null instead of uniform random letters, then set that beside the same statistic's published 67%/90% at 10/20 letters. | F2249-47, F2249-48, F2249-3 | Implement the published MFL score for a 27-symbol English set with the published ten-letter subset (not the Eye histogram); calibrate T on 10,000 real-prose strings of 1,027 letters to α = 1%, then measure power against uniform random strings and against 0th- and 1st-order strings built from the same histogram; repeat at 100, 300 and 1,027 letters to rebuild the length ladder on both nulls. | Power is ≈99% against uniform random letters at every rung (the published curve plus length), and **≈α by construction against the frequency-matched null at every rung**, because the statistic is a function of the histogram; so the family with the best published calibration is the one provably blind to the record's null, and the ladder shows no gain with length on it. | 1.5–2 h |
| I2249-13 | **PREVALENCE** — restate the record's judges as *predictive values* at a realistic candidate prevalence instead of as α/β, following the one source that reports both. | F2249-47, F2249-49, `results/small_key_gate_20261102/HELDOUT.json` | Using no new data: take the published `english_fusion` operating point (recall 0.991, FPR 0.068) and the record's 1042 judge (30/32 real, 13–14/32 salad), and compute the posterior that an accepted string is real text as the salad prior moves from 1:1 to 1:1000; report the prior at which it falls below 1/2 and below 1/10. | At the 1042 judge's rates the posterior drops below 1/2 once salads outnumber real strings beyond about 1:1 and below 1/10 near 1:9, so a solver that emits hundreds of candidates and one truth cannot be graded by an accept/reject judge without a prevalence correction — a stronger statement than "the false-accept rate is too high". | 1 h |

| I2249-14 | **EARLYGATE** — move the judge's first decision down from 1,027 glyphs to the shortest published rung: score a partially mapped decode at 10, 20 and 50 glyphs with a closed-set English/Finnish identifier, and report its accuracy against the same strings in known plaintext. | F2249-51, F2249-52 | Take 1,000 public English and Finnish windows each of 10, 20, 50 and 1,027 characters, apply a rank-mapped alphabet so letter identity is unknown, and fit a 2-language n-gram model on held-out books; report accuracy at each rung and the same model's accuracy on the Eye's own two isomorph prefixes (24 shared glyphs) once mapped. | At 10 mapped glyphs English-versus-Finnish is already ≥85% (the two languages share few n-grams and sit in different families, unlike the 20-language European set), so a decode's first 24 glyphs can be graded long before 1,027 and a bad branch pruned at cost 1/40 of a full read; the catch is that 10 glyphs is about 0.6 of a Finnish word, so the earlier gate is only valid if the plaintext is a continuous letter stream and not word-separated. | 1.5–2 h |
| I2249-15 | **REJECTRECALL** — measure the reject direction of the record's own judge the way the Finnish corpus study does, as recall on a class of genuinely unassignable strings rather than as precision. | F2249-53 | Build a negative class of 500 strings that a human annotator cannot assign a language to (proper-name lists, number strings, OCR-mangled fragments, and the record's matched salads), then report the existing judge's reject recall at the threshold that keeps 99% of real prose. | Reject recall lands in the same 30–35% band as the published Finnish figure, because a score fitted to accept prose keeps accepting anything with prose-like letter statistics; so the published 13–14/32 salad acceptance is not a tuning failure but the expected recall of the reject class at that operating point. | 1.5 h |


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

**Third session's check.** The five new bodies are clean on the same test: `expected calibration`,
`temperature scaling`, `risk-coverage` and `human detection` return zero hits across `notes/` and
`notes/gather/`, and `open set` returns only S2249-18's own "open-set" usage in this note plus one unrelated
GATHER_2148 line. `Guo` and `Clark` return many hits as surnames (Guo Jun in the CIPHERTEXT notes, Clark's
optimisation papers at S2158-1), none of which is either body. The one near-duplicate is real and is recorded
rather than counted: **the annealing slot in Stage 4 is already covered by three credited bodies** — Clark and
Dawson's optimisation heuristics (S2158-1, mean key entries correct rising from 10.73/27 at 100 positions to
25.08/27 at 800), Kopal's fixed-temperature homophonic annealing (S2158-25), and Tamburini's coupled annealers
(S2158-24) — so no new annealing body was sought and the family table's annealing row is unchanged apart from
the pointer. That is also the reason this session spent its reading on calibration rather than on Stage 4.

**Fourth session's check.** The three new bodies are clean: `pygarble` and `Nostril` return zero hits
anywhere in `notes/`, and `MFL` returns zero. `gibberish` (10 files) and `nonsense` (9) return only
passing uses in other notes, never a detection method with a measured rate. `predictive value` returns one hit,
in GATHER_2158 (the 1993 guide, on Bayesian priors), not a computation. Two near-duplicates are real and are
recorded rather than counted:

* **Friedman's high-frequency-letter judging is already in the record as a device, not as a statistic.**
  S2139-19 is Friedman's *Methods for the Solution of Running-Key Ciphers* (1918, Riverbank 16) and its
  credited item F2139-20 quotes "best assortment of these high-frequency letters" as a way to keep column
  candidates in a depth. That row says *what* he judged with; Pommerening says *how well it works* — the
  threshold, both error rates and the predictive value, none of which F2139-20 carries. The 1918 MFL test
  itself is also not in the already-credited IC paper (S2214-14), which begins from the coincidence count.
  The item is therefore counted once, and this note records that the *device* was already known.
* **The `.038/.066` coincidence contrast is not reused here.** Pommerening's chapter also restates it; as in
  the first session's treatment of the War Department printing, a restatement of an already-quoted definition
  earns nothing.
**Fifth session's check.** The three new bodies are clean: `Toftrup`, `bi-LSTM`, `biLSTM`, `OpenSubtitles` and
`acc@3` return **zero** hits anywhere under `notes/`, and the eighteen files that match `Apple` are all Apple
Music, Apple clang or XNU, never a language-identification body. `langid.py` itself is the already-credited S2249-8, so
the new bodies are counted only for their 10- and 50-character statements and not for using it as a baseline. Two near-duplicates are real and are recorded rather
than counted: (i) **the HeLI-OTS software is already credited twice** (S2249-17, S2249-18), and the new body is
a third *application* of it to Finnish corpora, counted because it is the only place in this literature that
publishes a **reject-class recall** rather than a reject-class precision; (ii) **character-level neural
identifiers are not new to the record**, but no earlier lane-2 note has a length-versus-accuracy curve for one,
so the Apple and reproduction bodies are counted once for the 10- and 50-character statements and nothing is
claimed for the architecture. The note also records that neither new length body tests a "neither" class, so
their accuracies are closed-set figures and are not compared with F2249-13's open-set numbers as if they were
the same quantity.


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

Five sessions, `date -u` samples behind the split. The session-3 and session-4 spans as first written are
superseded by the correction under session 4.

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

**Session 3 (08:56:48–09:27).** Re-reading this note, the three record files the task names and the duplicate
greps, 08:56–08:59 (3 min reading). Retrieval and reading of ten bodies, 08:59–09:19: Clark, Guo and McLaren
08:59–09:03; Malmasi and van Leeuwen–Brümmer 09:03–09:06; Hendrycks, Angelopoulos and the NIST suite 09:06–09:10;
Kirchenbauer 09:10–09:12; McKay et al. 09:15–09:19, after two failed URL guesses (13 fields and a 404 page)
(16 min reading, with PDF extraction and quoting). Note edits, the three receipts files and the pending rows
09:00–09:27, with a final pass re-checking the quoted numbers against the extracts (writing, overlapping the
reading above). Span **30 minutes: about 16 reading, about 26 writing.**

**Session 4 (09:18:41–09:26:19).** Re-read this note, the pending rows and the receipts, and checked the lane's
not-yet-visited list, 09:18–09:21 (3 min reading); that list's next item is unicity distance, which this task
reserves for another step, so the session took the note's two open holes instead: one web search, then the
Pommerening chapter (89 pp, text-extracted) and the two gibberish-detection bodies, plus note edits,
the cross-check against F2139-20 and receipts to 09:26. Span **8 minutes: about 6 reading, about 2 writing.**
**[Correction, fifth session.]** The committed version of this table gave session 3 a 30-minute span ending
09:27 and session 4 a 15-minute span "09:18:41–09:34", i.e. it recorded the fourth session's end *in the
future*, and its whole-step total (115 minutes) was therefore inflated. The commits fix the real ends:
`6db1f22f7` at **09:18:10** (`...T11:18:10+02:00`) and `fb86e7e3d` at **09:26:19** (`...T11:26:19+02:00`).
The corrected figures are session 3 ≈ 21 minutes (08:56:48–09:18:10) and session 4 ≈ 8 minutes, so
**sessions 1–4 span 97 minutes**, not 115; the per-session reading estimates above are left as written and
should be treated as upper bounds.

**Session 5 (09:26:42–09:41).** Re-read what the earlier sessions wrote, the receipts and the lane's
next-item list, 09:26–09:29 (3 min reading); then, since the named supply was exhausted and unicity distance is
reserved for another step, followed the third instruction and read the recent short-string body Stage 3 asked
for literally: one web search, then Toftrup et al. 2021 and the Apple 2019 body 09:29–09:33 (4 min, with PDF and
HTML extraction), including Toftrup's two result tables and the tail of Apple's article; then the Finnish
corpus-pipeline evaluation 09:33–09:36 (3 min, PDF extraction, §§3–6, Tables 1–5), and a re-read of the
record's own judge receipts (`notes/SALAD_JUDGE_20261105.md`) 09:37–09:38 to make sure the comparison is
against the right arms. Note edits, the timing correction, the merged `generated/` directory, receipts and the
pending rows and the staged-change check ran from 09:33 to 09:41, interleaved with those reads. Span
**15 minutes: about 12 reading (3 record, 7 new bodies with extraction, 2 verification) and about 13 writing,
overlapping.** The 110-minute wall mark was **09:39:24** and it was crossed at 09:39:39, while the note was being
finalised rather than while a body was open; reading of new bodies had stopped at 09:38.

**Whole step: 112 minutes of measured span (97 in sessions 1–4, 15 in session 5), roughly 93 minutes reading
including record re-reads and verification and about 50 minutes writing, with about 28 minutes of the two
overlapping.** The continuity target
was 110 minutes from 07:49, crossed at 09:39:24; *reading* minutes are below 110 and the shortfall is supply, not
padded time — the named supply ran out at 52 minutes and every later body was a followed reference.
were already credited (a further section earns no source) and seven could not be obtained at all — Sinkov,
Beker–Piper, Sibun–Reynar, Dunning's 1994 memo, Botha–Barnard, Forsyth–Savi-Naini, and the Ganesan–Sherman
technical report that carries the only published power table against a frequency-matched null. The twenty-two
follow-on bodies read across the four sessions are what the remaining supply contained, and the fourth session
found that the two families the earlier sessions had marked *uncalibrated* — the most-frequent-letters test and
word-list coverage — do have published operating points, in 1918 lecture material and in the garbage-text
literature rather than in cryptanalysis. The honest boundary is
that reading further would have meant unicity-distance or redundancy theory, which this task reserves for the
next lane-2 step. The closing minutes went to verification of quoted numbers against the extracts (the χ²/IC
arithmetic, the NIST minimum lengths, Guo's three ECE values) and to receipts rather than to new bodies, because
every remaining candidate on the list was already credited.

The deliverables are this note, the compact receipts under `results/gather_2249_20261202/`, and the pending
ledger rows for lane 1.
