# W695 — Rewind rejected action shuffles before the deal (Codex worker 2, GPT-6, 2026-12-14 08:25:53–09:28:38 UTC)

## Result

**No readable message.** I rewound whole candidate shuffles discarded before the posted deal.
Only six starting states can finish the requested table exactly there. All six require the singleton draw, and none gets past two payload glyphs.
Of 999 random endpoints, 723 admitted at least as many starts. The separate full-period comparison was only partly verified.
Reusing the shuffled array gave 252 complete numerical readings, all with the full 82-site alphabet and none readable.
Even varying the common rounding rule gave no complete panel with 37 or fewer sites. The source of the deal remains unknown.

## Test as fixed before running

Fixed 2026-12-14 08:27:03 UTC, before evaluating any of the new boundaries or bodies. The start in the heading is from the job. The publicly identified deal, opening relationships and lack of adjacent repeats are known. This is a Tier 1 literal trial with no key fitting, gate or holdout claim.

Targeted checks of notes/IDEAS.md and data/research-map.json for 234899046, 16807 with shuffle, duplicate tops, rejection/rewind with shuffle or actions, and pre-deal setups found no exact test. [W671](WORK_W671.md) fixes the posted deal. [W672 F](WORK_W672.md) allocates fixed pre-deal blocks. [W675 follow-up 2](WORK_W675.md) discards whole conflicting shuffles **after** the deal. [W681 follow-up 5](WORK_W681.md) rewinds repeated draws **within** a row. Here the last successful **whole shuffled permutation** must end exactly at the state immediately before the deal. Earlier draws are determined, including rejects.

