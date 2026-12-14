# W665 — Price a frequency filter against legal verse decoys (Codex worker, GPT-6, 2026-12-14T06:46:51Z–2026-12-14T07:41:33Z UTC)

## Result

The W638 English tetragram score preferred the verse in all 1,024 pairs with random rearrangements preserving adjacent-letter counts and endpoints. Both required lower bounds were 1.00.
Every letter-count filter tied on all matched pairs. To keep 95% of the verse, even the best combination of the three counts must also keep at least 87% of random strings drawn at training frequencies.
At 32 letters, one uniform rearrangement had a 0.58% chance of tying or beating its source on average. With 1,024 tries the chance rose to 38.37%.
At 128 letters, 66.75% of verse windows admit a tie preserving every tetragram, changing at least 32 positions and sharing no 33-letter substring.
This qualifies the score for ranking against the specified random controls. It cannot certify readable text and earns no Eye or recovery-gate credit.

## Test as fixed before running

Synthetic only, Batch 32. The present assignment supersedes gathering-only scheduling. No Eye inputs, selected decryptions, key recovery or gate. Targeted searches of notes/IDEAS.md and data/research-map.json for I2249-12, MFLCALIB, most frequent letter, histogram matching, Euler twins, matched bigrams and tetragrams found the proposal and unrelated solver orderings. [W089](WORK_W089.md) already studied matched-bigram controls including score optimization, using spaced nine-body packets and a different split. Here the unit is one short unspaced window, including unchanged draws. [G2249 S29 and F47–48](../gather/GATHER_2249.md) give the provenance. [CHECK_2249](../check/CHECK_2249.md) clarifies the direction of missed plaintext. The historical MFL sums ETOANIRSHD counts. It differs from both the observed maximum and the single E count requested here.

* K English only, checked-in Gutenberg 5186. W372 runo boundaries, skip subtitles, stop at EPILOGUE, uppercase NFC then concatenate A–Z letters within each runo. W638 protocol, English only. Fit on I–XVI. For n=32,64,96,128 independently draw 256 windows with replacement from XVII–L, flat over all legal (runo, zero-based letter start) in increasing order. No deduplication, cross-runo windows or conditioning on changed controls.
* Python Random seeded by big-endian SHA256 of ASCII W665|arm|replicate per Batch 32. Arms start-n, uniform-n, training-n, shuffle-n, euler-n, replicates 0…255. One paired draw per arm per window. Use randrange for starts and uniform letters, randrange over the concatenated training letters independently with replacement for training iid, shuffle a copy for exact shuffles, W576 via W550's lag4_isomorph_precision.EulerSampler for uniform directed trails on the whole window with fixed endpoints (200,000 Wilson steps per draw, no retries). Include loops, parallel edges, unchanged samples and repeated starts. Check lengths, histograms where matched and every directed pair and endpoint for Euler.
* Prefer larger maximum count, E count and mean natural log add-one conditional tetragram score per W638, summing n−3 terms. Count one for original win, half for tie. Check log rankings by a separate parser, integer ngram tables and exact cross products, including ties. Require exact ties of both count scores throughout both matched arms. For E derive inclusive upper tails versus both iid laws by binomial, and for uniform maximum by integer bounded multinomial DP. Check all thresholds exhaustively on small alphabets. Independently validate the Euler law on tiny open and closed walks. Failed checks or caps leave affected results UNCLEAR.
* 48 primary cells. For each n resample observed runo clusters with replacement, as many draws as represented clusters, pooling their paired rows with multiplicity before division. Common draws across that length's 12 contrasts, sorted runos, arm bootstrap-n, replicates 0…1998. Use central percentile 95% intervals (50th and 1950th ordered estimates). TOOL only for both 96 and 128 Euler tetragram lower endpoints strictly above .75 with all checks passing. No choosing among scores, no p-value search. A miss does not exclude other scorers.

### Follow-up A — Operating points and the source statistic

On the same pairs add S29's fixed ten-letter count as a separate diagnostic (16 cells), same intervals and matched-tie requirement. On **every** valid training start choose the highest integer lower cutoff retaining ≥95% of windows separately by length and each of the three count scores. Use every held-out start to measure retention and integrate exact paired win rates against the iid laws. Calculate the exact iid survivor fractions at each cutoff including the training-frequency maximum by weighted DP. Check these distributions by an independent recurrence and the census by direct recount. Report the cost in false survivors and missed verse, with no change to the primary decision.

### Follow-up B — Rare misses and a large bank of independent twins

The primary sample had no tetragram losses, so its bootstrap cannot quantify rare failures. Freeze a disjoint calibration/evaluation split of runos for this separate exercise (the primary has already used both). Use all valid XVII–XXIV starts to set the largest mean W638 cutoff retaining ≥95% of these verse scores. Count exact verse retention on **all** XXV–L starts. For each n use 1,024 independent flat draws with replacement on XXV–L and 1,024 iid W576 Euler twins per draw, unchanged retained. Arm bank-start-n and bank-twins-n, replicate the source index 0…1023, continuous Random stream per bank. Count equal and better twins, unchanged, passes of the fixed cutoff and the same events for the strongest twin per bank (earliest on ties). Report how often the best at prefixes 1, 16, 256, 1024 ties or beats the verse, distinguishing identity. No score threshold or rank adjustment to the primary. Audit winners and borderline calls by integer products. Conditional on the fixed book and independent draws, give simultaneous 95% binomial intervals for best-of-1024 ≥ verse and ≥ cutoff across four lengths (eight intervals, Bonferroni). This treats **banks** as independent, never twins sharing one source. A cap of 1,800 CPU seconds per length leaves incomplete banks UNKNOWN. Evaluate transfer on this translation only.

