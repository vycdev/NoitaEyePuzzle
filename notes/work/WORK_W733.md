# W733 — Cancel the running key between two verse openings (Codex worker, GPT-6, 2026-12-14 13:01:41–14:01:04 UTC)

## Result

No pair of word-start excerpts from either Kalevala book fits E1 and E4 for 20 characters under the original rules.
With plaintext feedback at delays 1 and 2, the first 64 clocks of the nine panels rule out **every fixed set of up to 30 ranks**.
On the original four alphabet shapes, just the splits at c3 and c6 rule out any shared additive history term.
With other delays and rescaled charts, only E1 and W1 can share a stream through their common length.
This rules out a shared aligned stream under the stated assumptions. It supplies no reading of the Eyes.

## Test as fixed before running

Tier 1, W733 in batch 42 only. Protocol started at the first local clock check after setup (13:02:33 UTC). All nine published inputs and opening relationships are exposed. This is a feasibility question with supplied passages. No fitted Eye key, plaintext search beyond the cribs, statistical selection, recovery run or gate. The fixed protocols below were recorded before their respective tests and grouped here for reading. Work is confined to this note, scripts/work/W733, results/work/W733 and generated/work_W733.

**Overlap.** Targeted searches of notes/IDEAS.md and data/research-map.json for two taps, running keys, plaintext feedback, autokey and verse openings found no exact match. IDEAS around line 27926 uses one old plaintext and one old ciphertext term on 83 labels with a constant. [W721](WORK_W721.md) tests feedback on earlier observed ranks under copy assumptions, [W716](WORK_W716.md) a scattered single-lag primer model, [W726](WORK_W726.md) equal histories under copy assumptions and [W714](WORK_W714.md) two Kalevala starts under letter-selected moves. Here two plaintext taps act together with a free shared clock digit on 82 ranks, with no assumed copy alignments.

**Frames and inputs.** Check data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order against all digits in data/derived/trigrams.csv. Use raw indexing c0 onward. Check the known c1,c2 = 66,5 and common prefixes of 24 and 20 from c1 for the first and last triples. Replay results/work/W671/deck.json once as a control, starting at identity with s = 234899046, p = 2147483647. Before each swap at i = 82 down to 1 set s = 16807s mod p and swap i with floor((i s + floor(p/2))/p). Check D9 after nine draws and D after 82, states 1465118639 and 278659395 and the unchanged deck after draw 83 at 1914101305. c0 comes from slots 74..82 and is external. There is no generator continuation.

Use scripts/work/W721/w721lib.py, 12 reset traces, each B in {D9,D} and start c1 or c3 with earlier fields retained. At each event SD deletes the previous glyph from fresh B (initial B[0] or 5 respectively) and takes the observed glyph's zero-based rank. M starts with B or brings 5 to the top by swapping at c3. Reject a top read. Read slot r, output y = r−1, swap the top and r, then either leave the tail (U0) or rotate it left r (U1). Check by inverse positions and forward physical replay. Payload clocks t start at 0.

**Alphabet.** Use data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately including front matter, NFC then uppercase, runs outside A–Z (also ÅÄÖ in Finnish) to one space, trim ends. Space last. Use each of scripts/work/W709/w709lib.py's eight KEYWORDS, unique in-alphabet characters first then unused ones in alphabet order. Map zero-based rank j to j or floor(82j/A) for A = 27 or 30. Test y[t] = x[t] + a x[t−1] + b x[t−2] + k[t] mod 82 with zero prehistory and arbitrary k common at each t. Test every ordered (a,b) in 0..81 squared except (0,0), including one-tap and nonunit cases. This is 12 × 6,723 × 2 × 2 × 8 = 2,581,632 named settings. Alphabet support ignores naming, leaving 322,704 tests for each panel scope. Check further aliases.

For all clocks with E3 as longest reference, compute d_i[t] = y_i[t] − y_ref[t] − a d_i[t−1] − b d_i[t−2] mod 82. Intersect X−d_i[t] over active panels including reference, X the set of letter values. Record the first empty clock or full survival. Independently run E1 minus E4 through the shorter trace, in particular [0,20), [0,40), [0,64). No nine-panel filtering of the pair.

**Why exact.** Subtraction forces the unique sequence d_i of plaintext differences, since the current coefficient is 1. Necessity follows by taking the reference x as a member of the intersection. Conversely choose any member at each clock, independently, and add d_i to get the other legal values. The reference residual y_ref[t] − x_ref[t] − a x_ref[t−1] − b x_ref[t−2] defines a common digit by the recurrence. Every value names a letter. Ended panels have no later constraints. Fixing letters only adds singleton restrictions on that clock's reference. This proves sufficiency without recovering any digit or letter on the Eyes.

**Passages.** For every pair rule passing 20, join the first 20 x values at all word starts with 64 characters available, using a per-book, per-key, per-map index reused across coefficients. Require E1−E4 = d at all 20 clocks, extend the same offsets to 40 and 64. Include equal offsets and retain multiplicities of repeated passages. Check every hit with E1 and E4 fixed in the nine-panel translations through the matched span, report also feasibility with unrestricted remaining clocks. No crossing books. Independently join forward sums x + a x[−1] + b x[−2] by their required y difference. Independently verify all alphabet failures and counts. Use exhaustive tiny direct common-key enumeration plus English and Finnish plants, nonunit taps, clashing third panels, repeated offsets and a changed last character. Python Random(733) for seeded controls. Each traversal has 1,500 CPU seconds. Failed checks, unverified negatives or caps stay UNKNOWN.

