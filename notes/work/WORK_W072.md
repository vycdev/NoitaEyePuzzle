# W072 — Profile homophonic crib matches at Eye copy widths (Codex worker, gpt-6.2-sol, 2026-12-03 10:45:26–11:22:08 UTC)

## Result

The single-window test retained all ten available planted passages, but it failed selectivity in both languages. Six planted sources could never reach the required glyph richness with three homophones.
The exact census explained the failure. English usually admitted too many passages. Finnish produced short lists on both planted windows and shuffled controls.
A separate synthetic tool worked with two windows under a supplied common chart. It retained the planted pair in all 489 available cases and returned one candidate in 486.
Both overlap-membership masks were enough without matched label identities. In a fresh test with at least eight shared labels, four supplied correspondences also passed in both languages. The two-window admission rate stayed below the primary target.
Every test used public verse and synthetic glyphs. The experiments establish no chart, plaintext or recovery-gate result for the Eyes.

## Test as fixed before running

Frozen 2026-12-03T10:47:45Z.

**Inputs and prior work.** The cipher input is entirely synthetic. Use the two local Gutenberg editions, `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt`, and the 25/26-character boundary census in W012. W012's bijective comparison had no match because the richest English and Finnish slices have 20 and 18 distinct letters. The older Kalevala homophone screen used repeated-label consistency on entire Eye bodies. This test measures bounded local crib retention and selectivity on fresh synthetic windows, with an explicit three-label capacity. Targeted ledger and map checks found no prior test of this design. [W012](WORK_W012.md) · [Earlier full-body screen](../HOMOPHONIC_KALEVALA_SCREEN.md) · [Idea audit](../check/CHECK_2228.md)

**Corpus and sampling.** Reuse W012's UTF-8/NFC/uppercase/NFC normalization and its A–Z/ÅÄÖ word tokenizer. Keep the text strictly between the Gutenberg markers, including front and back matter. Remove separators after recording word starts and ends. The search menu is every width-25 or width-26 window bounded by whole words in its own edition, including across line breaks. Count placements and distinct normalized strings separately. Plant sources start on verse lines in runes 26–50, stay within the same rune and end at a word end. Rune headings are flush-left Roman-numeral headings in English and the indented ordinal + “runo” headings in Finnish. Skip the English title line following each heading and end rune 50 at the epilogue in English or the Gutenberg end in Finnish. The first token on each eligible nonblank verse line is its start. Select sources uniformly over eligible physical lines, four at width 25 then four at width 26 per edition, without using any physical line twice within an edition. Process EN then FI. Use Python `random.Random(720012)` for the source draws. Fix the selected line before drawing its ciphertext and apply no letter-count filter at this stage.

**Homophones and controls.** For letter index `a` in the W012 alphabet, assign distinct local labels `3*a + j` with `j = 0,1,2`. Draw one uniform tag independently per position with `random.Random(720013)`. Take the first of at most 512 proposals for each cell with no adjacent equal glyphs and exactly `width - 2` distinct glyphs. Keep cap failures in the planned cohort. A candidate is legal when all occurrences of each glyph name the same letter and at most three distinct glyphs name any letter. Query the one-to-one rule on the same pair of edition and width. For each available plant, draw 199 independent histogram-preserving shuffles with `random.Random(720014)`, accepting each only if it has no adjacent equal glyphs. Repeated equality patterns and ties with the plant remain in the menu. Cap each null rejection loop at 512 and flag an incomplete null suite. Recompute the corpus independently with a character-run tokenizer and complete word accumulation. Replay every available plant from its assigned pools and compare exact match sets and counts for both plants and nulls by a separate direct mapping and letter-to-glyph-set scan.

**Decision.** Grade the W072 method positively only if every available plant is retained, at least 6 of the 8 planned cells per language have 1–10 distinct candidates, and at least 95% of the pooled null windows fall outside 1–10 distinct candidates. A capped plant earns no success. Report null performance by edition and report empty counts separately from excessive counts. A failed implementation replay or incomplete null suite blocks grading. A failed selectivity rule closes the declared local crib screen at this dose. This tests a local candidate filter on public verse and gives no owner recovery-gate credit.

### Follow-up 1 — Exact pattern and source census

Frozen 2026-12-03T10:51:29Z after the primary result and before the census.

