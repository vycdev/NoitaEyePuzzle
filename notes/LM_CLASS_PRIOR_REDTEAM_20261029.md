# Independent class-language-prior red team, step 219

**PARTIAL REPLICATION / DISCREPANCY IN WRITTEN SPECIFICATION.** No readable Eye plaintext appeared. This synthetic-only audit reproduces step 212's A4/A6 model tables and held-out entropies after an informed clarification, and certifies zero mandatory-motif support in all 24 supplied packets. It does **not** reproduce the original pilot shuffles or their exact win counts. Step 212's additive-margin verdict remains unassessable; these results supply no recovery or information claim.

## Independence and clarification

The initial implementation was written before reading `language.py` or model arrays, with discount .75, book/body boundaries, reset histories, and exhaustive one-global-naming log-mean-exp. Its explicitly recorded interpretation used training-quota prefixes to rank letters and separate language models. Whole-file filtering also yielded the wrong held-out lengths; published lengths led to the Gutenberg body-marker clarification before the census. Initial exploratory entropy was computed before the final census freeze. These are material limitations on independence, not a blind replication.

After sealing the first census, inspecting `language.py` established that ranks use **whole training-book frequencies equally weighted per book**, while the model pools the seven quota-prefix streams into one bilingual model. The stated 500,000-letter quotas alone do not specify these choices. For example, prefix ranks assign English O and A to A6 classes 3 and 2; whole-book ranks assign 2 and 3. The initial separate-English A6 order-3 probability of token 0 after context (0,0) is 0.15059151533418733; the pooled historical table's corresponding value is 0.20392798690671032. These are different models and inputs, not numerical rounding. A second independent implementation of the now-informed interpretation produces byte-exact floating-point A4 and A6 p1/p2/p3 arrays, with the same maps. It does not import or run the historical scoring code.

## Entropy and descriptive pilot

Held-out cross-entropy in bits/class, with 563,924 English and 451,112 Finnish letters, respectively:

| A | Language | Order 2 | Order 3 |
|---:|---|---:|---:|
|4|English|1.977731479558|1.965125291643|
|4|Finnish|1.957607425651|1.943712044024|
|6|English|2.517624525814|2.483780811084|
|6|Finnish|2.550508801911|2.536476463911|

These round to the published values. Full A2–A8 rows and independently recomputed pooled results, using the correct 1,015,036-token denominator, are in the receipts.

For the following descriptive extension, A4/A6 use their historical natural-window coordinates, the other A values reuse A4 coordinates, and every shuffle uses Python `random.Random(219000000 + index)`. Named and global-naming anonymous wins, out of 64, are:

| A | Named order 2 | Named order 3 | Anonymous order 2 | Anonymous order 3 |
|---:|---:|---:|---:|---:|
|2|42|42|40|41|
|3|53|53|43|45|
|4|54|58|55|59|
|5|57|60|47|55|
|6|56|61|49|57|
|7|64|64|60|57|
|8|63|64|62|63|

All ties are zero. Per-language wins and LLR minima, medians, and maxima are in [COMPARISON.json](../results/lm_class_prior_redteam_20261029/COMPARISON.json). The A2–A8 anonymous trend is not monotone and is descriptive for these particular windows and shuffled strings.

Step 212 reported A4 named/anonymous order-3 wins **60/58**, and A6 **62/51**, out of 64. Those are historical numbers, **not independently replicated here**. The pilot file supplies coordinates and result values but not shuffled strings; the protocol identifies a namespace and purpose without specifying the purpose-to-RNG derivation or the shuffle algorithm. The task restricts expansion of the historical access allowlist; the independent, new shuffle is consequently not represented as the historical one. Exact pair replay would require the missing RNG derivation within an authorized access scope. The new-stream differences above are not evidence that step 212's win counts are wrong.

## Motif certificates and validation

The initial independently sealed predicate misidentified the two required bodies. Only after that seal, the historical source objective clarified indices 1 and 2 and post-opening starts; the corrected predicate is therefore **informed**. It checks every possible length 3/4, legal start and common token assignment, while allowing a superset of possible BE overwrites: each of clocks 2–6 can mask either body, or both if their previous fork symbols agree. Positive and negative artificial fixtures pass before case scoring. Despite that relaxed model, every assignment for each of **24/24** packets has an explicit incompatible-position witness. A separate checker verifies all placements and **57,408** assignment witnesses. This agrees with the published support audit, without using numerical underflow. It is a zero-support certificate, not a general exact positive-source test.

The 16 natural plant packets reconstruct exactly from their recorded held-out book coordinates and the informed maps. All eight paired nulls preserve each body unigram, opening prefix, and opening tree. The case reader selects the permitted text/coordinate fields and skips embedded competitor values.

Artificial count/normalization, continuation, unseen-context, reset and mapping mutation checks, invalid/empty/zero-support handling and finalizer branch fixtures pass. The A4 cyclic control scores **64/64 wins** for both orders with both exhaustive implementations. A separate aggregation-based scorer rechecks eight predetermined pairs per A, including the complete 40,320-name A8 marginal; the informed and original-interpretation maximum errors are 2.28e-13 and 2.85e-13 nats, below the predeclared 1e-9 threshold. An independent aggregator checks 84 combined and language-specific rows. The four-pair A8 benchmark projected 587 seconds for the full menu plus held-out work, below 90 minutes. The task finalizer verifies the sealed files and returns DISCREPANCY; its PASS, DISCREPANCY, missing-file and corruption paths are separately exercised with fixtures.

## Scope and receipts

UTC start 2026-10-29 17:38:03; work and closeout stay within the three-hour cap, conservatively measured by UTC on the owner-described nonsleeping Mac. Stage-specific script elapsed times and file timestamps are preserved, but no persistent monotonic checkpoint was started at the beginning, and not every stage has a recorded pre-stage clock check. The early marker-delimited entropy development run also preceded completion of the full barrier. These process deviations limit the procedural claim. Numerical pools were set to one; the first development census and extended barrier were launched close together, so strict non-overlap of those two helper processes was not established. Later full computations were sequential.

No Eye input, private fixture, old answer or recovery generator, step 223 output, external post, game, login or system settings were accessed. Task-local ignored bulk is hashed in [GENERATED_MANIFEST.json](../results/lm_class_prior_redteam_20261029/GENERATED_MANIFEST.json); commands and dependencies are in [REPRODUCE.md](../results/lm_class_prior_redteam_20261029/REPRODUCE.md). The original model was consulted only after independent output sealing, and the original support audit only after certificate sealing. No gate run, cipher SIGNAL, or change to the step 212 verdict follows.