### Follow-up C — Exact collisions and a stronger matched control

W089 already tested isolated transpositions and optimized next-order scores on spaced packets. Instead count **every** held-out start admitting a substantively different twin that fools this fixed scorer, including exact ties. Keep all directed trigrams and endpoint pairs. Use consecutive character pairs as vertices of the walk. At cuts i < j ≤ k < l with equal vertices at i,k and at j,l, exchange the paths i→j and k→l, keeping the bridge j→k. Require distinct spelled strings. Report per length the number of starts admitting any exchange, one changing ≥n/4 letters, one at that distance matching all directed tetragrams, one at that distance tying the rational W638 score, and one strictly beating it. Also measure the number admitting any distinct exact tetragram twin by the same construction at triplet vertices, without a distance restriction. Count starts once per predicate, not moves. These are source-informed alternatives, not uniform draws or a new selector. No change to TOOL.

Use exact products for comparisons, validate by direct reconstruction, fresh ngram counts and recomputed integer score on the first 16 primary windows per length plus a full check of recorded positive witnesses. Test completeness of the unrestricted existence test against exhaustive small strings. Independently recount the unrestricted trigram and tetragram existence results via a separate algorithm. Cap at 1,200 CPU seconds per length. A capped search leaves the population frequency UNKNOWN.

### Follow-up B2 — Replay with a distance requirement

A bank can win by returning the verse unchanged, especially at length 32. During independent replay of all B banks count those with any twin changing ≥n/4 letters that (a) reaches the cutoff, (b) ties or beats the verse, (c) strictly beats the verse. Keep the original denominator, count per-twin as well, and do not replace near copies. These are descriptive decompositions of B. Verify the cutoff rank on every source start, bank outcomes, selections and confidence endpoints independently.

### Follow-up D — Uniform trigram twins

C tests existence. Measure how often the fixed scorer wins with a uniform twin preserving trigrams and endpoint pairs on each of the 1,024 primary windows. Use W089's directed matrix-tree count to compute sizes T and Q of the trigram and tetragram classes (endpoints fixed at each order). Verify by another elimination method. Report exact mean identity mass 1/T and exact tetragram-match mass Q/T, a lower bound on score ties. For T≤1,024 enumerate every distinct string and check T and Q. Otherwise take 256 unconditional W576 draws on pair vertices in one stream per source (arm triples-n, replicate primary draw index), keeping all ties. Compare by integer products. Pool rates with equal source weight. Report paired wins, changed and ≥n/4-change mass and corresponding conditional win rates as ratios of pooled masses. Use 1,999 runo bootstraps on the primary schedule for the unconditional win rate, plus a separate simultaneous 95% bound on Monte Carlo error in the four fixed-sample mean win rates by Hoeffding. No threshold or gate change. Budget 900 CPU seconds total, incomplete lengths UNKNOWN.

### Follow-up E — Exact short-window rank, fixed before counting

The length-32 primary sweep had no tetragram loss, but a 1,024-way bank often found at least one. Resolve the difference by counting the uniform W576 distribution on each of the **original 256 length-32 windows**. Compute the distinct walk denominator independently via two tree counts. Count all better and equal spellings by directed depth-first search, comparing to the original score and replaying from the opposite endpoint with transposed four-gram costs. Use exact integer comparisons at boundaries. Check small walks exhaustively. Give the exact conditional single-draw rates and the risk that the highest-scoring of 1,024 iid draws ties or exceeds the verse via 1−(1−p)^1024 per window, then average the probabilities. Include chance of zero observed failures in the original sample, conditional on its windows. Budget 750 CPU seconds total for counting both directions. Process smaller supports first. If capped, bound incomplete windows by [0,1] and leave their exact probabilities UNKNOWN. Descriptive only, same primary rule.

### Follow-up F — Is one unoptimized rearrangement enough?

C allows a deliberate choice of a high-scoring rearrangement. D draws a whole new trail. Test the intermediate case on the same primary source windows with a **uniform distinct result of a single exchange**, using letter vertices (fixed bigrams) or pair vertices (fixed trigrams). Keep i<j≤k<l as in C. Require at least n/4 positions changed so the experiment cannot turn on small edits or identity. Exhaust cuts, collapse identical outputs, and report how many starts give none. Average exact half-tie win rates and tie mass equally across starts offering any such move. Separately average over legal cut tuples, retaining duplicate spellings, to measure dependence on sampling convention. Report 1,999 runo bootstrap intervals for distinct-result half-wins with the primary schedule on eligible rows. Check the pair-vertex result against all matching C flags on the primary windows. Independently reconstruct and compare on the first two primary windows per length and vertex order. Budget 600 CPU seconds, no credit for incomplete cells, descriptive only. This control deliberately excludes identity in contrast to the unchanged primary.

### Follow-up G — Could a combination of count scores rescue the filter?

A tested monotone one-dimensional cutoffs. Give the count filter every advantage against iid training frequencies. On the finite uniform distribution of all XVII–L starts, compute the **smallest possibly attainable iid survivor fraction** at 95% verse retention for any randomized function of (maximum,E), and separately (maximum,E,MFL). Use exact joint iid masses and empirical verse weights. Sort cells by verse-to-iid likelihood ratio, randomizing the marginal cell if needed. If the optimum keeps over half the iid law, even knowing the test population cannot reject half while keeping 95% of that population. This is an oracle bound, not a held-out fit.

