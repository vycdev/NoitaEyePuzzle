# W525 — Distinguish contracted words by their neighboring code types (Codex worker, GPT-6, 2026-12-12 08:46:54–2026-12-12 09:43:24 UTC)

## Result

The four graph counts recognized **8 of 32** held word-code packets in each language. The required count was 24.
False calls on doubled consonants and random placement also exceeded the limits in both languages.
Even freely moving the three centroids cannot meet both requirements on these samples.
When sign locations were supplied, repeated contacts distinguished some sources in pooled tests. That evidence did not transfer to reliable anonymous recognition of a single packet.
The Eye comparison stayed closed. Whether the Eyes use word codes or signs for doubles remains unknown.

## Test as fixed before running

I2298-3 proposed spacing. WORK_W501 found too few gaps for the first selection. WORK_W484 pooled anonymous flanks by support stratum for dedicated doubles versus omission and ordinary letters. Targeted searches of notes/IDEAS.md and data/research-map.json also found reciprocal copied paths and overlap graphs, no identical W/D/R graph test. Here all eligible edges contribute without choosing ranks.

Use scripts/work/W501/source.py Book.draw and encode unchanged. K is the English and Finnish Kalevala, I–XVI to name the top six words and six internal double consonants, XVII–L for starts. W contracts those words, D contracts those doubles conditional on matching W's nine-panel special count, R scatters W's special multiset within each panel over ordinary text from W's starts. Shared key, cyclic ordinary homophones, spare for consecutive identical codes. Generate 96 triples per language, 0–63 train, 64–95 held. Python Random seeded by big-endian SHA256 W525|tag|i, tags language for generation and language plus arm for shuffles. Use W501 A (W459 atlas geometry), dropping [0,24) and both legs of all 18 spans, same masks for every arm. Never bridge excluded cells or panels.

Count ordered XY types seen at least twice, unordered pairs with both XY and YX, ordered (X,Y) types giving an intact XYX, and ordered XY types on at least two panels. Standardize each count within packet by 99 N means and population SDs. N uniformly permutes all free sites together per panel rejecting adjacent equality including fixed seams (100000 tries per panel per draw, cap means UNKNOWN). Omit zero SD coordinates from that packet's distances and corresponding centroid averages, omit any dimension lacking a class mean. Compare distances to the three class means by language, strict W win only. Repeat with the same draws and masks reversing every intact run for the graph, independently counting via adjacency matrices including a separate return matrix. Require identical features and calls, ≥24 W calls on W and ≤3 each on D and R of 32 in **each** edition. This is one conjunctive calibration. Failure gives UNCLEAR about the Eyes. No follow-up can authorize E.

Only on success use source.eyes() once and 199 outer N controls, each including E with 99 inner shuffles as above (tags outer index 0, inner indices 0–199). Require both strict W, distance ≤31st smallest held W distance per edition, and inclusive upper plus-one p for each rival distance minus W distance, Holm .05 over four. No key fit or decryption.

### Follow-up 1 — could moving the centroids fix calibration?

Before examining the held vectors, freeze a retrospective ceiling. With four complete coordinates the W decision region is the intersection of two open halfspaces. Allow arbitrary such intersections chosen with all held labels supplied. Bound how many W can be kept at the two false-call limits. Use exactly the stored binary64 z values treated as reals, and independent pair checks if useful. If any z is missing omit this diagnostic for that language. For each k descending from 32 to 24, enumerate halfspaces retaining ≥k W and ask whether two together retain ≥k W and ≤3 per rival. Stop at first feasible k or certify <24. Use supporting planes through four observations, relaxing boundary choices optimistically if needed, report an upper bound only unless a feasible witness is checked. Cap 600 seconds/language per implementation, incomplete UNKNOWN. Test the algorithm on low-dimensional or small finite examples and replay a decisive negative independently. This is a geometric feasibility check on one sample, no refit for use on E.

### Follow-up 1 replay refinement

The floating relaxation excludes 24 in both. The first independent integer check at 24 fractional bits with a global rounding allowance labels millions of incidences uncertain and permits even 32. Keep that loose comparison and repeat the same proof at 36 fractional bits using wider products. The new comparison must exclude 24 in both to count as independent confirmation. The original graph decision stands.

### Follow-up 2 — best possible recognition with the sign class and vowel information

A different question from moving centroids is whether the special sites themselves offer enough neighbor information. W501 bounded spacing, including complete ordered gaps. Freeze an analogous source-level bound on **ordered neighboring types** for Finnish, the edition with few special sites. W501 FI W starts are independent because all nine-panel W totals are admissible under D (verify by census). Compare W with the actual R overwrite law using the same starts. Also compare W with D on the normalized common part of each panel's pre-mask total distribution as in W501 Follow-up 12, to separate placement from rate conditioning. Give an oracle each panel total and, by intact segment, the ordered list of (left,right) contexts of every special site. Types are missing at the segment edge, another special, ordinary vowel or other ordinary letter, using W501's vowels. Merge all six signs and spare. Thus the oracle knows order and neighboring types but no coordinates, aliases or letter names. Run A and complete unjoined panels. Also collapse vowel and consonant together to measure the value of vowel information.

Enumerate W and D from every eligible start. For R count uniform overwrites exactly on the W support conditional on total and raw carrier, multiplying out excluded sites. Use a dynamic count of separated runs of hits and verify on small strings by exhaustive enumeration. Bound optimal randomized W sensitivity against each rival separately at false rate 3/32 by ordering observations by likelihood ratio. Use exact integer polynomial convolution following W501 certificate.py with log2 likelihood bins of width 1/256 and directed bounds, verifying tiny products. An upper bound <.75 rules out that population operating point from the specified observations. A lower bound ≥.75 is opportunity for that binary oracle only. Otherwise unresolved. Compare to a separately computed likelihood test by fresh Monte Carlo for the A vowel case. No packet calibration or target credit.

### Follow-up 2 replay settings

