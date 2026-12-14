# W660 — Find relocated lines in the Aino lament (Codex worker, GPT-6, 2026-12-14T04:12:31Z–2026-12-14T05:20:27Z UTC)

## Result

I found 388 exact line pairs and 823 one-word variants in the Finnish Kalevala. None matched across 468,080,040 ordered placements.
Even tested alone, all 518 lines of runo IV fail within their first 14 letters under the specified repeat rule.
One match emerged only after allowing many signs per letter and long gaps. Opening-preserving and text controls show it is too ambiguous to support a reading.
This closes the stated shared naming of the printed passages. It leaves changing ciphers and other sources open.

## Test as fixed before running

Fixed 2026-12-14T04:13:14Z. Targeted searches in notes/IDEAS.md and data/research-map.json for Kalevala, Aino lament, relocated lines, runo IV and I2266-18 found no prior test of this menu. I2253-2 concerns island spacing and notes/HOMOPHONIC_KALEVALA_SCREEN.md concerns a different mapping and span. W621 and W637 link fixed quotations. G2253 F2253-8 describes reuse of field verse. G2266 I2266-18 concerns linked forms. Neither identifies the lines tested here.

Use Batch 32 Finnish K (held PG7000, W372 headings, NFC uppercase alphabetic runs). A is every runo IV verse plus the next verse. B is a verse in any other runo plus its next verse there. Require different second lines, ≥20 letters on each side. Compare joined letters for exact first-line repeats of ≥12 letters. Separately require equal word counts, exactly one different word at corresponding positions, ≥12 letters in unchanged words. Count occurrences by one-based file lines even for duplicate strings. Preserve this roster throughout controls. Empty arms give no test.

Batch 32 E via W625 physical reconstruction, corpus.py, messages.json and trigrams.csv. Ascending chart after dropping raw 0, head rank 66 outside search. Use all nine panels in natural order, zero-based payload offsets (add one for body), every ordered distinct-panel pair and contained start. C alternates a flag on even copies within an identical-letter run across words, resetting at each line. Even at line seams a repeated token implies a repeated rank. Require equality iff equality over A then B under one naming. Index first occurrences and replay with explicit pair constraints plus inverse maps. Report longest compatible prefixes at contained starts, first conflicts, and all hits. Plant 24 edge/interior matches per populated arm and change one binding throughout B to keep both local matches intact. Check planted coordinates by both methods.

For each arm count full joint hits. Compare to 999 N (uniform panel payload multiset permutations rejecting doubles including head joins) and 999 consistent word scrambles (shuffle letters once per distinct word across the entire roster then rebuild flags). Repeat the scan. Use Python Random seeded by big-endian SHA256(W660|arm|replicate), replicates 1..999, N in panel order and text in sorted word order. Inclusive plus-one upper tails, Holm .05 across four arm × control tests, require both and a hit for attention. Zero hits ⇒ both p=1 by definition, omit draws per C. Compatibility alone gives no reading. Zero excludes these print forms under C. Missing or failed checks leave the affected claim unresolved. No fitted recovery.

### Follow-up 1 — is the shared line alone enough?

Fixed 2026-12-14T04:14:43Z. Drop both continuations and their space requirements. Test C on just the first lines, then test only repeated-token implications, permitting collisions. Independently, remove every test except cross-panel identity of unchanged letters at corresponding positions whose flags agree. Compare the latter both with and without starts in [0,24) body cells. No significance credit for any survival. Count with independent signatures and direct indexed checks. Tighten this last test by adding only within-A equalities on the unchanged cells, still permitting any behavior of the differing word. Check edge plants and broken links. Record seam-flag effects.

### Follow-up 2 — unknown distances inside the line

Fixed 2026-12-14T04:16:27Z. Keep both flagged first lines, then both whole couplets, in two distinct panels. Allow arbitrary unscored signs anywhere, with the original token stream an ordered subsequence. First drop order as well, testing per-token two-panel frequency capacity, with and without distinct representatives. Then check ordered feasibility with repeated tokens constrained, ignoring inequalities. If needed, separately check C including inequalities for survivors. Count source × panel assignments, never infer a key. Independently replay the capacity test by nested demand sets or subset checks, and order by a second algorithm. Include tiny exhaustive and planted cases. A necessary-condition miss excludes all stronger readings, survival is diagnostic only. This asks whether gaps, including extra signs inside words, could explain the primary failure.