Separately learn the same fractional rules from all I–XVI starts, reject cells absent there, and measure realized retention on XVII–L. Use ascending count tuples to break exact likelihood ties. Test the identical menus against uniform iid for comparison. Check joint probabilities against exhaustive short words, marginalize against A, certify optimality by a dual bound at the boundary, and keep the original matched-count identity. Eight cells per iid law. No decision change. Cap 600 CPU seconds.

### Follow-up H — Is large position change mainly block retention?

A path exchange can move a long intact passage. Repeat the **full population C pair-vertex count** independently by enumerating cuts once per runo, then updating all containing windows via interval differences. Require agreement at every start. Within this replay count the same far predicates with the extra requirement that **no contiguous substring longer than n/4 occurs anywhere in both original and rearranged text**. Compare higher-score, equal-score and equal-tetragram-table availability with the original far count. Count starts admitting even a length-feasible cut before requiring position change or checking accidental common substrings. For the latter bound, each of the five edge segments gives an intact substring two characters longer than its edge length. Verify every recorded restricted witness by direct integer products and explicit substring sets, and check a sample of negative starts (first 16 primary draws per length) by brute enumeration. Cap 900 CPU seconds, no decision change. This tests copying at a specified scale, not semantic coherence.

### Follow-up I — Can the whole tetragram class avoid long copies?

H found far fewer exact-table witnesses after removing long copies, but allowed just one exchange. At all held-out starts count existence of **any** walk preserving all tetragrams and endpoint triples, changing ≥n/4 positions, sharing no substring longer than n/4. Use triple vertices with indistinguishable parallel edges. A forced block is a sufficient obstruction. If some fixed central edge necessarily extends along the original walk by unique predecessor and/or successor symbols through n/4+1 letters, no spelling qualifies. Do not extend through the start on the left or through the root on the right, even if those vertices recur. Otherwise search by directed edge counts with explicit length, Hamming and substring checks. Audit every positive and check that all H exact-table positives are included or capped. Independently search in reverse, and exhaust small finite cases. Per traversal cap at 250,000 nodes per start and 750 CPU seconds total over n=32,64,96,128 then increasing positions. Combine forward and reverse certificates. An unresolved window is UNKNOWN. Report lower and upper population counts, not a random draw probability. No change to TOOL or cutoff.

### Follow-up J — Resolve bounded searches by sharing failed suffixes

The forward I traversal capped at 51 starts at length 96 and 1,404 at 128. Preserve its counts. On every start where **either** traversal caps, use an independent constrained Euler search with a state consisting of remaining edge multiplicities, current vertex, and longest suffix matching a substring of the original. Memoize failed states and their Hamming progress, prune disconnected residual graphs. Verify any resolutions against completed I searches, all H exact-table positives and direct witness checks. Check on all binary length-16 cases. Use ≤2 million cached states per start, ≤30 million search calls per start and ≤720 CPU seconds total. Prioritize starts unresolved by both I traversals, then others, sorted by length, runo and start. A cap is UNKNOWN on that traversal. Only a certificate or complete decision counts. Report the combined bounds separately.

### Follow-up J control — Nontrivial finite collision classes

All binary length-16 cases were negative. To exercise both outcomes, draw 64 uniform ABC strings at each of lengths 24, 32, 40 and 48 (arm finite-n, replicate 0…63). For classes with ≤1,024 distinct tetragram walks enumerate every walk using W550, check the tree count and test distance and common substrings directly. Compare both I directions and J on every eligible source. Report excluded class sizes and exact positive count. This checks the mechanism only.

### Follow-up K — Independent algebraic audit of forced copies

Both directions in I share the forced-block shortcut. Audit all 1,567,164 starts with a count-only lower bound. For each substring of length h=n/4+1, sum the source multiplicities of its tetragram edges and subtract the multiplicities of its interior triple vertices, including repeated positions in both sums. If the result is positive, every spelling with those counts must contain the substring. Require certification of every forced window in I and zero contradictions to a positive witness. Report any additional obstruction and the remaining gap to exact decisions. Replay the lower bound against all trails of the eligible J finite controls. This is a separate certificate check with no change to the primary score or recovery rule.

### Follow-up L — Complete independent negative audit

J finished all 2,531 capped-start probes cheaply. For each of the 1,567,164 windows, require independent full witness validation for every positive (I or J). For every negative require either K's direct lower bound or an exhaustive J decision from scratch, without I's forced-block shortcut. Reuse J where already available. Verify the three-way partition by window coordinates, and confirm the same affirmative totals by length. Same local J limits, 600 CPU seconds for the remaining calls. Audit failures or caps would leave that independent check UNKNOWN.

### Follow-up M — Coverage check for the degenerate intervals

For the fixed-book iid-with-replacement sampling law only, supplement the reported cluster intervals by a conservative simultaneous lower bound on the strict-win probability in all 64 paired cells (including A). Use a one-sided exact all-success bound at .05/64 for any cell with 256 wins, zero lower bound otherwise. This does not regrade the primary bootstrap or apply to other books.

## What was run

Python 3.9.6 standard library and local clang++ (C++17). The PATH interpreter is python3. No NumPy installation was needed. Run from repository root, assertions enabled. Commands are serial here. The actual run used at most two CPU workers. In bank replay, the native generator and Python verifier alternated through a request/response pipe.

