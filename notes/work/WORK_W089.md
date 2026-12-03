# W089 — Measure what exact-bigram decoys can fool (Codex worker, GPT-6.2 Sol, 2026-12-03 12:04:42–12:47:41 UTC)

## Result

The frozen trigram model picked the held-out original in all 16 English and all 16 Finnish pairs. Every unigram and bigram score tied.
The original still won against the best combinations in a bank of 63 random exact-bigram decoys per body. A score-seeking optimizer given only the bigram tables reversed all 32 comparisons on fresh packets.
Some decoys preserved every original word and still tied the character trigram score exactly. Longer contexts caught some attacks and could themselves be optimized against.
A verse-trained cutoff rejected every natural prose packet and accepted every optimized decoy in both languages, with or without spaces.
These results qualify a synthetic ranking control and expose its limits. They provide no Eye reading or owner recovery-gate result.

## Test as fixed before running

Protocol recorded at 2026-12-03 12:06:50 UTC.

Use the checked-in Gutenberg texts `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt`, with byte hashes from `data/reference_texts/kalevala_manifest.json`. Read only the numbered runes. English uses the standalone numbered headings and drops each subtitle, ending Rune L before EPILOGUE. Finnish uses the 50 indented ordinal `runo` headings, ending the last rune at the Gutenberg END marker. From each rune join the maximal NFC-uppercase A–ZÅÄÖ runs with single ASCII spaces, as in W028's tokenizer. The alphabet for scoring includes all 29 letters and space, even if a character never occurs. Train on runes 1–25, count within each rune and score within each body. Use runes 26–50 as the test population. Window starts and ends may land mid-word. Neither Eye transcription is an input. Use only the published body-length schedule 98, 102, 117, 101, 136, 123, 118, 119, 113 from Eye facts item 1.

Draw 16 nine-body packets per language at those lengths in that order. Draw each window uniformly over all eligible starts at its length within a single held-out rune, propose again if it intersects a selected window, and cap at 4,096 proposals per window. Make the draws disjoint throughout each language's cohort. Use Python Random with source seeds 8905186 and 8907000 for English and Finnish. For each body shuffle each outgoing bigram edge list independently, including spaces, and run a stack-based Hierholzer traversal from the original start. Use separate decoy RNG seeds 8915186 and 8917000. Take the first different string with the original endpoints in at most 32 attempts, retaining an unchanged copy and flagging the failure if no alternative is drawn. No replacement packets or post-selection by distance.

Train unigram, conditional bigram and conditional trigram scores using add-one smoothing. For order k, sum log((count(context, next)+1)/(count(context, all next)+30)) over the within-body positions with k characters available. Use natural logs and sum over all nine bodies. Baseline ties are checked per body and per packet for both scores, plus equality of complete directed bigram and unigram tables, length and endpoints. These invariants suffice for every score depending solely on the corresponding table. Exact table equality means exact ties with grouped deterministic summation. Compare trigram totals using a 1e-10-nat tie tolerance. The menu is two language-model cells, one fixed contrast in each. Qualify only if originals win strictly in at least 14 of 16 packets in each language and every complete lower-order baseline ties. Ties count against the win criterion, including ties attributable to unchanged bodies. A completed lower count closes this scorer check at this dose.

Place originals and decoys on random sides using a separately committed evaluator side seed. Keep origin labels and offsets out of the scorer's input. Record both baseline ties, both trigram scores and selected sides in a write-once seal before the evaluator reveals original membership. Replay the book split, draws, bigram verification and trigram scoring independently. This is scorer qualification only.

Prior overlap checked in `notes/IDEAS.md` and `data/research-map.json`. [CHECK_2249](../check/CHECK_2249.md) identifies Step 212's unigram-matched trigram pilot and existing Euler controls for ciphertext structure. [W028](WORK_W028.md) uses ordinary letter shuffles and a word segmentation model. [Step 1042](../SALAD_JUDGE_20261105.md) uses word-Markov salads, with a different scoring and acceptance task. The source-fixed game-autokey reinspection trained on these books but used literal-key decoys and training-text controls. The new comparison is held-out paired ranking against exact character-bigram decoys on both books, with spaces retained.

### Follow-up 1 — Best of 63 uniform exact-bigram decoys

Protocol recorded at 2026-12-03 12:10:50 UTC.