### Follow-up 3 — split spellings and lost source witnesses

Fixed 2026-12-14T04:18:21Z. Complement Follow-up 1 by allowing any number of signs per token, even combining both flag states of each letter, while one sign always requires one letter. Test complete pairs at original starts first, then discard both continuations and require unchanged corresponding cells with equal flags to carry identical signs. For whole pairs report survival both with and without that positional condition. Audit by repeated-rank positions and inverse maps, including artificial split and conflicting examples. No fitting or statistical credit. Then check C and equal-token implications locally over **every** runo IV line of ≥12 letters and each such line with any next verse in IV (≥20 in total), including those without another runo witness. Test joins to an unknown verbatim copy on a different panel by exact rank substring identity for the first line. Keep each complete A side in bounds. Replay from the independent verse parser, record any exceptions. This checks how much hinges on editorial source choice.

### Follow-up 4 — how many cells would have to be unreliable?

Fixed 2026-12-14T04:20:15Z. Keep original full starts and flags. Ignore any individual cells after tokenization. For each arm find the minimum erasures that could leave all equal-token implications true, still allowing distinct tokens to collide. Count every ordered placement. This is a conservative floor for C. Use the sum over tokens of count minus highest multiplicity of one rank, verify by independent duplicate counting over the full menu and check small exhaustive subsets. Return costs and coordinates only. Separately allow unlimited variants of each bare letter as in Follow-up 3 but require unchanged, same-flag positions to be retained and copied. Charge erasures anywhere else to make one sign imply one bare letter. Verify each minimum with disjoint conflicting groups or exhaustive per-rank subsets. These are deterministic margins only, with no partial-read or statistical credit.

### Follow-up 5 — one unknown replacement of unrestricted length on each side

Fixed 2026-12-14T04:21:52Z. For every runo IV line, keep a prefix and suffix totaling ≥12 letters, possibly deleting nothing or replacing an entire contiguous interval including word fragments. In two distinct panels allow arbitrary unscored nonnegative gaps of independent lengths in place of that interval, no continuations required. Keep C on all retained cells, allow either parity for the first run in the suffix independently on both sides (a relaxation even at zero gap). Use one placement per actual retained window when one flank is empty. Enumerate local occurrences then join by equality patterns, with explicit pair replay. Separate whole-word replacements and unrestricted intervals, count before and after the opening by requiring both first retained positions ≥23 payload in the latter. Report the maximum retained length and the first example, if any. Repeat for the original one-word pairs retaining their printed unchanged words. Test synthetic valid and broken links. A hit means only compatibility of fragments, no attribution.

### Follow-up 6 — can the adjacent context fit elsewhere?

Fixed 2026-12-14T04:26:30Z. Take the fully copied, split-spelling anchor survivors from Follow-up 3. Maintain every copied position and one letter per sign, allowing several signs per bare letter. Require each printed continuation intact somewhere later in the same panel after an arbitrary independent gap. If no pair survives, bound how much continuation the two sides can both carry by maximizing the smaller of the two supported prefix lengths, testing all placements. Record the full counts before and after insisting on any additional rank shared between continuations and absent from both anchors. Independently enumerate feasible tails using direct pair conflicts versus binding-set joins. Check 24 plants with separated tails and forced collisions. This combines the two freedoms that passed some marginal checks. No credit from selected short prefixes or gap survivors.

### Follow-up 7 — can a Finnish word fill the relaxed gaps?

