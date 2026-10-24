# Fresh analysis of the Noita eye messages

## Scope and timing

- Start: **2026-10-24 10:53:44 UTC** (13:53:44 Europe/Bucharest).
- Exploration ended and the hypothesis ranking was frozen: **2026-10-24 11:13:55 UTC**, approximately **20.2 minutes** after starting.
- Hard deadline: **2026-10-24 12:23:44 UTC** (15:23:44 Europe/Bucharest).
- Final stop time is recorded at the end of this report and in SESSION_LOG.md.

I read FACTS.md first, then messages.json and trigrams.csv. I did not read PROMPT.md, run.log, .git, earlier investigation notes, or outside sources. All reads of task data and all outputs stayed in this folder. The shell helper failed before executing; the analysis used local JavaScript modules through the Node REPL instead. Both transcriptions agree on all 1,036 triangle values and digit strings. There are 3,108 eyes.

This is an investigation report, not a claimed decryption. The hypotheses below were ranked before the targeted tests; two of the leading candidates then failed.

## Observations from exploration

### 1. The strongest evidence concerns relationships between labels, not their numerical sizes

E4 indices **68–101** and W4 indices **71–104**, using the supplied zero-based indices including the first value, form a 34-value bijective isomorph. There are **27 distinct labels and seven repeated occurrences** beyond their first appearances. Every repeated label in one passage repeats at exactly the corresponding positions in the other. None of the 34 aligned values is literally equal.

The two passages are:

    E4: 79 57 4 56 22 60 18 75 43 60 59 67 63 42 49 33 40 65 79 77 7 3 26 62 31 78 26 57 69 40 4 23 26 13
    W4: 63 5 37 19 43 66 47 53 34 66 23 73 31 54 38 77 67 11 63 79 6 22 21 51 69 74 21 5 17 67 37 29 21 60

Other strong examples are W4:34 → E5:33, length 33 with six repeats; W4:68 → E5:66, length 33 with five repeats; and W1:29 → E2:34, length 28 with seven repeats. Thus this is not confined to one pair of neighboring messages. Some late patterns also connect E3 with E4/W4/E5.

The longest passage's label map is poorly described by ordinary numerical arithmetic: even the best affine map modulo 83 fits only **4 of its 27 distinct correspondences**, after searching all 6,806 affine maps with nonzero multiplier. That is descriptive evidence against a simple numerical interpretation, not a general rejection of arithmetic constructions.

A 34-unit passage with 27 distinct symbols also looks more like an intermediate encoded stream than a raw sentence under a fixed substitution. As a deliberately small illustration, 34-character windows in the prose paragraphs of FACTS.md had 14–22 distinct case-folded characters. That tiny sample cannot establish the source language or rule out unusual prose.

### 2. The apparent four-step pattern is real relative to a simple null, but is partly copied content

Raw lag counts include **0/1,027** repeats at lag one, **5/1,018** at lag two, and **26/1,000** at lag four.

To reduce copied-opening effects, I removed the first value, then removed each message's longest initial prefix already present in an earlier message. The remaining tail lengths are 98, 78, 93, 99, 131, 118, 109, 99 and 93: **918 values** total. In those tails, lag-four repeats are **22/882**.

Against 2,000 frequency-preserving shuffled datasets conditioned to retain zero adjacent repeats, the lag-four count averaged **10.30**, with standard deviation **3.11**. The one-sided empirical p was about **0.0015**. Correcting the scan by taking the maximum absolute standardized deviation over lags 2–20 gave about **0.011**.

However, trimming openings does not remove later copied patterns. The 26 original lag-four events link into **15 groups** under the selected long isomorphs and exact copied passages. For example, E3:68, E4:77, W4:80 and E5:78 are corresponding events in shared structural material. Consequently the shuffled null breaks an important dependency, and its small p-value does **not** demonstrate a four-step cipher clock.

Literal four-wide avalanche blocks also look unpromising. With body blocks starting at indices 1,5,9,..., E4/E5 have changed blocks starting at 25, 29 and 37 that nevertheless retain **three of four** identical outputs. The original four-symbol difference bursts are interesting, but do not justify assuming a conventional four-symbol block cipher.

### 3. Most simple raw-eye geometry disappears under a suitable encoding control

Every full physical row has **39 eyes**, hence 26 standard triangles per row pair. All final row lengths fit wrapping a triangle stream without leftover eyes. The 34 inter-pair boundaries occur at multiples of 26.

I encoded 10,000 uniform 83-symbol streams with zero adjacent repeats into the exact supplied triangle coordinates and row shapes. Simple raw summaries—direction counts by row parity and column modulo three, horizontal direction pairs, vertical equality, and row-edge sums—showed no persuasive residual after allowing for the 55 inspected summaries. For example, there are **620** equal horizontal neighbors versus a control mean of **588.6**; the upper-tail p is about **0.078**. The most extreme inspected feature had an uncorrected lower-tail p of about 0.014.

