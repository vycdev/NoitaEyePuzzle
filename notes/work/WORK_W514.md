# W514 — Choose opening equalities without seeing the source (Codex worker, GPT-6, 2026-12-12T07:11:22Z–2026-12-12T08:11:01Z UTC)

## Result

Nine predictions learned on 240 synthetic openings kept only 103 of 240 new true bases and rejected 1.72% of the target alternatives (p=.875).
Truthful answers on those pairs rejected 22.89%. Choosing nine repeated pairs after seeing each source rejected 94.11%.
Even with hindsight, fixed questions and answers preserving 95% of evaluation truths rejected at most 0.77%, regardless of question count.
This rules out replacing the supplied source with this fixed prior for the local deck comparison. It gives no Eye plaintext or cipher identification.

## Test as fixed before running

Fixed 2026-12-12T07:12:44Z. Synthetic only. Targeted opening-equality, W482, W496 and source-selected searches in notes/IDEAS.md and data/research-map.json found supplied opening work (e.g. step 2089). [W482](WORK_W482.md) filters whole panels. [W496](WORK_W496.md) used supplied answers or chose nine repeated classes from each source. This test transfers both locations and answers without looking at the new text. No Eye data, unknown-key recovery or gate.

Use W482 plant.generate on W447 English Kalevala I–XLVIII, ten consecutive draws each, indices 462800–463279 (IDs 511000–511479). Train on the first 240. Only after saving the designs and votes generate the last 240. Use W424 registration and W496 raw clocks 0–25. Enumerate all 3,403 image exchanges per base. D counts those with nine distinct heads, exact 36 body prefix depths, at most 27 sites including heads and neither 0 nor inverse-base(0), whose 225 body sites fail the full anonymous partition. Give each D member unit weight. Replay the generating base and every legal pass with physical decks.

Order cells by registered panel then raw clock 1–25. Collapse forced prefix copies to first representatives (identical answers and gains). Exclude forced differences at each first split, including their copies. Among remaining unordered pairs greedily take nine by additional pooled D rejected using the true training answers, ties by lexicographically sorted cell pair. Predict each by unweighted packet majority, different on ties. Use 199 designs fixed across evaluation, Python Random(514), drawing in greedy order uniformly among remaining eligible representative pairs with the same unordered clock pair at each step. Use their own training majorities. Compare with truthful answers on the fixed nine and with W496's first nine distinct repeated classes ordered by descending clock span, first panel at each extreme, lexicographic sorted endpoint ties. Use all if fewer.

A single wrong prediction loses the packet's truth and earns zero kills there. Require all three of ≥228/240 truths, ≥90% pooled D killed with this penalty and (1 + number of random predicted scores at least as large)/200 ≤.05. This is a conditional design comparison. Report marginal and first losses per answer, overlap, full-match counts and packet scores. A miss closes this rule only. Any unresolved implementation discrepancy leaves affected results UNKNOWN.

### Follow-up — Interpretation, controls and a bound

Fixed 2026-12-12T07:12:44Z, before generation. Also train greedily maximizing the actual penalized score after each addition, even if the best gain is negative, ties as above. Give this descriptive arm 199 analogous controls with Random(5141). For both arms add 199 random designs using eligible physical cell pairs (before collapsing copies) matching clock pairs, seeds 5142 and 5143. Benchmark the truthful versions too. No rescue of the primary test. Independently grade physical reader partitions and greedy choices.

For any common nine pairs, even chosen in hindsight and answered truthfully, the sum of the nine largest individual discrepancy counts bounds pooled kills above. Also bound any fixed nine predictions retaining ≥228 truths by restricting to answers correct on ≥228 packets and counting discrepancies only where individually right. Check those counts by a separate implementation. A bound below 90% excludes the respective entire menu on these packets. Otherwise inconclusive.

### Follow-up — How far can reliable fixed predictions go?