Fixed 2026-12-14T04:31:16Z after seeing Follow-up 5 aggregate fragment counts. Inspect every surviving whole-word replacement and every interval survivor with both retained starts outside the opening. Count distinct placements collapsing parity choices. For each gap require one real word drawn from the alphabetic runs of Finnish K (all runos), with different words on the two sides. Include the original word if it fits. Nonempty internal gaps must be filled exactly. At an open edge try every fitting word length on that side. Rebuild flags over the full line, require C including both filled words and both flanks, never count a placement twice for the same two words. Report local versus joint counts and first coordinates. Independently validate the word check with pair constraints and the join with inverse maps. Check artificial examples. No evidence credit for these retrospective candidates. This tests the fragments only. Every unaltered IV continuation already failed locally.

### Follow-up 8 — check the single separated-context survivor

Fixed 2026-12-14T04:31:36Z after Follow-up 6 produced one full placement. Recover its coordinates and inspect both printed couplets, the alignments, further shared signs and gaps. Verify with a new full implementation. As a retrospective specificity check count all full Follow-up 6 hits over both arms together against 999 N, 999 text scrambles from the primary rule, and 999 shuffles holding the first 24 body cells fixed (arm head), rejecting adjacent doubles at joins. Use the same fixed pair roster, rebuild flags for each scramble and preserve which word was replaced. Repeat all gap choices. Inclusive upper plus-one tails, Holm .05 over these three comparisons. Check actual and sampled null counts independently, including artificial anchors and tails. A selected relaxation cannot give primary credit. Interpret frequent null survival as evidence of weak specificity.

### Follow-up 9 — specificity of the two tail windows

Fixed 2026-12-14T04:34:17Z after reading the separated-context witness. Hold the copied anchor and all coordinates fixed. At E5 payload 39 take every 19-letter IV verse, at W4 payload 35 every 18-letter verse outside IV. Also count distinct spelling pairs. Require the exact same bare-letter implication and additional shared sign as for the witness. Compare the full pair count by direct conflicts and by indexing the shared sign. Separately count alternatives among other occurrences of the very same anchor with those tail lengths. This measures ambiguity conditional on having selected the placement, with no tail probability.

### Follow-up 10 — are the alternatives real divergences?

Fixed 2026-12-14T04:37:35Z. Inspect the 672 ordered lexical completions. Count distinct ordered replacement strings, lengths, equal lengths, and genuine differences before the shorter word ends. A prefix relation alone can be explained by truncation. For each of the six placements independently enumerate candidate pairs via prefix tries and first divergence tests. Check whether either replacement is the actual deleted word of IV, and whether either completed line occurs anywhere in Finnish K. Separately tabulate how many distinct signs per bare letter the separated-context witness requires. These are constraints and diagnostics, no additional compatibility credit.

### Follow-up 11 — can word separators reduce the need for many signs per letter?

Fixed 2026-12-14T04:38:53Z. The single separated-context hit needs eight signs each for A and I. Keep the printed roster, aligned same-flag copies and one bare letter per sign. Permit zero or one unscored separator independently at each internal word boundary of both lines, with flags computed on the unbroken printed line. Check both zero/one and arbitrary unscored between-line gaps, in order in the same panels. Count all placements by minimum required upper bound on distinct signs per bare letter (the largest observed load), with and without an additional shared rank between tails absent from the anchors. Distinguish starts beyond the opening. Count different masks and offsets separately. Independently validate projections, replay the anchor and tail joins, plant separated copies and change a common sign. Recover Follow-up 6 exactly when internal separators are disallowed. No significance credit for this stress test. It asks whether the high load could be an artifact of stripping word boundaries.

### Follow-up 12 — do the gaps behave like separators, and do the actual continuations matter?

Fixed 2026-12-14T04:41:00Z after the 58 hits. Reconstruct every Follow-up 11 placement. Measure the smallest maximum inter-line gap. Count which optional separators could all be unused signs (disjoint from all retained letters), then a single such rank, and which mark every internal word boundary. Report the no-separator case separately. Independently check all coordinates. For a natural-verse control, hold the anchor pairs, mask budgets and panels fixed. Replace each distinct source occurrence's continuation consistently by a uniform verse occurrence with the same letter count and word count, from IV or outside IV respectively. Include the original. Draw for ascending source IDs from file-ordered pools, seed arm verse, 1..999. Reject a packet if a paired continuation becomes identical across sides. Record any singleton pools. Count all Follow-up 11 placements including both arms, then those with a new shared sign. Require both inclusive upper plus-one tails to pass Holm .05 for specificity. Compare the number of source pairs represented descriptively. Check observed and sampled draws independently. This is a retrospective conditional check only. No credit for the primary test.