Use the unchanged primary models and 16 additional nine-body packets per language. Use the same length and window rules, forbid overlap with the primary cohort and use source seeds 8925186 and 8927000. Use the repository's `EulerSampler` from `scripts/lag4_isomorph_precision.py` with prefix length one implicitly: uniform directed Wilson last-exit trees on labelled edge occurrences, final walk from the original start to its original end. First exhaust labelled tree/order weights and distinct trail support on tiny open/closed examples with parallel edges, and check 4,096 draws per fixture against the corresponding exact law (total variation at most .08). Use seeds 8935186 and 8937000 for the main bank. Build 63 packets of decoys for each source packet. For every body take the first different draw of up to 32. Record repeated and unchanged draws, keeping them in the bank. Verify exact unigram and bigram tables and endpoints.

Compare the natural packet's original trigram score with (1) the highest summed score among the 63 matched decoy packets and (2) the sum of the nine bodywise maxima among those same decoys, with the earliest slot resolving equal decoy scores. The second contrast allows independent body choices and is the maximum over the sampled Cartesian product. Both use the same fixed per-language scorer, for four language-by-selection cells. Require at least 14 strict natural wins out of 16 in each language against each selector to extend the paired result to this bank size. Use 1e-10-nat ties and retain all checked baselines. Count score ties, unique sampled alternatives and bodywise margins. Read all nine bodies of the assembled control closest to the source by trigram score in each language, along with the source bodies as positive controls. No score threshold is inferred.

### Follow-up 2 — Preserve trigrams and test the next context

Protocol recorded at the same time as Follow-up 1. Use the same 16 fresh source packets to isolate the effect of conditioning. Use a second uniform bank with seeds 8945186 and 8947000, 63 decoy draws per body, 32 attempts, using consecutive character pairs as Euler vertices. Reconstruct the text by spelling its first pair, then appending each successive state's last character. Require the exact trigram multiset and the original first and last pairs. Use the first bank slot for a nontrivial collision test. Require exact trigram-score ties in all packets and at least 14 of 16 per language with at least 25% of positions changed in that slot to show this generator produces materially different score-equivalent texts. Fit the fixed add-one tetragram score on the same first 25 runes, with the same count rule and no tuning. Compare the source with the joint best of 63 and the sum of body maxima under that score. The longer-context claim requires at least 14 of 16 strict natural wins in each language for each of those two selectors. The planned menu is two languages, one collision test and two tetragram selection contrasts each. Read all nine bodies in the assembled control closest to its source under the tetragram score in each language. Record these observations separately from the quantitative decision.

Sampler preflight uses one audit RNG seeded 8950201 and the sources ABACABCB, ABACBCA, ABCACBA, AABAAB and ABCD in that order. The reused Wilson implementation's 200,000-step per-draw guard applies. If it fires, the affected bank is incomplete and its qualification is unknown.

### Follow-up 3 — Optimize over the bigram table itself

Protocol recorded at 2026-12-03 12:13:57 UTC.

Use the same trigram models on a third disjoint cohort of 16 nine-body packets per language at the frozen lengths, excluding every earlier W089 source window. Use the same draw rule and seeds 8965186 and 8967000. Give the optimizer only each body's complete bigram table, first and last characters and the already trained language score. Keep the ordered originals with the evaluator until the alternatives, scores and bounds are sealed. The optimizer starts from the tables alone.

Treat each distinct bigram as a vertex and its multiplicity as both a required successor count and a required predecessor count. Add one distinguished closing edge from the last character to the first. A transition between real vertices of the form AB to BC scores log P(C | AB), rounded to the nearest 1e-9 nat. Transitions into or out of the closing edge score zero. Disallow the closing edge as its own successor. Solve the independent center-character assignments first. Those assignments upper-bound the connected optimum. A balanced connected transition multigraph permits an Euler cycle, which specifies a complete text after removing the distinguished edge. For a disconnected relaxation, greedily exchange two transitions across components at a shared central character until connected, choosing the largest gain with lexicographic ties. Search further by branching on at least one outgoing transition from a disconnected component. Use best-bound order, a cap of 2,000 assignment subproblems and three elapsed seconds per body, and retain the best valid complete alternative at cap. Report certified optima under the integer objective, any remaining bound and the rounding error. A cap cannot exclude a better valid string.

Independently verify the full bigram tables, endpoints, and real-valued conditional scores on every alternative. Before using the optimizer, compare it with exhaustive finite-string optima on all binary bodies of lengths 2–8 and ternary bodies of lengths 2–6 grouped by table and endpoints, with fixed general integer weights. Also compare the assignment implementation with full permutations on tiny feasible and infeasible matrices. The main menu is one fixed graph-only optimizer and one held-out comparison per language. Record how often the assembled optimized packet beats its ordered original by more than 1e-6 nat while changing at least one quarter of its positions. A single such packet refutes perfect selection within the class. Three or more out of 16 in either language prevent extending the primary 14/16 rule to this control. A capped search with fewer such counterexamples cannot establish resistance to optimization. Score ties and position changes do not define semantic readability. For each language I will read all nine bodies of the largest-gain optimized packet and its corresponding ordered source.

