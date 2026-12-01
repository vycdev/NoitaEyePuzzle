# Step 2234 · How much 1,027 glyphs can prove: published minimum samples, power and selection corrections behind three eye properties

Gathering only. Lane 2 (cryptography and puzzle design). Start recorded with `date -u` at
**2026-12-01 21:24:56 UTC**. Bodies were fetched and read from **21:25:24** until the first sitting's
commit at **22:22:14 UTC** (the commit timestamp), with the note compiled and quote-checked in the
last part of that window; the exact clock is in
[the reading log](../../results/gather_2234_20261201/READING_LOG.md), including the recorded
shortfall against the task's 120-minute reading floor and a clock correction for the first sitting's
later timestamps. Nothing here evaluates the
eyes: no statistic was computed on the published glyphs, no fit, no render, no test, no family
narrowing. The few products below (1027/83, √83, lines of a published power formula) are
**null-model arithmetic**, labelled as such wherever they appear, and they are not measurements of
the corpus.

Continuation, 2026-12-01 22:22 UTC (second sitting; the first ended at about 22:20 UTC).
The task's continuation note asked for new sources in three tiers: the named places not yet read, lane 2's
not-yet-visited list, then the best references met. Seven new bodies were read between 22:23 and 22:37 UTC
(Minitab's validity simulation, Kulldorff's scan-statistic power comparison, Georgescu–Simion's power
treatment of the NIST tests, Baignères–Junod–Vaudenay's distinguisher sample complexity, and the
Karlin–Altschul E-value as stated by Altschul's NCBI tutorial with a course-notes restatement, and
Smeeton–Cox's note on shuffling a multi-category runs count). They add six information items and one idea, and they close the gap the first sitting left in property 1 (power of
the runs test), in property 2 (a modern simulation of the expected-count rule), and in property 3 (what a
maximised window statistic costs to calibrate, and the multiplicative form of the alignment correction).
Several routes refused and are logged: IACR ePrint and PNAS PDFs behind Cloudflare interstitials, the arXiv
API returning 403 to this host, and the Romanian Academy's own server serving a bot check (an archive
copy was used instead). The clock is continuous in
[the reading log](../../results/gather_2234_20261201/READING_LOG.md); the 110-minute reading point is
23:14 UTC measured from the 21:24 start. The five-line summary of the whole step follows.

Third sitting, 2026-12-01 22:39 UTC onward (the second ended at its commit, 22:38 UTC). The task's
continuation 2 asked for new sources again, in the same three tiers. Five bodies were added:
Phipson & Smyth on what a finite number of shuffles can report (S2234-41), Ioannidis on the
post-study probability of a nominated finding given its power (S2234-42), a *new section* — §5, the
IID battery — of NIST SP 800-90B, already listed as S2234-22 for its §3.1.1 rule (F2234-37),
Donoho & Jin on higher criticism, i.e. what a sparse departure from flatness costs to detect
(S2234-43), and the official G\*Power 3 manual, checked because the task named its chi-square
section and found to contain no goodness-of-fit procedure (S2234-44). They add five information
items and three ideas, and they close the three gaps that
mattered most: the resolution floor of a shuffle-calibrated p-value is 1/(m + 1), so a twenty-shuffle
calibration cannot report anything below about 0.048; the published procedure for serial dependence
is NIST's pair-independence χ² with its own binning and degrees-of-freedom rule; and "near-flat" is a
statement about a chosen statistic, since against a sparse departure the aggregate χ² is the wrong
instrument and the classical combination of many weak tests provably fails.
Two routes refused and are logged: Kulldorff's 1997 spatial-scan paper is not open (the satscan.org
paper path served an HTML error page at 22:42 UTC, and the user guide sits behind a registration
form which was not filled), and Button et al.'s power paper has no open full text reachable here
(Europe PMC HTTP 500 at 22:41 UTC, `inPMC: N`).

Fourth sitting, 2026-12-01 22:53 UTC onward (the third ended at its commit, 22:53 UTC). The task named
Cochran's 1954 paper directly and the first three sittings had only secondary restatements of it; the
primary text is still unwalled, but the body that quotes its working rule verbatim, Kroonenberg &
Verbeek's *The Tale of Cochran's Rule* (the paper the first sitting hit at a Cloudflare interstitial),
was reached through an open-access mirror (S2234-45). It supplies the exact 1954 sentence, the 1952
definition of "allowable" and the paper's own numerical evaluation of the rule over 1.3 million
enumerated tables (F2234-40, F2234-41), and those two items do two things the earlier rows could not:
they give the rule a *form* that is not "five in every cell" (a minimum of 1 is allowable when at most
one cell in five is under 5), and they state the rule's own scope — conditional tests with fixed
margins, i.e. contingency tables, not a one-sample goodness-of-fit test whose margins are not fixed.
The rule's χ² statement is therefore a *claim borrowed by analogy* in every earlier row that applied it
to the 83-cell histogram, and the judgement bullet says so. One idea (I2234-11) follows from the two
items: the rule's own acceptance band, not its rule-of-five shorthand, is the criterion an exact or
Monte-Carlo calibration at this n would have to meet, and that calibration inherits the 1/(m + 1)
resolution floor of F2234-35. Two routes refused and are logged: Benjamini & Hochberg 1995 is hosted
on the author's own site as a 13-page image scan with no text layer (0 extractable characters at
22:58 UTC), and two guessed NCSS chapter URLs returned 404 at 22:56 UTC.

Fifth sitting, 2026-12-01 23:00 UTC onward (the fourth ended at its commit at 23:00 UTC; a new
session resumed the same step). The task's continuation 4 asked for the named places not yet in the
note and then lane 2's leftovers. Every place the task named has been read except two primaries that
stay under "Found, not read" for reasons already logged: Benjamini & Hochberg 1995 (a 13-page image
scan with no text layer, 22:58 on 2026-12-01) and Cochran 1954 itself (JSTOR, 21:26 on 2026-12-01).
Lane 2's leftover list still named one body that was genuinely unopened — the closeness-testing
follow-ups — and S2234-46 closes it: Diakonikolas & Kane's FOCS 2016 paper gives the first
*nearly instance-optimal* closeness tester, whose sample complexity "depends on the structure of the
unknown distributions – as opposed to merely their domain size" and is "much better compared to the
worst-case optimal ℓ1-tester in most natural instances". That is a different kind of statement from
every bound F2234-13/14/17 quotes, all of which are worst-case, and it matters here because the eyes
are near-uniform, i.e. the natural instance rather than the adversarial one. S2234-47 supplies the
standard variance-inflation definition of effective sample size, N_eff = N/(1 + 2Σρ_t), which is what
the note's own caveat that "1,027 is an upper bound on the effective sample size" needs in order to
become a number rather than a caution. S2234-48 (a methods summary of runs-test misuse) supplies the one
published limitation that bears directly on property 1's instrument: the runs family is reported
"incapable of signaling departures from randomness with run lengths of two", which is the pattern a
double-forbidding encoder produces, so the doublet count rather than a runs count is the right
statistic here. S2234-49 adds the selection effect the note was missing: the winner's curse, where the
*effect size* of a selected finding is biased upward as a function of power alone (about 60% at
power .05 and α = 10^-6 in its own worked case, with a replication designed for 80% power realising
30%), which prices the eighteen windows' match counts rather than their p-values. Two routes are
recorded as still refused: the arXiv API was
not retried (403 at 22:26 on 2026-12-01, second sitting), and the ACM AsiaPKC '16 body still has no
open copy (no exact DOI identified, first sitting). The clock is continuous in
[the reading log](../../results/gather_2234_20261201/READING_LOG.md); the measurement is stated
honestly there, including the shortfall against the 120-minute floor.

Sixth sitting, 2026-12-01 23:13 UTC onward (the fifth ended at its commit at 23:11 UTC; a new
session resumed only to finish the step). `date -u` read **23:12:24** and **23:13:19**, and the
task's 110-minute wall marker measured from the 21:24:56 start is **23:14:56**, so no new body was
opened in this sitting and nothing already listed was re-read. The work was the closing check
instead: the three tables hold 49, 45 and 14 rows, matching their highest identifiers (S2234-49,
F2234-45, I2234-14), the counting section and the fourteen rows in the pending-rows file. The
step's measured *source reading* is about 100–105 minutes against the task's 120-minute floor, and
the shortfall is stated here and in the reading log rather than padded with re-reads. Nothing was
run, nothing was measured on the published glyphs, no fit or render occurred, and no readable text
appeared at any point in the step.

Seventh sitting, 2026-12-01 23:14 UTC (a new session resumed to finish the step). `date -u` read
**23:14:15** at session start, 41 seconds before the task's 110-minute marker of **23:14:56**, so no
body was opened and nothing listed was re-read; the sitting is verification only. The three tables were
re-checked at 49 / 45 / 14 rows, the pending-rows file at fourteen idea rows, and the quote receipt was
reconciled rather than re-run: 165 checks, 158 found, 7 `superseded` with reasons, 0 unsupported. Lane
2's three leftovers in the shared state file are closed as described under "Already covered". No eye
statistic, fit, test or render occurred at any point in the step.

Five-line summary. I read forty-nine sources on what a short categorical sample can establish:
the NIST randomness suite and its own stated minima, Cochran's expected-count rule and its 20% type-I
tolerance plus Minitab's 10,000-test simulation of that rule, the 1954 rule's own wording and
acceptance band as quoted and then evaluated over 1.3 million enumerated tables, the chi-square
power relation λ = N·w² with
Cohen's conventions, the optimal uniformity/closeness sample complexities from Batu et al. through Chan et
al., Goldreich's impossibility of exact distributional decision, Diakonikolas et al.'s high-confidence
bounds, the Chernoff–Stein exponent and Baignères' explicit distinguisher constant, Gross–Vitells trial
factors, Kulldorff's scan-statistic calibration, the garden of forking paths, false-discovery control and
its 2026 failure case, selective inference, safe testing, Karlin–Altschul's E-value with its search-space
factor, and the two card-protocol bodies left unread at step 2230. For the no-double property the published
floors are 100 bits and the k-category runs test makes a no-double sequence the maximum-run case, while the
only power treatment of the suite's runs test found here uses n = 100 and n = 6,724 with the appendix's α = 0.01, under the
condition |π − 0.5| ≤ 2/√n, so 1,027 glyphs resolves this property but cannot establish its cause; a
methods summary adds that the runs family is reported blind to departures with run lengths of two, the
shape a double-forbidding encoder leaves, so the doublet count is the instrument to use. For the
flat histogram a χ² test at df = 82 has 80%
power only at Cohen's w ≈ 0.19 and the optimal uniformity test resolves about 0.10 in total
variation, so "near-flat" is assertable only to that resolution, with about 40% per-cell noise; the modern
simulation puts the validity floor near 1.25 expected per cell, an order of magnitude below 12.4, so
validity is not what binds, and the instance-optimal closeness result says this worst-case figure is
pessimistic for a nearly uniform corpus exactly as the effective-sample-size formula says it is
optimistic about 1,027 independent draws (at a lag-one correlation of 0.3 the effective size is about
553 and the 80%-power effect size rises from 0.19 to 0.26, arithmetic). For
the eighteen windows every published bound is per-test, and the selection corrections — trial
factor, scan-statistic Monte Carlo, E-value multiplicity, selective inference, false-discovery control —
put the significance at least a factor of the effective number of alignments below the nominal value, and
the third sitting adds the floor under any shuffle calibration: a finite number of shuffles can only
return p ≥ 1/(m + 1), and Ioannidis's formula prices the credibility of the single window that survives
as a function of its power and the pre-study odds, while the winner's curse prices its *magnitude* —
about 60% upward bias at low power in the published worked case, enough that an 80%-power replication
design realises 30%. No readable text appeared and nothing was run.

## The question

For each of three published properties of the corpus — no adjacent equal glyphs, a near-flat
83-symbol histogram, and eighteen repeat windows selected from a very large field of candidate
alignments (facts 2, 3, 7, 8 and 9 of [EYE_FACTS](../EYE_FACTS.md)) — what minimum sample and
attainable power does the literature state, what does the selection over candidate alignments
cost, and what does that mean for 1,027 glyphs with about twelve observations per label?

Short answer, stated once and then supported item by item. (1) A no-double property is a
first-order count, and every published minimum that bears on it (NIST's 100-bit runs and
block-frequency floors) is about an order of magnitude below 1,027, so this property is *resolvable*
at this size; what it cannot do is identify a mechanism, because the same count is produced by any
encoder that forbids doubles and by ordinary rejection sampling. (2) The flat histogram is the
weak property: with 83 cells and 1,027 observations the expected count per cell is 12.4
(null arithmetic), which satisfies Cochran's rule, but the χ² goodness-of-fit test at df = 82 has
80% power only for Cohen's w ≈ 0.19, so "near-flat" can be asserted only at a coarse resolution —
Goldreich's tight uniformity bound needs about 911 samples for total-variation distance 0.1 and
3,644 for 0.05. None of the distribution-testing lower bounds actually binds at this size: for
n = 83, n^{2/3} = 19 and Batu et al.'s hard pair needs the differences to sit on elements invisible
at o(n^{2/3}) samples, so a corpus of 1,027 is far above that regime (arithmetic). What binds is
power and selection, not data starvation in the distribution-testing sense. (3) The eighteen windows are a selection result, and the published corrections fix
what that costs: a trial factor that grows roughly linearly in the number of effective regions
(Gross–Vitells), a concrete 0.01 → 0.27 inflation for a selected test statistic
(Taylor–Tibshirani), and FDR control at (m0/m)α under independence or PRDS, at best α(1 + log m)
distribution-free, which a 2026 paper shows can still fail for correlated two-sided Gaussian tests.

## Sources

All bodies were read on 2026-12-01 by the route named; the exact clock and byte counts are in the
reading log. A body already credited by an earlier step is not counted again; those appear under
"Already covered".

