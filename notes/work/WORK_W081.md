# W081 — Predict same-reader returns from new cribbed action words (Codex worker, GPT-6.2 Sol, 2026-12-03T11:28:11Z–2026-12-03T12:03:50Z UTC)

## Result

The frozen twelve-crib test qualified one of eight true plants and zero of eight corrupt controls. The true graphs proved four withheld equalities in total, all correct.
With 96 verified returns and 512 withheld words, the method qualified all 32 fresh 11-slot plants and six of 32 83-slot plants.
A complete positive presentation for a transitive four-action, 83-slot orbit needs 250 carefully chosen returns. The 16 planted keys supplied examples whose longest needed word had 9–11 actions.
Hundreds of correct Rune II cribs still left every 83-slot graph incomplete. The work establishes a conditional inference tool for verified action words at a common reader. No Eye data were used.

## Test as fixed before running

Frozen 2026-12-03T11:29:32Z. The input is the repository's Crawford translation of the Kalevala, PG5186, in `data/reference_texts/kalevala_english_pg5186.txt` (SHA-256 `e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017`). Use only the verse after the Rune II subtitle and before the standalone Rune III heading. Uppercase, keep ASCII A–Z, concatenate the verse, and map A=0 through Z=25 modulo four. An action word is a contiguous window in this projected stream, with starts increasing and lengths 3 through 8 in increasing order at each start.

Use Python's `random.Random` with seeds 2026120308101 through 2026120308108. For each plant, independently shuffle four lists of 11 positions as destination permutations. Use supplied reader slot zero and distinct initial card labels. Read before the first action and after the last action of each window. In the shared full-body emission, choose the first 12 distinct words whose endpoints emit the same card. Start the holdout at the rightmost endpoint reached in the training scan, so their action intervals share no position. Withhold the first 48 distinct later words regardless of equality, excluding all literal training words and their inverses. Inverses reverse the order and negate the action orientations, so no inverse of a nonempty positive word occurs in the positive source bank. Count every scanned window, including repeated words, against one 50,000-window cap per packet. Record shortages and treat an incomplete packet as unqualified.

Construct a rooted directed loop graph for the supplied words with inverse edges. Fold edges of the same signed label leaving the same vertex by identifying their targets until the graph is deterministic. A withheld word predicts glyph equality exactly when its path is defined and ends at the root. All other words receive no prediction. Run the same fold after advancing the last action mod four in training ordinals 1, 3, 5, 7, 9 and 11. Literal reuse of the training words and inverses is the coverage baseline. Validate endpoint equality by direct chronological permutation products as well as a separate simulated deck read, and check the folded memberships via a second implementation. The learner receives the word lists and no planted permutations or withheld endpoint labels. Generate the packets and evaluator data separately, write predictions, then evaluate.

Qualify the method on this menu if at least six of eight true plants produce two or more new correct predictions with zero false equalities, and at most one of eight corrupt controls meets the same per-packet rule. Menu of two fold conditions and one literal baseline on each of eight paired packets, each evaluated on 48 words. No significance test or threshold selection. No Eye inputs, plaintext recovery attempt, or owner recovery-gate credit.

The checker identified I2163-1 as new. Fact 25 and `results/retspec_1248_20261110/LAW_CHECK.json` already establish the exact endpoint identity for a supplied key. W081 instead tests whether several observed returns imply new equalities with the action tables withheld. Targeted ledger and map searches found I2163-1 still marked untested. The neighboring action-word work in step 1943 concerns transfer along shared passages, and W057 concerns private holds. The existing W032 Rune II extractor supplies the heading and verse-boundary convention. Its quotation menu solves a different question.

### Follow-up 1 — More independent windows and more supplied returns

Frozen 2026-12-03T11:32:47Z after the primary screen. Its rule and result are kept as fixed. In 32 fresh 11-slot plants (seeds 20261203081101–20261203081132) and 32 fresh 83-slot plants (20261203081301–20261203081332), use the same source, reader, action sampler and emission convention. For zero-based packet index i in each cohort, start a 4,096-action training segment at 1,024(i mod 6), and put a 1,280-action holdout segment immediately after it. Use the same length and window order. Limit each training scan to 50,000 raw windows or the end of the segment, and stop selecting after 192 distinct loops. Alternate independent keys are generated from fresh seeds, with fixed source reuse across sizes.

Compare prefixes of 12, 24, 48, 96 and 192 confirmed returns. Use the first 48 and the full first 512 distinct holdout words after excluding all selected training words and their inverses once per packet, so training-size arms share their test words. Keep shortages explicit and leave a missing rung unqualified. Each rung has a true graph, the original alternating last-letter corruption, and a shape-matched control adding one mod four to every action of every training word. The latter preserves the labelled graph's shape up to a global relabelling and preserves the exact training length counts. Use the verified chronological action product and independent deck reads for held-out truth. Recompute folded membership independently on all packets and use a representative path to test whether the true folded graph maps injectively to the planted reader orbit. This separates failure to cover the source's returns from wrong equality predictions or collisions in the graph.