### Follow-up 13 — erasures with a surviving 12-letter link

Fixed 2026-12-14T04:44:56Z. The 35-cell floor need not leave the proposed link intact. Return to both original menus without gaps, keeping the original flags when cells are ignored. Require both endpoints of at least 12 corresponding unchanged, same-flag positions to survive, in addition to C on all retained cells. First count how many aligned equal ranks there are and how many such links can simultaneously satisfy C. If fewer than 12 can survive, report the exact maximum. Otherwise compute minimum erasures conditional on 12 via maximum consistent subsets of the anonymous equality classes, counting each placement once. Cross-check the link census by separate algorithms, including tiny exhaustive subsets, positive and broken controls. Solve unrestricted C at the 35-cell floor separately by checking whether the first minima admit collision-free choices. No fitted key or partial text output. This quantifies damage needed to preserve the feature under test.

### Follow-up 14 — specificity and full-roster planted coverage

Fixed 2026-12-14T04:50:26Z. The first 48 plants test their own coordinates. To check whether even a genuine pair would identify an occurrence, use every printed source pair admitting legal adjacent ranks and all 72 ordered panel assignments. For each, construct a legal nine-panel synthetic packet of the E lengths with head 66, uniform no-double filler, a random injection on all occurring tokens, and a negative twin switching one shared token throughout B to an unused rank. Require all 83 ranks in each packet. Seed arm roster, one-based trial order exact then word, ascending file pairs and lexicographic panel indices. Cycle through first, random interior and last starts per side. Rescan **all** contained starts and both source arms on each packet. Count true hits, other occurrence and other-text aliases on identical spans, additional different spans, and all hits on broken twins. Independently enumerate fixed-span aliases by direct compatibility on equal-length source pairs, and directly replay every returned hit. A missed injected placement or acceptance of its broken binding invalidates the affected control. Accidental other-source hits are ambiguity, not readings. This is a finite conditional matcher check, no key-recovery gate.

### Follow-up 14 audit — all choices of broken token

Fixed 2026-12-14T04:54:26Z. Remove dependence on random token selection for the fixed-span control. For every legal source pair enumerate every shared token as the B-side break, including a change to any sign used only in A as well as an unused rank. This preserves both local patterns. Use equality codes and replay any collisions by direct pairs. Count genuine fixed-span ambiguities after collapsing identical normalized passages. This is a finite source-only calculation, with no additional Eye search.

## What was run

From the repository root, use `sh scripts/work/W660/reproduce.sh` (Python 3.9.6 standard library, clang++ C++17 -O3). Elapsed program seconds below include controls, with some overlap. All coordinates in [receipts](../../results/work/W660/) use zero-based payload offsets and panel indices 0–8 in E1,W1,E2,W2,E3,W3,E4,W4,E5 order unless named. The two integers of each pair in pairs.json are the original PG7000 file lines. Its locations map gives runo and next file line. All 22,795 verses fall within 50 runos. I used W637's verse parser, W625's physical check and W648's pattern helpers, independently re-read CSV values and re-parsed K using heading regex and alphabetic grouping. The complete occurrence lists agree.