Keep the primary two widths, source pools, corpus menus, cap, capacity, and 1–10 criterion. Enumerate every no-double equality partition having exactly two excess positions. Separate the two possible multiplicity shapes, a triple and two disjoint pairs. Count all distinct candidate strings and placements for each pattern twice, first by the bitset index and then by starting with each corpus string and independently emitting its legal patterns. Verify the total shape multiplicities by elementary counting. Under uniform histogram shuffling conditioned on no doubles, every pattern within a shape is equally likely. Report exact empty, 1–10, and above-10 fractions by language, width and shape. For comparison with the primary null menu, weight the shapes by their frequencies among the available plants of that language and width. A shape with under 95% failing is inadequate as a null for that shape at the fixed rule.

For each eligible physical verse-line source, compute the exact single-proposal success probability under uniform independent three-way tags. A compatible pattern has weight equal to the product, across letters, of the number of injective assignments of their distinct glyph classes to three tags. Sum pattern weights, and independently compare to a convolution of per-letter three-color occupancies, using adjacent runs of each letter to account for the no-double constraint. Verify that convolution on tiny exhaustive colorings. A source with zero probability is impossible under the declared encoder. For each width and edition, average the 512-proposal success probabilities over the eligible lines and measure the proportion of source draws accepted and yielding 1–10 candidates. A single-width population proportion below 75% fails the population analogue of the 6/8 rule at that width. Also report the mean of the two width rates, since the primary cohort reserves four cells for each width. Report uncertified computations as incomplete. This follow-up replaces Monte Carlo for the pattern census and does not change the primary grade.

### Follow-up 2 — Best possible shortlists from equality alone

Frozen 2026-12-03T10:55:29Z after Follow-up 1 and before computing scores.

Keep the primary two widths, three homophones, no doubles, exactly two excess positions, 512 attempts per fixed source, and the same eligible verse-line starts. Give the candidate filter the extra source information that the true start is in runes 26–50 and is a verse-line start. Evaluate an oracle that observes only the equality partition. For each distinct normalized source string, weight it by the number of eligible lines that yield it. For each pattern, weight the string by its physical-line prior times its probability of giving that pattern at the first successful proposal before the cap. Compute that probability as the pattern's one-proposal probability multiplied by the sum of the 512 preceding-failure factors. The exact support of each source and the tag counts come from Follow-up 1. Rank strings by joint mass and count the best ten. Report the resulting unconditional correct-shortlist rate over all source draws, the conditional rate given a ciphertext, and the baseline obtained by naming ten source strings without observing a ciphertext.

Compute the maximum correct-shortlist rate for any rule that accepts at most 5% of the shape-matched shuffle null. Assign each pattern its top-ten joint mass as the reward and its null probability as the cost. Use descending reward/cost and allow fractional acceptance at the boundary, which gives an upper bound for deterministic filters. The shape mix for the shuffles is the exact mix emitted by the planted process. Then repeat that calculation with a stronger source-absent null. Use exactly the even runes 26–50 for true sources and the candidate pool. Use the odd runes 27–49 for the source-absent null and remove any odd source whose normalized string occurs in the even pool. Encode it by the identical law and cap, condition on availability, and reweight to the even-pool shape mix. Report the even-versus-shuffle and even-versus-odd bounds under that same candidate menu. Treat an unconditional ceiling below 75% as failure of this equality-only shortcut at the 5% null frequency in its stated population. Oracle bounds are diagnostics and cannot change the primary outcome.

Audit the shortlist totals by complete sorts as well as a bounded top-ten route, independently reconstruct the truncated geometric factors, and verify the allocation bound on a small exhaustive menu. If the null shows text from the even menu despite an absent source, count all returned entries as wrong. The oracle uses the full planted source law and finite null distributions, supplies no actual key, and uses no Eye data.

### Follow-up 3 — Neighboring repeat counts at the published widths

Frozen 2026-12-03T10:58:01Z after Follow-up 2 and before the neighboring census.

Run exactly two neighboring width and richness pairs represented in the W012 report, width 25 with 24 distinct glyphs and width 26 with 23. Use the same frozen text normalization, word-bounded edition menu, later-rune verse-line sources, three homophones, absence of adjacent doubles, 512 attempts per source, and 1–10 distinct-string criterion. Exhaustively enumerate legal patterns from each corpus source by forming unlabeled glyph partitions separately within each letter and then joining the partitions to the exact excess. Independently visit every no-double pattern at those doses using its multiplicity partition. Count its compatible strings by position-equality and capacity bitsets and check the shape totals by inclusion-exclusion. Shapes are one pair for one excess, and one quartet, one triple and one pair, or three pairs for three excess. The exact null is uniform within each multiplicity shape, mixed by the exact frequencies in accepted plants. Report the exhaustive 512-attempt source success and false acceptance per width/language, the fraction of source lines impossible at any cap, and the empty/nonempty null split. Require 75% of all source draws to yield a 1–10 list before the cap and at least 95% of the shape-matched null to fail that criterion. A result below either fixed requirement closes that neighboring setting in this population. If a census cannot be completed, any associated scope is unknown. Check the source-weight computation by exact proper-coloring convolution and tiny brute-force tag assignments. The two neighboring settings do not regrade the primary test.