The qualification cell is 96 training returns and 512 withheld words, separately for the two board sizes. Per-packet qualification requires at least two newly predicted returns, at least one quarter of actual withheld returns predicted, and zero false equalities. Require at least 24 of 32 true packets and at most four of 32 per control. Other cells describe sensitivity to changing the budget and holdout without regrading. There are five training sizes, two holdout sizes and three fold conditions per board size. These are descriptive fixed-menu comparisons on one verse source, with no p-value.

The first Follow-up 1 execution completed the score tables but failed during JSON serialization because its summary mixed integer and string keys. At 2026-12-03T11:34:41Z the output keys were coerced to strings and the same settings, seed ranges, inputs and comparisons were rerun. The corrected script SHA-256 is `a89f02dd0298885e10e3e72048b3ca6fc590c4e7c9087bb11e80a7a9f8254d7e`. The first stdout and partial serialization are preserved in generated storage.

### Follow-up 2 — Can the known slot count force additional returns?

Frozen 2026-12-03T11:35:59Z. Revisit the eight primary packets as a diagnostic of why sparse folding abstained. Also generate eight fresh 11-slot packets with seeds 20261203082101–20261203082108, same source and sampling law. In each fresh packet select 12 distinct returns and 16 distinct observed nonreturns in source order, stopping once both counts are met. From beyond the rightmost inspected endpoint, take the first 48 distinct words outside both training lists and their inverses. Maintain the primary 50,000-window cap across both phases. Score the fresh queries twice, using the return cribs alone and with the supplied nonreturn cribs. No thresholds are changed in either earlier test.

For each query, require a legal 11-slot permutation key satisfying the training labels and making the query a nonreturn. All slots are label-gauge copies except for the root fixed at zero. An exhibited key is a certificate that the training facts do not force equality. An exhausted exact search proves a positive equality only when a second implementation also exhausts its search and the training set itself has a checked legal witness. A node cap or disagreement leaves that query UNKNOWN. Compare to the original fold, which takes no slot bound. Check the original primary and fresh planted endpoint labels independently by products and deck replay. Exhaust all pairs of permutations on two, three and four slots on a small synthetic constraint menu as a separate oracle for both exact search implementations. This is inference from synthetic premises, without an Eye input, a plaintext fitter or a recovery gate.

Use at most 20,000 recursive nodes per query and implementation and a global wall budget of 540 seconds for the main search. Use the second implementation on every non-folded UNSAT and on a preselected first eight non-folded questions per primary and fresh training arm. All counterkeys are verified for every supplied fact and the query. The sharp test is whether genuine additional certified equalities exist beyond the fold. Report counts and paired net gains. Treat the bounded results as descriptive and caps as UNKNOWN.

At 2026-12-03T11:37:02Z, before generating these cases, fix witness reuse within an arm. A key found on an earlier query can certify later nonreturns after every constraint has been checked under that key. The preselected independent checks still run with their own search and node cap. Cross-arm and planted-key reuse in search are excluded.

### Follow-up 3 — Crib economy and complete coverage on 83-slot plants

Frozen 2026-12-03T11:39:35Z. Use 16 fresh 83-slot plants with seeds 20261203083101–20261203083116 and the same four sampled actions and supplied reader. For packet i, scan a 4,608-action training segment starting at 1,024(i mod 5), followed by an untouched 1,536-action segment. Compare positive Rune II cribs of length 3–8 and 3–12, each across all windows inside the training segment. At each width keep both the first 96 distinct actual returns and the first 96 distinct actual returns whose word is not already accepted by the current fold. Also use all distinct 3–12 returns as a saturation diagnostic. Every width scans fewer than 50,000 raw windows per packet. Record incomplete 96-return cells as unqualified.

Use the first 512 distinct withheld words for lengths 3–8, and separately for lengths 9–12 and 13–16, excluding the union of all distinct true 3–12 training returns so every arm uses the same queries and a separate part of the verse. For each trained graph run both the true and global label-rotation control. In a separate diagnostic take the first 512 unfiltered words per width and count literal reuse versus new inferred returns. Verify the true and rotated memberships by the independent prefix-congruence replay, and verify endpoint labels by deck simulation and independent products. The predesignated qualification cell is the novelty-filtered 96-return, 3–12 training arm on withheld lengths 9–12. Require at least two newly predicted returns, at least one quarter of actual returns predicted, and zero false equalities in at least 12 of 16 true packets and at most two of 16 rotated packets. Remaining cells describe coverage and sensitivity.

Use two key-supplied calibration arms to measure the possible performance if the needed cribs could be supplied. Construct a positive return basis by adding directed ears to the known rooted action graph, and separately construct positive return words from shortest paths to and from all rooted-orbit edges. Test both arms on all holdout words outside their own literal training, with zero misses and zero false equalities required on every full-size plant. Verify the learned complete graphs against the actual transitions by a root-preserving relabelling. The finite menu is the 16 fresh plants plus three deterministic nontransitive checks with rooted orbit sizes one, four and eleven inside 83 slots. Also exhaust all positive words through the computed critical length on fixed tiny two-action examples to independently check the edge-length bound. These supplied-key arms measure the best-case information needed for complete inference. They do not model obtaining cribs from ciphertext.