| Task | Programs under scripts/work/W660 | Seconds |
|---|---|---:|
| Roster, placement, independent exhaustive replay | source.py, scan.py, replay.py | 0.49, 5.17, 18.77 |
| First lines, capacity, subsequences | anchor.py, capacity.py, spaced.py using W621/skip.py | 4.87, 4.77, 99.76 |
| Letter variants, every IV line | split.py, alliv.py | 8.84, 17.30 |
| Two full error counts, copied-site count | erasure.py + erasure.cpp, copied.py | 350.21, 20.70 |
| Arbitrary interval, independent enumeration | replace.py, wildcheck.py + wildcheck.cpp | 990.21, 227.20 |
| Separated contexts and conditional controls | context.py, surrogates.py + contexts.cpp, rivals.py | 30.92, 73.72, 2.82 |
| Lexical gaps and independent trie | lexicon.py, divergence.py | 23.66, 24.62 |
| Optional separators, replay and natural controls | separators.py, sepcheck.py + sepcheck.cpp, versecheck.py + verses.cpp | 23.30, 22.22, 113.79 |
| Aligned links and constrained erasures | links.py + links.cpp, linkcheck.py, quota.py, quotacheck.py | 44.66, 187.81, 5.48, 6.82 |
| Whole-roster plants | plantall.py, aliases.py | 1,724.35, 21.55 |

For the quick receipt audit use `python3 -B scripts/work/W660/verify.py`. All timestamps come from `date -u`, elapsed durations from monotonic timers.

I stopped an early interval implementation before it returned counts. It indexed one common token and then checked the rest separately. The completed version indexes all shared tokens at once, with the same menu and checks. The independent enumeration uses two inverse maps at every candidate placement. A separator control initially assumed breaking one link would destroy every alternative offset in a synthetic packet. That assumption failed. I corrected the check before the separator Eye run to require rejection at the injected coordinates, as in C. No sweep or result was retuned.

## Results

### Fixed C

| First line | Source pairs | Other runos | A/B locations | Ordered joint starts | Joint hits |
|---|---:|---:|---:|---:|---:|
| Exact | 388 | 47 | 54 / 310 | 152,579,840 | 0 |
| One replacement | 823 | 48 | 63 / 549 | 315,500,200 | 0 |

For lengths a,b the contribution of an ordered pair of different panels of payload lengths x,y is (x−a+1)(y−b+1). Every passage fits in every panel by length alone. The 468,080,040 placements count duplicates from repeated verse occurrences. They are dependent. Zero survived even the two local checks before joining. Consequently all four inclusive upper tails equal 1, also after Holm. Per C no null simulation was needed. No selected output to read.

| Arm and side | Complete length | Local starts | Longest prefix (ties) | Example file line, panel, payload start | First conflict (within passage) |
|---|---:|---:|---:|---|---|
| Exact IV | 33–45 | 36,369 | 13 (3) | 1713, E1, 20 | M at 6 and 13 gives ranks 63 and 65 |
| Exact other | 32–48 | 205,609 | 13 (6) | 18973, E1, 20 | same M conflict |
| Word IV | 32–49 | 42,273 | 13 (3) | 1713, E1, 20 | same M conflict |
| Word other | 33–49 | 362,052 | 14 (4) | 5906, W2, 11 | P at 6 and 14 gives ranks 61 and 25 |

The examples are independent local maxima, with no suggestion that two E1 placements could be paired. Since no first passage completes, the longest joint prefix in IV-first order is 13 in both arms. Every maximizing IV start has room for a second passage on another panel. Duplicate locations across arms reduce the direct replay to 945 passages and 625,482 distinct starts. It agrees on the entire prefix histograms. An equal flagged token at a line join rules out 21 exact and 352 replacement pairs immediately from the absence of adjacent equal signs, but the prefix failures occur even earlier.

All 48 inserted placements were found at the planned coordinates. In 48 controls changing a shared binding throughout the second passage preserved both local matches and broke the joint match. First-occurrence codes, pair constraints and the inverse join agree. Plant seed arms are plant-exact and plant-word, draws 1–24, choosing pair, panels, offsets, shared token then distinct ranks. The same seed rule applies throughout. These check the conditional matcher only.

### Follow-up 1

The first lines alone admit 244,985,024 exact-arm and 510,218,824 word-arm placements. No full local match on either side even dropping all inequalities. Requiring only corresponding unchanged, same-flag positions to agree across panels leaves 10,284 and 19,214 respectively. Ten word pairs lose at least one aligned position to a flag change. With both starts beyond the opening only 0 and 140 remain. Adding just the within-IV repeated-token equalities on those copied positions eliminates all of them, including opening starts. Direct checks and signature counts agree, with 24 injected and 24 broken tests per arm.