* Use Batch 36 and W695 in IDEA_QUEUE.md. S = 234899046, p = 2147483647, advance s = 16807s mod p before drawing R(i+1) = floor((is + floor(p/2))/p). Exchange i with this index, starting at i = 82 and descending through 1. Verify [W671's trace](../../results/work/W671/deck.json) independently, including 82 draws ending at 278659395. B = D9 after nine exchanges or D after all 82. Slots 74..82 in increasing order give c0, a control. Read data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Independently reconstruct data/derived/trigrams.csv from its base-five digits and cross-check physical rows.
* Cross proposal stride 82 or 83 (include the final singleton draw on **each proposal** in the latter), shuffled identity or its inverse q, and A = 27,30,74,82. These are 16 boundary cells. Advance the stream even on rejects. Accept a row exactly when its top site q[0] is nonzero and new. Step back by whole proposals from S. Check every suffix, including possible initial rejects. Stop on a zero final top, previous use of the final top, more than A distinct nonzero tops, or 10,000 rows (unresolved remainder UNKNOWN). Give the proof. Start at each inferred predecessor and regenerate forward until first collecting A. Require termination at S and the exact deal next. Compare the entire set of legal lengths with direct forward rejection from every tested distance, using independent arithmetic.
* Take rows in acceptance order. For each B reset independently per panel. Copy c0 or c0..2 verbatim, begin at c1 or c3, emit deck[q[0]] and replace deck by deck[q[j]] at slot j. Use A–Z with space first and last for 27, A–ZÅÄÖ likewise for 30, [W676 L](WORK_W676.md) for 74, and CANON82 from scripts/tier1_game_seeded_keyword_autokey.py for 82. Count aliases, matched lengths, first impossible glyph and missing site. Check W675's legal.held and screen.py against direct forward simulation, physical encryption and a second decoding path. Require exact replay of all matched parts including frames and read every complete panel in full. Flag sustained English or Finnish even in one. Stop widening on credible text and require a single fixed setting, readable bodies and independent exact nine-panel re-encryption for a solution. No credit for numerical completion. No readable case means NOTHING for this menu only. Failed checks and incomplete cells stay UNKNOWN.
* Exhaust tiny decks and include forward plants with duplicates, zeros and leading rejection, impossible emissions, and round trips on both supplied data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt books uppercased with non-alphabet runs collapsed to spaces. Randomness uses Python Random(695), separate restarts for controls. Compare counts per cell and summed over the entire 16-cell menu with the **same 999** independent uniform nonzero PM terminals with replacement, reporting inclusive plus-one upper rank for the sum descriptively. A legal boundary alone gives no attribution regardless of rank. All null starts are checked forward too.
* Read conventions and prior work as above, AGENTS.md, ~/eyeloop/RESEARCH_STATE.md, data/README.md, scripts/corpus.py and W675 dependencies. No other Eye or answer sources. Write only this note, scripts/work/W695/, results/work/W695/ and generated/work_W695/. No commit or push.

### Follow-up 1 — vary the distinguished slot and remove the naming assumption

Fixed 2026-12-14 08:31:11 UTC after the six primary starts gave no complete panel. Check slot h=0 with every possible alphabet size 1..82. Also let any one of the other 82 slots be the fixed top throughout setup and use, with A=1..37 (the small alphabets plus punctuation). Accept q iff q[h] is new and differs from h. Emit there before gathering, so the emitted card is now at h. This also covers a physical bottom or a different numbering origin. Use the same pre-deal endpoints, strides, directions, decks, frames, 10,000 limit and stopping proof. Test **necessity** without fitting names. Record first failures by panel, maximum valid prefix and any complete paths. No full paths excludes every naming of those fixed pairs. If a complete panel occurs show its tokens and read the batch names where defined. Unnamed survivors supply feasibility only. Independently replay the histories and every trial by a different representation, check plants and tiny decks. No new attribution from boundary counts.

### Follow-up 2 — a start chosen uniformly is a different control

Fixed 2026-12-14 08:31:28 UTC. In the plants some different starts end at the same terminal. Compare uniform **terminal** weighting to choosing one of the original 16 rules uniformly and then a uniform **starting** PM state. Enumerate a complete generator period if feasible. For each terminal t let m_i(t) count all legal lengths under rule i. For every cell verify that the total over t is p−1 and reproduce the S and 999 control values. Contrast menu sum M=Σm_i by counting terminals with M≥M(S), and weighting those same terminals by M, denominator 16(p−1). Report cell availability and multiplicity, number of active rules, joint support and extremes. No significance or source claim under either prior. Use two independent implementations if feasible, verify full period, warm-up coverage, tiny exhaustive cycles and physical witnesses. Budget 35 minutes of elapsed computation per implementation maximum, up to two concurrent single-thread processes. Incomplete counts or disagreement leave the extra control UNKNOWN.

### Follow-up 3 — shuffle the same array again

Fixed 2026-12-14 08:36:40 UTC. Reusing the previous array would invalidate a simple list of fresh tops. Start U at identity and update U ← U∘P even on a rejection, with P either the next R shuffle or its inverse. Independently take q=U or q=U⁻¹ for the acceptance test and the action, in each case with h=0. Cross both strides and the four original sizes, 32 cells. Same display decks, frames, books, reading and replay rules. No alternate delays, seed fitting or attribution. This differs from W675's fixed number of post-deal cumulative rows.

For q=U, identify each prior top by its **slot in the final array**, including the initial top 0. For q=U⁻¹, try each terminal position of card 0 and undo each proposal on that position until the initial position can be 0. Count A+1 distinct values including the initial one. Require the final top never visited earlier, including initially. Stop at repeat of the final top, >A+1 values or 10,000 rows per path (UNKNOWN). Independently start at every distance through the last obstruction, replay in order and compare the entire boundary set. Check the positional reduction on exhaustive tiny tapes and physical plants with zeros and duplicates.

### Follow-up 4 — sensitivity to a common rounding convention

Fixed 2026-12-14 08:41:01 UTC before new sampler runs. [W671's rounding analysis](WORK_W671.md) admits 31 full display decks at S for the same nine-card deal. Fix the original fresh proposals with h=0. In **every** setup and deal exchange with i>0 take j=floor((i+a)s/p+b) with the same real a,b≥0, a+b≤1 throughout, conditioned on the nine known c0 cards. The singleton, where present, consumes one step and leaves its sole entry in place. Keep both strides, both row directions, D9/D from that very rule and both frames. Test the necessary condition of even one complete path, without fitting names or sampling the parameters. Include all sizes 1..37, explicitly tabulate 27 and 30 and replay any survivors. The question concerns the small alphabets. Extending to whole 82-site banks would permit essentially any wire with no adjacent repeat.

Partition the exact thresholds into constant-permutation regions. For an auditable fixed mesh first use 96 preceding proposals per stride, double the horizon if the last top has not repeated or width 37 has not been exceeded on every region (either obstruction suffices). Hard ceiling 10,000 rows as before, 15 minutes per implementation. Check the partition and feasibility with an independent route and physical plants. No signal from choosing a point, match length or boundary count. Zero full paths in verified completed regions excludes all these literal readings there. Surviving numerical flexibility is UNKNOWN. As in the primary trial, read any complete named panels and stop widening on credible prose.

### Follow-up 5 — could an 82-row table encode just a smaller alphabet?

Fixed 2026-12-14 08:49:32 UTC after reading the 252 complete in-place panels. With a full set of readers any nonrepeating body can pass the numerical test if the first card is available. Count distinct forced rows for each panel and the union for each packet, independently by row indices and by characters in CANON82. More than 37 excludes any choice of at most 37 rows assigned injectively to that alphabet, including a different subset in each panel if each crosses 37. Smaller support leaves the case open. Also check each complete inverse from the reported seed by replaying the **original exchange tapes** as actions, including a synthetic nonrepeating wire and a forced double per setting. No fitted names, message combinations or new literal settings.

## What was run

From the repository root run `bash scripts/work/W695/replay.sh` to reproduce the completed calculations. The script runs serially by default. The original jobs overlapped at most two single-threaded computations. I used the installed eyeloop Python 3.12.15, standard library, Apple clang++ 21.0.0, C++17 -O3 on arm64. The scripts use the repository's [W675](../../scripts/work/W675/) helpers for the main generator and inverse positions. The [independent code](../../scripts/work/W695/physical.py) uses Schrage arithmetic, remainder comparisons and explicit forward/reverse swaps. The screen uses literal rules and exact feasibility checks.

|Scripts under [scripts/work/W695/](../../scripts/work/W695/)|Elapsed seconds|
|---|---:|
|rewind.py with physical.py, tiny / plants / Eye / nulls|4.602 / 18.432 / 0.441 / 794.371|
|slots.py initial / corrected example replay|126.530 / 33.198|
|period.py and period.cpp, full cycle|1,599.981|
|parts.py and queue.cpp, first partition / second partition cap|1,915.179 / 1,250|
|peaks.py|12.222|
|inplace.py|10.750|
|support.py with tapes.cpp|5.124|
|regions.py, region.hpp, vertices.cpp, polygons.cpp, successful controls|54.687|
|82-draw vertices / polygons|94.874 / 43.624|
|83-draw vertices / polygons|182.238 / 94.303|

Times exclude compilation and setup unless included by that script. For the staggered forward check the first partition started at state 1. The second started at 1863868449 with `W695_LIMIT=1250` and `parts.py 1`. Its timeout yielded no credited counts. The replay script defaults to the completed prefix only. The optional `forward` mode implements both partitions and their comparison. [Audit](../../results/work/W695/audit.json) reduces the completed results. The staging check saw no staged files. Direct size checks covered 15 compact results totaling 447,947 bytes, largest 194,097. Bulk inputs to compiled checks are regenerated from pinned sources and written under generated/work_W695/.

## Results

### Why the rewind is exhaustive

Let t₁,t₂,… be the proposed top sites from latest to earliest, with t₁ from the row ending at S. A cut k rows back determines its predecessor uniquely as S·16807^(−k·stride) mod p. Running forward accepts the **first** occurrence of each nonzero site. Thus the final proposal is accepted as number A if and only if

1. t₁ differs from zero and from every t₂,…,tₖ.
2. Exactly A distinct nonzero values occur in t₁,…,tₖ.

The first condition can only be lost as k grows and the distinct count cannot decrease. Hence the stopping rule excludes **all** earlier starts, even across a generator wrap. When equality holds, record every cut until one condition fails. Extending through earlier zeros changes no row. Extending through a duplicate of a site other than t₁ moves the accepted occurrence earlier and may change its entire permutation. Counting only the shortest cut would miss those keys.

### The posted endpoint

[Primary receipt](../../results/work/W695/screen.json) gives both reset decks, inputs, reverse top lists, seeds, accepted proposal indices, bank digests and every panel trial. The order of each trial is bank, deck, frame length, alphabet tags, then nine pairs of matched zero-based row indices and first failure [absolute c index, glyph, required site]. Row numbers in the setup field `keep` are one-based. W671's complete trace, including the comparison floor draws, agreed. D9 and D both dealt **50 80 36 76 63 34 27 77 33** in engine order. The JSON, physical triangles and CSV agree on all 1,036 glyphs. Only c0 is checked by the deal.

|Draws per proposal|Action|Last top|First repeat, counting last as 1|Max distinct nonzero before repeat|A=27 cuts|A=30 cuts|A=74,82|
|---:|---|---:|---:|---:|---|---|---|
|82|Direct|38|17|14|None|None|None|
|82|Inverse|9|11|8|None|None|None|
|83|Direct|22|63|49|32|36|None|
|83|Inverse|19|74|44|33|41, 42, 43|None|

For the two 83-draw directions the first excess at A=27/30 occurs at 33/37 and 34/44 respectively. The longer repeat witnesses are from the larger A tests. No cap. The six successful predecessors below all regenerate exactly to S, then to the verified deal. No zero top occurred on these six routes. All rejects here are duplicate sites.

|Action|A|Proposals|Draws|Initial state|Rejected|
|---|---:|---:|---:|---:|---:|
|Direct|27|32|2,656|441198922|5|
|Direct|30|36|2,988|1854782702|6|
|Inverse|27|33|2,739|1333508606|6|
|Inverse|30|41|3,403|1559206364|11|
|Inverse|30|42|3,486|626397457|12|
|Inverse|30|43|3,569|955960919|13|

### Body failures

Each bank has distinct readers. After emitting the card at q[0], the new deck has that card at slot zero. Excluding zero rules out immediate repeats inside the payload. Every observed glyph therefore either forces **one** row or requires a missing site. This argument also applies if a different slot h is designated throughout.

The six banks are distinct even as unordered row sets. They give 24 unnamed packet settings and 48 named settings after the two space placements, or 432 named panel trials. **Zero complete panels.** The two alphabet orders per bank have identical paths. No text reached the reading threshold. Both implementations re-encrypted all matched positions together with the copied frames.

|Bank direction, either size|D9 from c1|D9 from c3|D from c1|D from c3|
|---|---|---|---|---|
|Direct|2 all|0 all|0 all|0 all|
|Inverse|0 all|0 first three, 2 other six|0 all|1 all|

Entries count consecutive payload glyphs before the first failure, including the shared 66,5 when starting at c1. For example D puts 66 at site 54, missing from all six banks. D9 leaves 66 at 66, available to the direct banks. They emit 66 then 5 but E1 next needs 48 at site 17 and W2 needs 49 at site 3. Both sites are absent. In the 83-draw inverse 30-site bank, extending the cut from 41 to 42 to 43 introduces earlier occurrences of 14 and 5, respectively. Their permutations change but none supplies the missing reader. This failure holds under arbitrary renaming of whole rows.

### Controls

[Tiny cases](../../results/work/W695/tiny.json) cover every length 1–7 top tape on 2–5 cards, 123,032 tapes, 3,117,814 cut/size pairs. I also used every sequence of five 3-card or three 4-card permutations in both directions, 43,200 cases, and 36,806 three-letter walks under every ordered injective nonzero-top bank on three and four cards from the reversed deck.

The [16 full-size plants](../../results/work/W695/planted.json) each contain an initial zero and a duplicate nonzero top. Planted lengths ranged from 35 to 681. The rewind returned every planted start and also the start after the initial zero. For example, the 610-proposal direct 82-draw, 82-letter plant has legal cuts 424–937. Across the two supplied books, decks, frames and compatible alphabets, all 1,152 prose panels (130,304 payload letters) returned exactly. A forced adjacent repeat failed at the intended site zero in each of 1,152 corruptions.

The [999 uniform nonzero terminals](../../results/work/W695/uniform.json) used 250,231 proposal rows shared across directions and 856,635 cell-specific candidate cuts. All 14,896 positive starts regenerated to their terminal, then dealt correctly. No cap. The sum of the 16 multiplicities had median 9, 25th and 975th order statistics 0 and 77, maximum 446. There were 60 ties at six and 723 totals at least six. Inclusive plus-one upper rank **724/1,000**. Four cells active at S gives rank **750/1,000**. The cells share terminals and histories.

|Stride, direction|27|30|74|82|
|---|---:|---:|---:|---:|
|82 direct|651 / 988|611 / 1,028|94 / 998|3 / 68|
|82 inverse|539 / 1,045|507 / 1,010|74 / 1,165|9 / 896|
|83 direct|649 / 1,010|611 / 998|108 / 987|12 / 644|
|83 inverse|526 / 915|486 / 902|64 / 1,083|7 / 1,159|

Each entry gives **terminals with a start / total starts** in the sample. Large alphabets can have rare endpoints with many starts each, making the sampled totals variable.

### Follow-up 1 — distinguished slot

[All slot results](../../results/work/W695/slots.json) retain the interval of legal cuts per size and the first failures through a digest. There are 161 starts at h=0 with A unrestricted, including the original six. Across the other 82 slots there are 12,674 starts for A≤37. Across both groups 12,767 distinct unordered banks with slot retained remain after collapsing aliases. The longest inspection took 74 proposals. Each table started on each deck with each frame. Zero of **462,060** panel trials finished. The best individual depths were 4 at h=0 and 15 otherwise. The best minimum across nine panels was 4 and 5 respectively. No permutation of the names can supply a missing row. The first display of a deepest example compared to the panel name length by mistake. I fixed the example selector and cached row inverses for the replay. The full trial digest and histograms stayed identical. The 15-glyph case is W3, stride 82, inverse, h=35, A=37, 49 proposals, D from c3, then glyph 34 requires site 25. Independent forward cuts and card positions agreed with physical lists. All 7,824 tiny tests and 415 full-size round trips with corruption checks passed.

### Follow-up 2 — whole period, incomplete independent verification

For a fixed rule, record the most recent occurrence of each nonzero site at proposal boundaries. Let b(t) be the timestamp of the A-th newest occurrence among these last occurrences. A setup started just before any row through b(t) has at least A sites by t. Later starts do not. Therefore the exact number of starts first finishing at t is b(t)−b(t−1) in row units. For stride 83 the top is that of the 82-draw shuffle ending one tick earlier. Maintaining a separate history for each phase makes it possible to count all terminal states by moving one draw at a time. This uses a cyclic stream unrolled in time, so it requires no assumption that the stride is coprime to p−1.

[First counter](../../results/work/W695/period.json) checked the order of 16807 by prime factors of p−1, preloaded 830,000 draws and required all 82 sites present in every history. Each of the 16 multiplicity sums is exactly 2,147,483,646. It reproduced all 16,000 counts at S and the 999 controls. It reports 1,567,418,258 / 2,147,483,646 = **72.99%** with at least six starts. Under a uniform rule and initial seed the reported fraction is 32,803,626,197 / 34,359,738,336 = **95.47%**. Each terminal is weighted by its total number of preimages. The first counter reports 2,007,393,544 endpoints with at least one active rule, 54 with all 16 and 625 distinct patterns of active rules. The receipt gives the endpoint count, total starts, peak and witness per rule in stride, direction, size order. These are single-implementation figures only.

The [independent forward implementation](../../results/work/W695/chunk0.json) physically dealt the relevant top sites and advanced each pending start as soon as its window reached the specified number of sites. Both counters agreed with direct enumeration on 12 small cycles. The first 1,250,000,000 forward endpoints include 912,326,119 with at least six starts. All 585 sampled terminals in that partition agreed, as did the peak multiplicity and its witness. The other 897,483,646 endpoints were assigned the remaining 1,250 seconds of the 35-minute wall allowance and timed out. **Full replication is UNKNOWN.** No extrapolation from that partition. The predeclared 999-terminal comparison stands independently.

[Physical peak checks](../../results/work/W695/peaks.json) verify the reported witnesses, including both ends and adjacent failed cuts of nonempty intervals. For instance, at terminal 84988290 the 83-draw direct 82-site rule works from every length 365 through 2,954. These 2,590 starts alone explain why a uniform start gives extra weight to certain endpoints. The witnesses establish attainability even without confirming global maximality.

### Follow-up 3 — persistent array

[In-place results](../../results/work/W695/inplace.json) use keys stride, invert increment, invert cumulative array, size and length. For a direct read let F map positions now to positions at the end. Initially F is identity at the end. Undoing P gives F ← F∘P⁻¹. Thus F[0] identifies the card now at top by its final position. In the inverse read the top is the position of card 0. For each possible final nonzero position r, step back by r ← P[r], requiring position 0 at the proposed beginning. In either version a valid k-row history has A+1 distinct tracked values from k+1 times, counting the initial top, with the final value never seen before. A repeat of the final value or excess diversity persists at every longer length. This proves the stop without guessing an initial permutation. It also accounts for rejected rows changing the array.

The longest reverse path inspected 667 rows. Direct forward simulation from each cut agreed, including every rejection. The two tiny permutation products above gave 43,200 tests with 74,960 legal cuts. Eight duplicate-and-zero plants and 16 prose checks passed. There were 40 distinct banks, 11/16/6/7 at sizes 27/30/74/82. The 2,412 named panel trials had **252 complete outputs**, all from the seven 82-row banks. The corresponding proposal counts are 367 for stride 82 with direct increments and inverse read, and 202, 304, 434, 493, 500, 552 for stride 83 with inverse increments and inverse read.

I read all 252 CANON82 renderings in full in the receipt's `texts` field. None is sustained English or Finnish. For example, the 367-row D9 c1 E1 text begins `EM8nez7Xd:äX0OsWFjzImv21`. Repeated openings carry through the inverse automatically. Once the first card is available, all subsequent nonrepeating glyphs are always available with 82 readers. The complete numerical inverses therefore supply no evidence of decipherment.

### Follow-up 4 — a common sampler for setup and deal

Write x=a and y=pb. For each positive i, is mod p is nonzero. The index is either floor(is/p) or one higher, taking the higher value exactly when sx+y ≥ p−(is mod p). Each draw therefore contributes a straight threshold line. A tie takes the high side. Moving infinitesimally toward (a,b)=(0,1) makes all ties strict while preserving all strict comparisons, since s<p. A further small move into the triangle preserves these decisions. No special lower-dimensional pattern is missed.

One implementation locates each open region where it starts at the left wall or at a crossing. Just to the right of that point, take the gap above its lower line. At a multiple crossing, process each distinct gap once. The second method clips the triangle by the nine required comparisons then recursively splits convex polygons. Both use integer signs on rational intersections. One rewinds by modular jumps, replaces each reader's row with its earliest occurrence as the window grows, and moves physical cards. The other rolls forward, swaps in reverse order to construct inverse permutations, re-accepts the suffix from scratch and updates card positions. They share reporting code only. I compared distinct sign-pattern digests, counts by direction, size, cut and depth, and a checksum including each first missing site.

[Controls](../../results/work/W695/region_controls.json) used nearest and the nearest proposal threshold to it with a=0, both directions, both strides and nine full panels. These exact ties reproduce the same side as nearest, so the 72 checks include 36 repeated paths. Stride 82 uses five sites and reduced text indices, stride 83 the 27/30-letter prose. On the first stride-83 plant, both programs found the same 22 full paths including all nine expected paths, but one reported the loop exit index 44 for 43 inspected proposals. I corrected that display to use the number inspected and repeated all controls before this Eye screen. The short plant horizon checks known cuts only.

Both implementations reproduced all 31 final decks at both strides. Their region and trial checks agreed. No region needed more than 61 rows. There were **zero full panels** in 692,112,456 panel trials. Even at A=27 or 30 with arbitrary row names, no path exceeded nine consecutive glyphs.

|Stride|Regions|Max rows inspected|Panel trials, A=1..37|Max depth|
|---:|---:|---:|---:|---:|
|[82](../../results/work/W695/regions82.json)|262,942|49|237,507,948|19|
|[83](../../results/work/W695/regions83.json)|245,210|61|454,604,508|9|

|Stride and action|27 starts / max depth|30 starts / max depth|
|---|---:|---:|
|82 direct|0 / —|0 / —|
|82 inverse|42,867 / 8|34,123 / 9|
|83 direct|122,518 / 7|116,177 / 7|
|83 inverse|121,905 / 4|169,314 / 4|

Here starts count region and cut pairs before deck and frame. The regions resolve the entire 96-row tape, so regions may differ only on unused proposals. This deliberately counts aliases. The interval proof concerns feasibility, and these counts carry no probability weight.

### Follow-up 5 — support of the numerical inverses

[Row support](../../results/work/W695/support.json) was **52–71** per complete panel and exactly **82 in every packet**. CANON82 character counts reproduced the row counts. Even selecting a different subset of 37 rows for each panel fails. This concerns one-to-one names and leaves homophones outside the test. An independent replay applied the exchanges of each cumulative row in reverse order at each letter, verified all 252 panels with framing and 28 arbitrary legal wires, 210,523,299 swaps altogether. All 28 forced doubles were rejected. This illustrates why mere completion is uninformative here.

## Limits

The original 16 boundary cells, six generated banks and their body failures are fully checked. This is conditional on S, a continuous stream, the specified acceptance rule and the deal following the final acceptance immediately. The additional tests change one assumption at a time. They do not cover arbitrary gaps, reseeding, rejection partway through a shuffle, other emission laws or all combinations of variants. The large numerical menus share rows, openings and histories. Their counts are coverage descriptions. No tail probability is claimed for a plaintext, the original discovery or a choice of author. No unknown key was fitted and no gate was run. The independent all-state control is incomplete.

## Next

One sharper variant would let inverse proposals abort early. In descending swaps the first exchange with slot zero permanently fixes the destination of card zero, hence the inverse reader. If already used, a program could immediately retry without consuming the remaining draws. This breaks the fixed-stride proof. A small-deck exhaustive test and a bounded backward search for this specific shortcut would take about 45–60 minutes. A cap would leave the affected histories open.

WORK_SUMMARY id=W695 verdict=NOTHING readable=no gate=none eye_data=yes minutes=63