**Decision.** Empty intersections exclude those alphabet laws irrespective of passage source. An empty pair join excludes only its supplied excerpt model. A verified 64 pair passing the packet test merits follow-up only, with no extrapolation. A surviving relaxation alone is inconclusive. No p-values or claim of decoding. A complete verified negative on both questions is NOTHING.

### Follow-up 1 — Could any amount of prior plaintext change the split?

Fixed after A's primary counts and B's alphabet pass, before testing all split groups. The early failures suggest a stronger test. Replace a and b by **any** additive function of the previous plaintext history and clock common to all panels, including feedback of arbitrary length. Keep one fixed X and arbitrary k. Among panels with identical y prefixes, the x histories must be identical and conversely. Therefore at every node of the y prefix tree the set of outgoing ranks must fit a translate of X. This is also sufficient in this relaxation. Assign a translation per node and use injectivity on the current letter to preserve distinct histories on distinct branches. No function will be constructed on the Eyes.

Test all split nodes on all 12 traces for the four original sets and their translates and unit multiples (all 40 units mod 82). Find the smallest consecutive alphabet size that fits all forks for each unit step. Record the earliest obstruction including panel indices and ranks. Verify independently by explicit shift tests and maximum circular gap or direct comparison of relative supports. Include a brute force tiny history-function control. A contradiction excludes all such feedback on that chart, including the primary law. A pass at this relaxation carries no positive evidence. No change to the original decision. Keep 1,500 CPU seconds per traversal.

### Follow-up 2 — Remove the two delay and chart choices

Fixed after the split audit. Some unit rescalings pass the necessary fork condition. On the same 12 traces test both the full packet and separately E1/E4 through 64. Use both original shapes at EN27/FI30 with **every** unit multiplier and arbitrary translation. Allow zero, one or two arbitrary nonzero taps at any positive distinct clock delays that can affect differences. Identical reset implies zero differences before the first fork f. For horizon H use delays 1..H−1−f, so later delays are exactly redundant. Zero, one and two taps count once each in this parameterization. Include all zero and nonunit coefficients, suppressing duplicate zero taps. Record support, first contradictions and chart aliases, including the original two delays. Scope is alphabet feasibility only. A 64 pair passing this relaxation carries no inferred text or lead.

Use early failure with no feedback to discard all settings whose first active tap comes too late. Apply the same rule to the second tap after evaluating the first alone. Recheck by an independent filter in chronological order or by an inverse polynomial on the surviving prefixes. Compare against exhaustive tiny menus, the primary counts in the shared slice and planted long delays with wraps. Cap 1,500 CPU seconds per traversal. Failure excludes this larger additive family only where coverage agrees. Success does not change the W733 decision.

### Follow-up 3 — Test the lone rescaled pair without fixing names

Fixed after the two-delay counts. Only D9 M F2 U1, delays 11 and 37 with coefficients 68 and 44, FI consecutive step ±23, fits both openings through 64 up to chart translations. Check its first packet conflict and the end of its E1/E4 alphabet support without producing letters. Test all eight keywords in both signs through 64 on the Finnish book (same three join tiers, first qualifying offsets must have 64 available). Then allow **any** joint injection into the same 30 slots, hence both signs and every translated origin. Use all word starts, all contiguous starts and all starts after removing spaces. Include English in the larger 30-slot set. Allow equal offsets. Count only feasibility, no decipherment.

For the free naming screen, each signed difference divided by 23 fits uniquely in −29..29. Intersect the interval of possible positions for each repeated letter on either side separately. Filter with exact matching of letters to distinct positions. If both lists survive, enforce the differences on the joint letter graph, distinct positions and simultaneous placement in 0..29. Verify independently with per-letter masks or explicit constraints and direct plants. Cap each traversal at 1,500 CPU seconds and each join at two million individual offset pairs. A local contradiction suffices, an unfinished join stays UNKNOWN.

For perspective on one alphabet survivor only, repeat the complete Follow-up 2 **pair** menu through 64 on 199 shuffled-head packets. Python Random(733), one permutation of indices 0..73 per packet, filtered for each B to leave slots of 66 and 5 fixed and preserve 74..82, assign the other cards in priority order to free slots in increasing order. Same permutation across frames, machines and decks. Count all passing settings after the same translation deduplication. Use the inclusive upper plus-one tail for description only. No significance decision or lead. Stop this control at 1,500 CPU seconds and report the completed count.

### Follow-up 4 — Can *any* scattered alphabet carry two complete excerpts?

Fixed before computing this screen. Return to the original 12 traces and 6,723 coefficient pairs at delays 1 and 2. At 64 only, both original books separately, every ordered pair of word starts with 64 available including equal starts. Remove both the keyword restriction and **all** conditions on rank placement beyond a single shared injective letter table in Z/82 (including space). This is a feasibility test on supplied pairs, with no table or key output and no attempt at uncribbed letters. A verified empty pair list closes every such placement for these books and settings. A survivor would still need a separate packet check and is inconclusive.