Fixed 2026-12-12T07:16:37Z after training, before evaluation. For each cohort bound even unlimited conjunctions of fixed predictions retaining 95%. First take the union of credited discrepancies over all individually eligible predictions. Then enumerate unions of error sets of size ≤12 (cap 5 million distinct states per cohort), merging identical sets. At a reachable lost set take all questions whose error sets it contains. This maximizes hits there since adding them loses no further truth. Find exact largest number of distinct usable relations and best unlimited score, including witnesses and the tradeoff by allowed losses. Verify by a second traversal or direct witnesses with a certified relaxation if capped. Copies never add information. A completed upper bound below 90% rules out the broader design on that cohort.

Training audit correction before evaluation: a unary minus in the independent endpoint check bound to the cell index before modulo. Parenthesizing the clock index restores decreasing clock order. No selection, grading or freeze change.

### Follow-up — What if the source can identify a few repeats?

Fixed 2026-12-12T07:18:45Z. Classify each D neighbor by whether it separates any same-letter pair and/or merges any unlike pair. An all-different predictor, even allowed to ask only correct questions separately on every packet, cannot catch a pure separation. Count these structural ceilings. For each packet give all correct differences for free, then let an oracle name up to k correct repeats (k=0…9) with access even to the key. Compute the maximum additional coverage by exact branch and bound over nonempty, deduplicated and nondominated equal-pair hit sets. Compare W496 endpoints and greedy true equalities. Cap at 2 million branches per packet across k, use conservative upper bounds for caps. Verify witnesses and compare against exhaustive small reductions. This prices the positive answers separately and cannot qualify a predictive design.

### Follow-up — Can nine distinct guesses ever have 95% prior reliability?

Fixed 2026-12-12T07:21:34Z. The evaluation menu upper bound is finite. Test the source law separately using 120,000 new source-only packets with equal mixture over evaluation runes XXV–XLVIII, selected independently with replacement by Random(514514), using W447 role 0 on packet IDs 5140000 onward. Generate just the opening bytes via W482's offset and fork rejection rule. No keys. Check against full W482 generation on the first packet of each rune, and against the original 480 opening sources. Condition the statistical interpretation on independent random draws (pseudorandom streams in practice), the pinned book and the stated mixture. A source cap counts as zero errors for every design.

For each of 6,659 questions permit either prediction. On the new draws any design containing a single answer with ≥8% errors already loses ≥8%. For remaining answers, lower-bound the union of errors of any nine distinct node questions by summing their error counts minus pair intersections (Bonferroni). Charge each answer half of its eight largest intersections with any other eligible answer, then take the nine smallest net charges. Check via an independent incidence calculation. Use the smaller of this bound and the single-answer cutoff, rounded down, as a simultaneous observed floor. Multiply the exact upper binomial tail under 5% by choose(6659,9) × 2^9. If ≤.01, reject existence of any fixed nine distinct predictions attaining 95% truth under this source mixture. No claim for duplicate queries or adaptive protocols. Also report the strongest simultaneous lower confidence bound on loss using the same menu and .01. Independent checks of a subset of rows and all single and eligible pair counts required. This is separate from the D benchmark.

### Follow-up — Sum over the offsets directly

Fixed 2026-12-12T07:30:06Z, before source-only simulation. Independently of random seeds, integrate pair probabilities over uniform offsets in each evaluation runo and the W482 rejection mechanism. First compute every eligible pair probability. Inside one panel's uncopied suffix the conditional offset is uniform given its first letter. Across panels propagate joint probabilities from the parent fork through the first-letter draw. At a three-way fork, marginalize the first sibling when linking the second sibling with earlier blocks. Check that the computed law reproduces every fork and is consistent with the fresh sample, allowing simultaneous two-sided Hoeffding error at .01 over 6,659 questions.

If all possible predictions with ≤5% individual loss are within a single suffix, propagate those binary loss features by the same method to compute all pair intersections. Test whether any nine can be ≥95% reliable via the same first-two-term union lower bound. If cross-block questions remain, report them and do not infer an exclusion unless separately bounded. Use a numerical margin of at least 10^-7 for a conclusion and bound any source-rejection cap probability. Check decisive quantities by a second calculation with different arithmetic or interval bounds.