Finite optimization controls use seed 8970201, 24 independent matrices per size 1–5 with a .25 probability of forbidding each cell, and weights in [-100, 100]. The exhaustive binary and ternary graph controls use integer weights in [-1,000, 1,000] drawn next from that same stream.

### Follow-up 4 — Increase preserved and scored context jointly

Protocol recorded at 2026-12-03 12:20:02 UTC.

Use one more disjoint 16-packet cohort per language with seeds 8985186 and 8987000 and the same rune split and lengths. Exclude all source windows used in earlier W089 stages. For each preserved order k=2,3,4,5,6,7 give the optimizer only the complete k-gram table and the first and last k−1 characters. Use the unchanged transition optimizer on the graph of consecutive (k−1)-character contexts. Optimize order k+1 at the same per-body assignment and elapsed caps, integer scale and graph-only input rule as Follow-up 3. Stop the optimizer stage after 12 aggregate minutes if needed, recording incomplete cells as unknown. Commit the graph-only input, seal outputs before reading the ordered originals, and directly recheck every output's table and scores by an independent positional computation.

For each optimized packet also score it under all orders above k up to 8, without additional fitting or optimization. The menu is two languages and 21 preserved-order by scored-order cells each. On the diagonal of order k+1, use the same material strict-win rule as Follow-up 3, with three of 16 in either language blocking extension of primary qualification to that control. Outside the diagonal count strict natural wins at 1e-10-nat tolerance. Require 14 of 16 in each language to say the longer context ranked this particular attack below source text. These are fixed-cohort comparisons. The diagonal is a capacity test for score-seeking, so failure to produce a material win is not proof of semantic validity or safety against a different selector.

Count the exact size of each body's k-gram-and-endpoint class using the directed last-exit tree count multiplied by the number of outgoing-edge orders and divided by parallel-edge factorials. Enumerate all binary strings of lengths 3–9 for independent finite checks at orders 2–5. Independently recompute tree determinants by fraction-free elimination on the first body of packets 1 and 16 for every order and language. This measures loss of alternative strings as more context is fixed. It does not measure readability. Read all nine selected bodies in the highest preserved-order material strict-win packet per language, selecting largest score advantage within that order. Report the accompanying change fraction and observable disruptions.

### Follow-up 5 — Find score mistakes within two changed positions per body

Protocol recorded at 2026-12-03 12:24:53 UTC.

Use one more disjoint 16-packet cohort per language with seeds 8995186 and 8997000, the original training split, and the same lengths. Keep all earlier W089 source intervals excluded. For orders k=2,3,4,5,6 exhaust all distinct-character transpositions inside each body, preserving the first and last k−1 characters and the exact k-gram table. Because these constraints also fix the unigram counts, a nonidentical string at Hamming distance two can only be one of these transpositions. This deliberately gives the control generator the source and probes local ranking rather than graph-only reconstruction.

Score each legal alternative with the fixed add-one order k+1 model. Record all legal swaps, ties, higher-scoring swaps and whether a higher-scoring swap exists among letters alone. For each body select its highest positive gain, preferring the earliest index pair within 1e-10 nat and leaving the body unchanged if no gain exceeds this tolerance. The assembled packet is at most 18 positions away, so it remains at least 98.247% identical. Count a strict packet preference only above 1e-6 nat, and call the order locally vulnerable if the rule yields at least three such packets out of 16 in either language. This is a fixed five-order by two-language menu. An independent algorithm will verify the full swap menu, exact tables, best gains and preference decisions. Read both versions of every changed body in the largest-gain order-6 packet in each language if one exists. Neither the position agreement nor the matching n-grams constitutes ciphertext equivalence.

### Follow-up 6 — Transfer to prose with and without supplied spaces

Protocol recorded at 2026-12-03 12:27:22 UTC.