At 2026-12-03T11:40:58Z, before generating these cases, fix the tiny critical-length oracle to the four two-action keys specified in the script. Inside the three nontransitive controls, the first action is a directed cycle on the root block, with otherwise seeded independent updates on each block. This makes the intended root orbit exact while leaving the other slots available but invisible to the reader.

### Follow-up 4 — A certificate that tolerates one wrong return crib

Frozen 2026-12-03T11:42:28Z. Generate 16 fresh 11-slot seeds 20261203084101–20261203084116 and 16 fresh 83-slot seeds 20261203084301–20261203084316. For packet i start at 896(i mod 7). Take the first 48 distinct true returns of length 3–12 a 2,048-action training segment supplies, the first 32 distinct trusted nonreturns of length 3–12 from the next 512 actions, and the first 512 distinct test words of length 3–12 from the next 1,536 actions. Exclude all training words, all possible single last-action replacements discussed below and all trusted nonreturn words from the test bank. Each set is fixed by source order, with window caps of 50,000 per packet and any shortages explicit.

Change the last action to the next action mod four at an index chosen uniformly from the changes that truly break a training return. Use a packet-specific RNG seed equal to the plant seed plus 100,000. For the two-error stress control use the same first wrong return and one more distinct wrong return drawn without replacement. Also test zero errors, the raw single-error fold and an oracle dropping the known single bad statement. Under a declared allowance of at most one bad statement, fold each possible one-removal training list. Discard a list if its graph asserts equality for a trusted nonreturn. Accept a withheld equality only if there is at least one surviving list and every surviving list implies it. Compare trusted negative-packet depths zero, eight and 32. The 32-negative, one-error cell qualifies separately at each size when at least 12 of 16 packets recover at least half the oracle's correct new predictions, with at least two such predictions and no false equality in each qualifying packet. Every false equality under zero or one error is a failed soundness check. The two-error stress cell is deliberately outside that guarantee and grades abstention or false equalities separately.

Check all trusted and withheld endpoint labels by independent deck reads and products. Recompute graph decisions and held-out predictions with prefix congruence for every surviving fold on the first two packets of each board size; on all other packets independently recompute the oracle, the raw single-error fold and the true-deletion branch. Aggregate the candidate counts before and after the trusted comparisons. This is a fixed descriptive experiment on known-action synthetic texts.

### Follow-up 5 — Check the sharp crib bound and count all possible withheld words

Frozen 2026-12-03T11:45:06Z after seeing the Follow-up 3 shape receipts. The shortest edge witnesses unexpectedly used exactly as many distinct returns as the directed-ear basis. Test the suspected identity independently. Use all labelled keys consisting of two permutations on each size 2–5, three permutations on size 4, and four permutations on size 3. Derive coherent shortest root-out and root-in trees by separate forward and reversed graph searches. Group identical positive witnesses, check exactly one adjacent shared-edge link per nonroot vertex, check the edge-witness length threshold and the rank count, and require every folded graph to match the actual orbit. Report any counterexample and retain small orbits. This audit is exhaustive only over the listed finite menus. The argument for arbitrary finite permutation orbits is given separately.

On the existing 16 Follow-up 3 packets, count by dynamic programming all uniform four-action words of lengths 3–20, 24, 32, 48 and 64 accepted by the true 83-slot key and by each of the five source-trained graphs. Exclude each arm's literal training words at its own length. Shortest-word complete graphs supply a same-key positive control. For the wide novelty-filtered arm and the wide all-return arm, also count the correctly and falsely predicted words from the shape-matched global label rotation through length 12. Check true and folded counts by direct enumeration through length 7 in the first two packets. Independently count the maximum supported path fraction starting from any folded vertex for a 16-action block. Report exact pooled recall at selected lengths and the block bounds. This is a new exhaustive query domain, with no change to the original source-holdout scores or verdicts.

### Follow-up 2b — Supply countermodels for capped finite-degree queries

Frozen 2026-12-03T11:46:59Z. Keep all original solver outcomes as scored. For each UNKNOWN query from Follow-up 2, inspect it only in the evaluator and use the planted permutation table as a starting witness. If that table returns on the query, try every single and then every ordered-by-index pair of transpositions of destinations within one action row, using all four rows and all pairs of positions at 11 slots. Pairs can touch the same row. Keep only legal keys matching all training facts and mark a query refuted as an implication only if such a key makes it a nonreturn. Verify witnesses independently using physical card pushes and direct products. Keep an unresolved query UNKNOWN, even if this entire local menu finishes. This is post-reveal certificate generation and does not upgrade the blind inference run.

### Follow-up 6 — How many independently framed cribs fit in a short packet?