### Follow-up 2

| Text retained | Source × panel assignments | Individual frequency requirements pass | Distinct representatives exist | Ordered, even ignoring inequalities |
|---|---:|---:|---:|---:|
| Exact, first lines | 27,936 | 5,420 | 3,726 | 0 |
| Word, first lines | 59,256 | 9,476 | 7,994 | 0 |
| Exact, both couplets | 27,936 | 47 | 7 | 0 |
| Word, both couplets | 59,256 | 38 | 2 | 0 |

An individual requirement of (u,v) means a sign occurs at least u times in the first panel and v in the second. Augmenting paths and Hall subset checks test whether different tokens can have different signs. For order, each token lists ways of selecting its occurrences with enough room for intervening cells. Joint choices must have nondecreasing skipped-cell counts on each tape. The independent algorithm places constrained cells as early as possible while checking repeated classes. Both reject every assignment clearing the individual requirements, with 150 brute-force cases and 24 plants for each stage. The result allows unscored insertions even within words as long as they do not change the precomputed flags.

### Follow-up 3

For the reverse implication alone, one sign always denotes one bare letter. Full local starts then number 1 / 4 (exact A / B) and 2 / 2 (word A / B). No roster pair combines two such starts on distinct panels. Removing both followers and requiring aligned same-flag copies admits 1,542 exact and 46 word placements. None starts beyond the opening on both sides. These artificial fragment freedoms do not identify verse.

Removing the second source altogether gives a broader negative under the original repeat rule. All 518 lines of IV qualify by length. They fail at all 439,754 local starts even allowing collisions of distinct tokens. All 517 adjacent IV pairs likewise fail at 346,837 starts. This includes lines with no qualifying other-runo occurrence. Both maximum prefixes are 13.

### Follow-up 4

At least **35 erasures** are needed in each arm even ignoring inequalities. Inside each token class only one rank can be retained. Equivalently, group occurrences by their ordinal within that token and rank. Each group has mutually different ranks and allows at most one cell. Keeping the most frequent rank realizes this bound per token. Two implementations agree on all per-pair histograms and first minima. Checked against exhaustive masks on 120 tiny two-panel examples. The exact minimum occurs twice, at IV 1757 versus 7492 or 9754, E1 and W1 both at 15 (68 cells total). The word minimum occurs once, IV 1861 versus 4422, E5 and E4 both at 0 (70 cells).

With arbitrary letter variants but compulsory copies, only 1,542 exact and 7,968 word placements permit the mandatory cells themselves. None has both starts beyond the opening. The remaining minimum costs are 7 of 68 (IV 1500 versus 8207, E2 and E1 both at 2, four ties across panels) and 8 of 71 (IV 1669 versus 1972, E4 and W4 both at 7, unique). Exhaustive subsets within each sign class verify these minima, with 150 small controls. These bounds concern ignored cells at fixed offsets and flags. They are not distances for insertions or reflagged edits.


### Follow-ups 5, 7 and 10 — editing a line in both copies

Allowing arbitrary wildcard intervals creates many apparent matches. The two counts agree, including 24 positive and broken checks in the indexed search. Counts include the independently chosen incoming flag parities. The independent enumeration also recorded the 98 instances needed for the dictionary test.

| Allowed unknown part | Source choices | Choices with a match | Matches | Both starts ≥23 |
|---|---:|---:|---:|---:|
| Original one-word slots | 823 | 0 | 0 | 0 |
| Any one whole word in IV | 1,064 | 8 | 84 | 0 |
| Any interval in IV | 77,754 | 523 | 7,149,984 | 14 |

Only 208,278 unrestricted matches use equal incoming parities. Just 20 keep the maximum of 16 letters. One example is line 1487 retaining 7+9 letters in E1 and W1, both [14,44). The longest whole-word example retains 4+9 on the same line in E1 and W1, [2,44). The gap can be arbitrarily long within the panel, so these counts do not measure evidence.