### Follow-up — Exactly nine, including the best training-feasible design

Fixed 2026-12-12T07:46:57Z. The unrestricted best evaluation conjunction used four questions and the largest feasible design had nine. Count feasible sets by size and find the exact best **nine distinct representative questions** under the same loss limit on each cohort, lexicographic ties. Also evaluate all feasible training nines on the same evaluation menus, including the best in training. Record how many transfer the truth criterion. Cross-check using a second traversal of feasible nines only, pruning prefixes by remaining compatible questions, and direct scoring. These are retrospective diagnostics.

### Follow-up — Maximum reliable number of questions under the book prior

Fixed 2026-12-12T07:52:31Z. If the corrected direct model passes both the simulation and within-suffix checks, test the 95% truth constraint for one through nine distinct guesses. Among all individually eligible questions, give the smallest single loss, exact two-event loss minimum and, for triples, minimum sum of singles minus pair intersections by exhausting triples. For four through nine use the charged bound with k−1 incident intersections. Any set containing an individually ineligible question already fails. Check constructive examples with the union upper bound or direct integration. If an interval straddles the target leave that size UNKNOWN. Check numerical accuracy by repeating the propagation with extended precision and checking the extremal pairs against direct offset histograms. No generalization to natural unedited books.

### Follow-up — Reverse recursion for witness sets

Fixed 2026-12-12T07:58:02Z. For the selected one-, two- and three-question witnesses, compute the joint loss directly by conditioning each suffix on the earlier sibling letters and accumulating compatible offsets from leaves toward the root. Check singles and pairs against the forward computation. If the exhaustive lower bound for triples leaves the threshold open, a directly checked triple below 5% loss supplies a feasible witness. Leave any remaining gap UNKNOWN. Also check the best nine-question evaluation witness by the same method when all its questions lie within suffixes. No additional design selection credit.

### Follow-up — What can prior-reliable questions buy?

Fixed 2026-12-12T07:59:52Z. If the two-question limit holds, exhaust the empty, single and two-question sets satisfying the direct 95% population reliability criterion. Exclude no borderline cases from an upper bound (allow 10^-7 slack). On each existing cohort find the largest penalized D count with hindsight, and separately transfer the highest training score to evaluation, ties lexicographic on question IDs. Check witnesses with the reverse offset method. Also independently verify the one-positive upper bound by direct histograms over all correct repeated pairs and the two-positive reachability result by checking the saved witnesses on rows without merges. No new qualification.

## What was run

Script and result filenames below are relative to [scripts/work/W514](../../scripts/work/W514/) or [results/work/W514](../../results/work/W514/). The system python3 had no NumPy, so I used the existing eyeloop Python 3.12.15 with NumPy 2.5.4 and SciPy 1.18.1. No installation. Run from repository root with these commands.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/generated/work_W514" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
sh scripts/work/W514/build.sh
cd scripts/work/W514
python plants.py train
python design.py
python grade.py train
python audit.py train
python plants.py test
python grade.py test
python audit.py test
for split in train test; do
    python reliable.py "$split"
    python subsets.py "$split"
    python positive.py "$split"