Frozen 2026-12-03T11:46:59Z. For 32 seeded plants at each of 11 and 83 slots, group nine disjoint 114-action synthetic Rune II excerpts into six training panels and three withheld panels, using a seed-indexed start of 768(i mod 12). Reset a distinct-card deck at each panel and use the same supplied reader and action tables throughout. Compare the original mod-four projection and the full A–Z alphabet with independently sampled actions per symbol. The four projected actions are the first four permutations of the full-alphabet draw, so both variants use paired keys and identical letters. Use seeds 20261203086101–20261203086132 (11 slots) and 20261203086301–20261203086332 (83 slots). Retain only intervals wholly inside a panel and lengths 3–12.

Compare all available distinct true returns from the six train panels, a physically disjoint train bank obtained by earliest-end interval scheduling within each panel followed by deduplication, and a dense bank with the same distinct-word count as the disjoint bank. The interval schedule before deduplication is the cardinality upper bound for any globally distinct disjoint bank under this scan. Use the first 512 distinct withheld words outside the dense training bank. Test both true and global label-rotation controls, with independent membership and endpoint replay. The declared practicality cell is the 83-slot mod-four dense oracle. Require at least two correct new predictions and zero false equalities in at least 24 of 32 true plants and at most four of 32 rotated controls. For each arm report the source return supply, learnt edge coverage and the known lower bound on the number of cribs needed for complete inference. This tests a supplied-crib scenario in 1,026 synthetic actions. The real glyphs, segment lengths and source are not used.

### Follow-up 3b — Estimate the missing positive cribs at 83 slots

Frozen 2026-12-03T11:49:38Z. Reuse the 16 supplied keys and the complete 3–12 Rune II training banks of Follow-up 3. Calculate a lower bound on supplementary cribs as the rooted full orbit's cycle rank minus the natural bank's folded cycle rank, floored at zero. Then add shortest positive edge witnesses from the supplied true orbit, skipping a word if it is already implied. Use two fixed orders, edge discovery order and length then lexicographic order. Compare actual number and character length of added cribs with the rank bound. Every upper bound requires the augmented graph to be isomorphic to the true orbit and the original source words to be implied. Also give an upper bound on the positive query benefit before supplementation from the exact complete set of natural training returns already tested. No fitting or eye access. This diagnoses the natural-bank shortfall with an oracle that can choose the desired crib words.

The same Follow-up 3b freeze at 2026-12-03T11:50:28Z adds a constructive fixed-degree countermodel check on those 16 wide-all banks. Trace every training word under the planted key and record which generator entries are used. Enumerate every single swap of two unused destinations in one action row, with the other entries fixed. Such a key must replay all supplied training returns. For each plant, try to certify a different positive return language using the first swap with a distinguishing word. Find the shortest distinguishing word by a product-graph search and independently check its length by reverse search. In the fixed unfiltered and filtered source holdouts, count actual positive words that these same legal keys turn into nonreturns, which proves they were not implied even with the legal degree supplied. Every scored witness must independently replay the training cribs and the specific queried word. A remaining unforced status is unresolved. Report distinct labelled completion lower bounds from permuting unused entries; use them as distinct rooted return languages only where all 83 sites are already visited by the common training traces.

### Follow-up 5b — Check the least total length of a complete positive presentation

Frozen 2026-12-03T11:53:13Z. The shortest-edge construction suggests a stronger optimum at every length cutoff. For each of the same small labelled-key menus, and the 16 83-slot keys already used in Follow-up 3, compute the positive graph formed by edges that lie on a rooted return of length at most L, for every L from zero to the critical length. Independently fold only the distinct shortest witnesses of length at most L and check that this reconstructs exactly that graph. Check the word count equals its cycle rank at every cutoff. Independently enumerate all positive words through all cutoffs for the four tiny threshold controls and compare the edge unions and restricted memberships. If the relation holds, derive a lower bound on how many cribs must be longer than L in any complete positive presentation, and compare the complete witness bank's total supplied word lengths with the sum of those bounds. Overlapping word characters are counted separately here. This measures a supplied-crib optimum for full reader-return inference, without reference to natural-source availability.

### Follow-up 7 — Match the disjoint-crib comparison on panel and length

Frozen 2026-12-03T11:56:45Z after the short-panel run. A disjoint bank from six panels beat the same-count earliest bank, especially with 26 letter actions on 11 slots. Test whether spreading words across panels and lengths accounts for the advantage. Use 32 fresh 11-slot full-alphabet seeds 20261203087101–20261203087132 and 32 fresh 83-slot mod-four seeds 20261203087301–20261203087332. Use the same nine 114-action synthetic panels, offsets, clipping and holdout exclusions as Follow-up 6. Compare the disjoint bank and same-count earliest bank with 128 matched banks per packet. Each matched bank independently samples uniformly without replacement within every panel-by-word-length bin to match the disjoint bank exactly. Reject draws with a repeated action word across bins, with a cap of 128 draws per replicate. Expose no holdout equalities during bank selection. A randomly matched bank cannot add a false positive because every crib in it is a true positive, which is independently checked. Include a global label-rotation control on the disjoint bank.