Use the cached public PG43 English Stevenson novella (GITenberg mirror, 163,048 bytes, SHA-256 `31df0a9af1bce24ccbb5ab3ccb659603353accde5b7e40f7c5b887fb88173d48`) and the existing PG45046 Finnish Grimm/Hahnsson anthology (539,923 bytes, SHA-256 `b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2`). Use ten named English chapters and 50 numbered Finnish stories, excluding chapter and story headings and edition wrappers. Use the same alphabet normalization and disjoint window rule. Draw 16 nine-body packets per book with seeds 9030000 plus the ebook number. Keep the 1,027-character spaced arm and remove all spaces from its very same source windows in the other arm. Train only on the original first 25 Kalevala runes, with the no-space model deleting spaces and smoothing over the 29-letter alphabet.

Against each source, compare the bodywise best of 63 uniform exact-bigram draws from the same arm and the graph-only exact-bigram score optimizer from Follow-up 3. Use null seeds 9040000 plus ebook number in the spaced arm and 9050000 plus ebook number without spaces. Keep the same 32-draw rule, invariant checks, 3-second and 2,000-subproblem optimization caps, and rounding scale. Require 14 of 16 strict natural wins in each language to extend paired qualification to a control type and framing. Report material optimized wins using each arm's own character count and the fixed 25%-change and 1e-6-nat rule. This is eight rank cells, covering two languages, two framings and two control types.

Also ask whether an absolute cutoff transfers. Fix one threshold per language and framing at the 14th-highest of the 16 natural Kalevala packet scores from Follow-up 4, dividing the score in each case by its scored trigram count. Apply those four cutoffs unchanged to prose sources and both controls. Call a cutoff transferable for this menu only if it retains at least 14 of 16 natural packets and accepts at most two of 16 from each control type. Verify every table and recompute scores for all selectors and all threshold decisions independently. Read every body of each language's largest-gain spaced optimized control, with the corresponding originals. This transfer test uses two prose sources and does not establish a general acceptance rate.

### Follow-up 7 — Keep the words and alter only their order

Protocol recorded at 2026-12-03 12:31:03 UTC.

Use the same two public prose sources and section policy as Follow-up 6. Draw another 16 disjoint prose packets per book at the original 1,027-character schedule with source seed 9100000 plus ebook number, excluding all Follow-up 6 source windows. Keep spaces, first and last tokens (including boundary fragments), and any leading or trailing space. From the same source create three controls. Shuffle all interior words freely using seed 9110000 plus ebook number. Shuffle inside interior word groups with identical first and last letters using seed 9120000 plus ebook number. Draw a uniform exact word-bigram Euler trail on the interior token sequence using seed 9130000 plus ebook number, fixing its endpoints too. For each sampler keep the first different string in at most 32 attempts, retaining any failures. The same source word counts and first/last tokens imply exact character bigrams in all three controls. Identical boundary letters at each slot also fix exact character trigrams. Preserving complete word bigrams and the first and last two tokens fixes character trigrams and tetragrams. Up to four adjacent characters can include letters from at most two words, and the extra end tokens fix the edge effects from windows touching a body boundary next to a one-letter token. Require these table ties in every case and verify independently.

Score with the same add-one character orders 3, 4 and 5, plus fixed word-unigram and word-bigram models trained within the same first-25 Kalevala rune split. Fold unseen words to one UNK event. The word unigram has add-one weights. The word bigram uses P(w|v)=(N(v,w)+P(w))/(N(v)+1). Sum within-body log likelihoods. Require 14 of 16 strict natural wins per language to extend any score's paired discrimination to a control type, with the original 1e-10-nat tie rule. Record changed and unchanged controls and how many tied packets still differ at at least 25% of positions. The menu is five scores by three controls by two languages. Read all nine bodies of the materially changed boundary-letter control with the strongest character 5-gram score in each language, and its original. These are controls with genuine words retained, regardless of phrasing quality.

### Follow-up 8 — Check where exact word-bigram controls gain support

Protocol recorded at 2026-12-03 12:34:09 UTC.

The preceding Finnish word-bigram control seldom changed a short body. Use the same two public prose sources. Draw 16 disjoint 128-word windows per book using seeds 9140000 plus ebook number, without crossing section boundaries and excluding words intersected by Follow-ups 6 and 7. Use the nested first 16, 32, 64 and 128 words as four fixed lengths. Section words use the same normalized alphabet. These windows are paired across lengths and do not form independent length groups. Preserving the first and last two tokens, draw one distinct uniform exact word-bigram control per window and width with 32 attempts, using seed 9150000 plus ebook number for the draw stream. Compute the exact type-class size conditional on those end tokens. Define a useful control length as one at which at least 14 of 16 controls in each language change at least 25% of word positions. Also count the longest common word subsequence to distinguish shifts from broader reordering.