Use 100000 independent nine-panel draws per binary pair, A vowels. Read the verse using W501 audit.separate and reconstruct. Use independent integer sampling of the common-part start bins for D. For R draw sites directly without replacement. Score the exact lower-bound bin rule using the stored accept fraction on the boundary. Compare W frequency to the computed lower value and false calls to ≤3/32 within .007 absolute Monte Carlo tolerance. Seeds FI-mcR and FI-mcD, index 0. No new classifier.

### Follow-up 3 — original D matching and finer sign information

Panel-by-panel common counts can select unusually dense FI W packets. Recompute the W/D optimum on W501's original FI total-matched law, with panel counts and A flanks, both with and without vowel types. Also test counts alone to identify rate leakage. For panel signature frequencies w_i and d_i including the count, Q/P = W(T)/D(T) times the product of d_i/w_i, where W(T), D(T) count all ordered nine-start tuples totaling T. T is observable. Use integer convolution by T and likelihood bin, 1/64 log2 grid (ten rounding operations including the total correction). Verify distribution against direct sampling and independent totals. Report rates at 3/32 as in Follow-up 2.

Separately, give the R comparison the full pre-mask multiset of the six W signs per panel, and the ordered identities of the intact hits, at A, keeping the vowel and no-vowel versions. Equivalent repeated signs use semantic identities before aliasing. R retains that multiset exactly. For k observed identities in order multiply uniform site placement counts by the probability of drawing this list without replacement from that multiset. Use the same exact bound as Follow-up 2. Compare also no observed ordered identities, keeping just the multiset and vowel flanks. Assess finite-text reuse by scoring the frozen lower-bin rule on 100000 fresh pairs from the same finite law, plus reporting how often observed signatures in either half of the source occur in the other (split after XXXIII, require full room within each, both unconditional and conditional on a free hit). This is an upper comparison with supplied labels, no anonymous detector claim.

### Follow-up 4 — transfer across disjoint verse, richer anonymous graphs and supplied types

The Finnish oracle can rely on exact reuse of finite verse and knows the special class. Test transfer in both languages on **different runos**. I–XVI still define codes. Use XVII–XXXIII for 4096 training and 1024 calibration triples, XXXIV–L for 2048 evaluation triples. Require 136 words of room within each split. A preflight found identical alphabet sizes across halves and D matching acceptance of .602/.417 EN and 1/1 FI. Keep W501 generation and total matching. SHA tags language+transfer, indices 0–7167. On held W add a contrast T from W501 matched.twin (same free segment multiset and ordinary order, special labels shuffled and interleaved legally, language+twin tag). T is a placement diagnostic only. This trial uses A and the same no-join rule.

Compare eight representations fixed here. (1) Sorted frequency summaries as a nuisance baseline. (2) Four original z scores with 99 N, zero for constants. (3) Richer hidden graph including (1–2), distributions over nodes of in/out diversity, repeated edges, panel spread, reciprocal, return, two-step and neighbor-degree/repetition summaries, degree mixing and closed walks. (4) Same graph with the seven special ranks **marked**, pooling their incident edge statistics separately. (5–7) Ordered semantic flanks compressed to a count vector of left/right pairs for each special site using ordinary/special, vowel/consonant/special, or distinct ordinary letters/special, with missing allowed. Use additive log likelihoods from training counts with half-count smoothing per cell, plus count. Merge special identities. (8) Graph plus marked ranks and letter flank scores. T keeps ordinary alias-to-letter mapping. Evaluate symmetry of the graph features by reversing the runs on a replay sample. Validate the four counts against the Python implementation and flank statistics against semantic strings. Replay test decisions independently.

Train two regularized linear discriminants per representation and edition, W vs each rival, pooled within-class covariance plus 0.1 times its diagonal, constant columns removed. Orient toward W. Require both scores to exceed their respective calibration rival 90.625th percentiles (928th of 1024, strict). Count W calls on W,D,R,T. A transferable diagnostic must hit ≥1536/2048 W and ≤192/2048 D,R in both languages. A placement-specific one must also call ≤192 T. Report individual ROC areas against D and R to separate transfer bias from ranking. No tuning on evaluation, no p-value selection or Eye permission. Two extra diagnostic fits on R vs W and D vs W alone are just the constituent scores. A capped twin or matched draw makes that series incomplete.

### Follow-up 5 — why does the return count vanish?

All 384 W/D packets (including training) had zero XYX types, versus 28 EN and 1 FI total R types. Freeze an exact structural check. Enumerate all W,D,R ordinary streams for windows with three consecutive identical ordinary letters. An ordinary X can return at lag two only on such a triple with a two-slot pool. Overwriting cannot create an ordinary triple. For special endpoints evaluate the spare rule from panel start, including consecutive spare-producing pairs. Compute the exact probability of at least one A return on W,D under total conditioning and shared random pool assignment. Compare full panels. For R bound the packet event from same-digit endpoints (first two inclusion-exclusion terms or exact), accounting separately for spare and ordinary exceptions. Check direct simulation on fresh samples and tiny exhaustive cases. This tests the raw count. A z coordinate can still vary with its N distribution at raw zero.

### Follow-up 5 replay settings

Generate 32768 fresh matched triples per language, tags language+return, case 0–32767. Compare any XYX found by scanning actual emitted labels on A and full panels to the analytic interval expanded by five binomial standard errors (use maximum variance on the interval, plus 2/N for rare events). These are implementation checks. No target test.

### Follow-up 6 — learn the neighboring types from the anonymous graph

A marked graph improved transfer substantially over pooled hidden statistics. Can a detector infer node types jointly from their contacts? Freeze one supervised message-passing network per edition, with no supplied marks at prediction, plus two ablations (degree-only and marked). Train on Follow-up 4 training and use its calibration section. Generate a fresh 2048 evaluation quadruples on the later half with W501 matching and 2048 with W501 matched.draw common per-panel counts. For common counts use w,d as drawn, R overwrites on W raw starts, T as before. Both use cyclic encode and A. Use tags language+net or language+common for generation, append T for the twin. These are fresh draws on the same held text, not a new text holdout. Add paired legal N controls on the original-law evaluation W (language+netN). No parameter selection by held result.