For any setting form the 64-bit zero mask of E1 minus E4 plaintext differences. The aligned-letter equality mask of the two supplied windows must be **exactly** this mask by injectivity. Group by mask, preserving multiplicity. For each matching window pair impose edges X(left) − X(right) = d. Reject if a cycle conflicts modulo 2. Each trace has just four parity recurrences, so test all 48 at once in a machine word. For parity survivors check full differences mod 82, distinct values in each component and disjoint translation feasibility across components. Count each tier. Verify negatives with a second implementation using a different equality computation, parity consistency algorithm and independent generation of required differences. Include exhaustive tiny injection controls, arbitrary scattered bilingual plants, wrong final letter and a mod-2-consistent but mod-82-inconsistent cycle. Stop each traversal at 1,500 CPU seconds including both books, FI then EN, with counts on finished blocks and no credit for incomplete negatives. If needed, use matched completed blocks for partial reporting. This cannot promote a finding on the primary menu.

Implementation detail before the full sweep. Two timing probes on the first 256 distinct left windows (both methods, 3.06 and 3.47 CPU seconds including both books) suggested a possible cap. Exploit exact pair reversal symmetry. Equality and parity are symmetric. A table for one orientation negated mod 82 works for the opposite orientation. Count each unordered pair twice, except a self-pair once, always with the product of window frequencies. Use the same symmetry for the full edge checks and retain the full ordered menu. Run FI first in both traversals. Include the probes in CPU accounting.

### Follow-up 5 — Bound arbitrary scattered alphabets on the packet

Fixed before computing projected support. Drop the books entirely and ask whether **any** one fixed subset X of at most 27 (then 30) ranks can work with the original 12 × 6,723 settings, still with no fitted key. Use a relaxation that discards most parity constraints. Write B for the support of X mod 41 and D for the residues occurring twice. Then D ⊆ B and |X| = |B| + |D|. For each clock project its difference set onto 41 residues to obtain P, marking as Q each opposite pair (two residues 41 apart in the original set). For some translation r that clock must have P+r ⊆ B and Q+r ⊆ D. This uses the same r for both. Ignore all parity choices on singletons. Contradictions transfer to the true model. A surviving relaxation proves nothing positive.

Split on q = |D|. For q above a cutoff test P only with |B| ≤ A−q, sharing work across coefficient lifts mod 41. For smaller q test P and Q jointly with both cardinality bounds. Choose hard clocks first, translate the first to zero by symmetry, enumerate placements on prefixes with pruning as soon as either limit fails. A contradiction on any subset suffices. May cache projection-equivalent cases, change traversal order or use stronger subsets to settle caps. Start with A = 27 split at q ≥ 5, then try 30 (initial split q ≥ 7). Verify with independent code and direct small exhaustive enumeration, feasible full-size plants, opposite pairs, and zero/one/doubled projection cases. Keep 1,500 CPU seconds per traversal across the two thresholds, prioritizing complete verified coverage at 27. Report capped and unverified settings as UNKNOWN. No empirical tail or recovery credit.

Implementation detail during Follow-up 5. The reverse-order traversal started first. Its 27 checks completed and the opening blocks at 30 repeatedly hit the first 50,000-node renewal point on the small-D side with split 7. As permitted above, use split **6** at 30 in the other traversal. This trades an additional allowed residue on the large-D projection for fewer double-pair translations on the small-D side. The two partitions separately cover all q. No change of test, inputs or success condition.

### Follow-up 6 — Is the 64-clock packet itself decisive without books?

Fixed while the 30-rank long-packet traversals are still running, after two complete 27-rank exclusions. Test just the first 64 clocks in all nine panels, without supplying any book passage, at the same two taps. Allow **any** chart of at most 30 distinct ranks. This would put a chart-independent obstruction inside the requested matched span, without looking to the ends of the panels. The decision remains simple feasibility, with no recovered key or uncribbed letters.

Use a separate traversal C. For q ≤ 5 retain **full** parity coherence instead of the earlier relaxation. Each clock's difference set has two masks over residues mod 41, one for even ranks and one for odd. A translation rotates both by the same amount and may interchange them (CRT). Enumerate all such placements up to a shared global translation. Bound the total occupied slots by 30 and the overlap by 5. For q ≥ 6 use the projected support limit 24. Compute differences by inverse polynomial convolution. Check against exhaustive finite controls, full-size plants and the long-packet proofs wherever complete. A prefix failure implies full-packet failure. A prefix cap or surviving relaxation cannot decide the prefix claim. If a prefix caps, try full-length columns for a separate packet verdict, explicitly retaining any prefix gap. Limit this traversal to 1,500 CPU seconds, including any full-length fallback. No change to the original decision.

Independent replay for Follow-up 6 specified before the prefix run. D will use low and high rank halves instead of even and odd, chronological rank differences and true mod-82 addition with carry between halves. Check the same projected limit 24 and exact 30/5 overlap branch in reverse clock priority within equal sizes. Same CPU and node bounds. Require both traversals for an exclusion at 64.

Prefix renewal fixed after C. One 64-clock case reached 15 million nodes but was rejected on the full packet. To distinguish an unproved prefix from a necessary later contradiction, retry **only** residual 64-clock caps with the unchanged two traversals, at most five billion nodes each and the unused part of each original 1,500 CPU seconds. Keep both the earlier cap and fallback receipts. No new alphabet, clock choice or success rule.