After collapsing parity duplicates there are 76 whole-word and eight late unrestricted placements. Filling from all 19,933 K word types gives local matches on both sides for 12 and six, respectively. No late joint match survives. Six ordered whole-word placements accept 672 joint completions, **all truncations**. Each uses the first 12 letters of file line 1857, KYYNELVIERUS, at payload 0 in two of E4, W4 and E5. Each admits the same 112 ordered pairs of replacement words, 54 distinct words of lengths 1–5. In every case the shorter word is a proper prefix of the longer. Neither replacement is VIEREMÄHÄN. None of the completed lines occurs in K. The prefix-trie and direct enumerations agree. One-letter alphabetic runs were allowed even if they are fragments of printed words. No inferred text.

### Follow-ups 6, 8 and 9 — one match under two simultaneous relaxations

With arbitrary letter variants and an arbitrary line gap, 1,542 exact-line anchors leave 7,821,344 continuation placements, and 46 word-variant anchors leave 177,036. One exact pair survives. No word variant survives, and 12 is the longest common supported continuation prefix length in that arm. For the other exact anchors that length reaches 18. Pair conflicts and the independent rank check agree, including 24 positive and 24 corrupted synthetic tail placements.

The single supplied pair read in full, with payload slices, is

| Source | First line | Following line | Panel and ranges | Gap |
|---|---|---|---|---:|
| IV, 1464–65 | vaivoja valittoani! | Sitä itken, taattoseni, | E5 [1,18), [39,58) | 21 |
| VII, 2680–81 | vaivoja valittoani! | Kauan oon meriä uinut, | W4 [1,18), [35,53) | 17 |

Both copies are inside the known opening. Neither tail reuses any anchor sign. The entire E5 tail has distinct signs. W4 repeats rank 81 at offsets 2 and 13, both U. The sole shared tail rank is 57 at offsets 5 and 17, both T. A and I each need eight different signs and T needs seven. These are supplied verses compatible with sparse equalities after allowing two long gaps, with no plaintext read from the Eyes.

Across the whole two-arm separated-context menu, the one hit beats N alone. Of 999 draws per control, 0 ordinary N, 122 opening-preserving shuffles and 219 consistent word scrambles yield at least one hit. Inclusive p = .001, .123, .220 respectively, Holm-adjusted .003, .246, .246. Ordinary N destroys the shared opening. The latter two controls show why the placement has little specificity. The independent four-sign index reproduces the observed counts, with direct checks on draw 1 of each control and 24 additional artificial injections.

At the fixed tail windows, 89 IV verses and 2,800 elsewhere have the required lengths. Only 181 of the latter meet the internal repeat. There are 1,700 compatible occurrence pairs, **1,314 distinct spelling pairs**. Restricting to actual followers of that exact anchor leaves two roster pairs and only one of the selected lengths. The 1,314 alternatives describe the information in the two windows conditional on the anchor, without requiring that they follow it in the book.

### Follow-ups 11 and 12 — optional word separators

Independent scans agree on 3,156 exact and 571 word anchors. Only the exact arm has locally compatible later lines on both sides (14,496 combinations). Both arms have **zero** hits with zero/one-sign line gaps. Allowing arbitrary inter-line gaps leaves 58 placements across 35 exact source pairs. All touch the opening on at least one side. The smallest possible maximum gap is 20 signs. Of the 58, 38 have a new shared sign between tails. With maximum signs per bare letter of 6, 7, 8, 9 respectively, the counts are 5, 13, 29, 11. Disallowing internal separators recovers just the preceding witness.

Only one of the 57 using any separator keeps all separator signs disjoint from letters. It has a single separator, IV 1476 versus 2680 at the same offsets as the preceding witness. Only one marks every boundary, and it conflicts with letter usage. All coordinates and masks are in versecheck.json, in order IV line, other line, then panel, first offset, first mask, continuation offset, continuation mask for each side, then both gaps, separator count, disjointness, distinct separator ranks, extra transfer and largest letter load. Bit 0 marks the gap after the first word.