Use 12 hidden units, two rounds of directed mean neighbor messages with separate incoming and outgoing matrices, local degree, recurrence and panel summaries, tanh and sum pooling, a three-way output. Auxiliary node loss predicts vowel, other ordinary, special using training labels only. Degree-only uses free frequency and panel support, no edges or marks. Marked gives membership in the seven reserved ranks. Use three fixed initializations, average logits. Adam 12 epochs, mixed batches of 48, learning rate .003. Cap 1500 seconds per edition for training/evaluation. A cap is UNKNOWN. Freeze function details in code before runs. Check analytic gradients by central differences on tiny samples, node relabeling by an independent score pass, and ensemble decisions by replay of final weights. Use same pairwise quantiles, marginal ROC, 1536/192 bars on each law and both languages as Follow-up 4. For node recovery take seven highest mean posterior special ranks (include spare and unseen ranks, numeric ties), report mean overlap and fraction of visible special sites covered on W. Compare W calls and margins against T and N controls. N is an out-of-distribution diagnostic. Only a hidden result passing both laws including T and both languages would support anonymous placement recognition. No change to failed primary.

### Follow-up 7 — matched geometry and a carrier-preserving null

As a second interpretation of matched masks, take the mirror image of each panel's A mask **within the suffix starting at 24**, keeping the token sequence in place. This preserves run widths and hole widths, reverses their order and changes which edges can be seen. Pair the same 96 triples with these masks. Repeat the original z calibration with 99 legal N per packet, counts checked also after graph reversal. Same split and cuts. This is sensitivity to position, not a second primary.

Test whether a diluted local effect can still be measured across packets. Freeze a randomization reference preserving each free run's ordinary subsequence, excluded cells and special rank multiset including spare. Independently permute and legally interleave the special ranks uniformly into the free run, as in T, rejecting adjacent matches including seams. For both masks test pooled W minus D and W minus R raw count differences, separately by language and feature, against 4999 draws of that entire contrast from the randomized carriers (independent conditional placements per packet). Inclusive two-sided absolute deviations from the all-5000 center, Holm .05 over 2 masks × 2 languages × 2 rivals × 4 coordinates = 32 comparisons. Verify by the two graph implementations and independent tail recount. These tests are conditional on this simultaneous random allocation law. A rejection can come entirely from the rival. Break down the shift by arm descriptively. A pooled effect cannot establish single-packet power. RNG and cap in placement.cpp frozen before running. No E.

### Follow-up 8 — train directly against relocation and split its two effects

In the EN graph test an anonymous network called 1078 relocation twins W, versus two N. Training against R could reward carrier recognition alone. Fix one final synthetic stress test before running. Train directly on W,D,T instead of W,D,R with the same disjoint text halves, original total matching, cyclic key, A mask, two-hop architecture, 4096 training and 1024 calibration triples from the earlier half. Keep the hidden and marked versions, two fixed initializations each, 12 epochs, same loss and thresholds. Generate new triples with SHA tags language+direct and indices 0–7167. On the 2048 later-half evaluations also include R, I (shuffle just the identities at special sites within each segment), and J (reposition the special subsequence in its original order, interleaving it with the unchanged ordinary subsequence). For I,J,T reject adjacent equals including seams, 100000 tries per run, seeds append I,J,T. Keep fixed cells. T does both operations as in Follow-up 4. Evaluate a paired alias control using independent legal ordinary choices on the **same semantic sequences and code assignments** as the evaluation triples, seed append iid to the direct and relocation tags. Check equal ordinary subsequences and exact segment histograms on all twins.

Require ≥1536 W and ≤192 D,T per edition on cyclic and independent controls for robust transfer. Report R,I,J separately. Bound possible W minus I, W minus J and W minus T calls for any deterministic detector by counting non-identical pairs. Check whether split effects are learnable **at paired ranking level** even when absolute thresholds fail, using W vs T logit differences on corresponding W and twin, dropping ties. Test only exchange under joint random assignment of the two placement labels conditional on each carrier and unordered pair. Use exact one-sided binomial tails for wins with Holm .05 over 2 languages × 2 alias modes × 2 mark settings × 3 twin kinds = 24 comparisons. A rejection is about those synthetic pair laws only. The same relabeling and inference checks apply. Cap each training run at 1500 seconds. No further detector selection.

### Follow-up 9 — which edges account for the pooled differences?

Follow-up 7 moves signs and changes which ordinary edges survive. Attribute the original A effects on repeated, reciprocal and cross-panel types separately to ordinary–ordinary, ordinary–special in either direction and special–special contacts, on all 96 primary triples per language. Use the same T law with an independent 4999 draws. As a stronger control hold each segment's leading and trailing special runs fixed, freeze every interior special block intact, and uniformly inject the distinguishable blocks into distinct gaps in the ordinary sequence. This preserves every special–special contact, the count of ordinary breaks and the segment ends. Verify that consecutive ordinary ranks after deleting specials differ, making every injection legal. For this control calculate conditional expectations of all three statistics by finite counting, cross-check by exhaustive tiny injections and 4999 independent full draws. No threshold or inference for an individual packet.

For a new pooled comparison under block injection use the exact expected center, absolute two-sided inclusive deviations of W−D and W−R, plus one over 5000. Holm .05 over 2 languages × 2 rivals × 3 graph statistics × 2 nonconstant edge classes = 24 tests. Verify graph counts independently. Use T only for descriptive decomposition, including its special–special component. This attribution is exploratory given Follow-up 7, with no independent replication claim.

### Follow-up 10 — independent proof check for the close .732 bound

The sharp FI supplied-identity endpoint is within two percentage points of .75. Independently bound W sensitivity against R on A using the **same** inventory, ordered identities and neighboring types. Reparse the words, count matches one hit at a time (adjacent or separated), and aggregate fresh integer P and Q masses. Do not use the run-prefix implementation or W501 certificate functions. Use the dual inequality sensitivity ≤ 2 × (3/32) + E_W max(1−2Q/P,0). Round Q/P products downward after each panel on a 9-bit binary significand grid. Charge discarded extreme state masses full sensitivity. Validate by brute force for small placements and compare panel supports to the first implementation. Require an upper bound <.75 to independently confirm the conclusion. Cap 900 seconds, incomplete UNKNOWN. No new classifier or new data.