Score character order 5 and a fixed word-trigram model against this matched control. Train on the same first-25 Kalevala rune split. Fold unseen words to UNK and recursively smooth order 3 by adding the Follow-up 7 word-bigram distribution with prior mass one. Confirm exact char-3, char-4, word-unigram and word-bigram ties. Require at least 14 of 16 natural wins in each language, and the support rule, to qualify either new comparison at a length. This is a fixed two-score, four-width, two-language menu. Check tables, exact class sizes and score comparisons independently. Read the selected English and Finnish 128-word controls with highest character 5-gram scores among the controls meeting the word-position change rule. Report the scope of any unpowered comparison.

### Follow-up 9 — Measure how much ordinary score search is enough

Protocol recorded at 2026-12-03 12:36:12 UTC.

Reuse the graph-only input packets and certified integer optima of Follow-up 3. This compares search budgets on the same tables. For each body draw one uniform Euler start from a canonical listing of the bigram edges and use it across all three arms. A proposal picks uniformly among all triples of equal-character positions and exchanges the two closed excursions between those positions. Keep endpoints and all directed bigrams. Use three fixed acceptance arms: accept every proposal, accept nondecreasing scores, and accept with probability min(1, exp(score gain)). Each reports its highest trigram score encountered so far. Use three separate proposal RNGs and the one per-language start RNG. Seeds are 9200000 plus the ebook number for starts, then 9210000, 9220000, 9230000 plus the same ebook number in the listed arm order.

Freeze checkpoints 0, 64, 256, 1,024, 4,096, 16,384 and 32,768 proposals per body. Budget at most 12 elapsed minutes per language, with a completed-body checkpoint rule if the cap fires. Score only the sealed candidates before reading originals again. Independently validate the full text, table and score for every checkpoint, and audit boundary-only score increments against full positional rescoring during the search. On all binary strings of lengths 2–9 and ternary strings of lengths 2–7, enumerate the proposal graph within each exact-bigram class. Check transition multiplicity symmetry and report disconnected classes. The finite-budget comparison makes no assumption that the walk mixes or reaches the full class.

The menu is seven checkpoints, three acceptance arms and two languages. A packet counts against qualification if its assembled best text changes at least 25% of positions and out-scores the original by more than 1e-6 nat. Report the first checkpoint attaining this in at least three of 16 packets in each arm and language, and the final distance from the already certified graph optimum. Show the unconditional-acceptance control at each identical checkpoint. A missing or capped comparison is unknown. This tests the effect of score-seeking without a specialized optimizer while keeping the same character tables.

Treat gain within 1e-10 nat of zero as a tie for the walking selectors. Independently rescore both ends of a proposal every 4,093 proposals per body and arm. The checkpoints themselves use full scoring again.

### Follow-up 10 — Account for the 128-word score ties

Protocol recorded at 2026-12-03 12:39:13 UTC.

Replay the 32 existing 128-word comparisons in Follow-up 8 with the same offsets and decoy seeds, including consuming the shorter-width draws in order. This diagnostic adds no source or selector. With exact word bigrams and the first and last two tokens fixed, test whether the entire character 5-gram table difference is supplied by windows touching letters in three tokens. Such a window must have a one-letter middle token. Independently validate the counting identity on all 4–7-token strings over the vocabulary A, B, AB, BA grouped by the same table and end conditions.

For the word-trigram likelihood, recompute the margin from training-observed word triples alone. Under exact word bigrams and fixed end tokens, the denominator context counts and the lower-order backoff contribution tie. The remaining term for each scored triple is log(1 + training trigram count / backed-off word probability). Check all 32 margins against the saved positional scores with tolerance 1e-10 nat and count ties explained by equality of the learned triples. Record singleton-word and out-of-vocabulary counts. If the decomposition fails, retain the observed score ties and leave their explanation unresolved.

## What was run

Run the entry points from the repository root with `python3 -B` (Python 3.9.6). Bulk data and selected readings are in `generated/work_W089/`, and results linked below are in `results/work/W089/`. The paired and graph-only preparation, selection and reveal commands were separate invocations. The primary seal hash was recorded after the scoring invocation started at 12:08:18 UTC and before the reveal at 12:08:25 UTC. The graph-only and context-ladder seal hashes were checked before reveal at 12:17:19 and 12:22:50 UTC. The compact receipts pin the input, evaluator and seal hashes and the code hashes used to generate them. The original source and decoy texts in the primary cohort replay from the printed seeds. Its randomized side seed was separately committed and is recorded after reveal.