### Follow-up 4 — Joint cribs with a supplied common homophone chart

Frozen 2026-12-03T11:02:07Z after the single-window oracle and before generating pair cases.

Test whether a second window from a different verse under the same unknown label-to-letter chart supplies the equality constraints the single-window filter lacks. In each edition draw 768 planned pairs, one width-25 and one width-26 source per pair. Use the same verse-line pools except for the physical lines selected in the primary trial. Draw both independently within those pools, conditioning the second on another rune. Draw with replacement across pairs. Reuse the primary tag law, cap and width-minus-two richness separately for each member. Give both accepted members the same randomized chart that injects the three slots of every letter used by the language's eligible verse lines into 83 synthetic labels. Use separate Python PRNG streams with seeds 720041 for sources, 720042 for tags, 720043 for charts and 720044 for controls. Process EN then FI, and width 25 then 26. Count exact distinct normalized ordered pairs from the two complete word-bounded edition menus. Require every common ciphertext label to name the same letter across the two windows, and enforce the three-label cap on the union of each letter's labels.

Use 199 matched relabeling nulls per available pair. Keep the left window and all right nonshared labels fixed. Within each equal-multiplicity group of shared right labels, uniformly permute those labels on the right, with identity moves and ties allowed. This preserves each window's glyph histogram, equality partition, and the set of shared classes and positions, and breaks the common naming at randomized overlaps. Also query each unperturbed pair with the planted right string withheld from the right menu. That control keeps a genuine joint encoding but removes its exact answer from the menu. Null success is a 1–10 candidate-pair result for both controls. Report nonempty and empty outcomes separately and report the fraction of all source pairs that produced two admitted ciphertexts.

Call the joint filter a conditional synthetic tool only if at least 64 pairs per language are available, every available planted pair is retained, at least 90% of available pairs in each edition give 1–10 pairs, and at least 95% of each null type in each edition falls outside 1–10. Report unconditional yield separately against the primary 75% target. Verify all real pair results plus the first shuffle and the withheld result for every pair with a different direct map join. Independently check all other nonempty shuffle results. Replay both physical encodings under the supplied synthetic chart. Treat the shuffled and withheld comparisons as control rates for this menu only. The common-chart assumption and two synthetic windows per case are additional inputs. A joint filter does not change the single-window grade or qualify for the owner recovery gate.

### Follow-up 5 — Number of verified ties needed by the joint crib filter

Frozen 2026-12-03T11:06:42Z after Follow-up 4 and before drawing fresh pairs.

Use 640 new planned pairs per edition with the same two widths, source rule, encoding and per-member cap as Follow-up 4. Exclude all physical ordered line pairs drawn in Follow-up 4 and any ordered pair used earlier in this run. If a drawn pair is excluded, redraw both members within a 512-draw source cap. Incomplete source sampling blocks grading. Keep both windows' usual within-window repeat and capacity checks. For each pair, uniformly order its genuine common labels using a fresh stream. Retain the first 0, 1, 2, 3, 4, 5, 6 or 8 as supplied cross-window ties. Hide all other cross-window identities, so compatibility requires agreement only on those named ties. Each use respects the same capacity within a window. With the other ties unspecified, the two partial pools for a letter may overlap arbitrarily, so omit the known-union-cap requirement of Follow-up 4. This represents partial information about the chart, with no free search for which labels to tie. Report the full ladder on the common cohort with at least eight genuine shared labels. Keep all other pair outcomes in planned-yield counts. Source, tags, chart, tie-order and shuffle seeds are 720051 through 720055 respectively. Use Python's ordered sampling, EN then FI, and width 25 then 26. Use the same matched shuffles and withheld-right control as Follow-up 4. For this ladder, any nonempty null result is a false acceptance.

A setting qualifies for the conditional calibration if at least 64 cases per language are in the common cohort, all planted pairs are retained, at least 90% of these cases per language give 1–10 pairs, and at least 95% of each null type per edition is empty. Report every setting and the smallest tested tie count meeting all conditions. A negative closes only this partial-tie menu and null. Recount plant, withheld and first-shuffle results for every eligible case by direct Cartesian pair comparison and longest matching prefix, independently of the lookup grouped by projected tied letters. Recheck all shuffle results with a nonempty answer at eight ties.

### Follow-up 6 — Separate source selection from choice of homophone tags