There are 68 matched continuation pools and four source slots with only one choice. After 38 rejected packets, 999 draws gave medians of 122 full hits, 36 with the extra transfer and 22 distinct source pairs. Upper tails for the two registered counts are .839 and .471 (both .942 adjusted). Rechecked the actual packet and draws 1 and 999 in Python. These controls preserve the exact anchor and count of internal word boundaries. They show no advantage for the printed followers under this permissive model.

### Follow-up 13 — retaining 12 aligned letters

| Arm | At least 12 corresponding equal ranks | At least 12 mutually compatible under C | Largest compatible count | Fewest erasures with 12 | Tied starts |
|---|---:|---:|---:|---:|---:|
| Exact | 72,406 | 6,930 | 15 | 36 | 7 |
| Word | 89,056 | 134 | 12 | 42 | 2 |

The corresponding pairs retained must have equal flags. Only 20 and zero of the 6,930 and 134 start beyond the opening on both sides. The seven minima in the exact arm include IV 1500 versus 8207 at E1 and W1 offset 2 (68 cells). The word minima are IV 1548 versus 14482, E4 or W4 versus E5 at offsets 0 (75 cells). Dropping the 12-letter constraint leaves exact C minima 36 and 35. In the exact arm neither of the only two placements at the relaxed floor of 35 satisfies the inequalities. In the word arm its sole placement does.

A direct enumeration of corresponding equal ranks and a shifted bit-grid count agree. I grouped cells by the joint token and rank equality classes. Within a compatible subset a retained class can include every one of its cells. A dynamic program bounds the score allowing rank collisions, then branches on incompatible classes. A separate search in order of token classes verifies each minimum over all 7,064 qualifying placements. Independent conflict-graph and quota checks each include 150 tiny exhaustive comparisons. The link graph was also checked on 24 positive and broken examples. No partial mapping is offered as a recovered key.

### Follow-up 14 — whole-roster specificity

The seam check leaves 367 exact and 471 word source pairs. Each was placed on each ordered panel assignment (26,424 and 33,912 positive packets, as many broken twins). For each trial draw the two offsets, shared token and ranks, then no-double filler in natural panel order. In these extra synthetic tests only, I reserved 66 from the random passage injection and from its replacement to accommodate edge starts. It can occur in the filler. Each packet uses all 83 ranks. Filler is sampled stepwise uniformly excluding the preceding rank, rejecting conflicting joins. Neither the source nor the injection is recovered from the packet. A prefix tree tests all printed patterns at each legal start. The fixed-span oracle separately tests all equal-length alternatives by pair comparisons.

For fixed spans, 87 exact and 25 word pairs are ambiguous by occurrence. The largest sets have nine and four members respectively, but each such set has identical normalized text. Breaking a B-side binding in every possible shared token class, including changes to ranks appearing only in A, yields no alternate fixed-span hits in 11,321 unused-rank cases or 32,218 A-only cases. An unused rank represents all unused names by symmetry.


The full-roster scan found all **60,336** true placements, plus 31,104 exact-arm and 3,024 word-arm copies of identical text at the same spans. There were no additional spans, no cross-arm hits and no hits anywhere on the 60,336 broken twins. These results validate conditional matching. They do not measure recovery of unknown words.

## Limits

The negative result applies to the held 1849 Finnish edition, the declared letter normalization and flags, forward contained payloads and shared token naming. CHECK_2253 F2253-8 concerns editing a field lament into the Old Kalevala. This screen does not identify those five lines or test the historical transmission itself. Ignored glyphs, deleted positions and extra signs are separate stress tests. Combining their freedoms would define another model. The retrospective comparisons are conditional diagnostics within each follow-up and supply no new signal. No fitted Eye key, decryption, recovery gate or held-out claim.

## Next

No further scan recommended for this spelling. The failure already occurs on individual IV lines, and the separated-context alternative does not distinguish the published continuations from controls.

WORK_SUMMARY id=W660 verdict=NOTHING readable=no gate=none eye_data=yes minutes=68