```sh
S=scripts/work/W665
B="$PWD/generated/work_W665"
mkdir -p "$B" results/work/W665
export TMPDIR="$B" CLANG_MODULE_CACHE_PATH="$B/clangcache"
python3 -B "$S/primary.py"
python3 -B "$S/audit665.py"
python3 -B "$S/counts.py"
python3 -B "$S/banks.py" 32 64 96 128
clang++ -O3 -Wall -std=c++17 "$S/exchange.cpp" -o "$B/exchange"
python3 -B "$S/exchange.py" 32 64 96 128
clang++ -O3 -Wall -std=c++17 "$S/redraw.cpp" -o "$B/redraw"
python3 -B "$S/bankcheck.py" 32 64 96 128
python3 -B "$S/triples.py"
for t in short random_move blocks paths memo
do
  clang++ -O3 -Wall -std=c++17 "$S/$t.cpp" -o "$B/$t"
done
python3 -B "$S/short.py"
python3 -B "$S/random_move.py"
python3 -B "$S/combine.py"
python3 -B "$S/blocks.py"
PYTHONPATH="$S" python3 -B -c "from audit665 import parse; print('\n'.join(parse().values()))" | "$B/blocks" > "$B/replayH.txt"
python3 -B "$S/paths.py" input > "$B/paths.in"
"$B/paths" 0 < "$B/paths.in" > "$B/paths0.txt"
"$B/paths" 1 < "$B/paths.in" > "$B/paths1.txt"
python3 -B "$S/paths.py"
python3 -B "$S/memo.py" tiny
python3 -B "$S/finite.py"
python3 -B "$S/memo.py"
python3 -B "$S/lower.py"
python3 -B "$S/negative.py"
python3 -B "$S/verify.py"
```

Receipts under `results/work/W665/`. `bulk.json` pins the sizes and SHA-256 digests of all 16 generated data files. Run verify.py with no argument to check against it. For a quick audit of only the compact receipts run `python3 -B scripts/work/W665/verify.py compact` from the root. The original manifest used the argument write. I removed the temporary bulk data and programs after verification because this worktree did not ignore the generated directory. Native executables and bulk data can be regenerated with the commands above. The book SHA-256 is e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017. Training supplied 186,621 letters and 23,839 distinct tetragrams. Held-out verse supplied 394,477 letters. CPU seconds for primary, replay and A were 3.31, 6.13 and 108.34. An initial A launch stopped after tiny checks because an imported repository module also used the name replay. Renaming this job's replay to audit665 resolved the import. C used 23.24 native and 68.53 Python CPU seconds.

## Results

### Fixed comparison

All **4,096** verse versus control comparisons went to the verse on tetragram score. That is 256 strict wins per cell in the four lengths by four controls. Every corresponding 95% cluster interval was [1,1], including both required Euler lengths. This meets the frozen TOOL rule. Zero observed losses makes a percentile bootstrap degenerate, so it cannot estimate how rare a loss is. B addresses this separately.

At **each** length on both exact shuffles and directed Euler twins, maximum, E and the additional historical MFL count had **256 ties**, giving .5 [.5,.5] each. No control happened to reproduce its source in this primary draw. Each length had 256 distinct starts, with 34, 33, 34 and 34 represented runos respectively. The table gives strict wins/ties out of 256, paired rate and 95% runo interval. MFL belongs to A. Exact counts and unrounded estimates are in `paired.json`.

| n | iid law | Maximum | E | MFL |
|---:|---|---|---|---|
|32|uniform|186/59 · .842 [.807,.875]|222/24 · .914 [.888,.939]|256/0 · 1 [1,1]|
|32|training|83/71 · .463 [.400,.522]|111/36 · .504 [.450,.562]|117/27 · .510 [.452,.565]|
|64|uniform|230/18 · .934 [.908,.958]|246/3 · .967 [.947,.985]|256/0 · 1 [1,1]|
|64|training|105/40 · .488 [.421,.556]|121/35 · .541 [.479,.608]|116/21 · .494 [.442,.548]|
|96|uniform|252/2 · .988 [.975,.998]|255/0 · .996 [.988,1]|256/0 · 1 [1,1]|
|96|training|103/39 · .479 [.409,.548]|115/29 · .506 [.443,.574]|107/20 · .457 [.400,.511]|
|128|uniform|255/0 · .996 [.986,1]|255/1 · .998 [.994,1]|256/0 · 1 [1,1]|
|128|training|110/30 · .488 [.436,.542]|120/20 · .508 [.450,.567]|120/22 · .512 [.451,.569]|

For each four-letter sequence abcd with training count f and number g of **extendible** occurrences of abc, the factor is (1+f)/(26+g). The independent line parser and integer products gave the same decisions for all 5,120 strings, maximum absolute mean-log discrepancy 8.89×10⁻¹⁶ or less. Replay regenerated the Wilson walks from final successor pointers, and all 64 intervals by cluster multiplicities and rational arithmetic.

The sampler distinguishes each edge occurrence. Wilson's tree probability is proportional to a product of inverse outdegrees, constant over trees rooted at the end. Reserve each non-root tree edge for last and uniformly permute the other exits. Successful labelled walks correspond one-to-one to these choices. Forgetting occurrence IDs divides by the same product of parallel-edge factorials for every vertex string. On all ternary strings of lengths 2–7, 1,551 distinct graphs with endpoints gave 32,985 labelled local exit orders. Exactly 15,357 completed, precisely those passing the last-exit tree test, with equal multiplicity per string in each class.

### Follow-up A results and exact tails