The file manifest records SHA-256 and byte lengths for the bulk outputs, scripts and compact receipts. For regeneration, use a fresh W089 output directory and keep the downloaded snapshot at the declared path. The frozen commands write their outputs exclusively, so an existing seal cannot be overwritten by a rerun. [File manifest](../../results/work/W089/manifest.json)

| Follow-up | Entry points under `scripts/work/W089/` | Counts and recorded runtime |
|---|---|---|
| Fixed paired test | `paired.py prepare`, `score`, `reveal`, then `verify_main.py` | 32 packet pairs, 288 body pairs. Stages .51s, 1.28s, .23s and 4.59s. |
| 1–2 | `banks.py`, then `verify_banks.py` | 32 new source packets, 36,288 decoy bodies. 31.68s generation/scoring and 15.16s replay. |
| 3 | `maximize.py prepare`, `solve`, `reveal`, then `verify_optimized.py` | 288 graph-only optimizations, 893 finite type classes and 120 assignment cases. Optimizer 5.05s, independent transport replay 5.46s. |
| 4 | `contexts.py prepare`, `solve`, `reveal`, then `verify_contexts.py` | 1,728 body optimizations, 2,890 finite type counts and 3,976 independently enumerated candidate scores. Solve 36.06s, reveal 9.93s and replay 36.13s. |
| 5 | `close_swaps.py` | 1,812,736 interior position pairs over the two languages. Two exhaustive scans in 50.32s. |
| 6 | `transfer.py` | 32 prose packets, two framings, 36,288 random control bodies and 576 graph-only optimizations. 48.96s including replay. |
| 7 | `word_order.py` | 32 additional prose packets and 864 controls by body. 8.69s. |
| 8 | `word_lengths.py` | 32 windows, four nested word lengths each. 5.18s. |
| 9 | `score_pressure.py controls`, `EN`, `FI`, then `reveal` | 28,311,552 proposals, 6,912 incremental-score checks and 6,048 checkpoint witnesses. Per-language runs took 469.07s and 482.41s in parallel. Reveal and replay took 3.16s. |
| 10 | `explain_ties.py` | 32 long controls replayed and 21,760 tiny word strings checked. 2.78s. |

The English prose input was the GITenberg copy of Gutenberg 43. The direct plain-text endpoints returned HTTP 503. The Finnish input was the repository's existing Gutenberg 45046 archive. Only the English mirror text was downloaded. [English edition](https://www.gutenberg.org/ebooks/43?msg=welcome_stranger) · [Downloaded mirror](https://github.com/GITenberg/The-Strange-Case-of-Dr.-Jekyll-and-Mr.-Hyde_43/blob/master/43-0.txt) · [Finnish edition](https://www.gutenberg.org/ebooks/45046)

## Results

### Frozen pairs and selected random controls

The training halves contained 401,294 English and 279,629 Finnish normalized characters. Each test cohort used 16,432 disjoint held-out characters per language. The first draw changed every body. Exact endpoints and directed pair counts also fixed the unigram counts because the outgoing pair totals count every character except the last. All 288 lower-order body comparisons tied, along with their packet aggregates. Positional scoring and a recursive trail replay reproduced the 32 sealed picks, with maximum body score error of 1.14e-13 nat. [Sealed paired results](../../results/work/W089/paired.json) · [Independent replay](../../results/work/W089/paired_replay.json)

| Language | Natural wins | Changed positions across the cohort | Minimum / median trigram advantage, nats per packet |
|---|---:|---:|---:|
| English | 16/16 | 14,712/16,432 | 695.55 / 920.23 |
| Finnish | 16/16 | 14,723/16,432 | 536.90 / 653.39 |

All 63 uniform controls were different at packet level in every bank. The five finite Wilson fixtures had equal enumerated weights per string and empirical total-variation distances at most .0141. All 36,288 decoy body invariants passed independent recounting. The trigram and tetragram comparisons each gave 16/16 natural wins per language under both bank selectors. The first exact-trigram control in every packet tied the trigram score despite changing at least 820 of 1,027 positions. The strongest assembled controls were read in full. The exact-bigram selections contained broken words and syntax. The exact-trigram selections retained many recognizable words and clauses, alongside reordered phrases and malformed joins. [Uniform banks](../../results/work/W089/uniform_banks.json) · [Independent replay](../../results/work/W089/banks_replay.json)