Frozen 2026-12-03T11:08:28Z after the primary census and joint-chart result and before the sensitivity calculations.

Keep the primary two-excess dose and both edition menus. Count eligible physical verse-line starts for which at least one legal no-double pattern gives 1–10 distinct full-menu candidates. The count divided by all eligible starts is a hard ceiling even for a tag chooser that knows the correct source and can select any legal pattern without a cap. Independently compare every available pattern and its probability numerator using the two different letter-partition generators from Follow-ups 1 and 3. Because any chooser emits a mixture of the same two shapes, the best possible shaped-null false acceptance rate is bounded below by the lower of the two exact null rates for that cell. A ceiling below 75% or a null lower bound above 5% closes a deliberate tag-choice rescue at that width under the primary compatibility and population rules.

As a separate sensitivity to the sampling interpretation, redraw both the source line and its tags on every proposal up to 512 within one cell. Use the same uniform physical-line prior at every draw and no exclusions between independent cells. Compute the exact first-success probability, preferred-list rate, and null rate under that source and tag mixture by averaging the one-proposal masses before applying the geometric cap. That alternate sampling interpretation would need the fixed 75% shortlist yield and at least 95% null failure. Finally compute the exact joint admission yield in Follow-up 4 by summing the products of the independent admission probabilities over the permitted ordered pairs after excluding the primary lines. Check the same sum by grouping on rune. This quantifies the unavoidable pre-filter loss of the joint tool under the fixed cap. None of these calculations changes the primary trial or evaluates an Eye ciphertext.

### Follow-up 7 — Does encoding a verse twice reproduce its equality pattern?

Frozen 2026-12-03T11:10:52Z after the shared-chart test and before the copy calculation.

Keep the primary two-excess dose, source prior and cap. Draw a source line once and make two conditionally independent tag encodings of the same normalized source at the same width. Measure the exact chance that both encodings are admitted and that they give identical equality patterns, also reporting the conditional probability given two admissions. Compare with two independent draws from the same verse pool conditional on different normalized source strings. As a second null, hold the same source and each draw's emitted multiplicity shape fixed and retry the pattern comparison with the second draw replaced by a uniform no-double partition of that shape. Count a copy mechanism as frequent under this simulation only if the conditional repeat rate is at least 10% and five times the larger null rate in all four edition/width cells. Report all four results even if they fail. As a compatibility check, if the two observed partitions are equal and the windows have independent charts, require that both windows return the same distinct strings under the same corpus search. Record the proportion of duplicated partitions that yield at most ten candidates, using exact copy weights.

Use the squared joint pattern masses for copies. For the unrelated control, sum across distinct normalized strings by both subtracting the identical-source diagonal and accumulating ordered cross-products independently as strings enter the index. Use the independent letter-partition generator and the previous exact count tables to check all input support and candidate counts. For the first 12 enumerated patterns per shape, replay the candidate sets directly with the original canonical labels and the relabeling `g → (17g + 19) mod 83`. This tests whether independent tag choices produce isomorphic synthetic copies. It does not sample the Eye corpus or assume its known alignments were generated this way.

### Follow-up 8 — Shared-label counts and membership without known matches

Frozen 2026-12-03T11:12:48Z after the named-tie ladder and before the redaction replay.

Reuse the 489 admitted pairs from Follow-up 4 for a different information ablation. Keep each window's independent repeat and capacity checks. In one menu reveal only the total number of shared glyph classes. In the other reveal which classes participated in the overlap on each side, without saying which classes match across the two windows. For a letter with separate pool usages \(l_a,r_a\), its possible number of shared labels is any integer between \(\max(0,l_a+r_a-3)\) and \(\min(l_a,r_a)\). Sum the endpoints to test a revealed total. For mask disclosure, require equal shared-class counts per letter and verify that the implied pooled usages fit the same limit. Each letter can then be completed independently by pairing that many classes. Compare both against a direct alphabet-wise completion on finite controls and the matched parent pairs. Include no common label names in either candidate query.

Use the same 1–10 rule on planted cases and require at least 90% small lists in each edition. Demand at least 95% empty results when withholding the true right text. For the mask menu also require at least 95% empty on 199 right-mask label shuffles per pair. Shuffle shared membership among all right classes of the same multiplicity, including classes that did not have shared membership, using Python seed 720081. Keep the left mask and both within-window glyph partitions fixed. The same shuffles are invisible in the count-only menu, so its counts are identical for the matched null and plant and it cannot qualify under that control. Report the scope of any discrimination specifically as counts, memberships or identities. Replay all plant and withheld counts, the first mask shuffle per pair and a fixed one-in-32 subset of the remaining shuffles by a direct, independent letter-count walk. This is a redaction diagnostic on the same pair cohort.