### Follow-up 11 — separate identity from location on fresh triples

The only repeated-edge attribution common to EN and FI in Follow-up 9 was a larger D than W excess on contacts with exactly one special. That comparison moved blocks. Test **which sign** independently of **where signs occur**, with no new classifier. Generate 256 fresh W,D,R triples per language and matching law on the later half XXXIV–L. Use W501 total matching and, separately, common per-panel counts as in Follow-up 6. Fresh draws can reuse source passages. Keep the cyclic key and A. SHA tags language+identity and language+identityCommon. Freeze a single feature, number of distinct repeated directed contacts with exactly one marked endpoint. Randomize (a) intact interior blocks as before, (b) observed special ranks only, including spare, on fixed free special sites together across all panels, (c) as b but within each panel separately. Uniform permutations with rejection of any adjacent equals including seams, 100000 tries per draw or UNKNOWN. Preserve excluded cells throughout. Test D−W and W−R excess relative to each randomized contrast, inclusive upper plus-one over 1999 simultaneous independent randomizations per arm. Holm .05 over 2 languages × 2 laws × 3 controls × 2 contrasts. Report observed counts, centered shifts, and number of packets with any possible change under within-panel identity shuffling (upper bound from two distinct marks in a panel). Independently recount the original and randomized features. No Eye or single-packet inference. This is the last source contrast.

### Follow-up 12 — definition check on the primary replay

“Distinct length-two returns” may refer to the pooled adjacency graph instead of intact XYX. For reproducibility, report the fixed calibration under the following readings, without choosing a winner or altering the primary definition. On binary adjacency B, count (i) the trace of B², which counts ordered walks and is exactly twice the reciprocal feature, or (ii) the number of positive diagonal entries of B², which counts distinct returning vertices. Also count (iii) distinct centers Y of actual consecutive XYX, deduplicating on Y rather than ordered (X,Y). Reconstruct the **same** 57,024 N draws and compare to their recorded reciprocal and return moments. Same split, thresholds and other columns. No new source or inferential contrast, model selection or target permission.

### Follow-up audit — multiple comparisons

As a final reporting check, before combining the receipts, apply Holm .05 once across all 104 exploratory p-values in Follow-ups 7, 8, 9 and 11. Use exact ranks and integer tails. Keep the four local menus and main calibration unchanged. This check is conservative across the listed tests and does not undo adaptive choices of later questions.

## What was run

Run from the root with system Python 3.9.6, standard library only and Apple clang++ at C++17 -O3. The shell had no python command, and python3 lacked NumPy. No installation was needed. All new scripts are in scripts/work/W525. Use `sh scripts/work/W525/run.sh` for serial regeneration. The bulk-file SHA-256 and size manifest is `results/work/W525/manifest.json`. The output directory also holds the compact receipts named below. All durations below are per-process elapsed seconds and can overlap. No Eye data file was opened. Inputs were the two W501 reference texts and the W459 allowlisted ATLAS.json geometry. The retrospective geometry reads only W525 primary.json. Synthetic evaluation here is a fixed split with reproducible labels, without any external custody or blind key-recovery claim.

| Scripts | Work | Seconds |
|---|---|---:|
| screen525.py | 576 observations, 57,024 legal shuffles, all reversed and recounted | 198.0 |
| verify.py | independent source, mask, carrier, shuffle and held-decision replay | 157.2 |
| geometry.py with planes.cpp and integer.cpp | 3,321,960 candidate boundaries per edition per pass | 7.9 floating, 28.1 fine integer |
| flanks.py with overwrite.cpp, sample.py | FI likelihood envelopes, tiny checks and 200,000 paired simulations | 95.8 + 36.6 |
| joint.py | original D law and 300,000 paired simulations | 35.0 |
| names.py | three finer R comparisons and 300,000 paired simulations | 190.5 |
| transfer.py, graph.cpp, fit.cpp, evaluate.py | 47,104 packets, 4,663,296 legal shuffles, eight representations | 87.6 + 290.7 + 8.3 + about 12 |
| returns.py | four nine-panel laws, finite checks | 73.5 |

## Results

### Fixed calibration

The mask leaves 448 of 1,027 positions in 19 runs, 429 directed edge occurrences and 411 possible intact triples. No zero-variance drop occurred. Every count agreed with the reverse matrix pass, including all shuffles. Two-pass SDs and the discriminant form of squared distance also agreed. The held table gives mean raw counts in test order, then numbers assigned to each class.

| Language | Actual | Repeated | Reciprocal | XYX | Cross-panel | Called W | D | R |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| EN | W | 54.09 | 27.84 | 0 | 48.63 | 8 | 13 | 11 |
| EN | D | 63.69 | 29.66 | 0 | 59.19 | 4 | 25 | 3 |
| EN | R | 52.34 | 29.28 | .375 | 47.41 | 8 | 5 | 19 |
| FI | W | 43.78 | 26.13 | 0 | 39.38 | 8 | 12 | 12 |
| FI | D | 41.34 | 26.34 | 0 | 37.38 | 14 | 3 | 15 |
| FI | R | 42.25 | 26.59 | .031 | 38.22 | 13 | 10 | 9 |

The recalculation in verify.py separately extracted both word lists, rebuilt the conditioned draw tables, cycled per-letter iterators and matched every carrier byte and reserved set. Using masks rebuilt from the 18 span pairs, it made 770,942 EN and 559,292 FI panel permutation attempts, including rejections. All raw observations, 99-draw sums and sums of squares, standardized values (within 1e−12) and individual held W decisions agreed with primary.json.

Both hit counts and all four false counts fail. The W radii were 3.775 EN and 3.769 FI. The conditional 199-shuffle Eye family remained closed. No selected output or plaintext exists.

### Follow-up 1 — a finite impossibility for centroid rules

**Even with all held labels given, any two halfspaces together keep at most 23 of 32 W at both false-call limits, in each edition.** No claim that 23 is attainable. All dimensions were available. Squaring distances cancels the observation norm, so each W-vs-rival decision is a halfspace. Allowing two arbitrary halfspaces relaxes the centroid restriction.