Let w be integer iid weights with sum W. For E or the fixed ten, sum their weights to get a. The inclusive numerator at t is the sum over j≥t of C(n,j) a^j (W−a)^(n−j), denominator W^n. For the maximum, let D(i,m) count weighted words of length m on i letters, each used at most t−1 times. Start with D(0,0)=1 and other entries zero. For letter i sum C(m,j) wᵢ^j D(i−1,m−j) over 0≤j≤min(m,t−1). The upper tail is 1−D(26,n)/W^n. All exact numerators indexed by t=0…n+1 with common denominators are in `tails_*.json`.

An independent exponential generating function check used F(x)=∏ᵢ f(wᵢx) for f(x)=∑_{j<t} x^j/j!, t≥1. Recover F by equating coefficients in F′=F∑ᵢwᵢ(f′/f)(wᵢx). Every bound agreed. All 194,950 short words over five weighted or uniform alphabets of size 2–4 at lengths 1–8 gave the predicted maximum and subset masses. A sliding histogram and direct recount agreed on every training and held-out histogram distribution.

Keep if score ≥ cutoff. Verse retention **also equals** retention for any matched control at the same starts. U and F denote iid uniform and iid training frequencies. The final two columns integrate half-tie win rates over every held-out start and the complete iid law. Rounded 1.0000 values below are strictly below one.

| n | count | cutoff | verse kept | U kept | F kept | win vs U | win vs F |
|---:|---|---:|---:|---:|---:|---:|---:|
|32|max|4|.9770|.6412|.9848|.8219|.4327|
|32|E|2|.9648|.3501|.9320|.9327|.5148|
|32|MFL|20|.9629|.005039|.9623|.9989|.4914|
|64|max|7|.9808|.2698|.9836|.9546|.4667|
|64|E|5|.9609|.09977|.9298|.9825|.5148|
|64|MFL|42|.9597|9.974×10⁻⁶|.9663|1.0000|.4890|
|96|max|10|.9826|.09912|.9834|.9878|.4864|
|96|E|8|.9664|.03192|.9409|.9950|.5156|
|96|MFL|65|.9472|6.352×10⁻⁹|.9585|1.0000|.4866|
|128|max|13|.9850|.03546|.9840|.9967|.4993|
|128|E|11|.9739|.01074|.9521|.9985|.5168|
|128|MFL|88|.9410|3.939×10⁻¹²|.9560|1.0000|.4846|

Each threshold decision is a function of one histogram. For a directed trail the count of a letter equals its outdegree plus one if it ends the trail. Thus every threshold, including any combination of the three filters, accepts or rejects both members together. A rejection rate of 5% on genuine windows would also reject 5% of their matched twins. This says nothing about the retention of a separately sampled iid string with the same **expected** frequencies.

### Follow-up B and B2 results

Each row used 1,024 sources and 1,048,576 uniform directed bigram twins. The score cutoff was learned on XVII–XXIV. The verse column counts all XXV–L starts. The last two columns give banks with at least one twin reaching the cutoff, and banks with at least one twin tying or beating **its own original**, respectively. Intervals are simultaneous 95% exact binomial intervals for these eight bank rates, conditional on the fixed book.

| n | cutoff, mean nats | verse kept | twins passing | banks passing [interval] | banks ≥ original [interval] |
|---:|---:|---:|---:|---|---|
|32|−2.493265|256,907/269,517|251,472|993 [.9520,.9824]|383 [.3329,.4164]|
|64|−2.371021|257,155/268,685|7,838|381 [.3310,.4144]|2 [.000079,.009585]|
|96|−2.319868|257,407/267,853|89|23 [.0118,.0383]|0 [0,.00562]|
|128|−2.289946|257,547/267,021|0|0 [0,.00562]|0 [0,.00562]|

At prefixes 1 / 16 / 256 / 1,024, bank counts ≥ original were 4 / 53 / 216 / 383 at n=32, 0 / 0 / 1 / 2 at n=64 and all zero at n=96 and 128. Counts reaching the cutoff were respectively 220 / 728 / 962 / 993, 8 / 56 / 250 / 381, 0 / 2 / 9 / 23 and all zero. Higher scoring than the verse and passing the fixed cutoff answer different questions.

At n=32 the 5,366 higher-scoring and 244 tying twins included 81 unchanged copies among the ties. At least one strictly better result occurred in 351 banks. The selected winner was identical to the verse in 25 banks. Restricting to ≥8 changes still gave 992 banks passing the cutoff, 354 at least tying the original and 346 strictly improving on it. At n=64 nine higher-scoring twins occurred in two banks. There were no ties at 64 or longer. The distance restriction left every reported bank count unchanged at 64 or longer. The original decision always includes near and unchanged samples.

For B2, a separate native implementation regenerated all 4,194,304 twins from the initial Mersenne Twister states, tracing final exit pointers. Independent integer products reproduced all bank decisions, selected indices and strings, and verified the cutoff ranks on all calibration and test starts. Exact binomial tail polynomials bracketed the interval endpoints to within 2×10⁻⁹. Simulation CPU seconds by length were 148.49, 252.48, 318.61 and 395.55. The Python side of replay used 47.97, 91.99, 134.74 and 182.19 seconds, excluding native generator time.

### Follow-up C results

Counts below are starts with at least one such alternative. “Far” requires ≥n/4 changed positions. “Same table” means the entire tetragram multiset. The far columns count one path exchange at **pair** vertices. A single start can supply both a tie and a higher-scoring alternative on different rearrangements. The final column allows any distance and tests existence of another spelling with the same tetragrams and endpoint triples.