| Matched table and score | English minimum / median natural advantage | Finnish minimum / median natural advantage |
|---|---:|---:|
| Bigrams, trigram score against best of 63 packets | 729.39 / 853.27 | 534.56 / 594.36 |
| Bigrams, trigram score against best per body | 542.40 / 624.32 | 383.23 / 408.02 |
| Trigrams, tetragram score against best of 63 packets | 123.94 / 169.08 | 86.11 / 134.35 |
| Trigrams, tetragram score against best per body | 32.77 / 61.97 | 20.09 / 50.53 |

### Score optimization and exact context

The optimizer beat the original by more than 1e-6 nat while changing at least a quarter of the packet in **16/16 English and 16/16 Finnish packets**. English gains were 124.35–219.93 nats, with a median of 179.56. Finnish gains were 173.20–246.72 nats, with a median of 195.42. The packets changed 896–933 English or 886–929 Finnish positions. No searches capped. Independent min-cost transport and connectivity branching verified all 288 integer optima, including 44 bodies whose optimum was strictly below the first assignment bound. The two largest-gain controls were read in full. Both had word fragments and broken phrases despite their high scores. [Graph-only optimization](../../results/work/W089/optimized.json) · [Independent certificates](../../results/work/W089/optimized_replay.json)

The context ladder independently verified all 1,728 integer optima and exact type counts, plus 24 uncontracted determinants. An order-4 scorer recovered 16/16 sources in both languages when the controls had been optimized for order 3. Order 5 similarly recovered 16/16 against controls optimized at order 4. Against order-5 optimization, order 6 recovered only 9/16 English and 5/16 Finnish. Order 7 recovered 14/16 in both, but could itself be beaten under exact 6-gram matching in 3/16 English packets. The inspected English 6-gram and Finnish 5-gram matches changed 371 and 302 positions. They retained recognizable clauses while changing who or what did an action. [Longer-context ladder](../../results/work/W089/contexts.json) · [Independent replay](../../results/work/W089/contexts_replay.json)

| Preserved order | Material optimized wins EN / FI | Singleton body types EN / FI of 144 | Median log₂ of packet type size EN / FI |
|---|---:|---:|---:|
| 2 | 16 / 16 | 0 / 0 | 1,396 / 1,413 |
| 3 | 16 / 16 | 0 / 0 | 278 / 310 |
| 4 | 16 / 15 | 1 / 3 | 64 / 65 |
| 5 | 10 / 5 | 24 / 51 | 24 / 15 |
| 6 | 3 / 0 | 60 / 95 | 10 / 5 |
| 7 | 0 / 0 | 107 / 121 | 3 / 2 |

Local counterexamples required far fewer changes. Exact-bigram transpositions yielded higher-scoring packets in 16/16 in each language, changing 14–18 positions in English and 16–18 in Finnish. Of the 557 English and 817 Finnish improving swaps at this order, 545 and 743 used letters alone. With exact trigram preservation, the next score still preferred a two-site-per-body alternative in 5/16 English and 9/16 Finnish packets. Exact 4-gram preservation gave 2/16 in each language. There were no legal transpositions at orders 5 or 6 in the sampled bodies. The independently checked maximum gains at order 2 were 19.35 and 18.46 nats. [Near-source exhaustive comparisons](../../results/work/W089/close_swaps.json)

### Transfer and word-preserving controls

The fixed prose transfer gave 16/16 natural wins in all four language-by-spacing cells against the best of 63 uniform decoys. The optimized decoy won all 64 packet comparisons and changed at least a quarter of each packet. The 14-of-16 calibration cutoff failed all four transfer cells. It admitted 0/16 real prose packets, 0/16 selected random controls and 16/16 optimized controls in each cell. The strongest spaced controls were read in full. Intact words and short phrases were interrupted by malformed word joins and incoherent sequences. [Cross-genre and space-removal results](../../results/work/W089/transfer.json)

The word-preserving controls exposed a different failure. Freely shuffling the original words gave trigram wins of 16/16 in English and 11/16 in Finnish. Matching the first and last letters at each word slot forced trigram ties in both languages. These ties survived changes to at least a quarter of positions in 4/16 English and 9/16 Finnish packets. I read both selected packets in full. The English control exchanged subjects and objects. The Finnish control reordered words enough to change relationships within sentences, despite keeping every original token. Exact word-bigram shuffles tied the character tetragram and the word bigram scores as well. They produced materially changed packets in 10/16 English and 0/16 Finnish comparisons at the original body lengths. [Word-order comparisons](../../results/work/W089/word_order.json)