done
python nines.py
python compact.py
python prior.py
python law.py
python threshold.py
python reverse.py
python benefit.py
python receipt.py
```

[freeze.json](../../results/work/W514/freeze.json) has SHA-256 `f5f781356863bee963ea9ee0320fe25bd9ee39190c3523f870e1f3d126b552f1`, recorded at 07:15:53 UTC and checked at 07:16:44 UTC before evaluation generation. It encodes the 6,659 questions in lexicographic order over 116 nodes after dropping 11 fork pairs. Cell 25p+c−1 means panel index p and raw clock c. All 6,659 votes were different (maximum training repeat count 40). Menus in each arm have the selected row, 199 node controls then 199 physical controls. Physical controls draw without replacement before contracting copies. Clock matching fixes both clocks of each individual question.

Generation and physical replay took 128.32 and 128.70 s. Design plus training bounds took 17.50 s. Grading took 1.53 and 11.19 s including evaluation bounds. Audits took 18.43 and 12.46 s. W482's additional random menu is generated as specified but only the generating base and all single exchanges enter this comparison. The W496 card-path executable re-encrypted all legal passes. Independently physical.cpp located every glyph in a fully shuffled deck, stopping failed branches at their first contradiction. The pass stages and every surviving site agreed byte for byte. Canonical first-occurrence labels agreed with W496's two-way site/letter association test. The score audit used whole partition graphs, first-hit histograms for all 18 greedy additions, and integer set unions for all 798 designs per split. It also recomputed every endpoint and the upper bounds.

## Results

| Menu | Exchanges | Prefix and heads | Also ≤27 | Also legal | Full matches | D |
|---|---:|---:|---:|---:|---:|---:|
| Train | 816,720 | 798,752 | 233,478 | 225,880 | 3,527 | 222,353 |
| Evaluation | 816,720 | 798,899 | 236,394 | 228,185 | 4,016 | 224,169 |

All D were positive (23–2,235 training, 13–2,451 evaluation). Each generating base passed the complete chart. Every full match answers every question like truth, so retaining the truth also retains those matches.

| Nine questions | Training kills | Evaluation truths | Evaluation kills | Fraction of D | Node p | Physical p |
|---|---:|---:|---:|---:|---:|---:|
| Greedy, predicted | 2,689 | 103 | 3,865 | 1.72% | .875 | .850 |
| Same, supplied | 74,287 | 240 | 51,319 | 22.89% | .075 | .060 |
| Penalty in training, predicted | 7,485 | 108 | 4,050 | 1.81% | .770 | .775 |
| Same, supplied | 38,386 | 240 | 52,347 | 23.35% | .100 | .090 |
| W496 source-selected equalities | 208,738 | 240 | 210,972 | 94.11% | — | — |

The primary rule failed all three requirements. The [evaluation comparison](../../results/work/W514/test_report.json) gives a node-control range of 3,419–5,118 predicted kills (median 4,264), with 174/199 at least tying the primary. The oracle reached 90% on 187 packets. Its coordinates change with the source. Of the gap between the oracle and the primary, 159,653 kills disappear on fixing the locations even with perfect answers. Guessing loses another 47,454. The penalty-aware design won against all 199 corresponding controls in training but failed on transfer.

### Which answers lost the true base?

Every prediction is different. A repeat is an error. First losses assign overlapping errors in greedy order. Forfeited kills are what the **whole** truthful design would have rejected on the packets first lost there.

| Pair | Train repeats | Test repeats | First losses | D first lost | Forfeited kills |
|---|---:|---:|---:|---:|---:|
| E1[3] W2[23] | 28 | 15 | 15 | 10,369 | 2,747 |
| E1[1] W2[24] | 21 | 25 | 24 | 23,990 | 11,152 |
| W2[5] W3[24] | 31 | 15 | 11 | 13,727 | 5,477 |
| W2[5] E4[25] | 26 | 23 | 17 | 15,672 | 5,505 |
| W1[25] W2[6] | 22 | 15 | 14 | 13,418 | 4,597 |
| E1[3] W2[24] | 22 | 20 | 17 | 19,259 | 7,925 |
| W2[3] E3[24] | 22 | 19 | 12 | 10,985 | 4,850 |
| E1[6] E2[25] | 25 | 25 | 13 | 11,477 | 3,216 |
| E1[1] E1[19] | 30 | 21 | 14 | 9,130 | 1,985 |

Of 2,160 predictions, 178 were wrong. Zero, one, two and three errors occurred on 103, 102, 29 and 6 packets. The 137 lost packets held 128,027 D members. [Packet records](../../results/work/W514/test_packet.json) include every prefix score, wrong-answer list and oracle location. No decrypted output was selected or read.

### Hindsight bounds

A rejection needs a question on which a competitor disagrees with truth. Even if the answers are supplied, a union of nine discrepancy sets can cover at most the sum of the nine largest individual counts. For predictions preserving ≥228 truths, each single answer must first do so on its own. Only 648 evaluation answers qualify, all different. Count their discrepancies only on packets answering as predicted. This still overcredits a design since another prediction may lose the same packet.

| Menu | Any nine supplied | Any nine consistent with 95% truth | Least supplied count not ruled out by the sum |
|---|---:|---:|---:|
| Training | 92,899 | 9,693 | 21 |
| Evaluation | 94,917 (42.34%) | 9,881 (4.41%) | 21 |

These are upper bounds for fixed locations even with hindsight. Duplicate representative questions cannot improve the union. Neither bound constrains the source-specific oracle.

### The 95% requirement with unlimited fixed predictions

The [subset search](../../results/work/W514/test_subsets.json) found a best possible **1,722/224,169 (0.77%)** with hindsight, even without the nine-question limit. Its four answers are different on W3[7,23], E4[23,25], W3[11,13] and E5[23,24]. The primary earned more kills only by sacrificing 137 truths.

For each eligible answer encode the set of packets answering otherwise. A feasible conjunction has at most 12 elements in the union of those sets. One traversal adds each eligible question in order, cutting a branch as soon as the union exceeds 12. This tests each feasible set once. To save scoring work, the sum of individual hit counts bounds the union for that set. A loose bound ignoring joint feasibility admits 93,080 D members hit somewhere by the 648 individually eligible questions. Their errors rarely coincide enough to use them together.

| Allowed truth losses | 0 | 1 | 2 | 4 | 6 | 8 | 10 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Best evaluation kills | 0 | 125 | 246 | 449 | 672 | 1,172 | 1,489 | 1,722 |
| Most distinct questions | 0 | 1 | 2 | 4 | 6 | 7 | 8 | 9 |

The maximum count and maximum kills can occur at different designs. Training allowed 12 distinct predictions at 12 losses but achieved at most 1,644 kills. The subset traversals covered 25,022,544 training and 5,024,401 evaluation sets, counting the empty set. A separate traversal collapses designs by their exact truth losses. For each attainable loss set S, adding all questions with loss sets contained in S keeps the losses unchanged and cannot reduce kills. I checked closure under adding any question and that the included losses regenerate S. The two traversals agree at all 13 budgets for both maxima. The union search took 1,715.59 s over 2,816,687 training states and 2,288.19 s over 3,983,004 evaluation states, running concurrently. The final subset reruns took 14.94 and 4.65 s. The subset method can skip the much slower union traversal if only the maxima are needed.

### Exactly nine distinct questions

Among 635,184 training designs preserving at least 228 truths, **none** preserved that many on evaluation. Their best evaluation retention was 211/240. The design with the highest training score went from 1,587 kills and 228 truths to 1,321 kills and 191 truths. Only 80 nines met the evaluation truth constraint even with hindsight. Their best score was 1,165 kills (0.52%) and 228 truths. This nine lost 16.5681% of true bases when integrated under the actual book prior. The apparent 5% evaluation loss reflects selection among many sets.

[Direct grading](../../results/work/W514/nines.json) enumerated in increasing error count, checked the exact family against the decreasing-order traversal and scored by packet (1,120.39 s, lists ordered truths then kills). [A second scorer](../../results/work/W514/compact.json) concatenated competitors, used shared question prefixes, and removed lost packets with a bit mask (148.51 s, lists ordered kills then truths). Every reported extremum and selected set agreed.

### Source-only reliability

On [120,000 new draws](../../results/work/W514/prior.json), no rejection cap was hit. The sampler reproduced the 480 earlier opening texts and 24 further W482 controls. Conditional on the longest copied prefix, smaller depths are already enforced. The new letter need only avoid sibling letters at that fork.

Of 13,318 possible signed questions, 6,287 individually lost fewer than 9,600 packets. For nine of these let nᵢ count errors on question i and nᵢⱼ count joint errors. In a packet with r errors, r−choose(r,2) ≤ 1 if r is positive and equals 0 otherwise. Hence the number of failed packets is at least the sum of nᵢ minus the sum of nᵢⱼ. For each question subtract half the eight largest incident overlaps from nᵢ. Even the nine smallest such charges summed together gave at least **8,062** failed packets after rounding down. An answer outside this menu already fails on at least 9,600. Independent row-wise histograms and packed set intersections checked every eligible overlap.

Under independent draws from the stated mixture, if a particular design has error probability ≤.05, its probability of ≥8,062 failures is bounded by the binomial upper tail. Multiplying by all 36,127,605,024,255,461,527,628,953,321,472 signed sets gives an adjusted bound below 10⁻¹¹⁷. Inverting at .01 gives a simultaneous lower limit of 5.875% on failure. This 274.62 s check treats the seeded simulation as independent sampling. It concerns a fixed choice of nine distinct relations, without observing the new source.

### The direct probability calculation

The first offset calculation failed its simulation check (maximum difference .019866 versus .007665). The cross-panel agreement sum incorrectly identified the earlier letter with the later block's first-letter axis instead of the queried letter axis. Transposing the emission table contracts matching letters. Kept law_initial.json for this failed check. The source simulation, packet scores, frozen rule and decision cutoffs are unaffected. Correction recorded 2026-12-12T07:51:33Z.

The [offset calculation](../../results/work/W514/law.json) integrates the actual W482 sampler over all start positions within each runo. It gives each runo equal weight. The alphabet includes the space. The 116 free cells form nine suffix blocks of lengths 25, 1, 1, 23, 20, 20, 16, 5 and 5. At a block's first clock exclude one or two sibling letters, or none at the root. Conditional on the first letter, its offset is uniform over the allowed starts with that letter. Earlier prefix checks need no further conditioning since the earlier forks are already copied. Minimum acceptance is bounded below by one minus the mass of the most frequent one or two letters, as appropriate. This was at least .701418, so truncation after 10,000 attempts changes any probability by at most 9 × .299^10000.

For each earlier letter or binary event Z, maintain its joint distribution with each later fork parent F already generated. If the next block has only that parent, multiply the joint by the transition from F to the new block initial C. For a second sibling, condition on both F and the first sibling initial H. For Z before the sibling, average the transition over H given F. For Z in that sibling, average over the joint of F and H, then use the distribution of Z given H. Finally compute the new block's letters or events from C using offset counts. Within a block count joint events at the same offset. This calculation takes 12.14 s. Maximum difference from the 120,000-draw sample was .0030515, below the simultaneous .0076654 Hoeffding tolerance.

**At most two distinct predictions together can reach 95% reliability under this prior.** The most probable unforced repeat has probability .087375 or less. Thus every usable guess is different. Only 207 questions meet the single-question requirement, all within one suffix. The next smallest error is 5.3770%. The pair of questions W3[9] versus W3[10] and E5[24] versus E5[25] together loses 3.326589% of truths. Among the 1,456,935 triples from these 207 questions the smallest sum of single errors minus the three pairwise overlaps is 5.037366%. The missing triple intersection can only raise the loss. Every longer choice contains a triple. For nine from just these 207 the incident-overlap bound gives at least 13.9830% loss. A design including another question already fails the 95% condition on that question alone.

[Reverse integration](../../results/work/W514/reverse.json) counted acceptable offsets starting from the leaves, weighting each parent by the compatible children and conditioning later siblings on earlier ones. It matched single and pair checks within 10⁻¹⁰ in 8.80 s. Adding W2[6] versus W2[7] to the two-question example gives the triple minimizing the lower bound. Its actual loss is 5.037921%. The minimum bound alone suffices even if another triple has smaller actual loss.

The [32-digit decimal check](../../results/work/W514/decimal.json) reaggregated integer counts by initial letter. Maximum absolute differences were 4.31 × 10⁻¹⁶ for single questions and 1.05 × 10⁻¹⁷ for intersections, in 429.93 s. These discrepancies are negligible compared to the triple margin .00037366. The 207-question check covers 21,321 pairs and 1,456,935 triples.

[All 21,529 prior-reliable sets](../../results/work/W514/benefit.json), including the empty set, were evaluated in 13.73 s. None was within 10⁻⁷ of the cutoff. The training winner (questions 6284 and 6623) had 659 kills and 231 truths on training and 276 kills and 231 truths on evaluation. The best with hindsight on evaluation (6257 and 6583) had 579 kills and 229 truths. The independent reverse recursion checked both probabilities. The calculation also reproduced every single-positive maximum below by direct counting and every two-positive witness by direct row comparison.

### Why true repetitions matter

A competing partition can separate occurrences of the same symbol or merge unlike symbols. On evaluation 224,090 competitors separated at least one repeat, 165,935 merged at least one unlike pair, and 58,234 separated repeats without any merge. Those 58,234 survive even every correctly predicted difference. This explains a second obstruction to guessing different, independent of how often the guesses lose truth.

For this diagnostic alone supply *all* true differences for free. Then let an oracle inspect both the source and key and pick positive equalities separately per packet. [Exact coverage](../../results/work/W514/test_positive.json) uses the union of discrepancy masks, dropping duplicate and contained masks. Branches are bounded by the sum of the largest remaining marginal gains, which cannot increase as the covered set grows. I checked every witness directly and compared all budgets on ten-question reductions with exhaustive subsets. No caps in 23,807 training and 58,548 evaluation visits (14.77 and 15.40 s).

| Extra true equalities | Best training | Best evaluation | Greedy evaluation | W496 endpoints evaluation |
|---|---:|---:|---:|---:|
| 0 | 164,706 | 165,935 | 165,935 | 165,935 |
| 1 | 198,961 | 199,520 | 199,520 | 178,212 |
| 2 | 212,433 | 213,715 | 213,651 | 187,098 |
| 3 | 218,405 | 220,047 | 219,907 | 193,901 |
| 9 | 222,352 | 224,169 | 224,169 | 216,028 |

One true repeat per packet, even with that much help, reaches at most 89.00% on evaluation. Two chosen with key access reach 95.34%. This comparison allows far more than nine total questions and says nothing about identifying those repeats before seeing the source.


## Limits

These are synthetic W482 packets with engineered prefixes, a known reset, and local alternatives differing from the generating base by a single image exchange. D excludes full matches from the outset. The 95% prior result assumes uniform selection among English runes XXV–XLVIII, uniform legal start draws with replacement, and the specified prefix construction. It applies to common hard same/different answers on distinct unforced relations. It does not cover a different source law, an adaptive supply of genuine repeats, soft scoring, or arbitrary base recovery. Random-design ranks describe these menus only. The oracle and all hindsight selections have no predictive credit. No Eye input, historical answer, private fixture or recovery gate was used.

The [manifest](../../results/work/W514/manifest.json) records sizes and SHA-256 for the scripts and 490 local generated files (150,996,570 bytes including executables). Reproduction commands above are serial for clarity. The two long closure runs overlapped and some other checks ran concurrently, with at most two heavy processes. The 30 compact result files total 767,042 bytes, largest 183,665. I did not stage, commit or push.

## Next

A synthetic test could disclose the locations of one genuine repeat and choose the next question conditional on those locations. Compare with a fixed truthful two-question baseline and the key-aware ceiling on fresh packets. Estimated cost 45–60 minutes. This requires actual side information.

WORK_SUMMARY id=W514 verdict=NOTHING readable=no gate=none eye_data=no minutes=60