Compare pooled held-out correct predictions in the disjoint bank with 128 pooled matched totals in each setting. Treat a disjoint count strictly above every matched total as the predeclared exceptional result, corresponding to a conservative rank of 1/129 for each conditional generator and at most 2/129 across the two settings. This is a fixed reference for the sampling model and source; it supplies no population claim about other corpora. Report gain versus the earliest bank, exact match rates, and the 128 draws' range and median. Independently replay disjoint, earliest and rotated predictions in every packet and the first eight matched banks in each. Limit the campaign to 300 awake-equivalent seconds of script runtime. Shortages or a capped campaign leave the predeclared comparison UNKNOWN.

### Follow-up 7b — Sample the exact matching control without rejection

Frozen 2026-12-03T12:00:17Z after Follow-up 7's rejection rule produced only 714 of 4,096 valid draws in the 11-slot setting. That original outcome remains UNKNOWN. Re-run the same conditional bank distribution with exact uniform unranking. Split the panel-by-length bins by shared candidate words. Count allocations of each shared word to zero or one eligible bin, with exact quotas; count unique-word choices with binomial coefficients. Draw a uniform integer over this count and decode it. Check exact counting and bijection against direct enumeration on fixed small incidence problems. Use the same packets and fixed-bank scores, a predeclared new sampler seed offset of 600,000, and the same 128 complete banks per packet. Require agreement whenever the original independently checked fixed-bank score is available. The comparison remains the frozen strict exceedance of all 128 conditional totals. This is a declared diagnostic after a sampling shortage, with no change to the original result. Give the sampler a 300-second script-clock cap.


At 2026-12-03T12:03:05Z, fix a primary illustration after scoring. For each of the four accepted true queries, use breadth-first signed products of up to three crib words on each side to seek an explicit product reducing to the requested word. Give a shortest expression within this six-factor menu, check the signed reduction and both endpoint glyphs independently, and record a shortage if no expression is found. This is a certificate for already scored questions.

## What was run

All commands use the system Python 3.9.6 with its standard library. Run from the repository root in the order shown. The scripts use exclusive output creation, so regeneration needs an empty W081 output directory or an isolated checkout. The per-stage freezes and compact receipts are in [results/work/W081](../../results/work/W081/). Bulk synthetic packets and protocol snapshots are under the ignored `generated/work_W081/` directory.

| Script under `scripts/work/W081/` | Argument | Campaign |
| --- | --- | --- |
| `reader_returns.py` | `all` | Generate primary packets, seal predictions, evaluate. |
| `replay.py` | none | Independently replay the primary result. |
| `budget_profile.py` | none | Follow-up 1. |
| `fixed_degree_audit.py` | none | Follow-up 2, using `fixed_degree.py`. |
| `orbit_coverage.py` | none | Follow-up 3. |
| `noisy_cribs.py` | none | Follow-up 4. |
| `coverage_audit.py` | none | Follow-up 5. |
| `capped_countermodels.py` | none | Follow-up 2b after the fixed-degree evaluation. |
| `panel_crib_supply.py` | none | Follow-up 6. |
| `natural_bank_gap.py` | none | Follow-up 3b after the orbit coverage run. |
| `length_filtration.py` | none | Follow-up 5b after the orbit coverage run. |
| `disjoint_controls.py` | none | Follow-up 7. |
| `exact_matched_banks.py` | none | Follow-up 7b after the rejection sampler. |

Use `python3 -B scripts/work/W081/<script>` with the listed argument. The primary note and script hashes precede packet generation. The primary learner seals forecasts from words alone. The evaluator's separate file supplies the synthetic endpoint labels and action tables.

## Results

### Frozen W081 screen

The verse contained 10,765 projected actions. All eight packets supplied the full 12 training loops and 48 held-out words within 154–242 raw window examinations each, 1,511 total. The holdout contained 42 actual returns. Every training interval was outside the holdout, although windows could overlap within either set.

| Packet seed suffix | Actual withheld returns | True fold correct / false | Corrupt fold correct / false |
| ---: | ---: | ---: | ---: |
| 101 | 7 | 3 / 0 | 7 / 41 |
| 102 | 1 | 0 / 0 | 1 / 47 |
| 103 | 6 | 0 / 0 | 0 / 0 |
| 104 | 5 | 0 / 0 | 5 / 43 |
| 105 | 9 | 0 / 0 | 9 / 39 |
| 106 | 5 | 0 / 0 | 5 / 43 |
| 107 | 5 | 1 / 0 | 0 / 0 |
| 108 | 4 | 0 / 0 | 0 / 4 |
| Total | 42 | 4 / 0 | 27 / 217 |

The literal-reuse baseline made zero forecasts by construction. Five corrupt graphs collapsed to a single vertex accepting all 48 queries. The independent replay matched 768 fold memberships, 384 literal-membership comparisons, 384 held-out endpoint tests and the sequence of selected source windows. The prediction seal SHA-256 is `26769f6def497d870563a632d42f1d836dd93f2073c9a97a977fbad8e6a97b8a`. Generation, prediction, evaluation and replay together took about 0.53 seconds. [Primary receipt](../../results/work/W081/primary.json) · [Independent replay](../../results/work/W081/primary_replay.json)

### How coverage changes with training and holdout budget

These are clean true-fold counts over the common 512-word bank. The 83-slot cells with fewer than 32 complete packets are marked explicitly. The qualification denominator stays 32.