### Follow-up 9 — Is one overlap-membership mask enough?

Frozen 2026-12-03T11:16:52Z after Follow-up 8 and before the single-mask queries.

Keep the Follow-up 4 pairs and local compatibility lists. Test exactly two disclosures. Supply the shared class mask only on the width-25 side or only on the width-26 side. The other window supplies no shared identities or mask. For each marked-side letter, if the side has \(l_a\) used labels of which \(m_a\) must be shared, the other window must use between \(m_a\) and \(3-l_a+m_a\) labels of that letter. These bounds are sufficient because the allowed overlap can be assigned independently within each letter. Compare a compact bitset interval query with explicit finite slot assignment.

Use the same 90% small-plant and 95% empty-control thresholds as Follow-up 8, including withholding the width-26 source in both disclosures. Shuffle only the supplied membership mask among glyph classes of equal multiplicity, at 199 draws per available pair and disclosure. Use seed 720091 and process EN then FI, and width 25 then 26. Replay all plant and withholding counts and the first and every 32nd subsequent shuffle with a direct walk. Treat this as a paired information comparison on the existing corpus and pair cohort. Do not select additional mask variants.

## What was run

All commands run from the repository root with the system Python 3.9.6 standard library and `-B`. The two text files are the only corpus inputs. The receipts pin input bytes, script hashes, settings and UTC times. The primary protocol hash covers the fixed test text before the later follow-up protocols were appended. The independent character-run parser and word-by-word accumulator are in [replay.py](../../scripts/work/W072/replay.py).

| Run | Command suffix after `python3 -B scripts/work/W072/` | Completed work | Seconds |
| --- | --- | --- | ---: |
| Fixed test | `screen.py` | 16 planned cells, 1,990 shuffles, 2,000 independently checked queries including repeated patterns | 62.845 |
| Exact two-excess census | `census.py` | 148,304 edition/pattern cells across two exact routes, 335,880 tiny color assignments | 44.659 |
| Equality-only ceiling | `oracle.py` | Full and split verse pools at both widths in both languages, 31 exhaustive allocation budgets | 12.215 |
| Neighboring doses | `neighbors.py` | 6,401,452 edition/pattern cells across two exact routes, 653,184 tiny color assignments | 499.046 |
| Shared chart | `joint.py` | 1,536 planned pairs, 97,311 shuffles, independent joins for 489 plants, 489 withholdings and 510 shuffles | 84.492 |
| Verified ties | `anchor_budget.py` | 1,280 fresh planned pairs, eight settings on each common cohort, 78,804 shuffles per setting, 404 independent replayed shuffles | 82.581 |
| Tag and source sensitivity | `sensitivity.py` | All eligible source lines, two exact source enumerators and 6,977,053 ordered verse-line pairs | 27.377 |
| Copy probability | `copy_probability.py` | Full finite source and pattern menus, 96 explicit renaming replays | 30.693 |
| Redacted chart | `redacted_chart.py` | 489 pairs, 97,311 membership shuffles, 3,423 independent shuffle replays and 40,960 finite capacity checks | 137.790 |
| One-sided mask | `one_mask.py` | Two disclosures on 489 pairs, 194,622 mask shuffles, 6,846 independent shuffle replays and 40 slot checks | 159.436 |
| Closeout | `verify.py` | Ten receipt and protocol checks, exact repeat of the seeded primary results | 59.032 |

The first exact-census self-check compared different tuple orderings for the same pair edges. I canonicalized the test oracle before running the corpus census. The first neighboring-dose self-check compared a zero-count quartet entry with an absent entry on width six. I corrected that check before the corpus run. No thresholds, inputs or admitted outputs changed.

The verification replay reproduced all 2,000 primary query results and the deterministic receipt fields. The original primary receipt put the two `screen.py` hashes under the same filename key and retained W012's hash. The verification receipt records both repository paths and hashes, and the original receipt stays intact so its links from other stages still verify. The eleven result files total 540,678 bytes and the largest is 384,174 bytes. [Verification receipt](../../results/work/W072/verification.json)

## Results

### Fixed 16-cell test

The English edition search had 32,404 and 31,999 distinct strings at widths 25 and 26, with 33,337 and 32,798 placements. The Finnish edition had 9,242 and 9,495 distinct strings and 9,983 and 10,159 placements. The plant pools contained 2,026, 2,070, 1,767 and 1,774 eligible physical starts in that order. The independent enumeration agreed on the candidates, multiplicities and physical starts. The one-to-one rule got zero matches for every available plant and every matched shuffle. Each query asks for 23 or 24 distinct source letters, and the maximum is 20 in English and 18 in Finnish.