| n | starts | any trigram twin | far | far same table | far score tie | far higher score | any tetragram twin |
|---:|---:|---:|---:|---:|---:|---:|---:|
|32|393,423|230,265|220,457|26,697|27,682|62,745|28,530|
|64|392,335|391,743|391,347|233,892|238,784|282,949|242,817|
|96|391,247|391,247|391,247|355,332|359,289|372,729|363,358|
|128|390,159|390,159|390,159|385,393|386,606|388,099|387,651|

The exchange is complete for **existence without a distance or score constraint**. For a different walk with the same edge counts take its first different outgoing step, at vertex i. That next edge must occur at some later k in the original walk. After using it the new walk must still enter the skipped segment to consume its edges. Thus some vertex j in (i,k] must also occur at l>k, since otherwise the remaining suffix cannot reach any skipped edge's tail (vertex i is also k). Swapping the two paths now realizes the different first step. This applies to pair and triplet vertices, even with a zero-length bridge.

Independent check at all 1,567,164 starts for both vertex orders used last exits. Two distinct nonreserved exits at the same vertex can be reordered. Otherwise seek a changed last exit leading to the root without returning through that vertex. If another last-exit tree exists, the changed vertex closest to the root in that tree already gives such a change by itself. Equal parallel arrows do not change the spelling.

Exhaustive binary and ternary checks covered 75,355 word/order cases. Swapping paths at pair vertices changes at most four turns between trigrams. All interior factors cancel. Each cross product at the joins has at most eight factors below 2¹⁶, so unsigned 128-bit comparisons suffice. Direct spelling, histogram and unbounded integer checks replayed the 816 recorded witnesses and 27,967 cut choices across the first 16 primary starts per length. Each `exchange<n>.json` records the six counts in table order after starts, their joint bit masks, per-runo counts and first witnesses as [runo,start,zero-based predicate,i,j,k,l]. At length 128, **99.47%** of starts admitted a far, strictly better alternative, even without combining multiple moves.

### Follow-up D results

Holding trigrams fixes directed edges between pair vertices. Under a uniform draw on that graph the original has probability 1/T. Tetragram counts plus the fixed trigrams determine the initial and final triples by subtracting incoming and outgoing counts. Conversely the tetragrams and endpoint triples determine those trigram counts and endpoint pairs. Thus Q/T is exactly the mass of matching the tetragram **table**. Other tables can also give equal scores. Both class counts used the rooted out-Laplacian cofactor times all root exit permutations and non-root permutations excluding the reserved last exit, divided by parallel-edge factorials. Independent counts used sparse rational elimination versus deterministic-exit contraction and fraction-free elimination.

| n | exact / sampled sources | walks scored | mean 1/T | mean Q/T | paired win [95%] | changed mass | win given changed | far mass | win given far |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
|32|256 / 0|989|.58645|.60027|.6249 [.6008,.6475]|.4135|.8021|.3825|.8074|
|64|188 / 68|58,614|.01978|.03155|.9117 [.8927,.9282]|.9803|.9200|.9657|.9221|
|96|0 / 256|65,536|.00001753|.0005725|.9785 [.9675,.9872]|.99998|.9785|.99988|.9785|
|128|0 / 256|65,536|3.224×10⁻⁸|3.304×10⁻⁶|.9977 [.9963,.9987]|1.0000|.9977|1.0000|.9977|

There were 98 singleton classes at length 32 and none at longer lengths. Even at 32 the exact score tie mass (.60222) exceeded the exact table match mass. At 128 none of the sampled twins reproduced the verse, though its probability is positive. For m sampled sources at a length, each simulation contributes a term of range 1/256² to the mean, giving simultaneous Monte Carlo margins √(m log(160)/(2×256³)), respectively 0, .00321, .00623 and .00623 rounded up. These margins concern simulation error conditional on the windows. The runo intervals resample the estimated per-window means. Audit plus scoring took 132.72 CPU seconds. See `triples<n>.json` for every class size and tally.

### Follow-up E results

All 256 short windows completed. Both traversals counted **253,959,816** distinct spellings summed across windows. The smallest class had 384 members and the largest 39,813,120. Counts agreed with both tree calculations. At each original the exact better/equal counts are in `short.json`, indexed from zero in primary draw order. A draw uniformly from each window's class, keeping the window weights equal, gives the following probabilities.

| event in at least one draw | 1 draw | 1,024 draws |
|---|---:|---:|
| higher score | .00574506 | .366350 |
| equal score | .00006829 | .044061 |
| equal or higher | .00581335 | .383668 |
| changed and equal or higher | .00575823 | .367189 |
| unchanged | .00005512 | .040886 |

The conditional chance of **zero** ties or losses in the primary length-32 Euler comparison was .20383, the product of the 256 individual no-event probabilities. The expected half-tie win rate was .99422. The bank calculation averages 1−(1−p)¹⁰²⁴ over windows. Substituting mean p first would give .99745 for equal or higher, a serious overestimate because the bank reuses its source. For example, draw 4 (XXXI, start 4261) had 106,326 out of 331,344 at least as good. Draw 50 (XXVI, 6636) had just 3 out of 18,748,800. Both originals and their primary Euler twins were inspected. These are known synthetic inputs.

The forward counter branches on distinct remaining destinations. The backward replay first enumerates distinct last-exit trees on reversed edges, then walks with those exits reserved and uses reversed four-gram costs. A separate direct check groups all 9,801 strings of lengths 4–8 over T,H,E by edges and endpoints. For both native counters, outward-rounded repeated squaring gives floor(2³⁰ log₂ z) for each positive integer factor z, checking each bit against both rounding bounds. A difference of two floored logs has less than one unit of error. Within 2(n−3) units of a score tie, compare the complete integer cross products instead. The 277 borderline leaves in the forward search were all exact ties. Native and Python CPU seconds were 162.74 and 1.55.