| Training returns | 11-slot returns predicted / actual | 11-slot qualifying packets | 83-slot returns predicted / actual | 83-slot qualifying packets |
| ---: | ---: | ---: | ---: | ---: |
| 12 | 58 / 1,011 | 1 / 32 | 2 / 66 | 0 / 32 |
| 24 | 199 / 1,011 | 11 / 32 | 6 / 66 | 2 / 32 |
| 48 | 628 / 1,011 | 29 / 32 | 12 / 66 | 4 / 32 |
| 96 | 912 / 1,011 | 32 / 32 | 23 / 57 in 26 complete packets | 6 / 32 |
| 192 | 1,001 / 1,011 | 32 / 32 | 0 complete packets | 0 / 32 |

At 96 returns both corrupt controls qualified zero packets at each board size. At 11 slots they made 15,373 and 1,357 false calls respectively. At 83 slots they made 13,255 and 136 false calls across the 26 complete packets. The 48-word cut on the same banks qualified 17/32 at 11 slots and 0/32 at 83 for the 96-return cell. The 83-slot source contained only 85–124 eligible distinct training returns per packet. Joint exclusion of the complete training bank gives a common test set across rungs and removes some words that smaller rungs could otherwise have predicted. There were 433,152 independent fold-membership replays. The successful serialization rerun took 37.85 seconds. [Budget and controls](../../results/work/W081/profile.json)

### What the fixed 11-slot degree adds

| Premises | True folded equalities | Concrete countermodels | UNKNOWN in the frozen search |
| --- | ---: | ---: | ---: |
| 8 primary packets, 12 returns | 4 | 380 | 0 |
| 8 fresh packets, 12 returns | 0 | 360 | 24 |
| Same fresh packets, 12 returns and 16 nonreturns | 0 | 343 | 41 |

The 380 primary abstentions each admit a legal counterkey within 11 slots. This establishes that a stronger exact solver cannot turn any of those particular abstentions into additional forced positives from the same premises. The fixed-degree search used independently implemented graph-quotient and chronological-trace models, with 192 audits at the full size and 306 solver comparisons on 153 exhaustive tiny cases. It took 174.82 seconds. On the capped queries, the separate post-reveal diagnostic supplied 63 additional legal countermodels, 57 using the unmodified plant and six using one or two row swaps. The original search outcomes stand, and two queries still lack certificates. [Fixed-degree search](../../results/work/W081/fixed_degree.json) · [Evaluator-side witnesses](../../results/work/W081/capped_countermodels.json)

### Longer cribs and the limit of the natural bank at 83 slots

The 96-word novelty-filtered wide arm used a completed training bank in all 16 plants. It covered 8 of 104 actual novel returns of lengths 9–12 and qualified 0/16, as did its rotated control. Using every available 3–12 return supplied 297–348 distinct known loops in each packet. This oracle covered 18/22 test returns at lengths 3–8, 70/104 at 9–12 and 41/102 at 13–16, with zero false equalities in each. The corresponding shape-matched control made 91, 58 and 33 false calls. Fifteen true plants cleared the per-packet criterion on the 9–12 words in the all-return diagnostic. None learned the complete orbit. The raw 3–8 test bank contained 84 returns, 62 by literal reuse and 18 by new inference from the full training bank. The strict common bank emphasizes the new inference directly. The run took 137.72 seconds. [Corpus and supplied-key controls](../../results/work/W081/orbit_coverage.json)

### Minimum positive crib supply for the full rooted orbit

For a finite rooted orbit of size \(d\) and \(r\) reversible actions, the connected labelled action graph has \(rd\) forward edges and cycle rank \(rd-d+1\). A nonempty return word adds at most one to the cycle rank of a root-based loop graph. Each fold identifies a pair of edges, with at most one vertex identification, so folding cannot increase cycle rank. A complete return language needs at least \(d(r-1)+1\) positive crib words. This concerns the orbit seen by the supplied reader. The three nontransitive 83-slot controls had orbit sizes 1, 4 and 11 and needed 4, 13 and 34 words.

Let \(p_v\) be the shortest positive path from the root to vertex \(v\), and let \(q_v\) be the shortest path back. Use consistent shortest-path trees. The shortest positive return traversing an edge \(u\xrightarrow{a}v\) has label \(p_u a q_v\), and its length is the sum of the two distances plus one. For every \(v\) outside the root, the outward tree's entering edge contributes \(p_vq_v\). This word and the edge's own return have the same suffix \(q_v\). Inverse folding therefore identifies the endpoint of the edge with the vertex reached by \(p_v\). This reconstructs the rooted graph. The maximum edge-witness length is the least possible longest word of a complete positive presentation.

The deduplicated witness set also achieves the least possible number of cribs. A particular closed word represents an edge on its own path exactly where the preceding prefix follows the outward tree and the following suffix follows the inward tree. Such split points form a contiguous run. Every consecutive pair comes from one nonroot vertex and joins its outward-tree entering edge to its inward-tree leaving edge. There is exactly one such join per nonroot vertex. The number of distinct witnesses is therefore \(rd-(d-1)\). A separate directed-ear construction uses the same number.