| Edition, width | Sampled rune and file line | Admitted on proposal | Distinct matches (placements) | Eligible nulls / 199 |
| --- | --- | ---: | ---: | ---: |
| EN 25 | 49 / 24656 | 93 | 38 (41) | 0 |
| EN 25 | 39 / 20426 | 12 | 54 (54) | 1 |
| EN 25 | 32 / 18062 | 20 | 44 (44) | 0 |
| EN 25 | 46 / 23061 | Cap | — | — |
| EN 26 | 48 / 24230 | Cap | — | — |
| EN 26 | 31 / 17665 | 2 | 29 (30) | 1 |
| EN 26 | 27 / 15766 | 237 | 35 (35) | 1 |
| EN 26 | 40 / 20802 | 1 | 30 (31) | 0 |
| FI 25 | 45 / 20703 | Cap | — | — |
| FI 25 | 31 / 15330 | 4 | 14 (15) | 166 |
| FI 25 | 42 / 19083 | Cap | — | — |
| FI 25 | 33 / 16160 | Cap | — | — |
| FI 26 | 38 / 17751 | Cap | — | — |
| FI 26 | 33 / 16307 | 26 | 9 (9) | 175 |
| FI 26 | 46 / 21103 | 5 | 3 (3) | 191 |
| FI 26 | 43 / 19617 | 51 | 6 (6) | 190 |

The three Finnish shortlists contained 8, 2 and 5 wrong strings. I read the selected source and alternative entries in the receipt. The three-string case retained `MESIKÄMMENKÄÄNNYTELTYLUONA` and also admitted `ELOSSAPISTIKÄTTÄKIUKAHALLE` and `PERÄNPEREÄKÄNÄTYÖLTÄSAATU`. The match count includes them because they reproduce the positions of both glyph repeats and obey the capacity. All three are normalized snippets from the same edition. [Primary receipt](../../results/work/W072/primary.json)

Every cap reached the limit of 512 proposals on a source whose letter frequencies already make the target impossible. For a width \(w\), even an encoder that coordinates all tags can emit at most \(w-\sum_a\max(0,n_a-3)\) distinct glyphs, where \(n_a\) is the source count of letter \(a\). The six deficits were 3, 3, 3, 5, 3 and 5, and the rule needs a deficit of at most 2. There were 1,990 null windows. The English nulls gave 3 qualifying and 1,191 above ten. The Finnish nulls gave 722 qualifying, 8 empty and 66 above ten. The pooled failure rate was 1,265/1,990 (63.57%), below the 95% requirement.

### Exact two-excess census

At width 25 there were 1,771 triple and 32,131 two-pair partitions. At width 26 there were 2,024 triple and 38,226 two-pair partitions. The string-first and bitset enumerators agreed on all 148,304 edition/pattern cells, including placement multiplicities. Checking support from proper-coloring occupancies and checking support by enumerating legal patterns gave identical success numerators.

| Edition, width | Lines with any legal output | Admitted at cap | Admitted with 1–10 | Shuffle 1–10, exact primary shape mix |
| --- | ---: | ---: | ---: | ---: |
| EN 25 | 1,627/2,026 | 76.98% | 0.029% | 0.171% |
| EN 26 | 1,485/2,070 | 66.37% | 0.114% | 0.600% |
| FI 25 | 795/1,767 | 37.45% | 28.20% | 88.13% |
| FI 26 | 664/1,774 | 28.40% | 26.04% | 93.01% |

The balanced rates of an admitted plant with a 1–10 list were 0.071% in English and 27.12% in Finnish. Across the four edition/width cells, the median candidate counts for triple and two-pair shapes were respectively 50 and 40, 40 and 33, 8 and 6, and 6 and 4. In Finnish, the exact 1–10 rate was 72.61–95.47% across the four shape-specific menus. The high null rates hold across both multiplicity shapes. [Census receipt](../../results/work/W072/census.json)

### Equality-only shortlist ceiling

The oracle knew that the source began on a later-half verse line and assigned each candidate its exact probability under the encoder and cap. The unrestricted top-ten lists contained the source on 99.96–100% of admitted draws. The source-absent null was formed from 27–49 odd runes, after dropping 30–46 overlapping lines per cell whose normalized source also occurred in the even candidate pool.