Increasing the number of words addressed Finnish control scarcity. At 64 and 128 words, the exact word-bigram controls met the declared diversity criterion in both languages. Neither the character 5-gram nor word-trigram score qualified at either width. Both 128-word selections were read in full. The English selection scrambled long clauses into incomplete constructions. The Finnish selection retained coherent phrases, with changes to the sequence of actions and speech. At 128 words the median word LCS was 51 for English and 65 for Finnish. [Word-length results](../../results/work/W089/word_lengths.json)

| Words | Material controls EN / FI of 16 | Character 5-gram natural wins EN / FI | Word-trigram natural wins EN / FI |
|---|---:|---:|---:|
| 16 | 1 / 0 | 0 / 0 | 0 / 0 |
| 32 | 13 / 8 | 2 / 0 | 0 / 0 |
| 64 | 16 / 14 | 2 / 0 | 7 / 0 |
| 128 | 16 / 16 | 3 / 0 | 9 / 0 |

The diagnostic accounted for every character 5-gram change in the long comparison using only joins across a one-letter middle word. The finite check gave the same result over 18,880 exact word-table and endpoint classes. None of the 2,048 sampled Finnish word occurrences was one letter long, so all 16 Finnish character 5-gram tables still tied. The word-trigram comparison also tied because the counts of training-observed triples were identical. The factorization reproduced every word-trigram margin within 1.60e-13 nat. English had 138 one-letter word occurrences and lexical coverage was higher. Out-of-vocabulary counts were 384/2,048 English and 972/2,048 Finnish. [Tie decomposition](../../results/work/W089/tie_explanation.json)

### Score pressure under a local search

The simpler nondecreasing walk produced material score reversals by 4,096 proposals per body in English and 1,024 in Finnish. The probabilistic arm first met the rule at 4,096 in both. The unconditional control never produced a material reversal, even when keeping the best score it had seen. At the final checkpoint the nondecreasing arm was a median 63.63 nats short of the exact English optimum and 26.75 nats short of the Finnish optimum. It still beat the original materially in every packet. None of the runs capped. All checkpoint texts preserved their body tables. The tiny exhaustive check found symmetric proposal counts but 99 disconnected classes among 973 with multiple strings, so these walks give no exhaustive-search or mixing guarantee. [Score-pressure results](../../results/work/W089/pressure.json) · [Finite move checks](../../results/work/W089/pressure_move_replay.json)

| Proposals per body | Unconditional EN / FI | Nondecreasing EN / FI | Probabilistic EN / FI |
|---|---:|---:|---:|
| 0, 64 or 256 | 0 / 0 | 0 / 0 | 0 / 0 |
| 1,024 | 0 / 0 | 0 / 16 | 0 / 2 |
| 4,096 | 0 / 0 | 15 / 16 | 4 / 16 |
| 16,384 | 0 / 0 | 16 / 16 | 15 / 16 |
| 32,768 | 0 / 0 | 16 / 16 | 15 / 16 |

## Limits

The primary qualification is a paired ranking result under fixed, public-book inputs and the specified decoy sampler. It does not estimate a general false-accept rate. English and Finnish Kalevala are versions of the same work, and the two prose books extend the genre check without establishing broad language coverage. Character Hamming distance counts shifts as changes. The word LCS and manual readings supplement that measure, and neither supplies a blind readability judge.

The exact optimization claims refer to the rounded integer objective and to the specified tables and endpoints. Witnesses with margins over 1e-6 nat were independently scored using the unrounded probabilities. Types at high context order can be singletons or have very few alternatives. A lack of materially changed selections at those orders leaves other control laws and selectors open. The equal-character excursion walk is a bounded search with a conditionally legal move, so a failed motion or a flat score is not a class exclusion.

Only public texts and the published nine-length schedule entered the experiments. One filename-only discovery command recursed under `data/` and traversed `data/raw/`. It opened no file contents. Subsequent reads under `data/raw/` used the explicit manifest and Finnish source paths. The actual Eye transcriptions, private fixture and historical answer files were outside the inputs. The ignored bulk outputs are protected by a self-ignoring rule inside `generated/work_W089/`.

The useful contrasts within this item were the random and optimal cases, bounded search pressure, tighter tables, near-source alternatives, out-of-book prose, removal of spaces, and word-level controls. Beyond them, another draw from the same sampler would leave the methodological conclusion unchanged. Measuring candidate acceptance under a genuine decoder search requires a new output distribution and protocol.

## Next

Freeze a supplied-key synthetic decoder's full candidate lists, including near-correct wrong readings and optimized controls, and evaluate a score using syntax beyond local n-grams against those lists. About 90 minutes.

WORK_SUMMARY id=W089 verdict=TOOL readable=no gate=none eye_data=no minutes=43