All 16 random 83-slot keys had a complete orbit. Both positive constructions required exactly 250 distinct returns, and independently reconstructed the full action tables up to a rooted relabelling. The shortest construction used 1,829–1,967 action characters and maximum lengths 9–11. The two constructions made zero mistakes across 24,536 and 24,525 nonliteral withheld checks respectively. The separate exhaustive identity audit passed on 30,136 labelled small keys across six size and action-count menus. [Orbit receipts](../../results/work/W081/orbit_coverage.json) · [Exhaustive size audit](../../results/work/W081/coverage_audit.json)

### Exact query coverage beyond local source windows

The exact count over all uniform action words shows the effect of longer intervals without a 512-word sample. Numbers are pooled recall among actual novel returns. The shortest supplied-key presentation recovers 100% for every checked length.

| Action-word length | Wide novelty-filtered 96 | Entire wide source bank |
| ---: | ---: | ---: |
| 8 | 14.32% | 75.59% |
| 12 | 2.06% | 43.39% |
| 16 | 0.285% | 25.55% |
| 24 | 0.00629% | 9.71% |
| 32 | 0.000161% | 4.06% |
| 64 | 0.000000000159% | 0.232% |

For the wide-all graphs, the most permissive starting vertex supported 0.89%–43.56% of uniform 16-action strings across the 16 plants. Each successive block has at most that plant's maximum possible continuation fraction. This decays in an incomplete connected graph: a nonempty vertex set closed under all positive labels would, by injectivity, also be closed under all inverse labels, so positive paths can reach a missing transition somewhere from any start. The counts describe uniform action words, and the previous section separately reports actual Rune II queries. Independent brute force verified the dynamic counts through length seven in the first two packets. The combined exact-count and small-key audit took 65.97 seconds. [Unrestricted counts, control intersections and block bounds](../../results/work/W081/coverage_audit.json)

### Tolerating a wrong return crib

The conservative certificate intersects the predictions of all one-deletion folds that agree with the trusted nonreturns. If at most one input equality is wrong, at least one branch uses genuine returns only. This branch survives the nonreturn checks, and any unanimous held-out equality is necessarily sound. With one wrong statement and 32 verified nonreturns, it gave 192 correct and zero false calls at 11 slots compared with 239 correct from deleting the known wrong statement. It qualified 11/16, one short of the preset target. The raw corrupt fold made 6,055 false calls. At 83 slots the robust fold gave one correct call, the deletion oracle gave five, and the raw corrupted fold gave 1,519 false calls. No 83-slot packet qualified. Removing the trusted comparisons did not change the one-error consensus counts, although it kept 768 rather than 167 deletion candidates at 11 slots and 768 rather than 631 at 83. Within the allowed error bound the true-deletion branch was never discarded and neither cohort had any false robust calls. With two bad entries and no trusted comparisons there were 4,668 false calls at 11 slots. With 32 trusted nonreturns, 11/16 such 11-slot packets rejected every deletion and the remaining five produced 24 correct and zero false calls in this sample. The guarantee still requires the declared error bound. Runtime was 66.91 seconds. [Noise and over-budget controls](../../results/work/W081/noisy_cribs.json)

### The length-by-length optimum

For a length cutoff \(L\), let \(G_L\) contain exactly the action edges that occur on a positive rooted return of length at most \(L\). The edge-witness length formula gives this support exactly. Every vertex of \(G_L\) lies on some such return, so its shortest \(p_vq_v\) also fits the cutoff. The same inverse-fold identification used in the full-orbit proof reconstructs \(G_L\) using only the shortest witnesses within the cutoff. The word-count argument restricted to \(G_L\) gives precisely its cycle rank, say \(r_L\), distinct witnesses.

All supplied words of length at most \(L\) are already implied by \(G_L\). To obtain the full orbit of rank \(R\), any complete positive presentation therefore needs at least \(R-r_L\) words longer than \(L\), since supplying one more word raises the rank by at most one. The shortest witness set attains each of these bounds simultaneously. Summing over the cutoffs proves that its 1,829–1,967 total supplied characters are also minimal for these 16 keys. Count repeated action characters separately across overlapping words. The audit checked 184,621 cutoff cases across the 30,136 small keys, every cutoff on the 16 full-size keys, and 554 direct enumerations of a word at a cutoff in the four tiny controls. Runtime was 30.90 seconds. [Cutoff and character totals](../../results/work/W081/length_filtration.json)

### How much the 83-slot natural bank leaves undetermined

The full short-natural banks had folded ranks 147–230, so any positive completion requires 20–103 further returns on the 16 plants. The edge-order oracle supplied 21–103 extra shortest cribs, using 176–864 additional action characters. It met the lower bound in eight plants. The two fixed orders added 710 and 712 extra returns in total, versus a 699-return rank lower bound. Checked additions preserved every original source return and completed the entire rooted orbit in both orders.