This matters because the five raw directions are not expected to be equally frequent: packing 0–82 into base-five triples already imposes strong digit-position biases. It would be easy to mistake those biases for a geometric message. This check covers simple local summaries, not every possible geometric rule.

### 4. Alphabet support alone is less decisive about grouping and direction than it initially looks

| Scan | Observed alphabet | Adjacent doubles |
|---|---:|---:|
| Standard triangles | 0–82, all 83 values | 0 |
| Raw rows in alternating horizontal directions, then triples | 0–84, all 85 values | 16 |
| Raw rows left to right, then triples | 114 distinct values, maximum 122 | 17 |
| Raw columns, then triples | All 125 values | 5 |
| Reverse the standard value stream | All 83 values | 0 |
| Reverse alternate triangle row pairs | All 83 values | 0 |

The contiguous 85-value row-snake alphabet is a useful caution, not a competing discovery: regrouping a constrained leading pair of digits with a different last digit can fill the two extra upper cells. The standard reading remains more economical and uniquely has its observed anti-repeat property among the raw regroupings tested. Reversal, however, preserves the anti-repeat property automatically. Shared beginnings favor forward processing only if one also assumes messages share beginnings of their source material.

### 5. The first value's uniqueness is weak evidence by itself

Nine independent uniform draws from an 83-symbol alphabet are all different with probability about **0.638**. The stronger observation is the immediate agreement at values 66,5 following nine different first values. That disfavors an ordinary initializer with persistent influence, but does not distinguish a label, metadata, checksum, ordinary first data unit under a rapidly forgetting process, or a trailer if processing runs backward.

## Ten hypotheses, ranked before targeted tests

These are qualitative judgments, not mutually exclusive probability estimates. A lower-ranked alternative may survive a test that rejects a specific higher-ranked model.

| Rank | Hypothesis and one-line rationale |
|---:|---|
| **1** | **An evolving, relabeling-equivariant permutation state emits 83 labels from shared source material.** Long isomorphs at shifted positions suggest the same input acting on different states; the base-five numbers may merely name the labels. |
| **2** | **Each source character cycles through a fixed small homophone group, plausibly three aliases plus controls.** 83 = 3×27+2 is suggestive, and alias cycling can prohibit doubles while preserving passage isomorphs. |
| **3** | **A symbol encodes an overlapping pair of smaller source units.** Adjacent equal symbols would then require a tripled source unit, so zero doubles might arise without a special prohibition. |
| **4** | **A short-feedback or fractionating encoder has roughly four-unit influence.** Four-value differences and lag-four enrichment motivate this, although copied motifs and partial block matches weaken a literal block interpretation. |
| **5** | **The first value is ordinary metadata or an ordinary data item, rather than a cipher initializer.** Immediate agreement after different first values is easier to reconcile with a separate field or rapidly forgotten state. |
| **6** | **Processing runs backward or follows alternating row-pair directions.** Neither alphabet support nor zero doubles establishes the usual forward direction; common openings might be common processing endings. |
| **7** | **The source is structured non-language data or a formal grammar, encoded by a state machine.** Repeated high-entropy structural passages do not establish that the underlying units are English letters. |
| **8** | **There are two encoding layers: an already mixed inner stream and an outer permutation updated by prior input or boundaries.** This could explain high symbol diversity inside long isomorphs without requiring the outer layer to map directly to letters. |
| **9** | **Two coupled stateful lanes are interleaved by triangle orientation.** A four-step feature could be a two-step feature in each lane, though the raw geometry controls provide little encouragement. |
| **10** | **The triangle-number projection is secondary; row-snake or two-lane packaging is primary.** The contiguous 85-value alternative merits awareness, but its doubles and larger alphabet make it less economical. |

The explicitly nonstandard readings are 1 and 10 (numerical interpretation), 3 (plaintext unit), 5 (marker), 6 (direction), and 7 (natural-language source).

**What differs from ruled-out approaches:** hypothesis 1 proposes recovering state relationships from the data, not another dictionary key search in a named deck cipher. Hypothesis 2 is history-dependent per source character, not a fixed positional substitution. Hypothesis 3 concerns overlapping sub-character units, not one word per symbol. Hypothesis 7 excludes the already rejected coordinates, world seeds and game-text-template routes. I did not repeat the known numeric additive-keystream searches. The hidden-cycle check below instead tests an unknown ordering of the entire ciphertext alphabet.

## Targeted tests of the top three

### Test 1: evolving permutation states — strong structural support, no recovered mechanism

I scanned all cross-message starts in the prefix-trimmed tails for bijective isomorphs of length at least 24 with at most 25% literal equality. The statistic was the largest number of repeated occurrences beyond first appearances. This avoids rewarding long all-distinct stretches, whose isomorphism is almost automatic.

The data achieve **seven repeat constraints**, with the strongest example spanning 34 values. In **1,000 fresh random controls**, generated after the ranking was frozen with seed 424242, the maximum was **three**; none matched seven. The Monte Carlo p estimate using the add-one convention is approximately **0.001**. An earlier exploratory run of 2,000 controls likewise had zero matches. A planted 34-unit relabeled passage with seven repeats was detected correctly.