Here is why looking at boundaries through four points suffices. For a finite strict classification, move the threshold slightly to put any ties strictly outside while preserving every inclusion. Lift each point to (z,1), and sign its row by the desired side. The closed cone of compatible coefficients has nonempty interior and is pointed because the rows span dimension five (nonzero determinants checked). An extreme ray has four independent active rows. Either orientation of their common plane is enumerated. On the boundary we grant every W and reject every rival, even if those choices are mutually inconsistent. Thus any feasible classification has an at-least-as-good representative in this list. Filtering out masks rejecting more than eight W is safe for intersections.

The floating pass allowed every determinant within 1e−6 of zero to be ambiguous. With coordinates bounded by 16, 24 products each bounded by 32⁴ and at most 32 binary64 rounding steps per path give error below that allowance. The integer replay uses pair minors and scaled coordinates rounded to 36 fractional bits. Each difference errs by ≤1 scaled unit. For maximum absolute rounded coordinate M, telescoping each product bounds determinant error by 96(2M+1)³. The four final products use separate high and low parts with 48 low bits discarded, allowing five more shifted units. The largest held magnitude is 8.713 rounded up, so the bound fits signed 128-bit arithmetic. Uncertain incidences beyond the four defining points were 255/440 EN/FI floating, 1705/1235 integer. The earlier 24-bit allowance gave 6,752,525/5,209,400 and was inconclusive.

A pair must jointly reject ≥58 controls, ≥29 of each kind. Sorting by total rejections left 363,725,324 EN and 2,430,071 FI candidate pairs at 24 hits. Independently bucketing by the two rival counts checked 475,712,717 and 7,013,753 with duplicates and looser rounding. Neither found a pair. A second compilation with integer overflow traps reproduced every fine count in 43.9 seconds including toy checks. Both procedures agree with all 20 exact toy optima on 18-point moment curves, where the possible partitions have at most four sign changes by the polynomial root bound and every such partition is realizable.

### Follow-ups 2–3 — what perfect knowledge of sign membership buys in Finnish

For each of 47,947 starts and each panel width, encode a run of adjacent specials by its length and its two outside flanks. This losslessly encodes the specified ordered flank list, including direction and segment identity. For R, work with the raw uncontracted carrier at the same word start. For every run prefix count ways ending before the next start with ≥1 separating position. Check both outside flanks, using missing at segment ends. Multiply by choose(excluded cells, remaining signs) and divide by choose(panel width, panel total). The C++ prefix counter matched 2,796,200 tiny raw/placement/mask cases. Ordered signs add the product of falling factorials for observed counts divided by the falling factorial for the total. Full multiset versions condition on the exact sorted semantic panel inventory.

Let P denote W and Q the specified rival. On P's support, spending Q mass on the lowest Q/P first maximizes sensitivity for any fixed false rate, allowing randomization on the last tie. Zero ratios have zero cost. Round log2(Q/P) down to the bin before adding across panels, shift by the number of rounded factors for the other endpoint. W501 certificate.py supplies exact integer power comparisons, packed decimal convolution and directed root bounds. Round the final ratio outward in units of 2⁻⁶⁴. Artificially lower costs give an upper bound and higher costs give an attainable lower bound. Products were checked against direct enumeration on a tiny nine-factor law. Rational endpoints for the nontrivial cuts are in oracle.json, joint.json and names.json.

All totals 0–71 needed by FI W are admitted by D. This makes the W and R panel laws independent across panels. For original D, joint.py additionally convolves by total T using a stride wider than the full log-bin range. It applies the total correction in Follow-up 3 and checks the resulting start counts against W501's suffix DP. The common-count comparison instead samples the normalized pointwise minimum of the two panel count distributions, then samples starts conditional on that count in each arm.

| Mask and information | Rival | Optimal W sensitivity at false rate 3/32, rounded |
|---|---|---:|
| A, totals alone | original D | .235–.252 |
| A, ordinary merged | original D | .456–.469 |
| A, vowels distinguished | original D | .972–.976 |
| A, ordinary merged | common-count D | .827–.829 |
| A, vowels distinguished | common-count D | .9999968–.9999971 |
| Full, ordinary merged / vowels | common-count D | .989 / 1 |
| A, ordinary merged | R | .376–.379 |
| A, vowels distinguished | R | .527–.532 |
| Full, ordinary merged / vowels | R | .635–.637 / .849–.852 |
| A, panel sign multiset and vowels | R | .694–.699 |
| A, multiset and ordered sign identities, ordinary merged | R | .520–.524 |
| A, multiset and ordered sign identities plus vowels | R | .728–.732 |

A and full comparisons include panel totals. In the last row even supplying each sign identity leaves the exact upper endpoint .731980 below .75. This bounds only these observations. The raw anonymous graph also sees ordinary contacts and alias behavior. The two information sets are different. The high common-count D result drops sharply without vowels under original matching. The matched source law matters.

The 100,000-pair checks of the conservative bin rules gave W hits / false calls of 52,755 / 9,231 and 100,000 / 9,214 for A vowels against R and common D. For original D, counts, merged and vowels gave 23,384 / 8,742, 45,723 / 8,748 and 97,217 / 8,828. The last three R rows gave 69,485 / 8,940, 52,114 / 9,346 and 72,620 / 9,237. All passed the tolerance. For the strongest R observations, signature overlap from the first source half to the second was 96.2% overall but 82.8% with any visible sign. In reverse it was 92.7% and 72.0%. The exact finite-source classifier can exploit passage-specific information.

### Follow-up 4 — transfer and carrier controls

The table gives simultaneous W calls on each of 2048 packets per arm. T preserves ordinary order, the special and ordinary rank multisets in each free segment, and all excluded cells. It directly tests relocation. The two AUCs measure ranking against D and R separately, giving half credit for ties.