Pairs of unused entries in a permutation row can exchange their destinations without changing any supplied training trace. The test enumerated 2,127 such swaps across the 16 plants. Every plant had a demonstrably different legal return language for the same training facts. The first distinguishing words had lengths 7–9, shortest under the selected swap by both search directions. Fifteen plants had all 83 sites in witnessed training paths. For these plants any root-preserving action relabelling fixes every site, so completing the unused entries independently within each row produces distinct rooted languages. Across all plants the certified labelled completion count was at least 17,280 per plant.

| Held-out word length | True returns | Forced by folding | Refuted as implications by a legal counterkey | Undetermined |
| --- | ---: | ---: | ---: | ---: |
| 3–8 | 22 | 18 | 1 | 3 |
| 9–12 | 104 | 70 | 20 | 14 |
| 13–16 | 102 | 41 | 43 | 18 |
| Total | 228 | 129 | 64 | 35 |

Even an exact 83-slot learner using these positive training premises can therefore force at most 164 of the 228 actual withheld returns. This upper bound uses concrete counterkeys, with the remaining 35 explicitly undetermined. Runtime was 295.51 seconds. [Extra crib bounds and countermodels](../../results/work/W081/natural_bank_gap.json)

### Crib supply in short, separately framed panels

| Slots / actions | Distinct dense training returns per packet | Distinct disjoint returns per packet | Dense correct / actual withheld | Disjoint correct | Dense same-count correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11 / 4 | 403–655 | 38–72 | 1,119 / 1,119 | 800 | 570 |
| 11 / 26 | 454–572 | 86–104 | 1,141 / 1,312 | 42 | 6 |
| 83 / 4 | 37–84 | 20–42 | 16 / 124 | 12 | 8 |
| 83 / 26 | 57–91 | 34–49 | 1 / 178 | 0 | 1 |

Every correct-crib fold had zero false equalities. The preset 83-slot mod-four dense oracle qualified 4/32, with 0/32 under the shape-matched control. The full-alphabet dense oracle qualified 0/32 at 83. For a transitive 83-slot orbit, the full-alphabet rank rises to 2,076. With four actions, six disjoint 114-action synthetic training panels and minimum word length three admit at most 228 separate windows, below the 250-word bound for complete folding even if every such window were an independently confirmed return. This bound concerns disjoint windows and full inference. The run took 445.02 seconds. [Short-panel results and rotations](../../results/work/W081/panel_crib_supply.json)

### Matching disjoint training banks on panel and word length

The original rejection sampler produced 714/4,096 valid matched banks at 11 slots with 26 actions and 3,847/4,096 at 83 slots with four actions. This comparison remains UNKNOWN under its original completeness rule. The exact replacement sampler completed all 8,192 matched banks, preserved the original fixed-bank scores and replayed all 114 valid assignments in seven tiny incidence problems. Runtime was 163.08 seconds for the original sampler and 100.12 seconds for the exact sampler.

| Slots / actions | Earliest bank | Disjoint bank | Matched median and range | Matched totals at least as large as disjoint |
| --- | ---: | ---: | --- | ---: |
| 11 / 26 | 11 | 69 | 62, range 39–80 | 25 / 128 |
| 83 / 4 | 5 | 11 | 11, range 9–12 | 85 / 128 |

The apparent advantage over the earliest same-count bank did not clear either matched reference. Matching on panel and length reproduced the advantage without requiring a disjoint schedule. These results concern the conditional sampling comparison and the fixed Rune II source. [Original shortages](../../results/work/W081/disjoint_controls.json) · [Exact matched control](../../results/work/W081/exact_matched_banks.json)

### Explicit products for the primary positives

All four new primary accepts had an explicit product of three to six supplied loop words or their inverses. For example, in seed 2026120308101 the held-out word `3302` at actions 26–29 is the free reduction of training word 1, two copies of the inverse of training word 4, and training word 9. Both endpoint glyphs were synthetic card 5. The receipt gives the other three products and the held-out positions. [Signed-word witnesses](../../results/work/W081/primary_explicit_witnesses.json)

## Limits

The inference assumes a single common reader, known chronological action words, and shared bijective letter actions. Its positive prediction has a proof from the supplied returns. An abstention by the fold leaves equality unresolved unless separate evidence settles it. The fixed-degree countermodels and the supply limits apply to their stated synthetic premises, alphabet sizes and finite banks. The character optimum counts action tokens supplied across all training words. It gives no claim about how the Eye glyphs were produced or about the availability of real cribs.

No plaintext or decryption was produced, no Eye data were opened, and no owner recovery gate was run. After the source-size, crib-quality, fixed-degree, matched-bank and full-orbit checks, the remaining practical bottleneck is independent evidence for the action words or reader. Further seed or width sweeps on the same verse would leave that premise untested, so this item closes on the tested scope.

## Next

- If independently sourced action words and reader assignments become available, freeze their framing and count verified, truly disjoint returns before using the fold. Use small supplied-key controls and the one-deletion rule to measure expected coverage under the stated crib error allowance. Allow 45–60 minutes.

WORK_SUMMARY id=W081 verdict=TOOL readable=no gate=none eye_data=no minutes=36