### Follow-up F results

Conditional on existence, uniformity over all single exchanges gives a different result from uniformity over all Euler trails. The table counts outputs within their respective source window. Tuple wins weight each eligible cut tuple equally within a source. The other rates weight each distinct spelling equally within a source. The paired rate always credits half a win for a tie.

| n | preserved | eligible / 256 | distinct | cuts | tie mass | verse win [95%] | tuple win |
|---:|---|---:|---:|---:|---:|---|---:|
|32|bigrams|256|32,300|43,247|.00080|.9356 [.9268,.9436]|.9239|
|64|bigrams|256|549,817|764,834|.00125|.9466 [.9399,.9524]|.9289|
|96|bigrams|256|2,781,531|3,936,169|.00133|.9540 [.9493,.9587]|.9355|
|128|bigrams|256|8,751,465|12,209,143|.00121|.9548 [.9510,.9583]|.9370|
|32|trigrams|152|474|782|.04549|.7968 [.7459,.8408]|.7886|
|64|trigrams|256|8,167|17,866|.07208|.8235 [.7986,.8445]|.7793|
|96|trigrams|256|47,454|101,570|.07317|.8249 [.8087,.8398]|.7629|
|128|trigrams|256|138,754|289,245|.07437|.8234 [.8129,.8335]|.7578|

All C overlaps agreed on existence of a far alternative, strict improvement and ties. Direct incoming-edge reconstruction and exact fractions agreed with the independent outgoing-edge and bounded-log calculation on the 16 planned window/order pairs. In `moves.json` each record gives runo and loss/tie/win counts from the original's perspective, first distinct, then by cut. During setup, the first F launch attempted log₂(0) for an unused table slot. The next crashed while indexing full training runos in a 128-letter test buffer. Set slot zero to a dummy value, counted training tetragrams directly, and bounded the buffer to test windows. No F scores from either launch. The complete run used 32.19 native and 28.67 Python CPU seconds.

### Follow-up G results

For each iid law, assign positions to E, the other nine MFL letters and the remaining sixteen. For counts e,a,b with sum n, the mass numerator with maximum ≤m is zero if e>m. Otherwise multiply C(n,e) C(n−e,a) w_E^e by the two bounded counts from A for a and b at cap m. Difference consecutive caps to get the joint law. All margins agreed with A. Direct enumeration agreed for 174,760 weighted and unweighted small words.

The lower bound permits **any randomized decision** on these two or three numbers. If verse cell counts are v and iid integer masses q, accept in order of increasing q/v. Take a fraction of the final cell to meet demand D=.95∑v. At boundary ratio λ the bound λD+∑min(0,q−λv) follows by bounding each decision between zero and one. The attained raw mass equalled this bound by exact arithmetic in every cell. Normalize by W^n. Unobserved cells are always rejected.

| n | uniform minimum, two | uniform minimum, three | training iid minimum, two | training iid minimum, three | train-learned three, training iid kept | train-learned three, test verse kept |
|---:|---:|---:|---:|---:|---:|---:|
|32|.22827|.002428|.88123|.87481|.88446|.95037|
|64|.02850|2.696×10⁻⁶|.90208|.89212|.89685|.93855|
|96|.004788|1.829×10⁻⁹|.91066|.89662|.89889|.93065|
|128|.0007924|9.794×10⁻¹³|.91555|.89842|.89858|.92489|

Even complete foreknowledge of these test starts cannot reject half of iid training-frequency strings with these summaries at 95% retention. The learned rule sometimes misses its retention target on held-out verse. See `joint.json` for all 16 comparisons including learned uniform rules, boundaries, fractions and exact masses. CPU 20.04 seconds. For matched reorderings the score-vector identity still applies, regardless of how the threshold is learned.

### Follow-up H results

The second census indexed the outer cuts in a runo, reconstructed the altered substring and counted its signed tetragram inventory, including the applicable outside turns. A move covers an interval of starts, with separate endpoint cases. It agreed with **every** C pair-vertex result, including negative windows. Independently checked 516 restricted witnesses and the planned 64 complete window scans.

| n | five segments fit | far, copy-limited | same tetragrams | score tie | higher score |
|---:|---:|---:|---:|---:|---:|
|32|80|8|0|0|3|
|64|21,580|6,965|72|81|964|
|96|84,924|55,961|1,602|1,747|8,131|
|128|220,306|176,676|15,268|15,833|38,398|

Each column counts starts, with the three rightmost predicates requiring both distance and copy limits. At 128 letters the higher-score incidence drops from 99.47% to 9.84%. With just five pieces the copy limit constrains where the cuts can go. At 32 letters, for example, the five pieces must each have exactly six edges because each spells two more letters than its number of edges. The unrestricted C witnesses can move many letters while retaining long phrases. CPU 98.46 native and 2.61 Python, plus 98.44 native to regenerate the complete flags for I.

### Follow-up I and J results

A collision here must match every tetragram and the endpoint triples, differ in at least a quarter of positions, and share **no** contiguous substring longer than a quarter of the window. It ties W638 exactly. These are counts of source windows admitting at least one such alternative, not the probability of drawing one.

| n | starts | I caps forward / reverse | I positive | I unknown | J additional positives | combined yes | combined no | fraction yes |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|32|393,423|0 / 0|0|0|0|0|393,423|0|
|64|392,335|0 / 0|10,853|0|0|10,853|381,482|.02766|
|96|391,247|51 / 50|109,397|23|0|109,397|281,850|.27961|
|128|390,159|1,404 / 2,003|260,339|954|85|260,424|129,735|.66748|