| Inputs | EN W/D/R/T | EN AUC D/R | FI W/D/R/T | FI AUC D/R |
|---|---|---|---|---|
| Frequency | 315/5/117/315 | .796/.670 | 61/16/52/61 | .700/.535 |
| Four z | 36/5/19/23 | .827/.675 | 190/170/148/161 | .547/.525 |
| Hidden graph | 1166/16/208/784 | .994/.865 | 184/36/126/156 | .809/.561 |
| Marked graph | 1851/5/175/494 | 1.000/.971 | 939/39/134/219 | .926/.811 |
| Generic flanks | 925/0/143/119 | .985/.819 | 934/30/106/205 | .836/.805 |
| Vowel flanks | 1994/0/185/146 | 1.000/.989 | 1036/0/142/187 | .994/.859 |
| Letter flanks | 2048/0/138/305 | 1.000/1.000 | 1439/0/150/279 | .996/.930 |
| Combined | 2048/0/165/505 | 1.000/1.000 | 1445/7/142/248 | .995/.934 |

AUCs rounded to 1 can include errors. The English vowel positive control clears all cuts. No method clears both languages. In particular English hidden graph ranking against D survives, but its 784 calls on relocation twins weaken a placement interpretation. The two score thresholds are calibrated separately, so a good W vs D ranking does not guarantee many joint W calls. Reversal and Python checks cover 184 packets per edition. All evaluation and calibration scores and thresholds were replayed. Maximum matching tries were 13/1, twin tries 5/2, N tries 477/200 EN/FI. The fresh halves have a different FI frequency profile from the full book, so the population bounds above do not transfer to them.

### Follow-up 5 — exact sources of XYX

An ordinary rank can recur after two steps only when all three semantic letters are identical and its pool has size two. Every Finnish pool has size ≥3. In English, eight of 28 letters get two ranks. For each fixed subset of ordinary triple letters receiving two slots, count valid starts by panel and total with no eligible triple and no special return. Weight the subset by its exact hypergeometric probability, once for the shared key. The spare alternates with the main sign in an identical run, so scan special endpoints by parity from the panel start. Convolve by total and apply the same W acceptance and D conditioning as before.

For R, at an intact triple let E mean equal semantic special endpoints. Its probability is the sum of the six falling factorials of order two divided by the falling factorial for panel width. Count also ordinary return events surviving all overwrites. Their union has the usual sum and sum-minus-pairwise-intersections bounds. Two E events two steps apart require three identical signs. Disjoint endpoint pairs require two equalities, possibly on one sign. An ordinary event requires all its sites avoided, so intersections use the combined set of required untouched positions. To cover the spare, subtract the probability that the preceding site also has the endpoint sign wherever possible. For an extra match of two spares add the probability of equal pairs at the preceding and current sites, and the next two sites. Clamp per panel before convolving. The tiny exhaustive checks covered 37,908 cases.

| Language, mask | W probability | D probability | R interval | W/D/R positives in 32,768 fresh triples |
|---|---:|---:|---:|---|
| EN A | .01907 | .00266 | .24493–.25830 | 646/84/8137 |
| EN full | .04526 | .00711 | .49956–.53018 | 1541/236/16512 |
| FI A | 0 | .00221 | .00574–.00581 | 0/76/196 |
| FI full | 0 | .00516 | .01401–.01419 | 0/182/469 |

simulate.py took 473.3 seconds. All 12 comparisons met the predeclared tolerance. This explains why a raw zero means little against either W or D and why forbidding immediate repeats alone gives a weak null for this particular feature. A raw zero can have different z scores across packets.

### Follow-up 6 — anonymous neighbor learning

netdata.py generated the later-half controls in 37.1/39.1 seconds. net.cpp uses the frequency and number of occupied panels at each node, optionally adding the two neighbor counts, two repeated-edge counts, reciprocal degree, distinct returns and two cross-panel degrees. Marking adds a flag for membership in the seven reserved ranks. Each round concatenates the current state and the two means over incoming and outgoing contacts including multiplicity. A three-class head reads the sum divided by ten. The loss is packet cross-entropy plus mean node cross-entropy. Initial weights are uniform on [−.3,.3), using mt19937_64 seeded at 525000 plus 100 for FI, 10 times the mode index and the replicate index. Finite differences check every thirteenth parameter at initialization per mode. Reconstructed neighbor lists after the node permutation i ↦ 17i+11 mod 83 gave identical probabilities and logits within 1e−9 for every scored packet, model and initialization. netgrade.py uses the two separate W logit differences and checks both forms of the decisions. Training, evaluation and weight replay took 498.0/496.6 seconds.

| Language, input | W/D/R/T/N, original law | W/D/R/T, common counts | Visible W sign recall original / common |
|---|---|---|---|
| EN frequency | 352/10/131/352/352 | 213/34/143/213 | .198 / .250 |
| EN hidden | 1368/11/215/1078/2 | 1060/44/466/935 | .185 / .386 |
| EN marked | 1991/0/167/518/107 | 1966/11/960/1310 | 1 / 1 |
| FI frequency | 47/10/26/47/47 | 26/5/15/26 | .001 / .001 |
| FI hidden | 250/28/142/202/42 | 359/9/114/244 | .017 / .008 |
| FI marked | 607/0/157/202/1 | 1106/0/139/290 | 1 / 1 |

Every denominator is 2048 packets. Site recall is pooled over visible W sites. On original W the seven ranks with the highest estimated probability of being special matched 1.80 actual reserved ranks in EN and 2.65 in FI on average. The rank measure includes unused signs. In FI the selected ranks covered only 117/6700 visible sign occurrences. Marked recall is a supplied-input check. The hidden EN margin (smaller difference above its own cut) averaged .419 on W, −.007 on T and −10.144 on N. FI corresponding means were −.537, −.588 and −.256. N can behave very differently from targeted relocation. Neither hidden graph passes.

### Follow-up 7 — matched geometry and pooled tests

placement.py and placement.cpp took 82.8 seconds in the native loop. The SHA streams for planting are the primary ones. Native generators use mt19937_64 with seeds 52501/52502 in graph.cpp, 525700 + twice the mirror flag + language index here, 525900 + language index in blocks.cpp and 5251100 + matching cell index in identity.cpp. EN precedes FI and original precedes common. The 99-shuffle mirrored calibration called W on 7/6/2 of 32 EN W/D/R and 16/12/16 FI. Every one of 5,760,000 pooled packet evaluations plus 57,600 mirrored calibration evaluations had a reverse matrix recount. Maximum T/N tries were 13/182. T holds ordinary order fixed, so the extra comparison is about reallocating the special ranks. The conditional null does not imply W, D or R is generated by that process.