### Follow-up 7 — Must the running key be different for every panel?

Fixed before testing other pairs. A nine-panel contradiction alone could allow two or more groups using separate streams. Test the weaker premise that **at least two** of the nine panels used the same aligned stream. For each of the 36 unordered pairs on each of the 12 traces, require the entire common length H (the shorter panel). Allow the chart, step and taps to differ **between** pair trials. Use the same shapes and exhaustive effective zero, one and two-delay menu from Follow-up 2, with L = H−1−f recomputed at the pair's first rank fork. Also count the original unit-one charts with delays 1,2 and nonzero coefficient pair separately. Do not constrain the other panels or require any given source. Identical lead-ins force zero differences and cannot supply independent evidence.

A complete absence on all edges would exclude any such reuse, even with arbitrarily chosen groups and unrelated keys on the other panels. A passing edge is only alphabet compatibility for that pair. It would not show the key was reused. Compare both independent sparse traversals, first-failure histograms and survivors. Test ragged common lengths and delayed divergence with planted pairs. Each traversal has 1,500 CPU seconds across the 36 edges. Report caps separately. No recovery, ranking or reading claim.

### Follow-up 8 — How unusual is pair reuse in the larger menu?

Fixed after the seven E1/W1 settings in Follow-up 7, before measuring any complete-pair control. Use the first 99 shuffled-head packets defined in Follow-up 3. This reuses controls for a new post hoc diagnostic and does not provide fresh validation. Repeat **all** 36 pairs, 12 traces, 60 translation classes and effective lags, through each shorter end. Use maximum count of chart/schedule settings on one pair and presence of any edge anywhere. Report inclusive upper ranks for perspective only. Recompute the same pair maximum with truly redundant taps on periodic charts collapsed by their periods. No threshold, SIGNAL or readability decision from these quantities. Use bit-parallel difference sets and check the counts against both Follow-up 7 traversals on the observed packet, plus direct small and long-lag controls. Limit to 1,500 CPU seconds and report any incomplete count.

### Follow-up 9 — Could different rank placements rescue the isolated pairs?

Fixed before testing their arbitrary placements. Take the seven complete-pair settings from Follow-up 7 and the one E1/E4 through-64 setting from Follow-up 2. Keep the trace and both delays and coefficients fixed. Remove all rank placement restrictions except a common alphabet of at most 30 ranks. Test all nine panels through 64 by passing the sparse inverse-filtered ranks to the zero-tap form of C and D. Verify the input transformation independently by impulse expansion and forward recomposition, including nonunits. Test a supplied 30-rank bilingual subset plant for each schedule. A verified empty result excludes just these eight schedules on the packet even after the placement relaxation. This does not exhaust simultaneous arbitrary placements and arbitrary delays. Ten million nodes per branch, 1,500 CPU seconds per traversal. Keep caps UNKNOWN. No new search over texts or selected keys.

## What was run