| Edition, width | All source starts, top ten without null constraint | All starts, best shortlist at 5% shuffle acceptance | Even starts, best at 5% shuffle acceptance | Even starts, best at 5% odd-source acceptance |
| --- | ---: | ---: | ---: | ---: |
| EN 25 | 76.95% | 13.27% | 15.70% | 38.79% |
| EN 26 | 66.36% | 11.80% | 14.26% | 37.22% |
| FI 25 | 37.45% | 8.36% | 10.36% | 25.80% |
| FI 26 | 28.40% | 7.59% | 10.02% | 22.71% |

All rates in the table are over planned source draws, including any rejection-cap losses. The two even-menu columns hold the candidate distribution fixed and use different control distributions. An integer policy can only tie or fall below these fractional acceptance bounds. The ceilings assume that all available information is the equality partition. [Oracle receipt](../../results/work/W072/oracle.json)

### Neighboring repeat counts

At width 25 with 24 distinct glyphs, every one of the 276 no-double single-pair patterns exceeded ten matches in both editions. At width 26 with 23 distinct glyphs, the exhaustive menu had 8,855 quartet, 473,110 triple-and-pair and 2,718,485 three-pair patterns per edition.

| Edition, width, glyphs | Lines with any legal output | Admitted at cap | Admitted with 1–10 | Shuffle 1–10 | Shuffle empty |
| --- | ---: | ---: | ---: | ---: | ---: |
| EN 25, 24 | 1,118/2,026 | 46.70% | 0% | 0% | 0% |
| FI 25, 24 | 390/1,767 | 14.30% | 0% | 0% | 0% |
| EN 26, 23 | 1,826/2,070 | 86.25% | 85.28% | 88.88% | 10.88% |
| FI 26, 23 | 1,098/1,774 | 55.29% | 55.25% | 38.90% | 61.10% |

The English three-excess menu cleared the planted yield threshold and failed the shuffle threshold. The Finnish cell failed both. The one-excess menus rejected every shuffle by returning too many candidates and failed to shortlist any plant. [Neighboring-dose receipt](../../results/work/W072/neighbors.json)

### Shared chart and verified label ties

| Edition | Pairs admitted | Correct pair retained | Unique pair | Shuffle with any pair | Withheld right source with any pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| EN | 395/768 | 395/395 | 392 | 21/78,605 | 0/395 |
| FI | 94/768 | 94/94 | 94 | 0/18,706 | 0/94 |

The English shared-chart cases had a median of 11 shared labels and the Finnish cases 12. The three ambiguous English cases had two, two and three pairs. Their alternatives used the correct width-26 source, since every list emptied when that string was withheld. The first shuffle of every pair was empty in both languages. The 199 shuffles per pair share one planted source pair, so the pooled shuffle fractions describe the declared menu. [Joint receipt](../../results/work/W072/joint.json)

The fresh tie test admitted 334/640 English and 68/640 Finnish pairs. The common cohort with at least eight shared labels contained 329 English and 67 Finnish pairs. The table gives true lists of 1–10 pairs and false nonempty lists.

| Verified ties | EN small / 329 | EN shuffle nonempty / 65,471 | EN withheld nonempty / 329 | FI small / 67 | FI shuffle nonempty / 13,333 | FI withheld nonempty / 67 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 65,471 | 329 | 2 | 13,333 | 66 |
| 1 | 0 | 65,471 | 329 | 63 | 11,807 | 56 |
| 2 | 260 | 64,109 | 324 | 67 | 3,253 | 10 |
| 3 | 329 | 20,938 | 111 | 67 | 360 | 2 |
| 4 | 329 | 1,823 | 10 | 67 | 43 | 2 |
| 5 | 329 | 181 | 3 | 67 | 9 | 1 |
| 6 | 329 | 29 | 2 | 67 | 2 | 0 |
| 8 | 329 | 8 | 0 | 67 | 0 | 0 |

Finnish first cleared all conditional thresholds at three ties. English needed four. The four-tie lists were unique in 297/329 English and 64/67 Finnish cases. The ladder compared the same cases across settings. Every tie consisted of a supplied, correct correspondence. [Tie-budget receipt](../../results/work/W072/anchor_budget.json)

### Deliberate tagging and source redraws

| Edition, width | Best possible deliberate tags | Lowest possible shaped-null 1–10 | First success if redrawing source each time | Redraw 1–10 yield | Redraw null 1–10 |
| --- | ---: | ---: | ---: | ---: | ---: |
| EN 25 | 30/2,026 (1.48%) | 0.169% | >99.99% | 0.031% | 0.171% |
| EN 26 | 124/2,070 (5.99%) | 0.593% | >99.99% | 0.194% | 0.604% |
| FI 25 | 795/1,767 (44.99%) | 72.61% | 97.65% | 73.86% | 87.21% |
| FI 26 | 664/1,774 (37.43%) | 88.09% | 84.76% | 78.40% | 94.99% |