Eleven of 32 contrasts rejected the simultaneous independent interleaving reference after Holm correction, all English. Both geometries had W−D shifts on repeated edges, reciprocal pairs and cross-panel edges, and W−R shifts on repeated and cross-panel edges. All adjusted p=.0064 except mirrored W−R cross-panel (.0138). Mirrored W−R returns also passed (.0308). On A the observed repeated-edge totals minus relocation means were +258.0 W, +583.9 D and +105.1 R across 96 packets. The strongest component was D. This population contrast does not supply an anonymous W detector. The exact pooled rows and all adjusted ranks are in placement.json.

### Follow-up 8 — direct relocation test

direct.py took 94.0/77.1 seconds to draw the two editions, net.cpp in direct mode took 216.2/179.5 seconds and directgrade.py took 5.2 seconds. The independent-alias control redraws ordinary emissions within the same rank pools except for the previous emitted rank (66 before a panel). No key, special positions or semantic letters change. It uses the cyclic model's thresholds unchanged. Maximum twin tries were 1248 EN and 511 FI. All histogram and ordinary subsequence checks passed. The cohort has 2048 later-half quadruples per edition, each also scored with the I and J changes and with independent aliases. T varies both sign placement and identity, I only identity, J only placement.

| Language, input, aliases | W/D/T calls | I/J/R calls | W wins / nonties vs T | vs I | vs J |
|---|---|---|---|---|---|
| EN hidden cyclic | 599/109/168 | 580/167/358 | 1899/2048 | 1097/2028 | 1867/2048 |
| EN hidden independent | 3/1/1 | 2/0/2 | 1615/2048 | 1000/2021 | 1644/2048 |
| EN marked cyclic | 1985/0/182 | 1982/198/213 | 2018/2048 | 886/2027 | 2022/2048 |
| EN marked independent | 1865/0/148 | 1878/135/168 | 2020/2048 | 848/2022 | 2021/2048 |
| FI hidden cyclic | 220/10/162 | 226/153/121 | 1255/1898 | 328/708 | 1247/1896 |
| FI hidden independent | 258/79/208 | 254/193/179 | 1215/1890 | 344/704 | 1172/1889 |
| FI marked cyclic | 668/1/210 | 682/217/166 | 1535/1898 | 296/663 | 1525/1896 |
| FI marked independent | 860/17/353 | 861/363/286 | 1494/1890 | 321/689 | 1507/1889 |

All 16 T and J paired comparisons passed Holm 24 (largest adjusted p below 5×10⁻²⁵). Only EN hidden cyclic passed against I (adjusted .000987 rounded up). Two integer summations of the exact binomial tails agreed. This is a paired assignment diagnostic. In particular, even 1899/2048 paired wins yielded only 599 standalone W calls. There is substantial variation between carriers. The EN supplied indicator worked on both alias modes against D and T, but FI failed. For FI cyclic I, 1262 packets stayed identical, giving at most 786 excess W calls for **any** detector on those pairs. The desired gap is 1344. FI independent I left 1253 unchanged. Identity changes were possible much more often in English (only 19/26 unchanged cyclic/independent). Exact equality and prediction ties are separate in direct.json.

### Follow-up 9 — which contacts move?

blocks.py took 28.0 seconds, blocks.cpp 62.1 and blocktest.py 3.0. All 576 primary packets preserve unequal successive ordinary ranks after deleting specials in each run, as required by cyclic aliasing. The toy check initially included noncyclic examples violating that premise. Restricting to its stated domain gave 4736 valid tiny examples with 37,984 enumerated injections. All matched the exact expectations. Every one of 5,760,000 observed or resampled graph evaluations was checked again in reverse. The largest discrepancy between a simulated and exact mean was 2.03 Monte Carlo standard errors, rounded up.

For H gaps and b interior special blocks, an ordinary directed edge survives at its unoccupied gaps. The H−b survivors are a uniform subset. For an ordinary-to-special edge, the placements of blocks starting with the desired sign are also a uniform subset. Reverse the argument for the other direction. Hypergeometric masses at zero and one suffice for repeated edges. Combine these masses over segments and then combine panel presence for the cross-panel statistic. For reciprocal pairs use inclusion-exclusion from the two absence probabilities and joint absence. In the mixed case the slots after and before a given ordinary rank are disjoint. Place blocks with both required ends avoiding both sets, then sum over how many first-only blocks use slots before the ordinary rank. Last-only blocks must avoid those remaining before it. Fixed leading and trailing contacts are added deterministically.

Repeated-edge totals on A, observed minus exact block-injection means across 96 packets, are below. Signs denote excesses, with one column per graph component.

| Arm | Ordinary contacts | One special endpoint | Two special endpoints |
|---|---:|---:|---:|
| EN W | +146.98 | +69.39 | 0 |
| EN D | +36.21 | +541.19 | 0 |
| EN R | +91.93 | +6.55 | 0 |
| FI W | +8.10 | +1.91 | 0 |
| FI D | +21.94 | +10.85 | 0 |
| FI R | +13.83 | −.21 | 0 |

All two-special components are fixed by design. Under unrestricted T the EN W excess instead splits into +177.87, +40.13, +40.17. Of 24 two-sided block contrasts, eight passed Holm. EN W−D passed for ordinary repeated and cross-panel types and all three mixed types (.0048). EN W−R passed for mixed repeated types (.0076). FI W−D passed for mixed repeated and cross-panel types (.0076). In FI the observed mixed repeated totals were just 4 W, 14 D and 3 R. Supplying the sign class exposes this contrast, but there is little support per packet. See blockExact.json for rational expectations and blocktest.json for all tests.

### Follow-up 10 — second FI identity bound

dual.py took 153.5 seconds. It matched 87,380 tiny placements and the nine signature support sizes (1003–2230). For each raw candidate and requested visible hit, the count at a site is the sum of preceding placements ending at least two positions earlier, or just the immediately preceding count for touching hits. Only allowable flank types contribute. Remaining distinct copies are injected into excluded sites. This computes Q on W support without the first program's run tables.