Reproduce at repository root with the pre-existing eyeloop Python 3.12.15 and NumPy 2.5.4. The system python3 alone lacked NumPy. No installation. One command at a time suffices. The two full-book arbitrary-placement traversals ran concurrently. Each run uses one computational thread. Native builds used the available arm64 clang++. Timing is per traversal. Output logs include CPU measurements and timed-stop coverage that can vary between runs. The [manifest](../../results/work/W733/manifest.json) records original hashes and sizes. The code checks assertions and writes only W733 outputs. The two primary traversals use the same public inputs, with [A.json](../../results/work/W733/A.json) recording hashes and charts and [B.json](../../results/work/W733/B.json) independently confirming the tables.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
s=scripts/work/W733
g=generated/work_W733
mkdir -p "$g" results/work/W733
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/modules"
python -B "$s/controls.py"
python -B "$s/main.py" A
python -B "$s/main.py" B
python -B "$s/forks.py"
clang++ -O3 -std=c++17 "$s/delays.cpp" -o "$g/delays"
python -B "$s/delays.py"
python -B "$s/randomheads.py"
python -B "$s/exception.py"
clang++ -O3 -mcpu=native -std=c++17 "$s/scatter.cpp" -o "$g/scatter"
python -B "$s/scatter.py" A
python -B "$s/scatter.py" B
clang++ -O3 -mcpu=native -std=c++17 "$s/projection.cpp" -o "$g/projectA"
clang++ -O3 -mcpu=native -std=c++17 "$s/projection_replay.cpp" -o "$g/projectB"
python -B "$s/projection.py" A
python -B "$s/projection.py" B
clang++ -O3 -mcpu=native -std=c++17 "$s/prefix.cpp" -o "$g/prefixC"
clang++ -O3 -mcpu=native -std=c++17 "$s/prefix_replay.cpp" -o "$g/prefixD"
python -B "$s/prefix.py" C
python -B "$s/prefix.py" D
python -B "$s/renew.py" C
python -B "$s/renew.py" D
python -B "$s/reuse.py"
clang++ -O3 -mcpu=native -std=c++17 "$s/reuse_null.cpp" -o "$g/reuse_null"
python -B "$s/reuse_null.py"
python -B "$s/rescue.py"
python -B "$s/reconcile.py"
python -B "$s/receipts.py"
```

[shared.py](../../scripts/work/W733/shared.py) imports the W709 keyword and normalization definitions and W721 trace rules. It checks every W671 draw and swap against modular exponentiation, the 1,036 raw trigrams against a second reconstruction, all 108 panel traces by inverse positions and exact physical frame-inclusive replay. No top read, no rejected trace. Twelve distinct full streams and twelve distinct E1−E4 difference streams. Payload lengths at c1 are 98, 102, 117, 101, 136, 123, 118, 119, 113. Subtract two at c3. E3 spans every clock.

[recur.py](../../scripts/work/W733/recur.py) intersects reference masks and uses byte-string posting lists for the x index. [forward.py](../../scripts/work/W733/forward.py) computes the inverse impulse h[0] = 1, h[t] = −a h[t−1] − b h[t−2] with negative indices zero. Convolving y rather than differences gives nine values up to one common translation at each clock. It tests all translations by packed Boolean arrays. Its independent join sorts forward sums and binary-searches the opposite side by the required y difference. No division by a or b. All 645,408 first-failure entries across the two scopes agree by per-cell digest, as do the exact join counts. A took 46.72 CPU seconds (46.74 elapsed), B 149.40 (150.67 elapsed), no cap.

### Controls and reproducibility

- [controls.json](../../results/work/W733/controls.json) took 10.36 CPU seconds. Directly tried every common digit string at lengths (3,3,2) mod 3 and (3,2,1) mod 4 for all observations, all tap pairs including zeros and all nonempty letter subsets. Both methods agree through the first contradiction or end on 2,792,766 scope checks. These include ragged tails, charts without zero and nonunits.
- All 48 full-rank planted cases returned their 64-pair in both methods and passed with the two sides pinned. Direct enumeration agreed on all 144 clean and damaged joins. A change at the last rank retained the intended pair at 40 and removed it at 64 every time. Each altered third panel left the pair intact and broke the pinned packet. All 48 duplications and 16 equal-offset cases passed. These are supplied-input checks, with no blindness or gate claim.
- Controls use fresh Python Random(733) per driver. Primary order is D9 then D, W721 rule order then EN consecutive, EN spread, FI consecutive, FI spread. Each case samples 24 offsets then 69 clock digits, with taps and keyword cycled by index. The delays driver draws tiny alphabets, common prefixes and tails then the planted sequences. Random heads use just the successive permutations. The exception driver samples synthetic left and right words, permutations and odd-trial mutations. The scattered-pair driver samples FI then EN rank injections and two starts each. All damage positions and full enumeration orders are in the scripts.

## Results

The [original screen](#original-menu) and [short split proof](#follow-up-1-results) settle the requested test. Two broader results separate the role of the supplied text from that of the alphabet.

- [Follow-up 4](#follow-up-4-results) uses just E1 and E4 with the books. Letter parity alone contradicts every pair that passes the equality filter, even with arbitrary rank assignments.
- [Follow-up 6](#follow-up-6-implementation-and-checks) uses all nine panels with no books. Two independent 64-clock proofs exclude every 30-slot chart under the original taps.

### Original menu

No alphabet law admits all nine panels, under **any** key digits. Across 322,704 settings without duplicate letter names the first empty clock was t = 0,1,2,3,4,5 in 80,676 / 25,822 / 98,143 / 63,209 / 17,467 / 37,387 cases. These are local payload indices. The following table counts settings passing E1 and E4 alone through 20, before the eight letter orders. The longest prefix measures alphabet support only.

| Letter set | D9 SD c1,c3 | D9 M F2 U0,U1 | D9 M F3 U0,U1 | D SD c1,c3 | D M F2 U0,U1 | D M F3 U0,U1 | Total | Longest |
|---|---|---|---|---|---|---|---:|---:|
| EN consecutive | 4,1 | 1,2 | 10,8 | 0,0 | 0,0 | 0,0 | 26 | 25 |
| EN spread | 0,0 | 0,0 | 0,0 | 7,0 | 1,3 | 5,3 | 19 | 32 |
| FI consecutive | 28,14 | 11,13 | 27,25 | 0,0 | 0,0 | 0,0 | 118 | 34 |
| FI spread | 0,0 | 0,0 | 0,0 | 20,8 | 12,8 | 28,20 | 96 | 29 |

All 259 passing difference vectors are distinct within their chart laws. The 259 pair settings yield **2,072 actual book joins**. English has 804,424 characters, 145,983 starts and 134,505 distinct 20-prefixes. Finnish has 539,802 characters, 71,536 starts and 62,236 distinct 20-prefixes. Both have eight distinct keyed orders. The index represents 16,432,960,658,792 ordered offset comparisons by multiplicity. There were **zero hits at 20**. Nothing qualified to extend at the same offsets or to pin on the packet. Even without book requirements there were zero pair survivors at 40 or 64. No selected outputs or inferred continuations to read.

### Follow-up 1 results

The [split witnesses](../../results/work/W733/forks.json) give a short proof, independently of any recurrence. At c3 E1 and E4 first split. At c6 W2, E3 and W3 separate after a common history. All 12 traces have the following obstructions.

| Deck and chart | Raw clock | Required difference | Why unavailable |
|---|---|---|---|
| D9 spread, both languages | c3 | ±1 | Smallest cyclic gap at least 2 |
| D consecutive, both languages | c3 | ±43 | Short arc 39 exceeds either width |
| D9 consecutive, both languages | c6 | W2 versus W3 at distance 37 for SD or 36 for M | Maximum distance 29 |
| D spread, EN | c6 | W2 minus E3 = 32 | EN values are 3j, 0 ≤ j ≤ 26. Neither 32 nor 50 is divisible by 3 |
| D spread, FI | c6 | W2 minus W3 = 4 | Gaps are 2 or 3, two successive gaps sum to at least 5 |

Thus even unrestricted additive past-history feedback with common reset fails on the original sets. All 5,103 tiny packet decisions agree with direct history-table enumeration. Of 1,920 nominal unit-rescaled fork tests, 44 pass. The best consecutive width over unit steps is 28 on D9 SD, 33 on D9 M, 27 on D SD and 42 on D M. Width here counts slots including endpoints. The separate fork computation took 0.51 CPU seconds.

### Follow-up 2 results

[delays.json](../../results/work/W733/delays.json) includes the chart aliases, first-failure counts and all survivors. The 160 scaled charts reduce to 60 up to translation. Each shape has 20 distinct unit images modulo translation, with signs paired. EN spread is itself a unit image of consecutive EN. For L eligible delays, count 1 + 81L + 81² L(L−1)/2 tap schedules. L is 133 for the packet and 61 or 63 on the two 64-prefix frames. The first possible effect of a lag j is f+j, so every later first effect inherits an already observed failure. A tried first delays descending with prefix reuse. B grouped by final delay and recomputed raw rank inverses from reset for all unresolved cases. All histograms and survivors agree, including 96 original chart/scope slices. The 60 small exhaustive and four long-lag (11,47) planted checks passed. Eye traversals used 1.41 and 4.04 CPU seconds.

| Scope | Nominal | After chart aliases | Pass |
|---|---:|---:|---:|
| All nine | 110,598,205,440 | 41,474,327,040 | 0 |
| E1 and E4 through 64 | 23,837,096,640 | 8,938,911,240 | 1 |

Every packet failure occurs by t = 12. The pair survivor on D9 M F2 U1 has lags (11,37), coefficients (68,44) and letter set 23j for 0 ≤ j < 30, equivalent to step 59 after translation. It fails the packet at t = 3 and fails the pair at t = 65. It has no bearing on the original two delays.

### Follow-up 3 results

[Random heads](../../results/work/W733/randomheads.json) gave at least one pair survivor in 121 of 199 controls over the full 8,938,911,240-setting menu per replicate. The descriptive upper rank is 122/200. The same code reproduces the observed count and the second traversal agrees on the original and first three controls. Total child CPU 162.76 seconds plus 7.23 in the driver.

The [exception check](../../results/work/W733/exception.json) found zero joint 20-prefixes in all 16 Finnish sign/keyword settings. At 64, even the **individual** repeated-letter intervals are inconsistent in every window, before enforcing distinct letters. The counts tried per side are below. At a given clock, for signed difference d the left position is in [0,29] ∩ [d,29+d]. Reversing d tests the right. Mask intersections and a second check for disjoint interval pairs agreed. All 400 tiny graph tests agree with exhaustive permutations. Supplied passage checks passed. CPU 13.44 seconds. A signed rank difference was initially compared to its mod-82 representative in a replay assertion, stopping before the book check. Reducing the input to that assertion modulo 82 fixed the comparison.

| Book | Word starts | All starts | Spaces removed, all starts | Surviving left / right |
|---|---:|---:|---:|---:|
| English | 145,983 | 804,361 | 658,368 | 0 / 0 |
| Finnish | 71,536 | 539,739 | 468,193 | 0 / 0 |

### Follow-up 4 results

**No 64-character pair under any common injective assignment of the letters to ranks**, including arbitrary holes and naming. This conclusion needs only the two supplied openings. It places no requirement on the other seven panels. The two independent traversals [A](../../results/work/W733/scatterA.json) and [B](../../results/work/W733/scatterB.json) produce the same counts below.

| Book | Distinct 64 windows | Ordered start pairs | Pairs matching ≥1 equality mask | Matching pairs × settings | Pairs passing parity |
|---|---:|---:|---:|---:|---:|
| FI | 70,726 | 5,117,399,296 | 800,190,176 | 1,266,326,888,852 | 0 |
| EN | 145,231 | 21,311,036,289 | 2,750,025,914 | 3,729,818,241,384 | 0 |

All 80,676 settings give 6,060 distinct required equality masks. The full nominal product is 2,132,140,469,255,460 setting/offset triples. Repeated texts were counted by their start multiplicities. Reversal negates both sides' rank values, preserving feasibility under an arbitrary injection. This normalization of the pair does not identify two settings or discard either ordering.

For a proposed pair, the letter variables are shared across both windows. Reducing the edges modulo 2 gives one binary variable per distinct letter, with no injectivity restriction needed after reduction. The edge labels must sum to zero around every cycle. Because the inverse recurrence reduces mod 2, coefficients with the same two parities on one trace impose identical binary edges. Traversal A uses the direct recurrence, SIMD equality of 64 character codes, and a weighted forest on letters. B convolves with the inverse impulse, compares five character bit planes and eliminates binary rows from the opposite end. They agree on every aggregate, with no cases reaching the full mod-82 check. No key constructed.

[scatter.cpp](../../scripts/work/W733/scatter.cpp) and [scatter.hpp](../../scripts/work/W733/scatter.hpp) verify 262,144 tiny edge decisions (all pairs of three-cell strings and difference patterns over four ranks, repeated to 64) against all permutations, including 21,088 compatible decisions. All parity masks also agree with direct binary assignments. Each of 48 EN/FI arbitrary-table plants fits. Changing the final repeated edge by 2 preserves parity and breaks full consistency in all 48. A and B took 514.18 and 411.34 CPU seconds respectively plus the timing probes and less than one second each in the drivers. No unresolved pairs.

### Follow-up 5 results

Both [A](../../results/work/W733/projectionA.json) and [B](../../results/work/W733/projectionB.json) contradict all 80,676 settings at 27. At 30, A contradicts all 80,676. B contradicts 66,065 before its CPU stop and leaves 14,611 **UNKNOWN in B**. No inference relies on a capped result. The separate 64-clock proof below addresses those settings as well.

For the projected-support bound there are 12 × 41² = 20,172 cases. A pair of coefficients mod 41 has four lifts, except (0,0) which has three allowed lifts. For each of the 80,676 lifts the small-D branch uses both P and Q. In both branches a placement of the first clock examined can be fixed to zero because translating every occupied residue preserves all costs. The remaining clocks are sorted by descending number of forced doubles then support size (support only for large q). The search discards a relative translation as soon as the resulting **union** exceeds a limit. If a column already fits without any added occupancy, that placement dominates all placements growing the union. The tests for many doubles need only a projected support of size at most 22 for 27, or 24 in A and 23 in B for 30. A contradiction at those bounds excludes larger q as well.

[projection.cpp](../../scripts/work/W733/projection.cpp) uses E3-relative differences. It tracks occupied sites and lower-bounds the required number of doubled sites by counting distinct directed gaps among mandatory pairs. If there are g such nonzero gaps, q(q−1) ≥ g. [projection_replay.cpp](../../scripts/work/W733/projection_replay.cpp) uses no reference subtraction, works with parity and residue bits, tracks unused sites and reverses the order within equal priorities. On the small-D branch both exploit a necessary overlap. If there are only r free pair positions, some member of any r+1 simultaneous required doubles must coincide with one already placed. A and B renew only capped branches at 50,000, 1,500,000 and 50 million nodes. A completed all rounds in 866.94 child CPU seconds. B stopped inside round two at 30, with 1,474.53 child CPU seconds across both thresholds. Each Python driver used under a second.

Direct placement controls in [projection.py](../../scripts/work/W733/projection.py) compare both bounds at 16,224 two-clock settings and 4,608 three-clock settings, with all relative translations, including wraps. Five full-length support plants and twelve ragged nine-panel plants with shared digits, coefficient lifts and 0–4 double sites pass in each implementation. The driver seeds Random(733), draws the three-clock controls, translated full-length supports, then the ragged packets. Per-trace status strings use index 41(a mod 41) + (b mod 41). Five characters record the projected bound then lifts 00,01,10,11 of the coefficient pair. Values 0/1/2/3 mean contradiction, relaxation pass, node cap and omitted. The zero tap pair is always omitted.

### Follow-up 6 implementation and checks

The same clock constraints have a useful exact form. After inverting the common linear filter, all panels at one clock can shift together by any rank. This follows from the same triangular argument as the original test. With q ≤ 5, use the union of **actual** occupied ranks. Adding a translation mod 82 is equivalent to choosing a rotation mod 41 and choosing whether to swap parities, because 2 and 41 are coprime. A feasible union must use at most 30 ranks and have at most five residues occupied twice. The search applies both tests after each placement. For q ≥ 6, rejecting every projected union of size at most 24 suffices. This branch is a relaxation only.

[prefix.cpp](../../scripts/work/W733/prefix.cpp) uses raw y convolved with the inverse polynomial. [prefix_replay.cpp](../../scripts/work/W733/prefix_replay.cpp) instead subtracts E3, updates the differences directly, and rotates actual rank halves, carrying across the 40/41 and 81/0 boundaries. Both compare exact and projected decisions against direct translations on 95,256 two-clock and 800 four-clock settings mod 6. Ten 64-clock English and Finnish planted supports and twelve actual forward two-tap plants with common digits exercise the full dimensions. Controls use Random(733), four-clock sets first, then bilingual charts and starts, then synthetic rank packets.

C's first native scan completed before the receipt driver stopped on a missing Counter import. After adding the import, the driver checked the complete ordered list of 20,172 computed groups, recorded the log digest and included its 317.66 CPU seconds in the same budget. The driver wall time in the C receipt is for the restart only. The reproduction commands run C from scratch. At the 500,000 and 15 million node limits, C left 53 and then one prefix branch unresolved. D9 M F3 U0 at a = 11, b = 36 failed on the full packet in 131,294 nodes, then on the prefix itself in 17,563,421 nodes on renewal. C used 322.76 child CPU seconds plus 1.35 on renewal. No target parameter or outcome rule changed.

D left 52 then one prefix branch unresolved on its first two rounds. The same exceptional setting failed at full length in 142,340 nodes and at 64 in 19,389,109 nodes. D used 418.03 child CPU seconds plus 2.94 on renewal. [C](../../results/work/W733/prefixC.json), [D](../../results/work/W733/prefixD.json) and the [C](../../results/work/W733/renewC.json) and [D](../../results/work/W733/renewD.json) renewals establish **0/80,676 settings feasible at 64, 0 unresolved**. The [coverage audit](../../results/work/W733/audit.json) counts each tap pair once. For the entire packet 66,065 settings have all four checks and 14,611 have A, C and D. The 64-clock proof includes all panels without a supplied book, rank order or chosen stream. A common invertible scale on the current letter would also be absorbed by rescaling the arbitrary rank set and the two coefficients.

### Follow-up 7 results

The [complete-pair search](../../results/work/W733/reuse.json) checked 11,617,344 original-chart pair settings before naming. **Zero** reached the shorter endpoint. Thus in those settings even one shared stream between any two panels is impossible. The enlarged menu covers 2,239,857,895,680 pair settings, 839,946,710,880 after chart translations. **Only E1/W1** permits any reuse. Even if each separate group could pick its own chart, delays and coefficients, at least eight independent streams would be needed. Eight suffice for bare alphabet support because the seven singleton streams are unconstrained.

| Trace | H | First fork | Chart up to translation | (delay, coefficient) pairs |
|---|---:|---:|---|---|
| D M F2 U1 | 96 | 22 | FI consecutive × 39 | (33,3) with (45,36), (45,48) or (46,26) |
| D M F3 U1 | 98 | 24 | FI spread × 23 | (16,32 or 73) with (33,33 or 74) |

For the spread FI chart, j and j+15 always differ by 41 before or after a unit scaling. A translation by 41 leaves the set unchanged. Thus the four lifts in the second row make identical feasibility predictions on this test. Seven settings reduce to four after this additional equivalence. There are no recovered letters here. Both traversals agreed on the histograms and survivors and [reuse.py](../../scripts/work/W733/reuse.py) rechecked all seven directly. Sixteen planted ragged pairs with common prefixes 2, 9, 20 and 24, lags 7 and H−1−f, passed. Random(733) draws a unit, left letters, a distinct right fork and remaining letters, then digits. Traversals used 25.41 and 99.24 CPU seconds on the Eyes with 2.41 seconds in the driver.

### Follow-up 8 results

[reuse_null.cpp](../../scripts/work/W733/reuse_null.cpp) packs the 60 chart tests into one word for each difference. The code counts a schedule once on a period-41 chart by taking its coefficients mod 41 and dropping zero taps. It reproduces all 432 observed pair/trace totals, 188 direct mod-6 checks and four planted schedule counts from the two earlier traversals. The [full-menu comparison](../../results/work/W733/reuse_null.json) used 472.47 native CPU seconds, plus 1.05 in planted oracle searches and 4.81 in Python. Random(733) generates the tiny queries and is reset before shuffling the heads. All 99 controls completed.

| Statistic over the 36 pairs | Observed | Controls at least this large | Inclusive rank |
|---|---:|---:|---:|
| At least one feasible pair | Yes | 79/99 | 80/100 |
| Most settings on one pair | 7 | 30/99 | 31/100 |
| Most after collapsing period-41 lifts | 4 | 32/99 | 33/100 |

The isolated E1/W1 passes are ordinary under this comparison. These descriptive ranks account for the expanded menu within each packet. They do not correct the post hoc choice of this diagnostic.

### Follow-up 9 results

All eight isolated settings fail the first 64 clocks of the nine-panel packet even allowing **any** 30 ranks. [rescue.py](../../scripts/work/W733/rescue.py) expands the inverse sparse polynomial by convolution and checks every input by forward recomposition. A separate direct recurrence on differences gives the same relative values. Both [traversals](../../results/work/W733/rescue.json) reject both branches of all eight cases. C used 0.050 CPU seconds, D 0.067. Eight supplied bilingual controls pass in both. Random(733) draws 30 sites with distinct residues mod 41, nine starts, then 64 digits. The E3 control uses one repeated anchor letter. No new readings.

## Limits

- These are finite decisions on common resets, fixed clock alignment, the specified two decks and 12 rank rules. The two-tap exclusion for an arbitrary set of 30 ranks assumes one fixed support shared across panels. It does not cover 31 or more ranks, independent starting states, changing alphabets or a different observation rule.
- The arbitrary-history split proof needs an additive contribution and the original fixed letter sets. Arbitrary charts and arbitrary delays were **not** jointly exhausted. Only the eight selected sparse schedules received the separate arbitrary-chart replay beyond the original delays.
- The two-book result concerns word starts with 64 characters available, the stated normalization, one shared injective rank table and the E1/E4 origins. It does not exclude other books, independent tables, omissions or adaptations. Follow-up 3 relaxed the text offsets only for its lone pair setting.
- One projection traversal timed out on a subset. Its missing proofs remain unknown in that implementation. The full-packet A proof and both 64-clock proofs independently cover them. There was no fitted Eye key, gate attempt, decoded panel or external claim.

## Next

Test delays (1,3) and (2,3) with all coefficient pairs and **arbitrary** 30-rank supports. The two 64-clock traversals give a starting budget of 25 CPU minutes each per delay pair, with no guarantee of completion. This would test the next unexamined combination of holes and delayed feedback.

WORK_SUMMARY id=W733 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