| ID | Source and route | What the reading gave |
| --- | --- | --- |
| S2234-1 | NIST, *A Statistical Test Suite for Random and Pseudorandom Number Generators for Cryptographic Applications*, SP 800-22 Rev 1a (April 2010), 131 pp — [nvlpubs PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-22r1a.pdf), text layer | The per-test input-size recommendations for the frequency, block-frequency, runs, longest-run, overlapping/non-overlapping template, serial and approximate-entropy tests; §3.11's warning that the serial statistic is not χ²-distributed; §4.2's two-level analysis and the ≥ 55-sequence rule; §4.3's sample-size/α rule and its short-input caveat; §4.4's 161-test dependence analysis on 10^6-bit sequences; §5.4's 0.960150 pass-rate baseline. |
| S2234-2 | D. Howell, *Chi-Square Test — Analysis of Contingency Tables*, Methods8 supplement, University of Vermont, 4 pp — [PDF](https://www.uvm.edu/~statdhtx/methods8/Supplements/Chi-Square-Folder/ChiSquareTests.pdf) | A public tutorial restatement of the smallest-expected-frequency rule with its basis (asymptotic approximation vs discrete statistic) and the attribution/arbitrariness caveat. |
| S2234-3 | I. Campbell, *Chi-squared and Fisher–Irwin tests of two-by-two tables with small sample recommendations*, Statistics in Medicine 2007, author preprint, 29 pp — [PDF](https://www.iancampbell.co.uk/twobytwo/files/campbell_twobytwo_preprint.pdf) | Cochran's own tolerance for the rule (a 20% error in actual type I error), the repeated statement that the criteria were arbitrary and provisional, and the redundant N ≥ 20 companion rule. |
| S2234-4 | *G\*Power tutorial*, statpower.net, 43 pp — [PDF](http://www.statpower.net/Content/312/Handout/gpower-tutorial.pdf) | The chi-square goodness-of-fit section: λ = N·w², df = m − 1 minus estimated parameters, Cohen's conventions, and two fully worked examples with N, λ, critical value and achieved power. |
| S2234-5 | Batu, Fortnow, Rubinfeld, Smith, White, *Testing that distributions are close*, FOCS 2000, 11 pp — [PDF](http://people.csail.mit.edu/ronitt/papers/closeness.pdf) | The L1 closeness algorithm with its sample count and gap, the L2 algorithm, and the claimed (later retracted) lower bound. |
| S2234-6 | Batu, Fortnow, Rubinfeld, Smith, White, JACM 60(1):4, 2013, 27 pp — [PDF](http://maths.lse.ac.uk/Personal/batu/papers/closeness_jacm.pdf) | The journal revision: the 2000 lower-bound proof had gaps, the exponent changed, and the matching bounds are restored via later work. |
| S2234-7 | Chan, Diakonikolas, Valiant, Valiant, *Optimal Algorithms for Testing Closeness of Discrete Distributions*, SODA 2014, 17 pp — [arXiv:1308.3946](https://arxiv.org/pdf/1308.3946) | The optimal L1 closeness complexity with its constant-factor-optimal statement, plus the learning and uniformity baselines it contrasts with. |
| S2234-8 | O. Goldreich, *Introduction to Property Testing*, CUP 2017, ch. 11 — [author PDF](https://www.wisdom.weizmann.ac.il/~oded/PDF/pt-v3.pdf), 466 pp | The distribution-testing model (error 1/3, total variation), the impossibility of exact decision from finitely many samples with its explicit perturbation, the uniformity upper and lower bounds, and the general lower-bound exercise. |
| S2234-9 | Cover & Thomas, *Elements of Information Theory*, 2nd ed. 2006, ch. 11, pp. 377–385 — public mirror, text layer | Stein's lemma, the Chernoff-information theorem, the tilted distribution, and the caveat about fixed-n optimality. |
| S2234-10 | C. Canonne, *A Survey on Distribution Testing: Your Data is Big. But is it Blue?*, Theory of Computing Graduate Surveys 9 (2020), 100 pp — [PDF](https://theoryofcomputing.org/articles/gs009/gs009.pdf) | A consolidated statement of the uniformity and closeness bounds with explicit "tight" language. No separate information item is credited: it restates S2234-7 and S2234-8. |
| S2234-11 | Diakonikolas, Gouleakis, Kane, Peebles, Price, *Optimal Testing of Discrete Distributions with High Probability*, STOC 2021, 14 pp — [MPG copy](https://pure.mpg.de/rest/items/item_3397603/component/file_3397608/content) | The δ-explicit closeness complexity, its optimality claim, and the remark that black-box confidence boosting costs a Θ(log(1/δ)) factor. |
| S2234-12 | Gross & Vitells, *Trial factors for the look elsewhere effect in high energy physics*, Eur. Phys. J. C 70:525, 2010, 7 pp — [arXiv:1005.1891](https://arxiv.org/pdf/1005.1891) | The upcrossing bound for a maximised statistic, the trial-factor formulae, and a worked toy model with its Monte Carlo sample size and effective-region count. |
| S2234-13 | Gelman & Loken, *The garden of forking paths*, 2014, 17 pp — [author PDF](http://www.stat.columbia.edu/~gelman/research/unpublished/p_hacking.pdf) | The data-contingent analysis argument, why it is a multiple-comparisons problem without active fishing, and the pre-registration remedy with its stated limits. |
| S2234-14 | Taylor & Tibshirani, *Statistical learning and selective inference*, PNAS 112:7629, 2015 — [PMC4485109](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4485109/) full text | The selective-inference problem with two worked numbers (the 0.01 → 0.27 conditional p-value and the six → two-or-three predictor count) and the truncated-normal construction. |
| S2234-15 | E. Dobriban, *The Benjamini–Hochberg procedure can fail to control the FDR for correlated two-sided Gaussian tests*, PNAS 2026 — [PMC13663779](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC13663779/) | BH's validity conditions, the distribution-free α(1 + log m) fallback, and a certified counterexample family with its empirical FDR figures. |
| S2234-16 | C. Genovese, *A Tutorial on False Discovery Control*, CMU, 50 slides — [PDF](https://www.stat.cmu.edu/~genovese/talks/hannover1-04.pdf) | The BH step-up threshold definition and the independence guarantee, stated as the tutorial's own summary. |
| S2234-17 | Grünwald, de Heide, Koolen, *Safe Testing*, arXiv:1906.07801v5, 47 pp | E-values, the threshold test at 1/α, Ville's inequality, and safety under optional continuation. |
| S2234-18 | Mizuki & Shizuya, *Computational Model of Card-Based Cryptographic Protocols and Its Applications*, IEICE Trans. Fundamentals E100-A(1):3–11, 2017, 10 pp — [author PDF](http://www.tains.tohoku.ac.jp/netlab/mizuki/paper/cardieiceinv_web.pdf) | The formal model's purpose, the two published impossibility/lower-bound results, and the attribution of the 2016 non-uniform-shuffle implementation. |
| S2234-19 | Saito, Miyahara, Abe, Mizuki, Shizuya, *How to Implement a Non-uniform or Non-closed Shuffle?*, TPNC 2020, 12 pp — [author PDF](http://www.tains.tohoku.ac.jp/netlab/mizuki/conf/shufhelp_tpnc2020_web.pdf) | What the earlier non-uniform-shuffle implementations physically require, and their stated class limitation. |
| S2234-20 | *pwr* package vignette, CRAN — [HTML](https://cran.r-project.org/web/packages/pwr/vignettes/pwr-vignette.html) | Cohen's conventional chi-square effect size for "small" (0.1) and a worked `pwr.chisq.test` call returning N = 1,487.939 at w = 0.1, df = 1, power 0.9, α = 0.01. |
| S2234-21 | ProbLab, *Sample size calculator for chi-square goodness-of-fit* — [page](https://problabtools.com/en/tamano-muestral-chi-cuadrado-bondad.html) | Cohen's three benchmarks for w, the required noncentrality by df at 80% power, a table of N at df 1/2/4, and the expected-count validity rule stated as N/k ≥ 5 at minimum. |
| S2234-22 | NIST, *Recommendation for the Entropy Sources Used for Random Bit Generation*, SP 800-90B (2018), 84 pp — [PDF](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-90B.pdf) | The validation sample sizes the second NIST suite requires before it will estimate a distribution's min-entropy, including the rule for concatenating smaller sets and the restart matrix. |
| S2234-23 | *mutoss* package reference, `BH`: Benjamini–Hochberg linear step-up — [CRAN documentation](https://search.r-project.org/CRAN/refmans/mutoss/html/BH.html) | The procedure stated in full (the largest i with P_(i) ≤ iα/m), the (m0/m)α guarantee under independence, and the PRDS extension. |
| S2234-24 | L. Paninski, *A coincidence-based test for uniformity given very sparsely-sampled discrete data*, IEEE Trans. Inform. Theory 54:4750, 2008, 6 pp — [author draft](https://sites.stat.columbia.edu/liam/research/pubs/sparse-unif-test.pdf) | The coincidence-counting test, its sufficiency-and-necessity condition, the sparse regime it assumes, and the birthday-problem connection. |
| S2234-25 | P. Valiant, *Testing Symmetric Properties of Distributions*, SICOMP 40:1927, 2011, 10 pp — [author PDF](https://www.cs.purdue.edu/homes/pvaliant/testing.pdf) | The two lower bounds: Ω(n^{2/3}) for the equal-versus-far problem, and n^{1−o(1)} for the robust version. |
| S2234-26 | NCSS, *Analysis of Runs* procedure documentation, 30 pp — [PDF](https://www.ncss.com/wp-content/themes/ncss/pdf/Procedures/NCSS/Analysis_of_Runs.pdf) | The k-category extension of the single-sample runs test: expectation, variance, exact maximum, and the conditional nature of the null, with its bibliographic attributions. |
| S2234-27 | *Using the one-sample chi-square (goodness-of-fit) test correctly in health research*, Biometrics & Biostatistics International Journal (MedCrave), 2026, 4 pp of text — [PDF](https://medcraveonline.com/download.php?id=using-the-one-sample-chi-square-goodness-of-fit-test-correctly-in-health-research-frequent-mistakes-and-practical-guidance) | A modern methods-journal restatement of the expected-count rule with its scope: many categories produce sparse expectations, collapsing is permitted only where scientifically appropriate, and never to obtain a p-value. |
| S2234-28 | *poolr* package reference, `meff`: effective number of tests — [CRAN documentation](https://search.r-project.org/CRAN/refmans/poolr/html/meff.html) | Four published estimators of the effective number of correlated tests from the eigenvalues of their correlation matrix, with the Li–Ji formula stated explicitly. |
| S2234-29 | MetricGate, *Cohen's w vs Cramér's V effect size* — [page](https://metricgate.com/blogs/cohens-w-vs-cramers-v-effect) | The w = √(χ²/N) identity, the V normalisation, the statement that V shrinks with df while w's maximum grows as √df, and Cohen's benchmarks. |
| S2234-30 | *Sample size calculations for chi-squared tests*, a public R walk-through — [page](https://rstudio-pubs-static.s3.amazonaws.com/280920_c232ceadc2724d12af5e4a99e5eedc14.html) | Four worked `pwr.chisq.test` calls with their N and power, used here only as an independent control on the power arithmetic (df 1–4, w .25–.3). |
| S2234-31 | Menyhart, Weltz & Győrffy, *MultipleTesting.com: A tool for life science researchers for multiple hypothesis testing correction*, PLoS ONE 2021 — [PMC8189492](http://multipletesting.com/publication) full text | A full open-access tutorial: Bonferroni (no dependence assumption), Šidák (independence), Holm step-down and Hochberg step-up with worked numbers, BH thresholds, the BY arbitrary-dependence refinement, and q-values. |
| S2234-32 | *Family-wise error and the Bonferroni correction*, Tidy Ecology tutorial, 2026 — [page](https://tidyecology.com/posts/family-wise-error-and-bonferroni) | The three FWER formulas stated explicitly, the dependence conditions ("under any dependence structure" for Bonferroni; "exact under independence" for Šidák), and a twenty-test worked comparison.
| S2234-33 | Döhler, Durand & Roquain, *Improving the Benjamini–Hochberg Procedure for Discrete Tests*, arXiv:1706.08250v2, 20 pp | The statement that BH applied blindly to discrete p-values is too conservative, and discrete-aware modifications with proved FDR control under independence. |
| S2234-34 | Minitab, *Chi-Square Tests*, Assistant white paper, 24 pp — [PDF](https://support.minitab.com/en-us/minitab/media/pdfs/translate/Assistant_Chi_Square_Test.pdf) | A 10,000-replicate simulation of the goodness-of-fit test's type-I error as a function of the smallest expected count, with its acceptance window and its two null models. |
| S2234-35 | M. Kulldorff, T. Tango, P. J. Park, *Power comparisons for disease clustering tests*, Computational Statistics & Data Analysis 42:665–684, 2003, 21 pp — [author PDF](https://compbio.hms.harvard.edu/publications/pdf/kulldorff_2003_disease_clustering_power.pdf) | What it costs to use a statistic maximised over a field of candidate windows: the infinite candidate set, the simulated null distribution, the power tables against two non-maximised competitors, and the sample-size/relative-risk calibration. |
| S2234-36 | C. Georgescu & E. Simion, *New results concerning the power of NIST randomness tests*, Proc. Romanian Academy A 18 (Special Issue):381–388, 2017, 8 pp — archive copy of the [acad.ro PDF](https://acad.ro/sectii2002/proceedings/doc2017-4s/08artSupl.pdf) | Analytical type-II-error expressions for five NIST tests including runs, the runs test's applicability condition, and the n = 100 and n = 6,724 baselines with α = 0.01 set in its code appendix. |
| S2234-37 | T. Baignères, P. Junod, S. Vaudenay, *How Far Can We Go Beyond Linear Cryptanalysis?*, ASIACRYPT 2004, LNCS 3329:432–450, 18 pp — [author PDF](https://baigneres.net/downloads/2004_asiacrypt.pdf) | The distinguisher sample complexity for two close distributions, with an explicit error-probability relation and the uniform special case in terms of the squared Euclidean imbalance. |
| S2234-38 | S. Altschul, *The Statistics of Sequence Similarity Scores*, NCBI BLAST tutorial, 34,973 bytes — [page](https://www.ncbi.nlm.nih.gov/BLAST/tutorial/Altschul-1.html) | The E-value's linear dependence on the search space, its Poisson interpretation and the conversion from expected hits to the probability of at least one, and the database-search multiplicity rule. |
| S2234-39 | *CH1: BLAST and Karlin–Altschul Statistics*, Brown CS 1820 course notes, Spring 2024 — [PDF](https://cs.brown.edu/courses/csci1820/spring-2024/notes/CH1.pdf) | A course restatement of the same equation and its p-value conversion, used here only to give the formula a second public statement (one item with S2234-38). |
| S2234-40 | N. Smeeton & N. J. Cox, *Do-it-yourself shuffling and the number of runs under randomness*, Stata Journal 3(3):270–277, 2003, 10 pp — [PDF](https://www.stata-journal.com/sjpdf.html?articlenum=st0044) | The case for calibrating a multi-category runs count by shuffling rather than by asymptotic formulas, with a worked four-category example and an explicit simulation-count rule. |
| S2234-41 | B. Phipson & G. K. Smyth, *Permutation P-values Should Never Be Zero: Calculating Exact P-values When Permutations Are Randomly Drawn*, Stat. Appl. Genet. Mol. Biol. 9(1):39, 2010, 12 pp — [arXiv:1603.05766 PDF](https://arxiv.org/pdf/1603.05766), text layer | The exact Monte Carlo p-value (b + 1)/(m + 1), the ≈ 1/m understatement of the intuitive b/m, Table 1's m = 100 example (smallest attainable upper bound 0.0099 at b = 0), the valid-p recommendation, and the statement that small m costs power only. |
| S2234-42 | J. P. A. Ioannidis, *Why Most Published Research Findings Are False*, PLoS Medicine 2(8):e124, 2005, 8 pp — [PMC1182327](https://pmc.ncbi.nlm.nih.gov/articles/PMC1182327/) full text | The positive-predictive-value formula PPV = (1 − β)R/(R − βR + α), the six corollaries including the one about "the number and the lesser the selection of tested relationships", the n-study form, and Box 1's worked genome scan (R = 10^−4, 60% power: a finding "increases about 12-fold ... but it is still only 12 × 10^−4"). |
| S2234-43 | D. Donoho & J. Jin, *Higher Criticism for Detecting Sparse Heterogeneous Mixtures*, Ann. Statist. 32(3):962–994, 2004, 34 pp — [arXiv:math/0410072](https://arxiv.org/pdf/math/0410072), text layer | The sparse-alternative detection boundary ρ*(β) and the null critical value √(2 log log n), the theorem that Fisher's combined-χ² method cannot separate at that amplitude, and Table 1's required sample sizes of 10^6–10^10 with the worked simulation at n = 10^6. |
| S2234-44 | *G\*Power 3 manual* (F. Faul, E. Erdfelder, A.-G. Lang, A. Buchner), official PDF, 85 pp — [psychologie.hhu.de](https://www.psychologie.hhu.de/fileadmin/redaktion/Fakultaeten/Mathematisch-Naturwissenschaftliche_Fakultaet/Psychologie/AAP/gpower/GPowerManual.pdf) | The manual's own list of 31 procedures: its single χ² procedure is the one-sample variance test, and there is no goodness-of-fit section, so the named "G*Power manual's chi-square section" cannot supply the df = 82 figure. |
| S2234-45 | P. M. Kroonenberg & A. Verbeek, *The Tale of Cochran's Rule: My Contingency Table has so Many Expected Values Smaller than 5, What Am I to Do?*, The American Statistician 72(2):175–183, 2018, 10 pp — open-access mirror at [artefacts-discovery.researcher.life](https://artefacts-discovery.researcher.life/full_text/DA-2/71/71f939071cc731b6b88564c9fce6a68f/full_text/da7c6cbe692c33757183c1f669240765.pdf), text layer (2,200,943 bytes, 43,528 extracted characters) | The 1954 working rule quoted verbatim with its page cite, the 1952 definition of what "allowable" means for an error, the authors' formal restatement as "Cochran tables" (df ≥ 2, all expected ≥ 1, 80% or more of cells ≥ 5), their statement of the rule's scope (conditional tests with fixed margins only), and their numerical evaluation over 1.3 million enumerated tables including the 2×2 and 2×3 exceptions. |
| S2234-46 | I. Diakonikolas & D. M. Kane, *A New Approach for Testing Properties of Discrete Distributions*, FOCS 2016, 28 pp — [arXiv:1601.05557v2 PDF](https://arxiv.org/pdf/1601.05557), text layer (311,270 bytes; the arXiv *PDF* endpoint answered even though `export.arxiv.org` had returned 403 the day before) | The first nearly instance-optimal closeness tester, whose sample complexity depends on the structure of the two unknown distributions rather than only on the domain size; sample-optimal-up-to-constants testers for identity, closeness with equal or unequal sample sizes, independence in any dimension, closeness for collections, and histograms; and lower bounds proved by bounding mutual information rather than by the birthday paradox or moment matching, so they are not restricted to symmetric properties. |
| S2234-47 | *Stan Reference Manual*, "Effective sample size" section, HTML — [mc-stan.org](https://mc-stan.org/docs/reference-manual/analysis.html), 24,644 extracted characters | The definition N_eff = N/(1 + 2Σρ_t) for a sequence with autocorrelations ρ_t, the lag-t autocorrelation definition, the statement that Monte Carlo standard error is proportional to 1/√N_eff rather than 1/√N, the thinning argument, and the caveats that the quantities are only as good as the estimated autocorrelations and that the setting is a Markov chain, not a text corpus. |
| S2234-48 | *Runs tests: Use & misuse*, InfluentialPoints.com, HTML (15,028 bytes, 5,194 extracted characters; CC-BY 3.0) | A public methods-page statement of the runs family's practical limits: a documented case where the test was "bound to be unproductive given a sample size of only 12", the rule that "Exact or Monte Carlo solutions should be used for small samples", the warning that the normal approximation with "large numbers of ties" misleads and that the test "should not be used at all" on such data, the cited limitation that the test "is incapable of signaling departures from randomness with run lengths of two" (Mogull 1994), and the secondary-literature pointers (Siegel, Gibbons & Chakraborti, Zar). |
| S2234-49 | A. K. Ghosh, F. Zou, F. A. Wright, *Quantifying and correcting for the winner's curse in genetic association studies*, Genet. Epidemiol. 33:453, 2009 — [PMC2706290](https://pmc.ncbi.nlm.nih.gov/articles/PMC2706290) full text (201,601 bytes HTML, 43,761 extracted characters) | The winner's curse stated with its baseline: for a fixed α the proportional bias in the uncorrected estimate of the effect δ "is solely a function of power", and at α = 10^-6 that bias is "∼60% when power is .05 but is nearly unbiased when power is 95%"; the worked example (1,000 cases + 1,000 controls, true δ = .0258, power .01) gives an expected naive estimate of .0524, "a proportional bias of 103%", and a replication designed for 80% power at α = .05 that "would have actual power of only 30%". |

## Information

Thirty-three items. Each carries its source's own baseline and sample size; where the source states
a claim without a sample, that is said in the row. (The header sentence is the first sitting's; the
table has grown to forty-five rows, and the extra rows are justified under "Counting".)

| ID | Source | Statement, with its own baseline |
| --- | --- | --- |
| F2234-1 | S2234-1 §2.1.7, §2.2.7, §2.13.7 | The 100-bit family: frequency ("a minimum of 100 bits"), block frequency (same, with "M >= 20, M > .01n and N < 100" and n >= MN), and cumulative sums (same floor). |
| F2234-2 | S2234-1 §2.3.7, §3.3 | Runs: 100 bits; the statistic is V_n = 1 + the number of changes; and the test is conditioned on the frequency — "For the fixed proportion π = Σ ε_j/n (which by the Frequency test of Section 3.1 must have been established to be close to 0.5 ...)". |
| F2234-3 | S2234-1 §2.4.2, §2.4.7 | Longest run of ones: minima by block size — n = 128 at M = 8; n = 6,272 at M = 128; n = 750,000 at M = 10^4; "a minimum of bits as specified in the table". |
| F2234-4 | S2234-26 | The k-category runs test: R_min = k; the maximum is computed by counting arrangements, and R = n exactly when no adjacent pair is equal; E_k(R) = [n(n + 1) − Σ n_j²]/n; an explicit σ_r for the asymptotic z, with the continuity-corrected z "usually more accurate"; and the same conditioning on the observed counts as the binary case. |
| F2234-5 | S2234-1 §2.9.7 (Maurer's "Universal Statistical" test) | "n ≥ (Q + K)L" with 6 ≤ L ≤ 16, Q = 10·2^L initialization blocks and K ≈ 1000·2^L test blocks; the table begins at n ≥ 387,840 for L = 6 and reaches n ≥ 10,342,400 for L = 10. |
| F2234-6 | S2234-1 §2.7.7, §2.8.7 | Template tests: m = 9 or 10 recommended, "N should be chosen so that N·(min πi) > 5", λ = (M − m + 1)/2^m ≈ 2, M > 0.01·n, N ≤ 100; the non-overlapping variant states "a minimum of 10^6 bits". |
| F2234-7 | S2234-1 §2.11.7, §2.12.7, §3.11 | Block-size rules for the m-gram tests: serial, "Choose m and n such that m < ⌊log2 n⌋ − 2"; approximate entropy, "Choose m and n such that m < ⌊log2 n⌋ − 5". And the methodological caution attached to the serial statistic: "it is a common mistake to assume that ψ²m has the χ²-distribution. Indeed, the frequencies ν are not independent." |
| F2234-8 | S2234-1 §4.2, §4.3, §5.4 | Sample size is tied to α: "the sample should be on the order of the inverse of the significance level (α^-1) ... for a level of 0.001, a sample should have at least 1000 sequences"; the P-value-of-P-values test needs "at least 55 sequences"; the worked baseline is 100 sequences at α = 0.01 with "minimum pass rate ... approximately = 0.960150". |
| F2234-9 | S2234-1 §1.1, §1.3, §3.1, §4.1, §4.2, §4.3, §4.4 | Caveats: "no specific finite set of tests is deemed 'complete'"; "All subsequent tests are conditioned on having passed this first basic test" (§3.1); β "is not a fixed value" and α, β, n determine each other; the interpretation framework names three typical outcomes — "The analysis of the P-values does not indicate a deviation from randomness ... clearly indicates a deviation ... is inconclusive"; "asymptotic approximations are used in determining the limiting distribution. Statements regarding the distribution for certain test statistics are more difficult to address for short length sequences"; block sizes approaching log2 n are empirically unreliable beyond m = 14 at n = 10^6; and the linear-complexity section rebuts a published normal approximation outright — "This is completely false ... the tail probabilities of the limiting distribution are much larger than those of the standard normal distribution ... Strictly speaking, the asymptotic distribution as such does not exist"; and on multiplicity the suite says only this — "How many tests should one apply? In practice, no one can truly answer this question. The belief is that the tests should be independent of each other as much as possible." |
| F2234-10 | S2234-2, S2234-3, S2234-27 | Expected-count rule and its basis: "the smallest expected frequency should be at least five", justified because the χ² approximation "worsens with small expected frequencies" and the statistic is discrete (a 2×2 with four per margin has only the values 8, 2, 0); Cochran "acknowledged that the number '5' seems to be chosen arbitrarily"; his tolerance, as quoted by Campbell, was a 20% error in actual type I error — "up to 1% at the 5% level, and up to 0.2% at the 1% level" — with the recommendations provisional ("may require modification when new evidence becomes available") and N ≥ 20 redundant. The modern tutorial adds the scope condition — "classifications divided into many categories can produce sparse expected frequencies" — the independence requirement ("The standard one-sample chi-square procedure assumes that observations are independent"), and the rule that categories may be collapsed "where scientifically appropriate" but "should not be performed solely to obtain a significant or non-significant p-value". |
| F2234-11 | S2234-4 | Power relation and a worked figure: "We use the effect size index w ... The noncentrality parameter lambda ... is given by N w² = λ"; df = m − 1 minus estimated parameters. Example 1: 10 intervals, df = 7, w = 0.1 (Cohen "small"), α = .05, power .95 → N = 2,184, λ = 21.84, critical χ²(7) = 14.0671, actual power .9500. |
| F2234-12 | S2234-20, S2234-21, S2234-27 | Cohen's benchmarks: w = 0.1 small, 0.3 medium, 0.5 large. At α = .05 and 80% power the required N is 785/197/88/32 at df = 1 for w = .1/.2/.3/.5, 964/241/108/39 at df = 2, and 1194/299/133/48 at df = 4, with "required λ" ≈ 7.9/9.6/11.9 — i.e. the required noncentrality grows with df while N falls as w^-2. The methods tutorial's Cramér's V = √[χ²/(N(k − 1))] is therefore w/√df, so the two effect-size conventions convert by w = V·√df; and since the maximum possible w is √df (one cell holding all the mass), Cohen's fixed 0.1/0.3/0.5 benchmarks shrink in meaning as df grows — at df = 82 the maximum is √82 ≈ 9.1 (arithmetic), so w = 0.3 is about 3% of it and corresponds to V ≈ 0.033. |
| F2234-13 | S2234-5, S2234-6 | Batu et al.: an L1 test with O(ε^-4 n^{2/3} log n log(1/δ)) samples distinguishing ≤ max(ε²/(32 n^{1/3}), ε/(4 n^{1/4})) from > ε, an L2 test with O(ε^-4 log(1/δ)), and a claimed Ω(n^{2/3} ε^{-2/3}) lower bound. The 2013 journal version states that "there were gaps in the proofs" of the 2000 lower bound, restates the algorithm at O(n^{2/3} ε^{-8/3} log(n/δ)), and says Valiant's "almost linear lower bound on the sample complexity of distinguishing the case that a pair of distributions have ℓ1 distance less than ε1 and ... greater than ε2" is what "justif[ies] the weaker choice of 'close' pairs" in the theorem statement. |
| F2234-14 | S2234-7 | Chan et al.: L1 closeness sample complexity is "Θ(max{n^{2/3}/ε^{4/3}, n^{1/2}/ε²})", "information-theoretically optimal, to constant factors", with the matching Ω. The same introduction gives the baselines: learning to L1 accuracy ε needs Θ(n/ε²), and uniformity testing has the tight bound Θ(√n/ε²). Confidence is the usual 2/3. Their lower-bound construction is worth naming: the hard pair is built from distributions that are permutations of one another ("when one of r or s is 0, the moments are equal, since p and q are permutations of each other"), i.e. the hardness is precisely label ambiguity. |
| F2234-15 | S2234-8 | Goldreich: exact decision is impossible from finitely many samples — a distribution differing from uniform by 1/(2n·s) in one cell cannot be distinguished with s samples; and the standard reduction shows why: learning an n-cell distribution by its empirical distribution takes O(n/ε²) samples, while per-cell approximation to an additive ε/(4n) takes Ω((n/ε)²) ("this will require Ω(n/ε)² samples"), which is why the closeness step "has almost linear complexity (i.e., it has complexity Ω(n/log n))"; ε-testing equality to a fixed D over [n] is achievable in O(√n/ε²) with "Ω(ε^{-2}√n) ... a lower bound ... including the uniform one", and more precisely in O(√m/ε²) where m is the grainedness of D (Corollary 11.9), so the cost scales with the effective support rather than n; 0.99-testing uniformity requires Ω(√n), by the birthday mechanism — "with probability at least 1 − s²/n, a sequence of s samples ... contains no collisions", and the same holds for a distribution on 0.01n − 1 points that is 0.99-far from uniform, so "a sample of size s = o(√n) is likely to contain s different elements, and so the tester cannot distinguish the two cases"; ε-testing uniformity requires Ω(min(n^{2/3}, ε^{-2}√n)); the elementary collision tester is O(ε^{-4}√n), superseded by the optimal O(ε^{-2}√n), and its statistic is the normalised coincidence rate — accept iff c/C(s,2) < (1 + 2ε²)/n, where c counts colliding pairs among the s samples, so the √n comes from the s² pairs. His estimator for the distance between two unknown distributions (§11.3, Eq. 11.6) subtracts the sampling-noise term: "it ignores the contribution of items i that appears exactly once (i.e., x_i + y_i = 1) ... the statistic (x_i, y_i) contributes positively if |x_i − y_i| > √(x_i + y_i)". |
| F2234-16 | S2234-9 | Chernoff–Stein: with α_n = P1^n(A_n^c) < ε and β_n = P2^n(A_n), lim (1/n) log β^ε_n = −D(P1‖P2); and the caveat that the relative-entropy typical set "although asymptotically optimal ... is not the optimal set for any fixed hypothesis-testing problem". Theorem 11.9.1 gives the Bayesian counterpart: the best error exponent is D* = D(P*‖P1) = D(P*‖P2) at the tilted P*. The finite-n form is Sanov's theorem (11.4.1): Q^n(E) ≤ (n+1)^|X| 2^{−nD(P*‖Q)}, with (1/n) log Q^n(E) → −D(P*‖Q) for sets that are closures of their interiors. |
| F2234-17 | S2234-11 | High-confidence closeness: Θ(n^{2/3} log^{1/3}(1/δ)/ε^{4/3} + (n^{1/2} log^{1/2}(1/δ) + log(1/δ))/ε²), "optimal, within a universal constant factor, for all n, ε, δ"; black-box confidence boosting costs a Θ(log(1/δ)) factor and is sub-optimal, and the paper states that "all previously studied uniformity testers are in fact sub-optimal in the high-confidence regime", so the δ-dependence needs a new algorithm. The paper motivates the whole regime by multiplicity: "Standard techniques for addressing the problem of multiple comparisons, such as Bonferroni correction, require vanishingly small p-values." It also states the finite form of the floor used below: "if two distributions can be distinguished with probability 1 − δ, the KL-divergence is Ω(log(1/δ))". |
| F2234-18 | S2234-12 | Look-elsewhere: the effect is framed as "a case when the standard regularity conditions of Wilks' theorem do not apply"; P(q̂ > c) ≈ P(χ²_s > c) + N·P(χ²_{s+1} > c) for large c, with N = (1/√2π)∫C(θ)dθ, which "can therefore be interpreted as an 'effective number' of independent search regions"; trial# ≈ 1 + (√π/2)·N·Z_fix for s = 1, "asymptotically linear with both the effective number of independent regions, and with the fixed-mass significance". Toy model baseline: c0 = 0.5, ⟨N(c0)⟩ = 4.34 ± 0.11 from 100 background Monte Carlo runs, equivalent to N = 5.58 ± 0.14 regions, checked against ~10^6 background simulations. They also price the brute-force alternative: running background-only Monte Carlo directly "is also time and CPU consuming, as one would have to repeat it O(10^7) times to get the p-value corresponding to a 5σ significance". For a discrete, correlated family of tests the same quantity is estimated from the eigenvalues of their correlation matrix: Li & Ji's m = Σ f(|λ_i|) with f(x) = I(x ≥ 1) + (x − ⌊x⌋), alongside three other published estimators (S2234-28) — with the documentation's own caveat that "there is no general solution on how such a matrix should be constructed". |
| F2234-19 | S2234-13 | Forking paths: the analysis choices are data-contingent, so "the mistake is in thinking that, if the particular path that was chosen yields statistical significance, that this is strong evidence"; "P-values are based on what would have happened under other possible datasets"; the remedy is pre-registering the entire protocol, which the authors say is often impractical for exploratory work. They also tie the problem to power: "small effect sizes, small sample sizes, large measurement errors, and high variation ... combine to give low power, hence less reliable results even when they happen to be statistically significant". |
| F2234-20 | S2234-14 | Selective inference: for a single test z = 2.5 the p-value is about 0.01, but when only |z| > 2 is reported out of many treatments "the conditional probability that |z| exceeds 2.5, given that it is larger than 2, is about 27% ... the correct selective inference would assign a P value of 0.27"; in the HIV forward-stepwise example naive p-values give "six strong predictors" and selection-adjusted ones "only two or three". They also give a sequential stopping rule with FDR control — k̂ = max{k : −(1/k)Σ_{i≤k} log(1 − pv_i) ≤ α} — which yields k̂ = 3 at α = 0.05 and k̂ = 5 at α = 0.10 on the same data, noting that FWER control is "useful ... when the number of tests m is not too large (say, <50)". The construction replaces the naive law by a truncated normal, β̂ ~ TN_{c,d}(β, τ²), with the HIV limits c = 4.3 and d = 6.3 around an observed 5.1 — "moderate but not overwhelming" evidence. |
| F2234-21 | S2234-16, S2234-23, S2234-15, S2234-31, S2234-32 | BH: the procedure defines k as "the largest i for which P_(i) <= i*alpha/m" and rejects H_(1)…H_(k); "for 0 <= m_0 <= m independent pValues corresponding to true null hypotheses and for any joint distribution of the m_1 = m-m_0 p-values ... the FDR is controlled at level (m_0/m)*alpha", with the extension to PRDS; distribution-free the bound is α(1 + log m) (Benjamini–Yekutieli, as summarised by S2234-15). The assumption-free alternatives are the FWER controls: Bonferroni's α/m "bounds the family-wise error at alpha under any dependence structure", Holm's step-down α/(m − k + 1) "controls the same family-wise error but rejects at least as much", and Šidák's 1 − (1 − α)^{1/m} is "exact under independence" — with the tutorial's worked n = 500 example rejecting at 0.005 and 0.0398 and stopping at 0.0596. With discrete p-values — which every test here produces — the classical procedure "will control the FDR in a too conservative manner" (S2234-33), and the discrete-aware corrections are substantial: in the paper's pharmacovigilance example the Heyse critical values "improve the BH critical values roughly by a factor 3", though that procedure "does not rigorously control the FDR in general"; its benchmarks move 24 → 27 discoveries on the m = 2,446 pharmacovigilance set and 2,097 → 2,453 on the m = 7,421 Arabidopsis set at α = 0.05. The same review draws the exploratory/confirmatory distinction that decides which correction applies: in exploratory work "all comparisons should be tested, followed by an appropriate adjustment of p-values", while confirmatory work pre-specifies a limited family. The price of correcting is measured in the tutorial's own 3,000-run simulation of twenty tests at α = .05: the uncorrected FWER is 0.636 (against 0.642 predicted), Bonferroni, Holm and Šidák hold it at 0.047, 0.047 and 0.048, and with five true effects the power falls from 0.861 to 0.486 (Bonferroni) and 0.499 (Holm). |
| F2234-22 | S2234-15 | BH's guarantee does not extend to every correlated two-sided Gaussian model: the paper's three-block factor model gives, for sufficiently large m, FDR_m(0.01) > 0.0111, FDR_m(0.05) > 0.0548 and FDR_m(0.10) > 0.1053 (certified asymptotic lower bounds), with empirical FDR ≈ 0.0106 at nominal 0.01 and ≈ 0.053 at nominal 0.05 at m = 167,000 tests, plus a separate m = 85 example at α = 10^-4 where the excess is only 9.27 × 10^-9. The authors call the violation "mild but nonnegligible", note it "appears most prominently for large numbers (thousands) of tests", and point to dependence-aware procedures. The practical guidance is the opposite way: BH "is sufficient for most cases, especially when tests are independent", and simulations suggest the corrections "perform reasonably well even in the presence of weak positive correlations" (S2234-31) — the failure needs a strong common-factor structure. |
| F2234-23 | S2234-17 | Safe testing: an e-variable satisfies E_P[E] ≤ 1 for all P in H0; reject at level α iff E ≥ 1/α; by Ville's inequality the type-I guarantee survives optional continuation, which p-value thresholds do not. GRO replaces power, and GROW e-variables are Bayes factors between information projections. The price is visible in their worked normal-mean example: at level 0.05 the e-value test needs |μ̂| ≥ √((5.99 + log(n + 1))/(n + 1)), i.e. of order √(log n / n), against 1.96/√n for the Neyman–Pearson test. |
| F2234-24 | S2234-18 | Card-protocol model results: it is impossible to make two identical face-down copies of an unknown card with perfect secrecy, and there is no finite-runtime committed AND protocol on four cards, so the five-card protocol is optimal. |
| F2234-25 | S2234-18 §7.1, S2234-19 | Non-uniform shuffles in that model are implemented physically, not mathematically: "In 2016, Nishimura et al. presented a secure implementation of a non-uniform shuffle", and the later account states that such implementations need special physical cases holding piles and that earlier ones "handle a limited class of non-uniform and/or non-closed shuffles". |
| F2234-26 | S2234-22 §3.1.1 | Entropy-source validation: "A sequential dataset of at least 1 000 000 sample values obtained directly from the noise source ... shall be collected for validation"; concatenation of smaller sets is allowed but "Smaller sets shall contain at least 1000 samples" and "The concatenated dataset shall contain at least 1 000 000 samples"; the restart matrix is 1000 restarts × 1000 samples. |
| F2234-27 | S2234-24 | Coincidence-based uniformity testing: "we only need N ε² ≫ m^{1/2} to make this decision reliably (this condition is both sufficient and necessary)", where m is the support size and the test counts "coincidences" (samples falling in the same bin), with "connections to the classical birthday problem". The paper works "in the sparse case m ≫ N, where the classical chi-square theory does not apply", and proves that "N must grow at least as quickly as ε^{-2}m^{1/2} to guarantee the consistency of any test (not just the coincidence-based test)". The mechanism is explicit: the drop in the expected singleton count from uniformity is of order N²ε²/m (Lemma 1), measured against a √N fluctuation, so detectability needs Nε² ≫ √m. |
| F2234-28 | S2234-25, S2234-7, S2234-8 | The lower-bound lineage: "Distinguishing two identical distributions from two distributions with statistical distance at least 1/2 requires Ω(n^{2/3}) samples"; and for the *robust* version, "distinguishing between distribution pairs with statistical distance less than α from those with distance greater than β requires n^{1−o(1)} samples" for any 0 < α < β < 1. Chan et al. give the sharp constant-ε form of the same contrast: robust ℓ1 testing "requires Θ(n log n) samples (for constant ε), as opposed to the Θ(n^{2/3}) for the non-robust testing problem". Goldreich's §12.1 adds the general statement that tolerant testing "may be harder than standard testing", with properties where an n^{Ω(1)} gap exists. Valiant's framework also states the principle that makes these properties testable at all — "collisions describe all", i.e. a relabelling-invariant property depends only on the collision profile — and the matching limitation, "low-frequency blindness": elements expected to appear fewer than about log n times are not individually resolvable. Goldreich proves the formal version (Theorem 11.12: label-invariant algorithms suffice) and notes that the profile (c_1, c_2, …), where c_j counts elements occurring j times, is "the only relevant information provided by the sample". |
| F2234-29 | S2234-34 | The expected-count rule as re-derived by simulation: "we performed 10,000 Chi-Square Goodness-of-Fit tests with a target significance level of 0.05" for each condition, taking the actual type-I rate as "the proportion of tests rejecting", with an acceptance window of "[0.03 – 0.07]" around the 0.05 target and a "small expected cell count" defined as ≤ 5. The result: "target cell counts less than 1.25 may lead to incorrect p-values when the percentage of small target cell counts is less than or equal to 50%", and "less than 2.5 ... greater than 50%"; the equal-proportion model's own table gives minimum expected counts 2.5, 1.25, 1 and 1.4 at k = 3, 4, 5, 6. The paper says these thresholds make its report-card "rules ... conservative" relative to the simulation. Two null models are used, one "following Read and Cressie (1988)" (proportions perturbed) and one equal-proportion. The criterion is type-I validity only: no power analysis is attached to the goodness-of-fit case. |
| F2234-30 | S2234-35 | A statistic maximised over a candidate field and its calibration cost: the scan "uses a set Z containing an infinite number of distinct circles, each with a different location and size, and each being a potential cluster", and "it is necessary for comparison purposes to obtain the critical values through a large number of simulated data sets randomized under the null hypothesis. In this paper we present two groups of 100,000 simulated data sets to estimate the critical values, with 600 and 6000 cases, respectively", with "10,000 random data sets for each alternative" (1,220,000 in total, the same null draws reused across tests to remove data-to-data power differences). Power at α = 0.05 for the first rural edge hot-spot: scan 0.998, M 0.355, maximised-excess-events 0.196 at 600 cases; 0.991, 0.102, 0.058 at 6,000 cases. The alternatives are calibrated so that the single-window test has "80% power": (k − m0)/√v0 = 1.645 under the null and (k − mA)/√vA = 3.09 under the alternative. So the price of maximising is an empirical null whose resolution is set by the number of simulated maxima, not by a closed-form law. |
| F2234-31 | S2234-36 | Power of the NIST suite's own tests: the paper computes the second-error probability β for frequency, block-frequency, runs, spectral and serial tests ("we need to compute the minimum sample size necessary to achieve the desired rejection rate α"), with α = 0.01 set in its code appendix, for "n = 100, p1 in the range [0.3,0.7]" and "n = 6724, p1 in the range [0.48,0.52]", with a third sweep over n ∈ [6,724, 9,604]. The runs test "is applicable provided that |Π − 0.5| ≤ 2/√n", and the paper checks that condition in each sweep. Its β values are drawn as curves rather than tabulated (Fig. 2), and the paper reports that "in some local situations, some tests dominate others tests". It also claims, without a control, that "even in the case when we have small values of n and a and b are very close one to another, the above formulas are still good estimations". |
| F2234-32 | S2234-37 | The distinguisher's sample complexity, in the cryptanalytic form: with iid samples from one of two close distributions of the same support, "n = d ∑_{z∈Z} ε_z²/p_z ≈ d/(2D(D0‖D1))" and "the overall probability of error is Pe ≈ Φ(−√d/2)" (Theorem 6, explicitly a heuristic derived by a central-limit approximation; the authors note that "strict tight bounds instead of an approximation for Pe" can be had "using, for instance, Chernoff bounds"). For the uniform ideal, "n = d|Z| ∑_{z∈Z} ε_z²", and with the squared Euclidean imbalance Δ(D0) = |Z| ∑ ε_z², "a χ² cryptanalysis needs O(1/Δ(D0)) queries". The binary linear case reduces to n ∝ ε^{−2}. |
| F2234-33 | S2234-38, S2234-39 | The multiplicity of alignments in a scan, in closed form: "E = Kmn e^{−λS}" is "the expected number of HSPs with score at least S" when a query of length m is compared with a sequence of length n, so "doubling the length of either sequence should double the number of HSPs attaining a given score" (S2234-38's equation 1 and text; the same equation is printed as "E = kmne−λS" in S2234-39). The count is Poisson, so "if one expects to find three HSPs with score >= S, the probability of finding at least one is 0.95", i.e. p = 1 − e^{−E} (S2234-39). For a search over many sequences, "one simply multiplies the pairwise-comparison E-value by the number of sequences in the database" (FASTA's rule), while BLAST instead treats the database as one long sequence of total length N, which is the same linear-in-search-space statement. |
| F2234-34 | S2234-40 | Calibrating a multi-category runs count by permutation, and what that costs: "obtaining the exact distribution analytically for the number of runs from the permutations of this sequence is not trivial" (the published formulas are "challenging" and tables extend only to n = 12), so the authors shuffle instead. Their worked example is a 17-symbol sequence over four categories with counts (12, 2, 2, 1) and seven runs, giving an estimated lower-tail probability of 0.0969. The resolution rule: "roughly 8,000 permutations are needed to give a 95% confidence interval of ±0.005 for a tail probability of 0.05" — they use 100,000. |
| F2234-35 | S2234-41 | What a finite number of shuffles can report: with b of m permutations at least as extreme as the observed statistic, the valid p-value is (b + 1)/(m + 1) — "the exact Monte Carlo p-value is p_u = P(B ≤ b) = (b + 1)/(m + 1)" — while the intuitive b/m is, in their words, "understated by about 1/m", badly enough that in their own 30,000-gene, m = 1,000 example "the number of exact zero values will be around 30, even when there are no differentially expressed genes". Table 1 (m = 100 permutations, one-sided two-group test with groups of five) prints, for b = 0…4, the estimate b/m = 0/.01/.02/.03/.04 against upper bounds .0099/.0198/.0297/.0396/.0495 and exact p-values .008047755/.017818517/.027718516/.037619829/.047520825 — i.e. with m = 100 the smallest value the rule can return is 1/101 ≈ .0099 (arithmetic on the printed column), and the estimate is conservative at exactly the small end that matters. Their recommendation is to use the valid p-value rather than b/m, and they note that "the only penalty for choosing m small is a loss of statistical power to reject the null hypothesis". |
| F2234-36 | S2234-42 | The post-study probability of a *nominated* finding, from power, α and the pre-study odds R: "PPV = (1 − β)R/(R − βR + α)", with the six corollaries — smaller studies, smaller effects, "the greater the number and the lesser the selection of tested relationships", greater flexibility, greater interest, and hotter fields all lower it. The multiple-team form is "PPV = R(1 − β^n)/(R + 1 − [1 − α]^n − Rβ^n)" for n independent studies of equal power, and the paper notes PPV falls with n "unless 1 − β < α". Box 1's worked example: 100,000 polymorphisms with R = 10/100,000 = 10^−4 and 60% power at α = 0.05 gives, for a result that barely crosses 0.05, a post-study probability that "increases about 12-fold compared with the pre-study probability, but it is still only 12 × 10^−4". |
| F2234-37 | S2234-22 §5.1, §5.2.1 (a new section of a source listed earlier; see "Already covered") | NIST's own IID battery, i.e. the published procedure for exactly the question "is there serial dependence here": the generic permutation test "generate[s] 10 000 permutations of the dataset" and rejects the IID assumption when the original statistic ranks in the extreme tail — "If ((C_i,0 + C_i,1 ≤ 5) or (C_i,0 ≥ 9995)) for any i" — with the cutoffs "calculated using a type I error probability of 0.001" per test, applied to the 1,000,000-sample validation dataset of F2234-26. The non-binary independence test works on *successive pairs*: expected counts e_{i,j} = p_i p_j L/2, cells binned "starting from the smallest e_{i,j} ... such that the expected value of each bin is at least five" (last bin merged if it falls short), pairs read with j advancing by 2, statistic Σ(o − E)²/E tested against χ² with "nbin –k degrees of freedom" at α = 0.001, and the instruction "If the value of degrees of freedom is less than one, do not apply the test"; the worked Example 11 has L = 100, k = 3 and p = (.21, .41, .38). The document frames the battery as checking "the validity of the IID assumption" and says different statistics target different dependencies — compression for "repeated patterns of particular values", directional and median runs for "the association between the numeric values of the successive samples". |
| F2234-38 | S2234-43 | Against a *sparse* alternative the aggregate goodness-of-fit test is the wrong instrument, with a stated boundary: for n independent tests with a fraction ε_n = n^−β of non-null means at μ_n = √(2r log n), H0 and the alternative separate iff r > ρ*(β), where "ρ*(β) = β − 1/2 for 1/2 < β ≤ 3/4 and (1 − √(1 − β))² for 3/4 < β < 1" (their eq. 1.6, from Ingster), the matched null critical value is h(n, α) ≈ √(2 log log n) (Theorem 1.1), and "Fisher's method is unable to function well asymptotically: If ε_n = n^−β, β > 1/2 and μ_n ≤ √(2 log n), asymptotically F_n is unable to separate" (Theorem 1.5). Table 1 gives the sample sizes this implies for means *below* the visible maximum: with r = 0.1, β = 1/2 the test statistic moves from 2.7582 at n = 10^6 to 6.0976 at n = 10^10 against √(2 log log n) = 2.2916…2.5046, and with r = 0.05, β = 1/2 it stays below the critical value at every tabulated n up to 10^10 (1.6439…2.2931); their own simulation uses "n = 10^6, ε = 1/1000 and μ = √(2·0.15·log n) ≈ 2.04", repeated 100 times. |
| F2234-39 | S2234-44 | A dated negative with its own baseline: the G\*Power 3 manual distributed on the official site (85 pp) lists 31 procedures, and the only χ² procedure it documents is "χ2 test: Variance - difference from constant (one sample case)", whose effect size is the variance ratio σ²/σ²₀, with inputs in the range [0.999, 1.001] prohibited. It contains no χ² goodness-of-fit procedure and no noncentrality form in w, so the named route for the df = 82 power figure is absent from that body, not paywalled: the figure stands on S2234-4's tutorial and S2234-20's *pwr* vignette instead. |
| F2234-40 | S2234-45 §3 (quoting Cochran 1954, p. 420; Cochran 1952, pp. 328–329, 334) | The rule in its own words, which is not the rule usually quoted: "Contingency tables with more than 1 d.f. If relatively few expectations are less than 5 (say in 1 cell out of 5 or more, or 2 cells out of 10 or more), a minimum expectation of 1 is allowable in computing X²." "Allowable" is defined in the 1952 paper as a disturbance where "if when the P is 0.05 in the χ² table, the exact P lies between 0.04 and 0.06, and if when the tabular P is 0.01, the exact P lies between 0.007 and 0.015", and the authors' formal restatement is: df ≥ 2, all expected values ≥ 1, and 80% or more of all cells ≥ 5. Three scope statements come with it — "Cochran does not give any indication of the basis for his rule", the rule "was not meant to apply to 2×2 tables" (where the 1954 text prescribes Fisher's exact test below N = 20 and when 20 < N < 40 with any expectation under 5), and the authors' own framing, "we look only at conditional tests with fixed margins" — i.e. the rule as stated is about contingency tables, not about a one-sample goodness-of-fit statistic over 83 free cells. The authors also name the washed-down textbook version (Hays 1973, p. 736): "a minimum expected frequency of 5 ... although when there is only a single degree of freedom a minimum expected frequency of 10 is much safer". |
| F2234-41 | S2234-45 §4, §5 | How sharp the rule actually is, measured over enumerated tables rather than asserted: "In total, this adds up to 1.3 million tables" — all 2×3 Cochran tables with n ≤ 125 plus all 2×4, 2×5 and 3×3 Cochran tables with n ≤ 72 — with the exact null distribution computed by enumeration. For 2×3 the wider band [0.03, 0.07] holds almost everywhere ("only 73 violations in around 1 million tables") but Cochran's own [0.04, 0.06] does not, so "2×3 Cochran tables do not behave according to Cochran's rule and, unless we are prepared to use the wider boundaries, the asymptotic results cannot be trusted in this case"; for 2×4, 2×5 and 3×3 "Cochran boundaries are the 'correct' ones". For 2×2 the rule fails outright — the minimum expected value "must be at least 15" to stay inside the wider limits, and with Cochran's own boundaries it takes n = 256 with minimum expected values of 45–50 before exact and tabular p-values agree. The closing recommendation is the one that matters for df = 82: "for Cochran tables with more than two degrees of freedom, the asymptotic critical value is very reliable and it can generally be used with impunity. However, it is necessary to take care when dealing with equal or proportional marginals", because equal or proportional margins make the exact distribution more discrete. Their explanation for the violations is discreteness, not sample size: "for each size of table n bears very little relation to the size of the boundaries". |

| F2234-42 | S2234-46 | Worst-case is not the only bound: "the first nearly instance-optimal algorithm for testing equivalence between two unknown distributions. The sample complexity of our algorithm depends on the structure of the unknown distributions – as opposed to merely their domain size – and is much better compared to the worst-case optimal ℓ1-tester in most natural instances." Its own baselines: the testers for identity, closeness (equal or unequal sample sizes), independence in any dimension, closeness for collections and histograms are all "sample-optimal, up to constant factors", and identity testing was the only problem with a previous sample-optimal tester; the lower bounds bound "the mutual information between appropriate random variables" rather than using the birthday paradox or moment matching, so they are "not restricted to symmetric properties". No numeric sample size appears in the abstract; the constants sit in the body's theorems, which is why the row is quoted as an order statement with its own conditions (unknown distributions, ℓ1/total-variation distance, constant error) rather than as a figure. |
| F2234-43 | S2234-47 | Effective sample size, the formula behind the note's caveat: "The effective sample size of N draws generated by a process with autocorrelations ρ_t is defined by N / Σ_{t = −∞}^{∞} ρ_t = N / (1 + 2 Σ_{t = 1}^{∞} ρ_t)." The same section states the consequence in the form used here — Monte Carlo standard error "is proportional to 1/√N_eff rather than to 1/√N" — and defines ρ_t at lag t from the process mean and variance, so the formula presumes a stationary process with finite variance. Its own baseline is a Markov-chain sampler with estimated autocorrelations, and the document warns the quantities are only as good as those estimates; it is a definition with an assumption, not a measurement of any corpus. |
| F2234-44 | S2234-48 | The runs family's practical limits, as a methods page states them with its own cited cases rather than with a power curve: one reported application was "bound to be unproductive given a sample size of only 12", the page's rule is that "Exact or Monte Carlo solutions should be used for small samples", the normal approximation with "large numbers of ties" is called misleading and the test "should not be used at all on data with large numbers of ties", and it relays Mogull's finding that the test "is incapable of signaling departures from randomness with run lengths of two". No numeric power is given; the page's baseline is the published applications it reviews, and its authority is that of a teaching summary citing Siegel, Gibbons & Chakraborti and Zar, so this is recorded as a claim with a citation trail, not as a measurement. |
| F2234-45 | S2234-49 | Selection biases the *effect size*, not only the p-value: for a fixed significance level the proportional bias in the uncorrected estimate of the selected effect "is solely a function of power, and is otherwise independent of sample size, allele frequency, or genetic model", and at α = 10^-6 it is "∼60% when power is .05 but is nearly unbiased when power is 95%". Its own worked baseline is 1,000 cases and 1,000 controls with a true δ = .0258 detected at power .01 (α = 10^-6): the naive estimate averages .0524, "a proportional bias of 103%", and a follow-up sized for 80% power at α = .05 — 310 cases and 310 controls — "would have actual power of only 30%". The setting is a genetic association scan; the row is quoted as a published magnitude for a selected maximum, and applying it to a window's match count is an analogy, not a measurement. |
### Digest by property (a reading of the rows above; no new items)

| Property (eye fact) | Published minimum / power at this corpus size | What the selection costs |
| --- | --- | --- |
| No adjacent repeats (fact 2) | The nearest published floors are 100 bits for the runs, frequency, block-frequency and cumulative-sums tests (F2234-1/2), and the longest-run test's own table starts at 128 (F2234-3). The property itself has a published multi-category form: the k-category runs test, whose expectation is computed from the observed counts and whose maximum value is attained exactly when no adjacent pair is equal (F2234-4). The m-gram generalisations are stated as a 10^6-bit minimum (non-overlapping template, F2234-6) and as m < ⌊log2 n⌋ − 2 or −5 (serial and approximate entropy, F2234-7); 1,027 symbols clears the first family and is far below the template minimum. At this n the null doublet count is 12.4 ± 3.5 (arithmetic), and a flat no-double sequence necessarily leaves 83 of the 6,889 2-gram cells empty — 0.0175 bits per 2-gram below a flat 2-gram law (arithmetic); the community's construction search reaches zero doubles in 3.8% of trials, so the property is not generic. The suite's runs test also has a published power treatment: with the appendix's α = 0.01 the second-error curves are computed for n = 100 and n = 6,724 under the applicability condition |π − 0.5| ≤ 2/√n (F2234-31), the only power statement found for the test the 100-bit floor belongs to. A methods note also prices the shuffle route to a multi-category runs p-value: about 8,000 permutations for ±0.005 at a 5% tail (F2234-34), and the valid p-value from m shuffles cannot go below 1/(m + 1) (F2234-35). The published procedure for exactly this question — is there serial dependence? — is NIST's IID battery on successive pairs, with expected ≥ 5 per bin, df = nbin − k, α = 0.001 and 10,000 permutations for the distribution-free version (F2234-37). A methods page adds the family's practical limits and one blind spot: exact or Monte-Carlo p-values below the normal approximation's range, no use at all with many ties, an application at n = 12 called "bound to be unproductive", and the cited finding that the test "is incapable of signaling departures from randomness with run lengths of two" (F2234-44) — which is the shape a no-double encoder produces. | None: the count over 1,026 adjacent pairs is a single statistic, and it constrains only 0.19% of the corpus's 526,851 pairs. But its null is one number (1/83 under a flat draw) and a "no doubles" outcome is also what rejection sampling produces; and because it forces a 2-gram hole, the three properties are not independent evidence. |
| Flat 83-symbol histogram (fact 3) | Expected 12.4 per cell clears Cochran's ≥ 5 (null arithmetic; F2234-10, F2234-12's N/k ≥ 5). At df = 82, n = 1,027, α = .05 the power is 0.199 at w = 0.1 and 0.9997 at w = 0.3; 80% power needs w ≈ 0.19, which is Cramér's V ≈ 0.021 (arithmetic on F2234-11/F2234-12). Optimal uniformity testing needs ≈ 911 samples for TV 0.1 and ≈ 3,644 for 0.05 at n = 83 (F2234-15, F2234-14). NIST's entropy-validation suite asks for 10^6 samples before it will estimate the distribution at all (F2234-26). A 10,000-replicate simulation puts the validity floor for the same test at an expected count of about 1.25–2.5 at α = 0.05 (F2234-29), so 12.4 is an order of magnitude inside the valid region: validity is not the binding constraint, power is. The rule's own text is both looser in form and narrower in scope than the shorthand: a minimum of 1 is allowable when at most one cell in five is under 5, acceptance means an exact-versus-tabular P inside 0.04–0.06 at the 5% point (F2234-40), and the rule is stated for fixed-margin contingency tables, so applying it to a one-sample 83-cell test is an analogy; over 1.3 million enumerated tables it holds for 2×4, 2×5 and 3×3 but not 2×3, and the authors' own closing statement is that beyond two degrees of freedom the asymptotic critical value is "very reliable ... with impunity" except under equal or proportional marginals (F2234-41). Two qualifications from the fifth sitting pull in opposite directions and both are arithmetic on published formulas: the Θ bound quoted above is worst-case, while the instance-optimal closeness tester is better on natural instances such as a nearly uniform corpus (F2234-42); and the whole power calculation assumes 1,027 independent draws, whereas N_eff = N/(1 + 2Σρ_t) (F2234-43) gives about 840, 553 or 342 draws at a lag-one correlation of 0.1, 0.3 or 0.5 under an AR(1) reading, which would move the 80%-power effect size from 0.19 to 0.21, 0.26 or 0.33. | The test statistic is chosen after seeing the histogram shape, which is exactly the forking-paths situation (F2234-19) and, if several shape statistics are tried, a multiplicity problem (F2234-21/22). A sparse departure would also need a different statistic: the detection boundary for a fraction n^−β of elevated cells at amplitude √(2r log n) is r > ρ*(β) with a null critical value ≈ √(2 log log n), and Fisher's method fails there (F2234-38). |
| Eighteen selected windows (facts 7–9) | Every published bound here is a *per-test* bound at a fixed alternative: closeness at Θ(max{n^{2/3}/ε^{4/3}, √n/ε²}) (F2234-14), with a δ-explicit version (F2234-17), and a distinguishability floor of n ≈ log(1/δ)/D from Stein (F2234-16). The windows are also not reproduced by generic constructions: the community's best trial averaged 219 aligned equalities against 338 real, and 133 shared-run characters against 266 ([GATHER_2231](GATHER_2231.md)). | The trial factor is at least of order the number of effective regions and grows with the significance itself (F2234-18); a selected statistic inflates its own p-value by a published factor of 27 in the worked example (F2234-20); FDR control is (m0/m)α under independence/PRDS and α(1 + log m) distribution-free, and can fail under correlated two-sided tests (F2234-21/22). A statistic that *is* the maximum over the candidate field needs its null simulated rather than looked up — 100,000 null draws in Kulldorff's comparison (F2234-30) — and the alignment-multiplicity form is linear in the search space, E = Kmn e^{−λS} with p = 1 − e^{−E} (F2234-33). Whatever the correction, a calibration by m shuffles cannot report a p-value below 1/(m + 1) (F2234-35), and the credibility of the one window that does survive is the PPV question, which falls with the field's size and selection and rises only in proportion to power (F2234-36). Selection also biases the *magnitude*: the proportional bias of a selected effect is a function of power alone and reaches about 60% at low power, with a worked case where a follow-up sized for 80% power realises 30% (F2234-45), so the windows' match counts are upper estimates rather than reproducible rates. |

## Judgement — six bullets, each tied to a source and a recorded fact

1. **No adjacent repeats is resolvable here, and that is all.** NIST's runs and block-frequency
   minima are 100 bits (F2234-1/2), about an order of magnitude below 1,027, and the count of
   equal adjacent pairs is one binomial statistic over 1,026 pairs. The literature even has the
   multi-category form: the k-category runs test conditions on the observed counts and takes its
   maximum exactly when no adjacent pair is equal (F2234-4), so "no doubles" is the most extreme
   run count a sequence of this length can have. It constrains only 1,026 of the 526,851 symbol
   pairs in the corpus — 0.19% of the pair structure (arithmetic). Eye fact 2 records that no
   adjacent equal glyph exists. A test of that count against the flat null is a genuine, cheap test:
   the null standard deviation is about 3.5 counts (arithmetic), so a halving of the doublet rate is
   resolvable at roughly two standard deviations while a 10% shortfall is not; an outcome of exactly
   zero doublets has null probability (82/83)^1026 ≈ 4 × 10^-6 under the flat iid-draw null that
   F2234-1's frequency test assumes (null-model arithmetic, not a measurement of the corpus). The property is also
   not generic, but its evidential value is family-dependent and, by the community's own reckoning,
   weak under its leading model: its construction search reaches zero doubles in only 3.8% of trials
   ([GATHER_2231](GATHER_2231.md)), while P(no adjacent repeat) is 0.65 for the leading
   character-level model at k = 37 against 0.21 for the word model, with about 250 boundaries needed
   for rejection at 5% ([GATHER_2229](GATHER_2229.md), F2229-40). So a no-double corpus can
   discriminate between some families and is close to uninformative within others. It also
   cannot separate a double-forbidding encoder from rejection sampling, and NIST's own caveat
   ("no specific finite set of tests is deemed complete", F2234-9) is why the absence of doubles
   supports no mechanism on its own — and one methods summary makes the choice of statistic concrete:
   the runs family is reported "incapable of signaling departures from randomness with run lengths of
   two" (F2234-44), which is exactly the shape a double-forbidding encoder leaves, so the doublet
   count rather than a runs count is the instrument to use here. The suite's runs test does have a power treatment in the literature —
   Georgescu and Simion compute its second-error curve for n = 100 and n = 6,724 with the appendix's α = 0.01, under
   the condition |π − 0.5| ≤ 2/√n (F2234-31) — but it is a binary test, so it prices this property
   only as an analogue: the eye corpus has 83 symbols, and no published power figure for the
   k-category version was found. What the literature does give for the serial-dependence question
   itself is a procedure with a stated sample and a stated decision rule: NIST's IID battery tests
   successive pairs with an expected count of at least five per bin at α = 0.001, reads the pairs
   skipping two, and calibrates the distribution-free statistics against 10,000 permutations of its
   10^6-sample dataset (F2234-37). On the rule's own arithmetic the 6,889 pair cells of an 83-symbol
   alphabet cannot each reach five expected counts from a corpus of this length, so the published
   procedure must bin — which lands on the same coarse test that the collapsed doublet count gives.

2. **The flat histogram is testable only coarsely, and "near-flat" has no standard.** With 1,027
   observations over 83 cells the expected count is 12.4, so Cochran's rule is satisfied (F2234-10)
   and a χ² test at df = 82 is *valid*; its power is 0.199 at Cohen's small w = 0.1 and 0.9997 at
   medium w = 0.3, with w ≈ 0.19 needed for 80% (F2234-11/12, arithmetic). Equivalently, the
   optimal uniformity test distinguishes TV distance ≈ 0.10 from uniform at this n and not 0.05
   (F2234-15/14), a bound that Paninski's coincidence test shows is both sufficient and necessary
   in that regime (F2234-27), and the other NIST suite will not even estimate a source's min-entropy
   below 10^6 samples (F2234-26). A 10,000-replicate simulation of the same test's type-I error finds
   the validity floor near 1.25–2.5 expected counts at α = 0.05 (F2234-29), so 12.4 is an order of
   magnitude above what validity requires: the rule of five is conservative, and power is the binding
   constraint, not validity. The rule itself needs one correction of scope here. Its 1954 wording is a
   contingency-table rule — a minimum expected value of 1 is allowable when at most one cell in five
   is under 5, with "allowable" meaning an exact-versus-tabular P inside 0.04–0.06 at the 5% point
   (F2234-40) — and its scope statement is "conditional tests with fixed margins", which a
   one-sample 83-cell histogram is not; so the rule of five arrives at this test by analogy and is
   not, strictly, evidence about it. What does bear directly is the same paper's numerical
   evaluation: over 1.3 million enumerated tables the rule holds for 2×4, 2×5 and 3×3 but not for
   2×3, and for more than two degrees of freedom "the asymptotic critical value is very reliable and
   it can generally be used with impunity" except under equal or proportional marginals
   (F2234-41). At df = 82 that is a statement about the critical value, not about power, and it
   agrees with the note's reading: the χ² approximation is not the obstacle. The corpus sits just above that minimax threshold (911 < 1,027), in
   the dense regime N ≫ m where the classical χ² route applies — which is why Cochran's rule, not the
   birthday bound, is the binding constraint here. Valiant's low-frequency blindness threshold puts
   the per-cell resolution at about log2(83) ≈ 6.4 expected counts (F2234-28), and 12.4 is above it,
   so all 83 cells are individually visible — barely. Learning the distribution itself is a different
   matter: O(n/ε²) ≈ 8,300 samples are needed to learn an 83-cell law to TV 0.1 (F2234-15,
   arithmetic), about eight times the corpus, so the corpus can test flatness at that resolution
   without being able to estimate the histogram at it. At cell level the same limit appears in
   Goldreich's estimator: counts differing by less than √(x_i + y_i) "contribute nothing"
   (F2234-15), and with about 12 observations per cell that noise scale is √24 ≈ 4.9 counts, some
   40% of a cell's expectation (arithmetic). So eye fact 3's "near-flat" can be given a resolution —
   about 0.1 in total variation, or about 40% per cell — and nothing finer, without more glyphs. That
   is the statistic-and-resolution eye fact 3 says is missing ("'Near-flat' is descriptive until its
   statistic and control are stated"); it supplies the resolution, not a measurement. One recorded
   result already sits at that resolution: the step-1247 prose control gives a histogram χ² of
   155.4469 against an envelope of [85.2970, 152.2142] at p = .05970, from a manufactured English
   source prior (EYE_FACTS, "Controlled measurements and limits"). Read against a nominal χ²(82),
   whose 95% interval is about [58.8, 108.9] (arithmetic), that envelope is shifted up by about 37
   and about a third wider — which is what a reduced effective sample size looks like when the
   source is not iid. That is also why every figure in this bullet is optimistic: the χ² procedure
   requires independent draws (F2234-10), the corpus does not supply them under any encoder, and
   1,027 is therefore an upper bound on the effective sample size — with the standard formula
   N_eff = N/(1 + 2Σρ_t) (F2234-43), a lag-one correlation of 0.3 would leave about 553 effective
   draws and push the 80%-power effect size from 0.19 to 0.26 (arithmetic). None of this contradicts the
   community's "data-starved" verdict: that verdict is about blind search for the key
   ([GATHER_2231](GATHER_2231.md): "blind search can't reach the key's (narrow) basin"), which is a
   recovery question, not a property-testing one. One published caveat sharpens all of the above:
   the aggregate χ² is not the best instrument if the true deviation from flatness is *sparse* — a
   few elevated cells — and F2234-38 puts a boundary on when any method can detect that: with a
   fraction n^−β of affected cells at amplitude √(2r log n), detection is possible only for
   r > ρ*(β), the null critical value is ≈ √(2 log log n), Fisher's combined-χ² method provably fails
   in that regime, and the paper's own table needs 10^6–10^10 tests before the statistic clears the
   critical value at amplitudes below the visible maximum. At 83 cells with about twelve
   observations each, nothing in that asymptotic boundary applies quantitatively, but the lesson
   does: "near-flat" is a statement about one chosen statistic, and a sparse departure would be
   seen (if at all) by a max-cell or higher-criticism statistic, not by χ².

3. **Exactly flat is unrecoverable in principle, not merely hard.** Goldreich's perturbation
   argument (F2234-15) says a distribution differing from uniform by 1/(2·83·s) in one cell is
   indistinguishable from uniform with s samples; at s = 1,027 that is about 5.9 × 10^-6 per cell
   (arithmetic). Any claim that the histogram is *exactly* uniform, or that a deviation of a few
   counts per cell is real, is outside what the corpus can support.

4. **The eighteen windows carry a selection cost that no per-window p-value can ignore.** They were
   chosen from a large field of candidate alignments (facts 7–9), and the two recorded controls say
   what that costs in practice: fact 8's independent selector, calibrated on twenty no-copy suffix
   shuffles, produced twenty selected null windows in total — "a finite calibration mean, not a proven
   population expectation" — and fact 6's histogram-matched no-copy packets yield one false window in
   eight, which its own note calls "a small conditional calibration sample ... not independent
   Bernoulli trials". Gross–Vitells makes the cost explicit
   (trial# ≈ 1 + (√π/2)·N·Z_fix, F2234-18), Taylor–Tibshirani give the magnitude in a published
   case (0.01 → 0.27, F2234-20), and BH/BY bound what survives as a set (F2234-21/22). Their own
   recipe — estimate ⟨N(c0)⟩ from background simulations at a low reference level — is what fact 8's
   twenty-shuffle calibration does, at a fifth of the 100 Monte Carlo runs their worked example used
   (F2234-18); and its resolution is bounded by the number of nulls, so twenty shuffles can speak to a
   tail of order 1/20 at best, where they put the direct route at O(10^7) background experiments for a
   5σ p-value. Eighteen windows may still be the right object; their *significance* is at least a
   factor N below the per-window value, where N is the effective number of alignments examined.
   A maximised-window statistic makes the same point constructively: Kulldorff's scan maximises over
   an "infinite number of distinct circles" and obtains its critical value from 100,000 simulated null
   maxima, with 10,000 draws per alternative for power (F2234-30); and the alignment form is exactly
   linear in the search space, E = Kmn e^{−λS}, with p = 1 − e^{−E} (F2234-33). For nine bodies the
   search space is the sum over ordered pairs of body lengths times their offsets, so the correction
   grows with the corpus, not with the number of windows kept — with nine bodies of about 114 glyphs
   that is 72 ordered pairs of roughly 227 offsets each, of order 16,000 candidate alignments
   (null arithmetic on fact 1's layout, not a measurement). The third sitting adds the floor
   beneath any shuffle calibration: with m shuffles the smallest p-value the valid rule can return is
   1/(m + 1) (F2234-35), so fact 8's twenty shuffles cannot report anything below ≈ 0.048, and "twenty
   selected null windows in twenty shuffles" describes a statistic sitting at the floor of its own
   resolution. If a window did survive that correction, its credibility would be the PPV question of
   F2234-36 rather than its p-value: at the pre-study odds of Ioannidis's own worked scan (R = 10^−4)
   and 60% power, a result that barely crosses 0.05 moves the post-study probability to 12 × 10^−4 —
   his arithmetic, quoted as a scale, not as a claim about this corpus.

5. **What 1,027 glyphs can distinguish at all is bounded by an exponent, not by a p-value
   threshold.** Stein's lemma (F2234-16) gives n ≈ log(1/δ)/D(P‖Q): with 1,027 glyphs and δ = 0.05
   the two models must differ by at least ≈ 0.003 nats per glyph (≈ 0.004 bits) to be separated
   (arithmetic). That is the honest resolution of any "encoder versus chance" comparison at this
   corpus size, and it is why the high-confidence refinement (F2234-17) matters: it is the only
   published bound that prices the confidence needed when many candidates are scanned. The one bound
   that can go the other way is the instance-optimal one (F2234-42): for a nearly uniform corpus the
   requirement can drop well below the worst case, so the exponent above is an upper bound on the
   difficulty for this instance, not a fixed cost. The finite-n
   form of the same statement (Sanov, in F2234-16) adds the other half: its prefactor (n + 1)^|X| is
   about 2^830 at 83 categories and n = 1,027 (arithmetic), so the exponent is only informative once
   the two models differ by of order 0.8 bits per glyph — some two hundred times the 0.004-bit
   detectability floor. The cryptanalytic form of the same floor carries an explicit constant:
   Baignères, Junod and Vaudenay give n = d/(2D(P‖Q)) with Pe ≈ Φ(−√d/2) (F2234-32), so Pe = 0.05
   corresponds to d ≈ 10.8 (arithmetic) and n ≈ 5.4/D — a factor of about two above Stein's 3.0/D
   at δ = 0.05, which is what an equal-prior overall error costs. If the comparison is the *robust*
   one — "close" versus "far" rather than
   "equal" versus "far" — Valiant's n^{1−o(1)} bound (F2234-28) says no sublinear shortcut exists at
   all.

6. **Corrections are not optional even when nobody fished.** Gelman–Loken's point is that the
   analysis is contingent on the data even when each choice seemed obvious (F2234-19), so the
   correction applies to our window-selection and statistic choices as much as to a deliberate
   scan; and Dobriban's 2026 counterexample (F2234-22) shows the correction itself can be
   optimistic when the tests are correlated two-sided. The only published remedy that survives
   both is to fix the whole protocol in advance (F2234-19) or to use evidence that is safe under
   continuation (F2234-23).

## Found, not read

Locating a body does not credit it. Each row names the route that refused.

- **JSTOR / publisher wall.** Cochran 1954, *Some methods for strengthening the common χ² tests*,
  Biometrics 10:417–451, doi 10.2307/3001616 — the JSTOR landing page was visible only through a
  search result at 21:26 UTC and no copy was fetched (the DTIC report that quotes the rule also
  returned an HTML error page at 21:26:50). The rule is credited through S2234-2/3 and the search
  snippet is recorded as a claim, not as a source.
- **Incapsula bot wall.** Cochran 1952, *The χ² test of goodness of fit*, Ann. Math. Statist.
  23:315–345, doi 10.1214/aoms/1177729380 — Project Euclid (21:37:37) and the DOI resolver
  (21:37:42) both served a challenge page.
- **Cloudflare challenge.** *The Tale of Cochran's Rule* (The American Statistician 2017, doi
  10.1080/00031305.2017.1286260) at 21:26:48, and the Taylor–Tibshirani PDF on pnas.org at
  21:33:56. The American Statistician body was not read; S2234-3 covers the same ground from the
  same author group's preprint.
- **Closed access.** Benjamini & Hochberg 1995, JRSS-B 57:289–300 — the JSTOR stable page served
  HTML at 21:33:14 and Semantic Scholar reports `openAccessPdf: CLOSED` (21:34). The procedure is
  credited through S2234-16 and S2234-15.
- **Bot check on an author mirror.** Taylor & Tibshirani PDFs at stat.cmu.edu and tibshirani's own
  host served a "Preparing to download" interstitial and 404s (21:33:44–21:33:56); the PMC full
  text (S2234-14) was used instead.
- **No exact DOI identified.** The ACM AsiaPKC '16 body (*An Implementation of Non-Uniform Shuffle
  for Secure Multi-Party Computation*) was not fetched; its claim is credited only through the two
  author-side bodies S2234-18 §7.1 and S2234-19, which is stated in F2234-25.
- **Repository block page.** Cornell eCommons BU-976-M, *a test of randomness versus clustering …
  multinomial data*, served an HTML block page instead of the PDF (21:52:29 UTC). The multi-category
  procedure is therefore taken from S2234-26, not from that paper.
- **Three further BH mirrors** (Berkeley, McGill, CMU course copies) returned HTML 404s at
  21:54:46 UTC; JSTOR's PDF endpoint served an HTML page at the same minute. The BH primary text is
  unread, and the procedure is credited to S2234-23 and S2234-15.
- **Three further Cochran mirrors** (JSTOR PDF, JHU biostat, Duke) returned HTML at 21:54:55 UTC.
- **Bot check on the publisher's own server.** The Romanian Academy's PDF of S2234-36 served
  "Checking if you're a bot..." at 22:24:03 UTC on 2026-12-01; the same file was read from the
  Internet Archive's copy (recorded in SOURCES.json) rather than bypassing the challenge.
- **Cloudflare interstitials.** IACR ePrint 2014/058 (Schneider & Moradi, *Leakage Assessment
  Methodology*) and 2017/138 (Standaert, *How (not) to use Welch's t-test*) both returned
  "Just a moment..." at 22:26 UTC. The side-channel analogue of a scan over thousands of positions
  was therefore dropped rather than cited from a summary.
- **403 from the arXiv API.** `export.arxiv.org` returned 403 to this host at 22:26 UTC on both
  http and https, so no arXiv record was looked up in this sitting; the one arXiv body used
  (S2234-11) was already in the first sitting's manifest.
- **HTML instead of PDF.** The PNAS PDF of Karlin & Altschul 1990 returned an HTML page (5,482
  bytes) at 22:29 UTC. The E-value formula was taken from S2234-38 and S2234-39 instead, which
  state it explicitly; the PNAS primary is unread here.
- **Blocked public page.** CDC MMWR *Benchmark Data and Power Calculations* (`su5301a28.htm`)
  returned a 416-byte page at 22:24:40 UTC. Its content overlaps S2234-35 and was not needed.
- **Not open, and a registration form.** Kulldorff 1997, *A spatial scan statistic*, Statistics in
  Medicine 15:1481 — the satscan.org paper path returned a 196-byte HTML error page at 22:42:04 UTC
  on 2026-12-01, and the SaTScan user guide that states the Monte Carlo p-value rule is served from a
  `register.pl` form URL; the form was not filled. The scan-statistic material is therefore credited
  through S2234-12 (trial factor) and S2234-35 (power comparison), and the resolution rule for a
  finite number of null draws comes from S2234-41 instead.
- **Publisher paywall.** Button, Ioannidis, Mokrysz, Nosek, Flint, Robinson & Munafò, *Power failure:
  why small sample size undermines the reliability of neuroscience*, Nat. Rev. Neurosci. 14:365,
  2013 — the Europe PMC full-text endpoint returned HTTP 500 at 22:41:10 UTC and the Europe PMC
  record reports `inPMC: N`, so no open full text was reachable without a publisher subscription, and
  no author copy was located within the sitting's time limit; the low-power/selection point is taken
  from S2234-42 instead. (One guessed PMC identifier resolved to an unrelated paper and was discarded
  without use.)

## Already covered, and why nothing here repeats it

- [Step 2228](GATHER_2228.md) read the classical chance-repeat binomial table (100–1,000 letters,
  digraph through pentagraph) and the three-to-four-letter repeat rule. That is the *repeat*
  baseline; this step reads the *test* baselines (input-length minima, expected-count rules,
  power, closeness, selection). F2234-1…9 are NIST's, not Friedman's, and no row here restates the
  chance-repeat table. The nearest idea overlap is deliberate and distinct: I2228-1 asks whether
  the eighteen windows exceed the chance-repeat expectation at all, while I2234-3 asks what
  significance survives once the field of alignments that produced them is counted. The first is a
  null-comparison, the second a selection correction; neither implies the other.
- [Step 2132](GATHER_2132.md) and [2160](GATHER_2160.md) read classifier/type-detection bodies and
  period field-cipher case studies. Several of their rows do state operational minimums, but for
  *key recovery* under a known machine ("about eight rows a reasonable minimum" for an additive
  book; several explicit "no general minimum" verdicts), which is the recovery question 2228
  already covers, not a minimum sample for testing a ciphertext property. This step cites no
  classifier and no field-cipher case.
- [Step 2157](GATHER_2157.md) and [2159](GATHER_2159.md) record community chi-square results on
  the eyes (a 7.86–8.44% summary and a p = 0.91 direction-count comparison). Those are results;
  this step supplies the validity rule, the power curve and the selection correction that such
  results need, none of which appears in either note.
- [Step 2134](GATHER_2134.md) asked, inside an idea row, whether nine short bodies give enough
  statistical power. It did not answer with a published minimum or a power figure; F2234-11/12/15
  do.
- **Lane 2's remaining list after 2234.** `~/eyeloop/RESEARCH_STATE.md` names three leftovers:
  the remaining 2020s cipher-identification papers that state an explicit minimum, the
  closeness-testing follow-ups not opened, and 2230's "Found, not read" bodies. The last were read
  in the first sitting (S2234-18/19, F2234-24/25); the closeness follow-up was read as Canonne's
  survey and the high-confidence STOC paper (S2234-10/11, F2234-17), and the fifth sitting added the
  one follow-up that changes a *direction* rather than restating an order — Diakonikolas & Kane's
  instance-optimal tester (S2234-46, F2234-42). The cipher-identification
  papers are *not* pursued here because the task excludes anything GATHER_2132/2160 already covers
  and those notes are exactly the classifier/type-detection bodies; the nearest uncovered item is
  recorded under "Found, not read" instead of being claimed. No source in this step is counted
  twice across the two sittings. The third sitting made one deliberate exception: S2234-22's §5 (the
  IID battery) was not read in either earlier sitting, so it is a new *section* of an already-listed
  source and supplies a new item (F2234-37), exactly as S2234-18 supplies two; its §3.1.1 sample-size
  rule is not restated and F2234-26 is unchanged.
- [Step 2158](GATHER_2158.md) records decipherment *recovery* accuracy as a function of cipher
  length (100–1,200 positions for substitution-style solvers). Those are accuracy curves for a
  known channel and a supplied language, not minimum samples for testing a property of the
  ciphertext, and no row here repeats them; the distinction matters because the eyes fail at
  recovery while remaining testable at detection. [Step 2137](GATHER_2137.md) is the parallel-script
  literature (Rongorongo, Linear A/B, Indus), which supplies structural analogies rather than
  sample-size theory and is likewise untouched here.

## Ideas

None was run. Each names what it would predict about the published glyphs and a rough cost. None
duplicates the twenty-one ranked proposals in [GATHER_SHORTLIST](../GATHER_SHORTLIST.md), which are
all glyph checks; these eleven are statistical-inference tests, and the nearest neighbour (I2228-1's
chance-repeat comparison) is distinguished under "Already covered".

| ID | Hypothesis (Tier 1) | Prediction for the published structure | Rough cost |
| --- | --- | --- | --- |
| I2234-1 | The no-double property is a single binomial count against the flat null, not a property needing a cipher model. | Under a flat 83-draw the expected number of equal adjacent pairs is 1,026/83 ≈ 12.4; a significant deficit is the signature of a double-forbidding encoder (or rejection sampling), and a count inside the binomial band would remove "no doubles" as evidence for either. | 30 min |
| I2234-2 | A 2-gram uniformity test is unpowered at this size, but the 83 "double" cells are not. | The full 6,889-cell 2-gram test has 0.149 expected per cell and cannot reject; the collapsed 83-cell doublet test has 12.4 per cell and can. So any excess of repeated pairs should show in the collapsed test and not in the full one. | 45 min |
| I2234-3 | The eighteen windows' nominal significance is inflated by a trial factor of order the number of candidate alignments. | If the alignment field is enumerated and Gross–Vitells applied, the corrected p-values should fall by a factor of order N_eff, and the count of windows surviving at 0.05 should drop toward the null rate recorded in fact 8 (about one per shuffle). | 3 h |
| I2234-4 | Body-to-body histogram differences are below the resolvable scale. | With ~114 symbols per body and 83 cells, the expected count per cell is ~1.4, below Cochran's 5, so a per-body χ² is invalid; a high-confidence closeness test at TV 0.3 should find no pair separated. | 1 h |
| I2234-5 | The no-double constraint is informationally cheap. | The per-glyph KL divergence between the best no-double model and the unconstrained flat model should be below the ≈ 0.003-nat floor set by Stein's lemma, so 1,027 glyphs cannot distinguish them even in principle. | 1 h |
| I2234-6 | A pre-registered window scan would report fewer discoveries than the post-hoc one. | Freezing the statistic, the alignment field, the correction and the threshold before scanning should yield a discovery count at the null-shuffle rate; anything above it would be the first selection-corrected repeat evidence. | 2 h |
| I2234-7 | Treating the eighteen windows as a scan statistic (the maximum over all body-pair offsets, null calibrated by shuffling) is a better-defined object than eighteen separate p-values. | The statistic should be the single maximum over the alignment field; its null should be the distribution of that maximum across null shuffles (Kulldorff's route), and its corrected value should follow the E-value form E = Kmn e^{−λS}, i.e. scale linearly with the number of offsets scanned. Prediction: the observed maximum will sit far inside the shuffle null, because the community's best construction reaches only 219 of 338 aligned equalities. | 3 h |
| I2234-8 | A shuffle calibration of the window scan must report its resolution, and twenty shuffles have none to spare. | Applying the (b + 1)/(m + 1) rule (F2234-35) to saved shuffle output should move every selected window's p-value up by about 1/m and, at m = 20, pin the smallest reportable value at 1/21 ≈ 0.048; the prediction is that every window currently quoted below 0.05 sits at that floor, and that 1,000 or more shuffles is the minimum for a 0.01 claim. | 1 h (re-uses saved shuffle outputs) |
| I2234-9 | The published IID battery, not a bespoke doublet count, is the defensible test of property 1. | NIST's pair-independence χ² with expected ≥ 5 per bin, df = nbin − k, α = 0.001 and pairs read by skipping two (F2234-37) makes the null 513 independent pairs rather than 1,026 overlapping ones, so its statistic differs from I2234-1's and its bins are few; the prediction is non-rejection under the flat null and a rejection driven entirely by the collapsed doublet bin. | 45 min |
| I2234-10 | If any deviation from flatness is sparse (a few elevated cells) rather than diffuse, the aggregate χ² is the wrong statistic and a max-cell or higher-criticism statistic should be reported beside it. | Donoho & Jin's boundary says a sparse alternative at amplitude √(2r log n) needs ρ > ρ*(β), and Fisher's combined χ² provably fails there (F2234-38); with about twelve observations per cell the prediction is that no cell-standardised z reaches the 83-cell Bonferroni line and that the max-cell and aggregate χ² statistics disagree about "flat", so any "near-flat" claim must name which statistic it means. | 45 min |
| I2234-11 | The criterion the histogram test should be held to is Cochran's own acceptance band (exact-versus-tabular P inside 0.04–0.06 at the 5% point), not the rule-of-five shorthand, and at this n that band can be checked by simulation rather than assumed. | F2234-40 gives "allowable" that operational meaning and F2234-41 shows the χ² critical value is reliable beyond two degrees of freedom except under equal or proportional marginals; a flat-multinomial Monte-Carlo null at n = 1,027 with m shuffles would put the corpus's own p-value on the same band with resolution 1/(m + 1) (F2234-35). Prediction: the simulated 5% critical value at df = 82 sits within about a count of the tabulated χ²(82) line, so the published histogram's asymptotic p is trustworthy to the band and no re-reading of "near-flat" follows. | 30 min |
| I2234-12 | The flatness of an 83-cell histogram can be tested more sharply than the worst-case bound suggests, because "near-uniform" is the natural instance the instance-optimal tester is built for. | F2234-42 says the instance-optimal closeness complexity "depends on the structure of the unknown distributions" and is "much better ... in most natural instances" than the worst-case Θ(max{n^{2/3}/ε^{4/3}, √n/ε²}); a near-uniform 83-cell corpus is such an instance, so the prediction is that the achievable total-variation resolution at 1,027 samples is at or below the worst-case 0.1 and the gap widens as the histogram flattens. | 2 h (needs the body's theorem constants, which the abstract does not give) |
| I2234-13 | 1,027 is an upper bound on the effective sample size, and every power statement in this note should be re-expressed in N_eff rather than N. | F2234-43 defines N_eff = N/(1 + 2Σρ_t); under an AR(1) reading with lag-one correlation 0.1/0.3/0.5 the corpus's effective size is ≈ 840/553/342, which raises the 80%-power effect size at df = 82 from w ≈ 0.19 to ≈ 0.21/0.26/0.33 (arithmetic on F2234-11/12/43). Prediction: the measured lag-one and lag-two symbol autocorrelation will be small but not zero, so the reported resolution is optimistic by a factor between 1 and 2. | 1 h (a published autocorrelation estimate, not a cipher test) |
| I2234-14 | The eighteen windows' match counts are winner's-curse-inflated, so a figure like 219 aligned equalities of 338 is an upward-biased estimate of what would reproduce. | F2234-45 says the proportional bias of a selected effect is a function of power alone and reaches ~60% at low power (α = 10^-6, power .05), while the community's construction already reaches only 219 of 338; the prediction is that the same selector run on held-out bodies or on a fresh shuffle calibration recovers a lower match count, with the shortfall largest for the windows selected at the weakest power. | 2 h |

## Counting

Forty-nine sources, forty-five information items, fourteen ideas. S2234-10 (Canonne's survey) is a
source but credits no item, because its two theorems restate S2234-7 and S2234-8; that is stated in
its row, and S2234-39 (Brown course notes) likewise credits no separate item because it restates
S2234-38's equation. No item is a search listing, an index, a mirror or a re-read. The
digest-by-property table and the six judgement bullets are readings of the rows above and are not
counted again. Sixteen rows go beyond the soft cap of twenty-five, each for its own reason. F2234-26 is
separately new because it is a different NIST document about *estimating* a distribution rather than
testing randomness, and it supplies the one minimum here that is three orders of magnitude above 1,027.
F2234-27 is separately new because it states the sufficiency *and necessity* of the √m/ε² law that
F2234-15 only quotes as a lower bound, and it names the statistic (coincidences) that property 1 is a
special case of. F2234-28 is separately new because it prices the robust version of the question: when
the alternative is "close" rather than "far", the requirement jumps from n^{2/3} to n^{1−o(1)}, which no
other row states. F2234-29 is separately new because it is the only *simulation* of the expected-count
rule in this reading, and it puts the validity floor about four times lower than Cochran's five, which
changes what 12.4 per cell means. F2234-30 is separately new because it is the only body here that
calibrates a statistic which *is* a maximum over a candidate field, and it prices that calibration in
simulated null draws. F2234-31 is separately new because it is the only power treatment of the NIST
runs test encountered here, the test whose 100-bit floor property 1 rests on. F2234-32 is separately new
because it gives the distinguisher floor an explicit constant (d ≈ 10.8 for Pe = 0.05) rather than an
asymptotic order, and it is stated in cryptanalytic terms. F2234-33 is separately new because it gives
the selection correction in the alignment form, linear in the search space m·n with a Poisson
conversion, which no other row states. F2234-34 is separately new because it is the only row that
prices the *shuffle* route to a runs-test p-value, and its 8,000-permutation rule is the concrete
resolution figure against which the eyes' twenty-shuffle calibration can be read. The three from the
third sitting are each separately new: F2234-35 is the only row that states the *valid* p-value from a
finite number of shuffles and therefore the resolution floor 1/(m + 1), which no other row gives and
which decides how fact 8's twenty-shuffle calibration may be read; F2234-36 is the only row that prices
the credibility of a single surviving finding as a function of its power and the pre-study odds, which
is a different question from the family-wise or false-discovery corrections (those bound the *set* of
claims, not the probability that one claim is true); and F2234-37 is a different section of a source
already listed — NIST's §5 IID battery rather than its §3.1.1 sample-size rule — and it is the only
published *procedure* here for testing serial dependence, with a binning rule, a degrees-of-freedom
rule and a permutation count of its own, so it is neither a re-read nor a restatement of F2234-26. F2234-38 is separately new because it states a *detection boundary* for sparse alternatives — an attainability result of a different kind from every power figure here, with its own sample sizes up to 10^10 — and because it is the only row that says the classical way of combining many weak tests (Fisher's method) provably fails in that regime, which bears directly on combining per-window or per-cell p-values. F2234-39 is separately new because it is a scope finding about a body the task named — the G*Power manual documents no goodness-of-fit χ² procedure at all — which is what licenses using the tutorial and the *pwr* vignette as the substitutes, and a negative about a named route is not a restatement of a positive about another one. Two rows need a note but no extra credit: F2234-25 compresses
two sources (S2234-18 §7.1 and S2234-19) into one item because they make one point — how a non-uniform
shuffle is physically realised — and F2234-4 is the only published *multi-category* runs procedure in
this reading and the only row that says what a no-double sequence is (the maximum run count), so it is
not a restatement of F2234-2. The two rows from the fourth sitting are each separately new and are the
first rows here that quote the expected-count rule's **primary** wording rather than a restatement of
it: F2234-40 gives the rule's actual form (minimum 1 allowable when at most 20% of cells fall under 5),
the operational meaning of "allowable" (exact P within 0.04–0.06 of tabular P at the 5% point) and the
rule's declared scope (fixed-margin contingency tables), none of which F2234-10 or F2234-12 contains;
F2234-41 is the only row in this reading that **tests the rule numerically**, over 1.3 million
enumerated tables, and its finding that the rule holds for 2×4/2×5/3×3 but not 2×3, together with its
statement that beyond two degrees of freedom the asymptotic critical value is reliable except under
equal or proportional marginals, is a different claim from any power or validity figure here. I2234-11
is separately new because it is the only idea that uses the rule's own acceptance band as the criterion,
rather than a p-value threshold or a power target. The fifth sitting's two rows are each separately new:
F2234-42 is the only *average-case/instance-optimal* bound in this reading — every other distribution-testing
row (F2234-13/14/15/17/27/28) is a worst-case lower or upper bound — and it is the only one that says the
requirement can be *smaller* than the worst case for a particular distribution shape, which is the opposite
direction from every other number here; F2234-43 is the only row that converts the corpus's length into an
*effective* length, and it is the definition behind a caveat the note had already stated qualitatively
("1,027 is an upper bound on the effective sample size"), so it turns a caution into a formula with an
assumption. Both were earned with a fetch and a text-layer read on 2026-12-01; neither restates a listed row. F2234-44 is the only row in this reading that records a *documented power failure of the runs family in practice*, with its own cited cases, as opposed to a computed power curve (F2234-31) or an input-length floor (F2234-1/2); it is separately new because it is a claim about misuse and about a blind spot ("run lengths of two") rather than about a sample size. F2234-45 is separately new because it is the only row here about *estimation* bias after selection rather than about the p-value: every other selection row (F2234-18/20/21/22/30/33/35/36) prices significance or credibility, while this one prices how far the selected *magnitude* is inflated, and it supplies the concrete replication-power collapse (an 80%-power design realising 30%) that none of them states.

## Receipts

- [Reading log](../../results/gather_2234_20261201/READING_LOG.md): start/stop clock, every fetch
  with byte count, every refusal with its date and reason, per-stage checkpoints.
- [Arithmetic check](../../results/gather_2234_20261201/ARITHMETIC_CHECK.json): the published-formula
  arithmetic quoted above (χ² power at df = 82 and the control reproduction of the G*Power
  example), with its inputs. No eye data, no corpus file, no count of glyphs.
- [Source manifest](../../results/gather_2234_20261201/SOURCES.json): URL, fetch time, byte size
  and SHA-256 for each body retrieved. Large bodies were deleted after the manifest was written
  (see the final message).
- [Quote check](../../results/gather_2234_20261201/QUOTE_CHECK.json): 156 rows of substring checks
  of phrases the note quotes against each body's extracted text (15 added in the fourth sitting, all
  15 passing for S2234-45 under a tightened normaliser; 7 added in the fifth sitting, all 7 passing
  for S2234-46/47), with the normaliser documented in the
  file and the earlier sittings' counters left as written. The extracted
  `.txt` files named in `file` fields were deleted with the bodies after the check; each can be
  regenerated by fetching the URL in SOURCES.json and verifying its SHA-256 first.