A tag chooser told the source and given unlimited attempts could meet neither language's 75% shortlist yield at the fixed dose. Redrawing sources can admit more cases, but no cell met both requirements with that interpretation. The exact expected joint admission rates were 51.10% and 10.62% in English and Finnish. Those are upper bounds for the unconditional success of any filter on that fixed paired experiment. The observed joint yields were 51.43% and 12.24%. [Sensitivity receipt](../../results/work/W072/sensitivity.json)

### Re-encoding the same passage independently

| Edition, width | Same text, both admitted and patterns equal | Same text, repeat given two admissions | Different text, repeat given two admissions | Shape-shuffled repeat given two admissions | 1–10 given a repeated pattern |
| --- | ---: | ---: | ---: | ---: | ---: |
| EN 25 | 1.717% | 2.289% | 0.00357% | 0.00387% | 0.033% |
| EN 26 | 1.390% | 2.188% | 0.00291% | 0.00325% | 0.156% |
| FI 25 | 0.796% | 2.355% | 0.00370% | 0.00396% | 74.78% |
| FI 26 | 0.542% | 2.203% | 0.00313% | 0.00336% | 91.01% |

Matching equality patterns were much more common for repeated sources than either control, but every rate fell below the fixed 10% repeat requirement. With independent charts and equal partitions, the two windows constrain exactly the same glyph classes at the same positions. Their compatibility lists are identical. In this case the copy observation reweights likely sources without shrinking any individual list. [Copy-probability receipt](../../results/work/W072/copy_probability.json)

### Redacted chart

| Edition | Total overlap only, plant 1–10 | Both membership masks, plant 1–10 | Both masks, unique plant | Both masks, nonempty shuffled right mask | Both masks, nonempty with true right withheld |
| --- | ---: | ---: | ---: | ---: | ---: |
| EN | 0/395 | 395/395 | 392 | 4/78,605 | 0/395 |
| FI | 11/94 | 94/94 | 94 | 0/18,706 | 0/94 |

The total count supplied no unique matches and gave a nonempty result in all 489 cases after withholding the true source on the right. With both membership masks, every planted pair was retained and both language menus passed the frozen conditional rule. Aggregate list sizes matched the full-chart run. In this experiment, knowing which classes participate was enough even without a label-to-label correspondence. [Redacted-chart receipt](../../results/work/W072/redacted_chart.json)

### One-sided overlap disclosure

| Edition, supplied mask | Plant 1–10 | Unique plant | Nonempty shuffle | Nonempty with true right withheld |
| --- | ---: | ---: | ---: | ---: |
| EN, width 25 | 394/395 | 144 | 44,738/78,605 | 242/395 |
| EN, width 26 | 395/395 | 191 | 36,223/78,605 | 171/395 |
| FI, width 25 | 94/94 | 87 | 340/18,706 | 5/94 |
| FI, width 26 | 94/94 | 91 | 224/18,706 | 1/94 |

The Finnish width-26 mask passed this conditional menu. The width-25 Finnish mask missed the withholding limit by one case, and the English masks gave nonempty results for many perturbed or absent-source controls. These disclosures used the paired-chart cohort from Follow-up 4, so the one-sided Finnish result has no separate replication. Both masks passed in both languages. [One-sided mask receipt](../../results/work/W072/one_mask.json)

## Limits

These results are for NFC-normalized contiguous word-bounded snippets from two specific editions, the two copy widths, three glyphs per letter, and the declared source, cap and control laws. The single-window negative also survives the two neighboring published richness values and the exact tag-selection and source-redraw checks at the original dose. Other glyph inventories, source boundaries, corpora and stateful tag rules remain untested here.

The conditional joint tool needs two windows plus trustworthy information about how their glyph classes overlap. The unconditional admission rates cap its yield under the current encoder. None of the synthetic controls establishes that the real Eye windows share a stationary chart, a reliable overlap mask or named ties. The Eye plaintext and applicability of this joint screen remain unknown. No fitted-key recovery gate was run.

The remaining distinctions require a new encoding rule or independently justified cross-window information. The completed finite censuses and independent pair checks exhaust the declared menus, so additional rounds of the same sampling would repeat work.

## Next

- Test a concrete tag update or reset that predicts when equal source snippets should emit equal partitions. Compare with the already enumerated independent-tag and shuffled baselines. About 45–60 minutes.
- On disjoint synthetic verse, test whether an independently specified chart relation can supply reliable overlap masks or four correct ties before any crib search. About 45 minutes.

WORK_SUMMARY id=W072 verdict=TOOL readable=no gate=none eye_data=no minutes=37