Controls preserve each trimmed tail's exact symbol counts and its absence of doubles. They use 30×length random-transposition proposals, rejecting swaps that create adjacent repeats. This is an approximate conditional permutation sampler. A 200-dataset check using 100×length proposals also produced no comparable match.

**Interpretation:** the relabeled structure is substantially stronger than chance under these simple nulls. It supports a common structural source viewed through changing labels. It does not prove equal plaintext, select a state-update rule, explain the anti-repeat rule by itself, or exclude intentionally constructed non-cipher data. Fresh controls are a random-seed replication, not held-out message data; the broader exploration was not globally preregistered.

I also checked a restrictive variant: all local maps being translations in one unknown cyclic ordering of 83 symbols. Such maps must commute. The four strong passage maps give **five observable composition comparisons, all contradictory**. For example, two maps applied to label 43 yield 29 in one order and 80 in the other. Thus an unknown common cycle does not rescue a simple cumulative-shift account, assuming the passage alignments represent equal source material. The broader noncommuting permutation-state family remains viable.

### Test 2: fixed cycling homophone groups — rejected under the shared-source interpretation

If aligned units represent the same source character, each map edge x→y must stay inside that character's fixed homophone group. I joined the corresponding labels from the four strong isomorphs and inspected connected components.

The strongest passage alone forces a component containing **seven labels**, already incompatible with three aliases. A concrete chain is **33→77→79→63→31→69→17**. Together, the four passages force **75 labels into one group**, leaving eight singletons. That cannot be a useful three-alias-per-character system.

For comparison, 1,000 random sets of bijections with the same map sizes had a mean largest component of **76.6** labels, with a central 95% range of **71–81**. The observed maps show no useful small-group partition. Generated examples of a real three-alias cycling encoder instead recover groups of size at most **three**.

**Scope:** this rejects fixed small homophone classes if the strong isomorphs are repeated source passages. It does not reject changing homophone membership or a different interpretation of those passages. It is not a rejection of every history-dependent homophonic scheme.

### Test 3: fixed overlapping-pair code — rejected directly

Give every label x unknown source endpoints L(x),R(x). For every observed neighboring pair x,y, overlapping source pairs require **R(x)=L(y)**. Unioning these equality constraints across message bodies, without crossing between messages, merges **all 166 endpoints into one component**. Every label is consequently forced to denote the same ordered pair. A fixed injective code with 83 distinct pairs is impossible.

All 1,000 random no-double controls of matching lengths also collapse this way; this is a model-consistency test, not a special nonrandom property of the real data. A generated valid overlapping-pair stream using an 83-edge code on ten source states retains **83 distinct assignable pairs**, and passes the diagnostic.

**Scope:** the fixed overlapping-pair reading fails. Non-overlapping pairs, variable-length units and state-dependent pair tables remain outside this test.

## The single idea I would pursue next

**Infer a small noncommuting permutation-state update rule from the long isomorphs, before assigning plaintext letters or guessing a keyword.**

The concrete starting material is the E4/W4/E5 passage network, including its different offsets before and after the middle of the messages. Recover the partial maps between the states that would emit those passages, then fit a tightly bounded family of position operations—such as a small number of cuts and swaps—rather than arbitrary per-position substitutions. Require one rule to account for the anti-repeat constraint and the local return to literal equality in E1/W1. Reserve correspondences from the W1/E2 family as a falsification target rather than adding another free map whenever a prediction fails.

This is the best use of the evidence because it exploits the strongest surviving structure and the demonstrated need to go beyond one common cyclic operation. It also gives an explicit failure condition. Another unconstrained keyword search, or interpreting the lag-four excess as a proven period, would not use what these tests established.

After testing, hypothesis 1 remains my leading family. The specific versions of 2 and 3 fall sharply; 4 and 8 are the most relevant surviving alternatives or refinements, not demonstrated solutions.

## Reproduction and saved evidence

The inputs are untouched; input_hashes.json records their SHA-256 hashes. Scripts use only local data and standard Node modules. From this folder, the principal commands are:

    node explore.mjs
    node explore_geometry.mjs
    node explore_isomorphs.mjs
    node explore_lags.mjs
    node test_permutation.mjs
    node test_constraints.mjs

The most useful machine-readable outputs are geometry_controls.json, lag_controls.json, isomorphs.json, targeted_isomorph_results.json, targeted_constraint_results.json, permutation_commutation.json and lag4_pattern_groups.json. HYPOTHESES.md preserves the pre-test ranking. The sampling helpers and structural scan are in null_helpers.mjs and isomorph_null.mjs. Auxiliary exploratory results are descriptive and are not additional independent tests of the leading hypothesis.


**Stopped:** 2026-10-24T11:20:22.311Z; elapsed **26.6 minutes**. The exploration phase took about 20.2 minutes; targeted tests, report writing and verification used the remainder. Finished before the 90-minute deadline.