If a decision function g is in [0,1] and E_Q g ≤ 3/32, then E_P g ≤ 6/32 + E_P max(1−2Q/P,0). This follows by splitting off 2Q and dropping negative contributions, including any mass outside P support. dual.py rounds products downward with integer arithmetic, giving only smaller savings in the equivalent expression 19/16 − E_P min(1,2Q/P). It gives no saving for discarded states. The independent upper bound is **.73217428**. This confirms the .75 comparison without relying on packed decimal convolution or choosing an optimal threshold.

### Follow-up 11 — fixed locations versus fixed blocks

identity.py generated 1024 new triples in 9.9 seconds. identity.cpp took 74.2 seconds for 18,432,000 packet evaluations with two counts each, maximum 131 tries. The table gives raw mixed repeated types, then the D−W excess above each conditional mean, pooling 256 packets per arm. Parentheses are Holm-adjusted upper tails in the 24-test menu.

| Edition, match | W/D/R totals | Move blocks | Permute signs globally | Permute signs within panel |
|---|---|---:|---:|---:|
| EN total | 682/2397/604 | +1348.57 (.012) | +431.96 (.012) | +342.24 (.012) |
| EN common | 186/431/142 | +242.86 (.012) | +70.74 (.012) | +43.54 (.012) |
| FI total | 15/38/10 | +15.20 (.026) | −1.61 (1) | +1.07 (1) |
| FI common | 85/203/50 | +76.44 (.012) | +4.77 (1) | +3.40 (1) |

For W−R, moving blocks passed in EN total/common and FI common (.012/.014/.012). Only FI common passed both fixed-location controls (.012 global, .026 panel). For FI total just 129 W, 87 D and 127 R packets even had two different free marks on one panel, versus 232/226/242 on common counts. EN opportunities were 256/256/256 and 243/240/244. The conditional references are distinct. See the combined correction below for sensitivity to the size of the menu. These shifts cannot simply be subtracted to partition a causal effect. Repeated contacts with supplied signs are sensitive to placement in both languages and to identity under some source laws. The held anonymous rule failed.

### Follow-up 12 — alternate meanings of return

definitions.py took 87.1 seconds to replay the same draws with outgoing and incoming bit sets. All reciprocal and consecutive return moments agreed. Counting the trace of the squared binary adjacency matrix simply doubles the reciprocal count before standardization. That effectively weights reciprocity twice, giving W calls on W/D/R of 10/7/9 EN and 13/18/15 FI. Counting positive diagonal entries instead gave 9/3/10 EN and 12/16/15 FI. Counting distinct centers of consecutive returns recovered the primary call counts. No definition passed.

### Combined exploratory correction

menus.py verified the four local Holm adjustments by exact fractions. With one family of 104 comparisons, the numbers remaining below .05 were 10/32, 17/24, 8/24 and 10/24 in Follow-ups 7, 8, 9 and 11. In particular the fresh block D−W effect in FI under original total matching moved from adjusted .026 to .114. It stayed below .05 on FI common counts and both EN laws (.035). Fixed-location identity shuffling retained a D−W difference in English under both laws, with no corresponding Finnish finding. These are exploratory conditional contrasts on synthetic data. Combining the menus cannot turn the reused texts or post-calibration questions into independent validation.

### Independent inference and artifact checks

nochart.cpp reloaded the saved weights and reconstructed node features directly from the masked labels in 102.8 seconds. It skipped the entire key chart for the two anonymous modes and used only the supplied special flag for marked inference. It did not receive target classes. The 239,616 calibration and evaluation records across the ten fitted ensembles included 141,312 anonymous records. Maximum absolute logit difference was below 5×10⁻¹⁴. Recomputing both thresholds in every ensemble changed zero decisions. This checks that the reporting path's knowledge of the synthetic labels did not supply the anonymous predictions.

The system compiler reported denied cache writes by xcrun. Compilations and the final strict C++17 syntax checks succeeded. All Python sources parse, the shell script passes `sh -n`, and the numerical stages were exercised individually. The regeneration script puts them in serial order. Native random shuffles and floating training can vary across toolchains. The generated directory is untracked in this checkout. After verifying the manifest for 32 bulk files (693,726,206 bytes), I removed the local intermediates and executables to keep them out of the job's commit. The 40 files under results/work/W525 total 251,862 bytes, largest 105,757. The prospective size check covers these unstaged files directly. The repository's staged check sees zero files by design.

## Limits

- The calibration failure concerns the W501 law, these masks and this classifier. The geometric ceiling concerns the two finite held samples. Each language used a single verse edition, with later runs reusing source material. The disjoint-half tests prevent reuse of identical offsets across the split but allow recurring expressions.
- Word signs are the six frequent complete words. Double signs are six kinds of internal nonoverlapping doubled consonant. Cyclic allocation, special counts, masking and the spare all matter. The common-count and independent-alias checks change specific assumptions. The supplied-information bounds do not apply to arbitrary observations of the rest of the graph.
- A whole packet can give away which carrier or matching law generated it. Identifying the original of two paired carriers is easier than declaring one unknown packet to be a word-code packet. The pooled tests condition on marked sites and particular assignment laws. None is a result on the Eyes.
- No fitted recovery gate, real-input fit, readable output or family exclusion. Eye-derived geometry was used only as specified. Neither derived ciphertext file was read. The verdict is UNCLEAR because the anonymous test failed its synthetic prerequisites while supplied and paired tests show real differences in those synthetic sources.

## Next

The four-count decision, alternate return definitions, carrier controls, supplied-type limits and two richer anonymous approaches exhaust the useful questions here under W501's text law. Further tuning on these passages would reuse exposed outcomes.

One new-source check would cost roughly 30–45 CPU minutes plus corpus preparation. Freeze the direct W/D/T hidden and marked models and thresholds on K, then test on separately selected English and Finnish prose with the same six-code mechanism and common-count control. Report single-packet results separately from paired accuracy.

WORK_SUMMARY id=W525 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=56