The first recorded forward 128-letter witness is XVII, start 7. Both strings have maximum 15, E count 14, ten-letter total 93 and mean log score −1.762690458. The second changes 79 positions. Their longest shared substring has length 32. I inspected both synthetic strings. The first is the public verse, the second is a constructed rearrangement.

```text
INENOLDANDTRUTHFULDIDNOTLEARNTHEWORDSOFMAGICINTUONISGLOOMYREGIONSINTHEKINGDOMOFMANALATHEREUPONHELONGDEBATEDWELLCONSIDEREDLONGREF
INENOLDANDTRUTHFULDIDNOTLEARNTHEKINGDOMOFMAGICINTUONISGLOOMYREGIONSIDEREUPONHELONGDEBATEDWELLCONSINTHEWORDSOFMANALATHEREDLONGREF
```

For I, any fixed edge must occur. It must extend in both directions as long as adjacent vertices force the next symbol and the trail boundary cannot interrupt it. Reject if this forces a common substring longer than n/4. Otherwise decrement available transitions, forbidding each length-(n/4+1) source substring as it appears and requiring enough remaining characters to reach the distance target. The forward index verifies hash matches literally. Reverse search uses direct substring lookup, with reversed exits. Every emitted witness passed independent full tetragram sorting, endpoint, Hamming and substring-set verification. Every restricted H exact-table positive was included. See `paths.json` for per-direction counts, first witnesses by runo and unresolved coordinates. B marks a forced copy, N an exhausted search, C a cap and Y a witness. Traversals used 56.46 and 355.04 native CPU seconds, plus 170.84 Python seconds for checks.

J ran on the union of **2,531** capped starts. To continue, track the longest suffix that is a substring of the source via a trie with failure links. Reaching depth n/4+1 is forbidden. When trying one of multiple exits, the trail must still be able to return to consume the others. A previously failed state with the same unused multiplicities, vertex and suffix and at least as many differences also rules out the current continuation. This left no J caps in 54,344,707 calls, at most 757,154 calls and 50,054 cached failures per start. Of the 977 originally unknown, 85 passed and 892 failed. All 1,554 one-direction decisions agreed. Records in `memo.json` give length, runo, start, prior call, J call, nodes and cached states. CPU 8.59 native and 2.24 Python seconds.

All three searches agreed with exhaustive grouping on 65,536 length-16 binary words, all negative. Additional finite controls used 162 of 256 ternary parents with class size ≤1,024. Full enumeration of 18,777 walks gave 57 positive and 105 negative parents, correctly classified throughout. Skipped sizes are in `finite.json`. These checks took about ten CPU seconds combined.

### Follow-up K and L results

Take a particular string of h letters from the source. Its first edge has its original multiplicity in every tetragram twin. To extend a prefix ending at triple v by edge e, at most count(v)−count(e) prefix occurrences can fail to extend, including one ending at the terminal if applicable. Iterating gives the sum of the h−3 edge multiplicities minus the sum of the h−4 interior triple multiplicities. Repeated positions are counted each time. This proves the lower bound without requiring a vertex to have a unique successor. It held on all 18,777 finite walks.

| n | arithmetic rejection | additional J negatives already checked | new exhaustive negatives | verified positives |
|---:|---:|---:|---:|---:|
|32|393,419|0|4|0|
|64|373,117|0|8,365|10,853|
|96|244,782|53|37,015|109,397|
|128|88,129|1,305|40,301|260,424|

The arithmetic proof covered every forced-copy rejection and 32 further length-64 starts. The 85,685 new negative audits took 80,033,648 calls without caps. All 1,567,164 starts now have a separate verification, with no contradictions. See `lower.json` and `negative.json`. K took 209.23 Python CPU seconds, L 48.19 native and 3.06 Python.

### Follow-up M result

For a fixed success probability p, all 256 independent draws succeed with probability p²⁵⁶. The simultaneous lower bound for each of the 20 all-win cells is (1/1,280)^(1/256) ≈ .972439. The union bound does not require independence between cells. This supplements the requested [1,1] bootstrap intervals only under the fixed-book draw model. It does not measure between-book variation.

## Limits

* This is one English translation with recurrent phrases. A new random start may overlap another or repeat parts of training. A runo interval does not establish transfer to another source, alphabet, scorer, key search or human reader.
* Ranking a pair, screening one candidate and selecting the best of many alternatives have different error rates. The B cutoff is specific to its calibration runos. The G optimum knows the finite population. Neither is a universal plaintext test.
* The I–L census decides existence under the stated constraints. It does not count every equal-score alternative, estimate the probability of drawing one or decide whether rearranged passages remain intelligible. Equality of ngram counts says nothing about cipher equivalence.
* No Eye inputs, decryptions or fitted keys. No control is claimed as a recovered reading. The frozen comparison and every scoped population decision are complete. Further draws under these same laws would refine precision without settling transfer or readability, so I stopped within the hour.

## Next

* Test the unchanged English model and B cutoffs on a different held-out translation or prose book with the same four bank sizes. Allow about 45 minutes on two CPU workers for sampling and integer replay.
* Measure what additional separation a fixed longer context gives on the I witnesses after excluding long copies. Use the same short-window split, paired runo intervals and a matched longer-context control. Allow 30–60 minutes.

WORK_SUMMARY id=W665 verdict=TOOL readable=no gate=none eye_data=no minutes=55
