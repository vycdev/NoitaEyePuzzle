# W728 — Unpack four letters from three deck slots (Codex worker, GPT-6, 2026-12-14 12:16:37–13:15:56 UTC)

## Result

None of the 384 fixed settings passes both the keyword and padding rules across all nine panels.
I read all 500 individually valid outputs. None contains sustained English or Finnish.
Even with an arbitrary alphabet, any duplicated value and any shared bit pattern of length 1–32, nonzero padding rules out every one of 62,208 cases.
Allowing every shuffle generator start gives 981 keyword matches on format alone. Even dropping both format rules, no start allows 10% spaces without adjacent spaces with space at rank 26.
With spaces removed, all 79,992 samples from the English and Finnish Kalevala editions exceed both [letter repetition bounds](#follow-up-13--letters-without-spaces).
This closes the [fixed menu](#fixed-menu). The [wider spacing result](#follow-up-10--no-padding-and-no-selector-restriction) depends on the packing and space convention.

## Test as fixed before running

Fixed 2026-12-14 12:17:54 UTC before accessing the two Eye inputs. Tier 1, [batch 41 and W728](IDEA_QUEUE.md#batch-41-2026-12-14t115149z-ranking-job-by-worker-6). All panels previously exposed. No fitted key, held-out claim or recovery gate.

* Prior overlap. Targeted searches of notes/IDEAS.md and data/research-map.json for four-trit packing, ternary/base 81, deletion ranks, three slots and GOLAY81 found 1158-TERNARY81 and 1169-GOLAY81, both stopped by a fixed 81-label printed inventory. [W684](WORK_W684.md) had broad right-slot use, [W713](WORK_W713.md) allowed a spare tag, [W709](WORK_W709.md) rotated a homophone book. No exact duplicate found. Here 82 slots in a changing 83-card inventory carry four trits across letter boundaries.
* From data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order, compare every value with base-five reconstruction from data/derived/trigrams.csv. Check c1,c2=66,5, common c1 prefixes of lengths 24 and 20 in the first and last triples, and c0 against slots 74..82. Reproduce results/work/W671/deck.json with S=234899046, p=2147483647, advance s=16807s mod p then R(n)=floor(((n−1)s+floor(p/2))/p), swap i with R(i+1) descending from i=82. Take B=D9 after 9 draws or D after 82. Continue at 1465118639, 278659395 or (D plus a singleton draw) 1914101305. From each state shuffle a fresh identity of 82 with i=81..1. Use resulting Q or its inverse as code → slot. No further draws.
* Reset each panel. Preserve fields before c1 or c3 verbatim. At payload clock t from zero use scripts/work/W721/w721lib.py stable deletion, restoring B each event, initially omitting B[0] for c1 or 5 for c3, thereafter the preceding output. Use EN27 (A–Z space) and FI27 (A–Z except QXZ then ÅÄÖ space). Move distinct in-alphabet keyword letters first in encounter order, preserving remainder. For each of eight KEYWORDS from scripts/work/W709/w709lib.py take the low bit of the full cyclic uppercase code point at t, including letters outside the alphabet.
* Concatenate three trits per rank, zero-fill on the right, four trits per code, either high first throughout or low first throughout. Value 0 uses code 0 on even or 81 on odd, others own code. Require floor(4L/3) letters, L mod 3 trailing zero trits for L payload glyphs. Count first violation at a wrong bit, or nonzero padding at last clock if no earlier bit failure (bit wins ties). Record both marginal filters. Menu 3×2 directions ×2 frames ×2 orders ×8 keys ×2 languages = 384 packets, 3,456 panels. Read every complete literal panel, deduplicating only identical strings. Require sustained English or Finnish across all nine at one setting, independent exact re-encryption including frames for SIGNAL. Stop widening if credible text. No credit from padding. No readable joint setting means NOTHING for this literal menu.
* Decision only. Same 24 mechanical cells, duplicate v=0..80 with code 81, arbitrary alphabet and one common binary schedule of period p'=1..32. Each v and 81 forces opposite bits at t mod p' across all panels. Count a (v,p') once if consistent and all padding passes, regardless of smaller periods or free bits. Count bits alone, padding alone and joint, over 62,208 cells. Empty excludes only these rules. Any survivor inconclusive. No choice or text from free parameters.
* Independent replay via inverse deck positions, separate PRNG, base conversion in groups of twelve trits and explicit last-block checks. Cross-check both literal directions and decision counts, exhaust all short blocks through three glyphs including invalid tails, both zero codes, all three tail lengths, same- and cross-panel bit clashes. Plant all literal settings with supplied keys on packet-length excerpts from data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt, NFC uppercase, collapse nonletters including omitted letters to spaces, trim. Check both encoders and decoders. Python Random(728). Unverified or capped results UNKNOWN.
* Context only. Fresh Random(728), 199 shuffles of indices 0..73 each filtered to unpinned positions for each B, filling those positions in ascending order. Pin cards 66,5 in place and keep the deal fixed, share permutations across settings. Repeat literal menu, compare complete packet counts and panel totals descriptively. No p-value or promotion. Owned paths only WORK_W728.md here, scripts/work/W728, results/work/W728 and generated/work_W728.

### Follow-up 1 — does prose fit even if the whole shuffle is arbitrary?

Fixed 2026-12-14 12:22:25 UTC after the literal and padding results. No alphabet, bit, duplicated value or shuffle search. Drop the padding and bit tests. Keep all complete 3-glyph groups only. For each, the first slot contains the first letter plus one trit, the last slot contains the fourth letter plus one trit, and the middle slot is determined by the two middle letters up to the spare spelling. This yields three disjoint sets of observations.

* For any k, the k most frequent first letters can account for at most the mass of the 3k+1 busiest first slots, similarly for fourth letters at last slots. For the k most frequent middle digrams use k+1 slots. The extra one allows any single duplicated value. For **any** starting deck, replace slot counts by printed counts and double those capacities, since slot j exposes only B[j] or B[j+1]. The latter bound even allows different deletions. Sum over the three phases the nonnegative maximum excess of plaintext counts over these envelopes across k. This lower bounds changed characters needed at the supplied alignment. Keep strongest (smallest) excess across D9,D for each packet, and separately the all-deck bound. Positive excludes the given source packet, zero inconclusive. Record phase contributions. No plaintext inferred.
* Compare 1,999 fresh draws per language × frame × source law from Random(728), contiguous offsets uniform with replacement at full decoded lengths in the same normalized books. Use independent panels, then the same samples copying the first ceil(4g/3) letters from E1/E4 to each triple partner for g=24/20 at c1, 22/18 at c3. This forces at least the opening when using a common selector. In each of two scopes (fixed decks, any deck) flag **source tension only** if every one of eight inclusive plus-one fractions (1 + zero-excess count)/2000 ≤ .005. No population claim about other prose or positive lead. Add 199 structure controls from fresh Random(728) shuffling c25 onward inside each panel, rejecting adjacent doubles, comparing the slot bounds on the same samples descriptively. Preserve frames, counts and both triple openings.
* Check the envelopes by independent cumulative histograms and direct counting, verify all sampled source decisions twice. Require zero false rejection on real-length plants from both books and both laws with arbitrary permutations of decks, code maps, letters and duplicate value, independent spare choices. Include tiny exhaustive capacity checks and deliberate changes, respecting the distance bound.

### Follow-up 2 — repeated triples under every starting deck

Fixed 2026-12-14 12:26:22 UTC after the all-deck frequency test proved weak. Allow any common B, any common code map, any per-occurrence use of one spare, any alphabet and padding. Use only complete three-glyph groups starting at c25 or later. For four corresponding letters ABCD, ABC forces the first two four-trit values and BCD the last two. In each phase compute X, the sum over plaintext triples of occurrence counts above two (positive part). Sum the two X's. The following upper bound needs no text on the Eye side.

* Group by two consecutive values instead. Merging bins cannot decrease X. Charge each repeated printed digram beyond its first occurrence once, leaving distinct edges a→b. Two ordinary slots give at most two edges, since a has two possibilities and fixes b. Let I,J be the two unordered endpoint pairs of the slots for the duplicated value, U their union. Maximize the following charge over all distinct I,J including overlap, jointly for the two phases.
* Special first only. For each of I,J the second ordinary slot produces a fixed b regardless of which endpoint printed a (it is a different slot). Beyond two edges, charge a shared out-neighbor of the two ends of I or of J. Each such pair of edges can pay only once among distinct edges. Special second only. At most two a's per first slot, so excess requires a with edges to distinct b's from I and J. Charge each such common in-neighbor for each unordered cross pair, skipping loops and duplicate pairs. Both special. One bin, at most eight distinct edges (two first slots × two endpoints × two second slots), all inside U. Add positive part of min(8, induced edge count) minus two. These charges can overcount, safely. No free key material or text reported.
* Verify exhaustively on small orders and synthetic printed traces, including adjacent duplicate slots. Independently recompute the maximum by a different representation. Require no violation on supplied-case plants. Fresh Random(728), 9,999 independent packets per frame and language in frame then EN/FI order, with the Follow-up 1 lengths and books. Copied opening partners give identical tested windows. For each pair of frame and language report (1 + number with summed X ≤ bound)/10000. Require all four ≤ .005 for source tension, never a positive lead. Report X by phase and ceil(positive excess/2) as a lower bound on character changes for fixed alignment. A failure to distinguish leaves the all-deck comparison inconclusive. This is a new post-primary test.

### Follow-up 3 — all offsets, arbitrary alphabets and spare choices

Fixed 2026-12-14 12:29:39 UTC after the repeated-triple comparison. The Finnish distribution still overlaps the bound. Here take the exact finite hypothesis that panels come from contiguous substrings of one of the two normalized books, arbitrary independent offsets with reuse, no edits. Keep the primary lengths and alignment. Test D9, D and arbitrary B. No text, offsets, letters or maps selected or reported. No period or padding checks. Two tests.

1. For each panel and each offset, first and fourth letter positions separately (include the available first letters of partial groups). For fixed B every slot holds one endpoint letter per phase, so resolving conflicting letters costs at least total occurrences minus the largest count at each slot. Each letter can occupy three slots, one letter up to four. For arbitrary B a printed glyph can support two endpoint letters, each letter six glyphs and one up to eight, since each slot borders two cards. In each phase also bound substitutions by the total above these per-letter capacities, keeping the most frequent entries. Take the larger of the two bounds per phase, sum over phases then minimize over offsets. Sum panel minima to get a necessary substitution count even allowing different alphabets, code maps and spare choices across panels. No insertion or deletion bound.
2. With a common alphabet, deck and map the common opening g forces floor(4g/3) initial letters in common. Intersect zero-cost offset sets on this prefix for each triple. For two excerpts with l equal leading letters, r=floor(3l/4) leading four-trit values must agree. On those r clocks mark each differing output pair that follows equal barred cards. Both glyphs must be among at most four cards U at the two duplicated slots. Also, two successive differing pairs cannot both be ordinary unless the second is the reverse of the first. Indeed the first ordinary slot read in parallel leaves adjacent barred positions if its outputs differ, so another difference requires selecting the gap between them. Require one U covering all forced pairs and at least one pair in every such disjunction. Allow any subset of at most four labels. Apply even to identical offsets. Count triple feasibility by prefix joins and this monotone common-length test. A failed triple suffices. Overlap, unequal lengths and identical offsets allowed. No fitted key.
3. Double check all offset minima and zero sets by two implementations, prefix joins by direct letter tests versus indexed prefixes, U-cover by exhaustive sets or disjunction replay. Exhaust tiny supports, adjacent spares, and supplied positive and deliberately changed excerpt cases in both languages and both frames. Cap each implementation at 15 CPU minutes and each triple at 5 million direct candidate triples. Verify sufficient contradictions first. A capped conclusion stays UNKNOWN. No source generalization.

### Follow-up 4 — count every slot permutation

Fixed 2026-12-14 12:32:32 UTC while Follow-up 3 runs. The primary padding contradictions use six specific maps. For each of the four SD traces now count all 82! maps, preserving the same bit and pad rules. No output beyond counts and rates. In particular no selected permutation, feasible schedule, names or plaintext.

* Keep zero as the duplicate and each W709 bit schedule, then allow any duplicate v with declared period 1..32. Count ordered slot pairs passing bits and exact permutation counts with simultaneous padding. For periodic schedules report (map,v,period) admitting some schedule once, and totals weighted by number of consistent length-p bit strings, including nonprimitive strings. Both digit orders have the same counts after summing v by trit reversal. Alphabet and language do not multiply counts. Zero exact count excludes the specified settings even with arbitrary shuffle history for that B. Positive is inconclusive. The counts measure how selective the format is, with no evidence of a source.
* For each slot take maximum required trailing zeros over panel ends, aggregate the two slots assigned to v, then count injective assignments of the remaining 80 distinct values by nested capacities (9,27,81), subtracting v where eligible. Check by independent per-value dynamic counting or enumeration of all restricted terminal assignments, with clocks via absolute differences instead of residues. Exhaust small permutations, periods and bit strings with repeated terminal slots and unused ranks. Compare exact count of permitted keywords (nonempty strata) to the same 199 pinned heads, descriptive only. No generator sweep needed for any zero-count stratum.

### Follow-up 5 — remove the warm-up limit on the generator

Fixed 2026-12-14 12:34:36 UTC after the all-map counts. Three trace/keyword strata admit permutations. Keep B=D9 or D. Allow every nonzero Park–Miller state before the 81 rounded draws of Q (2,147,483,646 states), both directions, frames and trit orders. A decision test only. Report aggregate counts of states by arm, no state values, maps, inferred text or key. Triple stops index subsets of this menu, not extra trials.

* Count full nine-panel format support at v=0 with a W709 schedule (per keyword), and existence for any v and period ≤32, also counting admissible (state,v,period) tuples. An impossible pad digit eliminates all choices except that code 81 can stand for any value. Use the same residue and simultaneous padding conditions as in the primary. Count states once per arm regardless of map aliases. Empty verified count rules out the corresponding shuffle starts. Nonempty is inconclusive, no selection from survivors. No significance inference.
* Two independent native enumerations from opposite directions of the cycle, one forming Q and the other undoing it. Verify full period by modular powers and factorization. Compare against Python and independent explicit padding/clock calculations on small state ranges, exact three continuations and planted compatible packets. Cap at 1,600 CPU seconds per full traversal. If projected too slow, optimize implementation before completing a full pass. No exclusion from capped or unmatched counts.

### Follow-up 6 — require one common deck across each triple

Fixed 2026-12-14 12:36:34 UTC after the all-offset screen. The unknown-deck marginal bounds leave several thousand possible triples. Repeat the all-offset zero-cost joins at c1 and c3, EN and FI, keeping only trials admitted by Follow-up 3. Count surviving triples, never their positions, alphabet or readings. No key construction.

* Apply both capacity conditions again after pooling the three excerpts. Then require equal endpoint letters whenever the omitted glyph and current glyph match in the same endpoint phase. Treat the first c1 omission as a separate common symbol. Include ordinary within-panel repetitions. A glyph seen at both phases must use the same binary split of predecessor observations wherever two distinct endpoint letters occur. Express this as a bipartiteness test on inequalities after contracting equalities, separately per physical glyph. This relaxes the need for one deck total order. Finally any repeated adjacent plaintext pair in first, middle or last positions in a four-letter group forces one four-trit value for the corresponding slot in that phase. Thus its observed physical support is at most two, except that all supports exceeding two must be covered by the same set of at most four physical labels for the spare. Ignore partial groups in this last test.
* Independently replay the pooled tests with direct set counts and brute enumeration of binary splits or parity propagation. Join via streaming one triple at a time. Use the same caps and failure rules. Verify on fresh positive cases with shared openings, shifted offsets, adjacent specials, arbitrary alphabets and spare choices, and small counterexamples. A failed triple excludes the nine exact excerpts even for unknown B. A survivor does not establish feasibility. The known c1 opening result is retained.

### Follow-up 7 — can any generator origin support ordinary spacing?

Fixed 2026-12-14 12:39:29 UTC during the first full-period run, after its controls and small-range agreement and before full counts. A structural pass would still leave the spacing of one symbol exposed independently of naming 26 letters. Across the same entire cycle, retain canonical framing and zero padding, drop all bit requirements, allow any duplicate v, any alphabet order. Do not select or report parameters or readings.

* For every state/arm where every non-81 terminal code passes, compute the maximum occurrence count of any one letter over the packet and the minimum, over a common choice of that letter, of the longest run without it inside a panel (include leading and trailing runs). Use one common v at a time satisfying the terminal condition on 81. Report aggregate extrema separately and number of states admitting a common symbol with at least 10% share and no run over 40. Repeat extrema and joint condition with no adjacent copies of that symbol. A verified bound applies to every v regardless of keyword or period. Zero joint support excludes that explicit spacing convention. Also compare to both normalized book maxima for word length. No definition of universal language or evidence for a cipher from passing.
* To avoid scoring impossible improvements, upper bound each symbol's count and lower bound its worst gap by treating trits at code 81 as independent wildcards. Adjacent forced copies remain fatal to a single separator. Use exact replay of all potentially improving v and ranks. Bound and verify through different representations (trit masks vs arithmetic groups), brute small menus including shared tails, all three positions of an 81, ties, prefixes/suffixes, identical neighboring letters, no occurrences, and bilingual legal plants. Count and check all loose padding admissions against Follow-up 5. Two full passes, 1,600 CPU seconds each, no exclusion unless both agree.

### Follow-up 8 — an upper bound on a letter's frequency without a generator

Fixed 2026-12-14 12:44:57 UTC during the spacing enumeration. The remaining counter-hypothesis is a completely different slot permutation. For D9,D × c1,c3 relax even padding bits (keep canonical length), all schedules and the entire 82-slot map. Seek certified upper bounds on occurrences of any one letter, separately unrestricted and with no adjacent copies of that letter. Compare to the 10% convention and to actual space counts from 1,999 fresh draws per book and frame (Random(728), same independent and copied-opening laws, descriptive). A bound at least as large as the comparator is inconclusive. No naming, key search, probabilistic lead or claim about unspaced language.

* Relative to a distinguished rank abc, classify the 81 trit quadruples by six tests for prefix abc, suffix abc, last digit a, prefix bc, suffix ab and first digit c. Simultaneous renaming of 0,1,2 leaves five equality types of abc. Slot masses per class sum to at least their ordinary counts (one arbitrary extra), each slot has unit mass. Count direct first and fourth letter indicators. Middle letters require the corresponding two tests on adjacent slots. Enforce their indicator upper and lower bounds, shared indicators on repeated ordered slots at a given phase, and true intersections for equal slots. For no adjacent copies, include adjacent inequalities and the simultaneous-eligibility restrictions from the endpoint and middle tests.
* Solve only for nonnegative weights on valid inequalities giving an upper bound by weak duality. Scale to integers, account for every residual with the unit upper bounds and round the resulting count down. A second implementation must check integer certificates independently on the same traces. Exhaust the local rules on trit pairs and tiny packets, check symbolic constraints on arbitrary assignments, and include positive spaced and unspaced plants. Cap each solve at 60 seconds. If no verified certificate, leave that comparison UNKNOWN.

### Follow-up 9 — interleave the twelve trits arbitrarily

Fixed 2026-12-14 12:48:29 UTC while Follow-up 7 runs. The endpoint and excerpt arguments depend on concatenation. Test a common reordering of the twelve trits inside every complete group, including trit layers, keeping the six directed Q maps and two frames. Allow any duplicated v, arbitrary selector and arbitrary partial blocks. No padding test. Bound aggregate frequency of one unnamed letter over all possibilities, compare with 10% and the Follow-up 8 source counts. A sufficiently low bound rules out that frequency, no positive decision. No settings selected.

* Split twelve positions into four unordered triples (15,400 partitions of 220 possible triples). For each v, triple and trit multiset, retain the highest frequency among orders of that multiset in the triple. The four maxima for a partition and common multiset can be added because within-triple permutations are free and the four triples are disjoint. This gives the exact maximum on complete blocks for any common rank across all 12! positional permutations. Also bound separate alphabets per phase by ignoring the multiset. Add every trailing letter as a possible occurrence. Both original trit orders are absorbed by the position menu.
* Independent check by recursive disjoint packing or subset DP and separate base conversion, including per-v optima. Exhaust smaller analogues and verify recovery of planted frequency bounds on both books with random interleaving, spare and direction. Compare to the same 199 pinned heads only if making a statistical claim. No unseen-language or fitted key interpretation.

### Follow-up 10 — remove both padding and schedule over the entire cycle

Fixed 2026-12-14 12:54:08 UTC after the origin-spacing and arbitrary-map results. Follow-up 7 still depended on padding. Every one of the sixteen named alphabets puts space last, with rank 26 (222). Now require only this space rank and canonical length, for all 34,359,738,336 combinations of state, deck, frame, direction and digit order, any v, arbitrary spelling choices, arbitrary final trits. Count full support for at least 10% spaces without adjacent spaces. Also check the additional requirement of no run over 40. An empty verified count rules out those conventions, positive is inconclusive. No alphabet enumeration, state or plaintext output.

* High-first codes giving first-letter spaces are 78..80, last-letter spaces 26,53,80. Middle letters each need a particular pair of 2s in the middle slot, either its first two or last two digits. With no adjacent spaces at most one of those two letters counts, so the union suffices for an upper bound. Swap first and last code sets for low-first. Always include code 81 in all eligible sets. Sum these capacities over actual traces by slot. If high enough, bound the two middle letters using their actual outer trits too and then enforce all adjacencies and common v exactly for remaining cases.
* Use independent forward and backward cycle arithmetic, two independently coded capacity and rank checks. Retain counts, no values of parameters. Compare with direct rank tests including planted ordinary spaces, almost-all spaces, both orders, variable tails and no eligible marker. A small contiguous pilot may be used for optimization. Cap at 1,600 CPU seconds per full traversal. If projected over cap, use the same test and sharpen the implementation. A cutoff or disagreement leaves the larger claim UNKNOWN.

### Follow-up 11 — can shifted passages be exact letter copies?

Fixed 2026-12-14 12:59:15 UTC during Follow-up 10. The common-deck argument in Follow-up 3 only treated equal-start copies. Use the exposed 18 isomorphic pairs in results/eye_passage_context_atlas_20261029/ATLAS.json via W721, in its body coordinates plus one, and W721's two E1/W1 literal runs as controls. Their locations and offsets are already known. W721 used one letter per slot and feedback. Here offset d in glyphs need not give an integral 4d/3 in letters.

* Compare every letter lying wholly inside both windows at the floor or ceiling of 4d/3 letters of displacement. Deduplicate identical shifts. This includes residual misalignments of one or two trits. Check each pair alone, the two runs, and groups P01–05, P06–08, P09–17, P06–17 and P01–18, allowing independent rounding per pair. Require exact aligned plaintext equality inside these ranges, no slack elsewhere in the compared letters. Treat all claims as conditional, never evidence that a copy exists.
* For D9,D and c1,c3 allow **any** common slot map, spare, selector and alphabet, no padding test. Equate corresponding trits of four-trit values attached to the observed deletion slots. A valid 82-row assignment becomes a full 81-word ternary cube on removal of one spare slot. For each of the 15 nonempty position subsets of size k, any class of slots forced equal on the subset has size at most 3^(4−k) after that same removal. Reject if impossible. For pairs with integral displacement also check the four-card U test for every B on the complete matched glyphs, allowing unequal entering barred cards. A passed necessary condition supplies no key, copy finding or reading.
* Replay via independent components and coordinate arithmetic. Check all groups, both shifted directions, overlaps, literal runs and raw digit boundaries. Require no false rejection on planted copies at all permitted shifts, both languages, arbitrary shuffled tables and both frames. Cap each implementation at 300 CPU seconds. If all rounding choices fail, exclude the indicated copy premise only.

### Follow-up 12 — how far from an exact passage copy?

Fixed 2026-12-14 13:03:28 UTC after the five integral shifts failed for every B. Use the same letter ranges. For P01, P06, P07, P09 and P10 derive lower bounds on unequal letter comparisons, with D9, D and every B, arbitrary common map, one spare, any selector. No changes of alignment, insertions or deletions. Separately count compatibility of the nonintegral shifts without the five forced failures.

* For fixed B every unequal slot pair except the single possible merged pair needs a mismatched letter touching that glyph. For every B a differing printed pair after equal bars needs a mismatched letter or both labels in U. Consecutive differences that are not swapped require a mismatch touching one of the two glyphs or a pair covered by U. Use only fully covered glyphs. Enumerate exception sets modulo unused labels. Each remaining mismatch clause is a letter interval. Use right-endpoint stabbing to minimize mismatches, replay by independent interval DP or direct search. Report single-window minima and jointly shared exceptions, deduplicating repeated letter comparisons for identical panel pairs at identical offsets. Different comparisons sharing one letter do not imply different edits to the underlying source.
* For P02–05 and P08 plus P11–18 enumerate subsets with one of two roundings per selected pair. Use the same two projection checks as Follow-up 11 to bound how many can be simultaneous exact copies. A surviving subset is only a relaxed possibility. Test altered bilingual plants and tiny interval oracles. Cap each traversal at 300 CPU seconds. Claim only verified bounds.

### Follow-up 13 — could it be unspaced prose?

Fixed 2026-12-14 13:05:34 UTC after the spacing and copy results. Compare the pooled index of coincidence, sum nᵢ(nᵢ−1)/(N(N−1)), for unnamed letters to unspaced samples. This depends on all 27 frequencies, ignores alphabet order and imposes no spacing or dominance convention. Two scopes. No selection of states, letters, interleavers or readings.

* As in Follow-up 7 allow the entire generator period, any v or even a different value per 81, retaining padding checks only where the terminal code is ordinary. Remove any letter touched by an 81 and give all removed counts to the largest remaining bin for an upper bound by convexity. Check independent digit extraction and 12-trit arithmetic, all four frames/decks and both orientations and orders, count loose admissions against Follow-up 5. Check on small state sets, arbitrary use of 81 and bilingual plants. Cap each traversal at 1,600 CPU seconds.
* Separately, on the 12 traces of Follow-up 9 allow any partition of complete 12-trit groups, any reordering of the 27 names separately in each phase, arbitrary v common and unrestricted tails. Sort the four projected histograms in the same order to maximize every pairwise scalar product simultaneously. Allocate tails to the largest total. Verify by independent partition enumeration or DP with separate extraction, miniature permutations and nonuniform plants. Use the same cap.
* For each frame, take 9,999 packets per book, independent offsets in the normalized texts with spaces removed, plus the paired copied-opening law of Follow-up 1. Random(728), c1 then c3, EN then FI. Flag conditional tension for a scope only if (1 + number no more concentrated than the largest bound in that frame)/10000 ≤ .005 in all eight comparisons. No universal rejection of unspaced language and no signal from a source mismatch.

## What was run

I ran the scripts from the repository root using the existing ~/eyeloop/venv Python 3.12, NumPy 2.5.4 and SciPy 1.18.1 (the system python3 lacks NumPy). The build uses installed Apple clang++ with C++17. Two native processes at most. Scripts are under [scripts/work/W728/](../../scripts/work/W728/), receipts under [results/work/W728/](../../results/work/W728/). Reproduce with

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
sh scripts/work/W728/build.sh
export TMPDIR="$PWD/generated/work_W728"
for job in controls primary frequency edges offsets permutations period pooled spacing dual verify_dual interleave freespace copies nearcopy icc unspaced
do
    python -B "scripts/work/W728/$job.py" || exit 1
done
```

[packing.py](../../scripts/work/W728/packing.py) uses the W721 physical lists. [independent.py](../../scripts/work/W728/independent.py) computes stable rank as position minus the indicator of a lower omitted position, advances by Schrage arithmetic and converts three base-81 digits to four base-27 digits. For 1 or 2 remaining codes, check divisibility by 3 or 9 (high first), or last value below 27 or 9 (low first), respectively. A three-letter remainder is noncanonical. Every valid short sequence was repacked. The named inputs and generated complete-panel file have sizes and SHA-256 in [primary.json](../../results/work/W728/primary.json). The latter file regenerates locally only. No raw-data validation script that rewrites the corpus was run.

## Results

### Fixed menu

All 1,036 labels agree with the base-five digits. c0 reproduces 50 80 36 76 63 34 27 77 33. States after Q are 621421753, 127609429 and 1542993497 (D9, D, D plus singleton, here D1). The six directed permutations are distinct. All 82 deletion indices occur on each of the four physical traces. D and D1 share a trace before Q. The c1 and c3 starts use 1,027 and 1,009 slots, implying 1,366 and 1,343 letters.

The eight keywords in result order are NOITA, SAMPO, LUMIKKI, SALAKIELI, KIRJOKANSI, TAIVAANNUPPI, KORTITRIIMUJA and EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE. They give 16 distinct named alphabets. Digit order and naming do not affect the bit test, language does not affect legality, and every keyword shares the 0/81 pad test. Thus the 384 settings use 96 bit tests and 24 padding tests on the nine panels. [primary.py](../../scripts/work/W728/primary.py) records all first failures and checks every valid text with two encoders.

| Filter | Complete panels / 3,456 | Complete packets / 384 |
|---|---:|---:|
| Keyword alone | 856 | 0 |
| Padding alone | 1,872 | 0 |
| Both | 500 | 0 |

All settings encounter a bit error somewhere by clock 65, the earliest at 5. The first failures across panels split into 2,600 wrong bits and 356 bad tails. No setting finishes more than four panels. I read all 500 distinct complete outputs (72,188 characters), in the order indexed in primary.json. All re-encrypt exactly, none contains sustained English or Finnish. For example, the isolated word HIKI on line 76 is surrounded by nonsensical groups. No nine-panel text to present. The 199 [pinned-head controls](../../results/work/W728/heads.json) all give zero full packets too. They complete 230–688 panels (mean 452.45) and at most 3–6 per common setting.

Of 62,208 relaxed cases **992 pass the clock test alone and none pass padding**. Each cell has an ordinary terminal code that fails for every v, so even dropping the shared-bit law entirely cannot save these maps. For example, with D9 Q, c1 and high trit first, W2 requires two final zeros. Its last code is 14, written 0112 in base three. Changing the meaning of 81 cannot change this 12 ending.

The table gives the first such panel in natural order with its terminal code. The bits column counts (v,period) per order and frame, out of 2,592. Removing two clocks from every panel preserves the differences between all remaining clocks. The counts agree at both starts.

| Map | c1 high | c1 low | c3 high | c3 low | Bits |
|---|---|---|---|---|---:|
| D9 Q | W2 14 | E1 9 | W1 20 | E2 76 | 83 |
| D9 inverse | E1 73 | E1 73 | W1 71 | W1 71 | 20 |
| D Q | E1 37 | E1 37 | E3 57 | W1 57 | 34 |
| D inverse | E1 60 | E1 60 | E2 22 | W1 63 | 67 |
| D1 Q | E1 3 | W2 12 | W1 53 | W1 53 | 18 |
| D1 inverse | E1 77 | E1 77 | E2 4 | E3 12 | 26 |

[Controls](../../results/work/W728/controls.json) took 14.526 s. Both orders exhaust 1, 82, 6,724 and 551,368 sequences of length 0 through 3 each, accepting 1, 28, 820 and 551,368 before the bit test. All 58,320 brute schedule checks and 12,960 explicit clash tests agree. All 384 supplied-key packets (520,128 letters) replay exactly, including 2,907 ordinary zeros and 5,160 extra zeros. The three pad lengths occur on 1,344 / 960 / 1,152 panels. Main run 0.223 s plus 14.564 s for heads.

### Follow-ups 1 and 2 — source checks

[frequency.py](../../scripts/work/W728/frequency.py) took 12.213 s, including 262,272 binary capacity cases, 648 arbitrary-map plants and 41,246 planted substitutions. There were no false rejections or distance overstatements on these controls. Across all **15,992** sampled comparisons **zero** passed the fixed-deck bound, for 1/2000 in each of eight cells. This meets the predeclared source-tension rule for those books on D9/D. All-deck printed counts do not. In the table, independent / copied denote matched draws. The last column gives the number with zero lower bound out of 1,999 using printed counts only.

| Frame | Source | Median necessary changes, best of D9 and D | Median range on 199 shuffled bodies | Any B, zero |
|---|---|---|---|---|
| c1 | EN | 116 / 119 | 91–126 / 94–128 | 937 / 911 |
| c1 | FI | 128 / 130 | 103–136 / 105–139 | 1,988 / 1,972 |
| c3 | EN | 122 / 125 | 88–130 / 91–133 | 877 / 822 |
| c3 | FI | 132 / 134 | 96–140 / 98–141 | 1,988 / 1,966 |

The smallest forced change count on either fixed deck among all samples is 79. The endpoint letters account for most of the discrepancy. The shuffled-body comparison preserves all glyph counts and openings through c24, and places the observed medians inside its ranges. This tests a proposed plaintext source, without establishing an anomaly in the Eyes. [Full distributions and bounds](../../results/work/W728/frequency.json).

[edges.py](../../scripts/work/W728/edges.py) and edge_audit.cpp took 9.390 s. They agree on the maximum charge over 5,788,503 unordered pairs of potential endpoint pairs per frame. The first implementation uses adjacency matrices and the second joins observed edges, enumerating three- and four-element unions. All 22,294 tiny checks and 324 positive packets passed. The two phase counts below are raw repeated-edge charges. The four inclusive comparisons do **not** meet the source-tension rule. The source score X counts occurrences beyond two per triple. [Receipt](../../results/work/W728/edges.json).

| Frame | Groups | Raw repeats | Total X ceiling | EN median, plus-one fraction | FI median, plus-one fraction | Median change bound EN / FI |
|---|---:|---|---:|---|---|---|
| c1 | 267 | 8 + 14 | 34 | 47, .0752 | 26, .8795 | 7 / 0 |
| c3 | 262 | 12 + 7 | 32 | 45, .0606 | 25, .8563 | 7 / 0 |

### Follow-ups 3 and 6 — exact excerpts

The normalized editions contain 804,424 EN and 539,794 FI characters. [offsets.py](../../scripts/work/W728/offsets.py) checked **72,571,626** panel, frame, deck-scope and offset combinations in 83.474 s. offsets.cpp builds sparse counts, replay_offsets.cpp uses positional bit sets and largest-weight lists. Every score agreed. The letter cost counts lost occurrences per letter when keeping at most three slots (six printed glyphs), allowing a single bonus of one slot (two glyphs). The slot cost counts lost occurrences per slot or glyph keeping at most one or two letters. They can charge the same substitution so only their maximum is used per endpoint phase.

| Frame | D9 EN / FI | D EN / FI | Unknown B EN / FI |
|---|---:|---:|---:|
| c1 | 73 / 75 | 70 / 73 | 0 / 0 |
| c3 | 62 / 61 | 64 / 64 | 0 / 0 |

These are lower bounds on substitutions across the nine passages. **No individual panel** has a zero-cost offset on either supplied deck. With unknown B the per-panel bounds alone cannot rule out any panel. [pooled.py](../../scripts/work/W728/pooled.py) then takes 26.781 s to pool their constraints. Here are all unknown-deck joins. Each entry counts ordered offset triples with the required prefix, then those passing the common-length test, then those passing pooled capacity.

| Start and triple | Required leading letters | First impossible shared value lengths by pair | EN | FI |
|---|---:|---|---|---|
| c1 E1 W1 E2 | 32 | 33,29,29 | 33 → 0 → 0 | 58 → 0 → 0 |
| c1 E4 W4 E5 | 26 | 25,28,25 | 58 → 28 → 0 | 460 → 321 → 0 |
| c3 E1 W1 E2 | 29 | 31,27,27 | 4,047 → 331 → 0 | 8,626 → 1,461 → 0 |
| c3 E4 W4 E5 | 24 | 23,26,23 | 2,021 → 1,014 → 0 | 30,418 → 24,426 → 0 |

Lengths in the third column count complete four-trit values for pairs (1,2), (1,3), (2,3) within each listed triple. These are first contradictions under the four-card cover test. Direct character comparisons agree with substring joins. A set propagation and independent mask recursion agree on every first contradiction. The pooled two-sided capacity checks alone finish all remaining triples. The additional predecessor, split and pair tests do no work on the Eyes. Consequently neither triple can be drawn intact from either one edition under this aligned packing, for any common deck and map.

[Offset controls](../../results/work/W728/offsets.json) include 15,600 tiny shared-value paths, 16,800 direct scalar checks, 72 plants and 32 perturbed packets. One development assertion wrongly included a partially padded last code in a common-source plant (158 letters give 118 complete values, the 119th can differ). Corrected before offset scoring to the stated floor rule. [Pooled controls](../../results/work/W728/pooled.json) pass 324 plants and three contradictions. A missing NumPy import stopped the first pooled driver before joining. The corrected driver completed both languages.

### Follow-ups 4 and 5 — how often does the whole format work?

[permutations.py](../../scripts/work/W728/permutations.py) took 3.962 s. Every slot appears. Both values in a candidate spelling pair must have consistent bits on all their visits. Once those two slots have been fixed, a single pair contributes the falling factorial for assigning eligible double-pad values, times the falling factorial for remaining single-pad options, times a factorial for the unrestricted slots. Coefficients of the product of individual value-choice polynomials give the same answer. The tiny harness initially failed to short-circuit an empty capacity and used the full-size spare label in a smaller menu. Both were fixed before testing the Eyes. All 24,912 tiny map/v cases check, including complete enumeration of bit strings through length 4.

| Trace | Single / double pad slots | Keyword with any map | Eligible ordered slot pairs | Fraction of 82! maps passing it | Periodic fraction, any bits | Weighted by schedules |
|---|---|---|---:|---:|---:|---:|
| D9 c1 | 2 / 4 | TAIVAANNUPPI | 2 | 1.0802e−9 | 1.5038e−7 | 2.1077e−10 |
| D9 c3 | 3 / 2 | none | 0 | 0 | 7.4554e−6 | 1.0407e−8 |
| D c1 | 2 / 4 | EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE | 5 | 2.7005e−9 | 1.8009e−7 | 2.9454e−10 |
| D c3 | 2 / 2 | NOITA | 1 | 1.2261e−7 | 2.8391e−5 | 4.8582e−8 |

[Exact counts](../../results/work/W728/permutations.json) use denominators 82! × 81 × 32 for existence of any bits and 82! × 81 × (2³³−2) for the weighted column. The doubled pad slot in D c3 shared with another tail is charged only at its strongest requirement. Of 199 pinned heads, 35, 70, 57, 25, 7, 3 and 2 have respectively 0 through 6 nonempty keyword strata. The observed 3/32 is descriptive. Counts for a uniform permutation need not apply to a rounded generator.

[period.py](../../scripts/work/W728/period.py) runs origins.cpp and reverse.cpp. They enumerate 2,147,483,646 starting states each, using a moving tape of 81 draws, one forward constructing Q with integer Mersenne reduction, the other walking backwards with multiplier 1407677000 and undoing the swaps by direct division for the rounded indices. The prime factors of the period are 2, 3², 7, 11, 31, 151 and 331. The multiplier raised to the full period is 1 and omitting any one prime factor prevents return. Each row below adds four arms in Q high, Q low, inverse high, inverse low order. Counts retain aliases across states or arms. [Cycle receipt](../../results/work/W728/cycle.json) columns per arm are eight keywords in W709 order, presence of any periodic choice, number of (v,period) choices and passes with 81 unrestricted at the end. Total 396.411 s elapsed, 385.923 / 257.936 CPU s for the two full passes. Fourteen small-range origins and 64 supplied compatible packets match independent Python tests, as do both native traversals on 4,194,304 states and the full cycle.

| Trace | Eight-key format counts by arm | State-arms with some periodic choice | (state,arm,v,period) | Loose padding |
|---|---|---:|---:|---:|
| D9 c1 | 3 / 3 / 0 / 0 | 79,454 | 3,187,881 | 91,027 |
| D9 c3 | 0 / 0 / 0 / 0 | 3,427,273 | 158,311,460 | 3,561,295 |
| D c1 | 5 / 8 / 9 / 6 | 104,920 | 4,448,486 | 104,920 |
| D c3 | 250 / 430 / 134 / 133 | 14,080,850 | 744,243,207 | 14,100,419 |

Across 34,359,738,336 combinations of state, deck, frame, direction and digit order, there are **981** keyword matches. **17,692,497** combinations support some periodic choice, with **910,191,034** total such choices. At D9 c1, both digit orders fail for inverse Q with TAIVAANNUPPI even though a permutation exists in principle. Positive counts are format coincidences only. The aggregate calculation never exports a state or plaintext.

### Follow-up 7 — generator-wide single-letter bounds

[spacing.py](../../scripts/work/W728/spacing.py) uses the same native traversals compiled with SPACING. The forward implementation uses masks of possible ranks at each letter, the reverse a base-81 to base-27 lookup over whole groups. Expand code 81 into all possibilities to bound improvements before exact scanning. Adding possibilities can only increase the potential count and decrease the gap. A consecutive pair forced in this relaxation must stay consecutive. Threshold candidates are always checked even if they cannot improve either extremum. All 17,857,661 loose admissions match Follow-up 5 arm by arm. [Results](../../results/work/W728/spacing.json) give admissions, then maximum count, minimum worst gap and joint passes, first unrestricted and then without adjacent copies.

| B, start | Total letters | Max count | Min worst gap | Max count without doubles | Min worst gap without doubles |
|---|---:|---:|---:|---:|---:|
| D9 c1 | 1,366 | 114 | 39 | 94 | 41 |
| D9 c3 | 1,343 | 115 | 35 | 96 | 36 |
| D c1 | 1,366 | 114 | 38 | 92 | 42 |
| D c3 | 1,343 | 121 | 33 | 103 | 35 |

Extrema need not coincide. No arm reaches 10% (at least 137 or 135) even allowing doubles. Without adjacent spaces the highest possible share is at most 103/1,343 = 7.67%, and even the most favorable assignment leaves at least one 35-letter stretch without a space. The longest normalized EN/FI words in the two books are 16/20. Four short-state tests and 16 full plants matched brute replay. Both traversals agreed over 8,388,608 pilot states and the entire period, 516.963 / 526.120 CPU s, 536.441 s elapsed.

### Follow-up 8 — arbitrary map bounds

[dual.py](../../scripts/work/W728/dual.py) took 5.436 s including 354,294 digit-pair checks, 1,170 short traces and 40 planted packets with four full duals on controls. Simultaneous permutations of digit names take all ranks to the representatives 000,001,010,011,012 in the absence of a pad constraint. The result is a certified **upper bound**, which can exceed the true optimum. Linear relaxation can mix fractional masses impossible for one permutation.

For an inequality system Ax ≤ b, objective cᵀx and 0 ≤ x ≤ 1, nonnegative integer weights w prove the bound floor((wᵀb + sum of positive components of 10⁶c − Aᵀw)/10⁶). [verify_dual.py](../../scripts/work/W728/verify_dual.py) independently checks all 40 certificates, using only integers, the raw panels, reversed position arithmetic and the sparse weights in proof_*.json. It does not need SciPy. [Summary](../../results/work/W728/dual.json).

| B, start | Any single letter | No adjacent copies | EN counts, both laws | FI counts, both laws | FI draws within no-adjacent bound, independent / copied |
|---|---:|---:|---:|---:|---:|
| D9 c1 | 213 | 205 | 226–275 | 161–212 | 1,998 / 1,998 |
| D c1 | 213 | 201 | 226–275 | 161–212 | 1,993 / 1,987 |
| D9 c3 | 208 | 197 | 221–270 | 158–207 | 1,987 / 1,979 |
| D c3 | 204 | 195 | 221–270 | 158–207 | 1,982 / 1,976 |

No sampled English count fits the bound even allowing doubles, but Finnish counts usually do. The draws use the same seed and lengths as Follow-up 1, with 1,999 in each cell. This single-symbol comparison gives no 10% exclusion under arbitrary Q.

### Follow-up 9 — positional packing

[interleave.py](../../scripts/work/W728/interleave.py) and project.cpp check 12 × 81 = 972 map, frame and duplicate combinations by explicit partitions versus subset dynamic programming. Four ordered triples in any internal order give 15,400 × 4! × (3!)⁴ = 12! possibilities. All 17,280 miniature order tests and 24 supplied bilingual controls pass. Elapsed 2.388 s. There are 339 / 334 complete groups at c1 / c3. The bounds include a bonus of all 10 / 7 possible trailing letters, even if they violate the bit or padding rule.

| Map | c1 common / separate | c3 common / separate |
|---|---|---|
| D9 Q | 110 / 119 | 107 / 116 |
| D9 inverse | 111 / 120 | 111 / 121 |
| D Q | 117 / 131 | 105 / 111 |
| D inverse | 106 / 115 | 102 / 111 |
| D1 Q | 119 / 136 | 116 / 125 |
| D1 inverse | 117 / 122 | 109 / 117 |

[No single letter reaches 10%](../../results/work/W728/interleave.json) even allowing the rank of the letter to differ at the four positions. Both source minima in each frame exceed the ceilings. This check covers rearranging digits within a group, including taking all leading trits together. It still assumes one common positional permutation and one supplied map.

### Follow-up 10 — no padding and no selector restriction

Each permissible letter rank is a triple of trits. Space at rank 26 always has the representation 222, so the twelve trits of four letters can be tested for possible spaces without naming anything else. For the middle two letters, either the first or the last two trits of the middle glyph must be 22. Those two adjacent letters cannot both be spaces under the rule here. Even treating code 81 as able to supply a 2 at every occurrence and counting the outer positions as generously as possible, **zero** of 34,359,738,336 combinations of state, deck, frame, direction and digit order have room for 10% spaces after checking the relevant outer trits.

| Trace | Pass the first capacity bound | Also check outer trits for ordinary middle codes other than 80 | Also check 80 and 81 |
|---|---:|---:|---:|
| D9 c1 | 137,175,906 | 0 | 0 |
| D9 c3 | 97,962,455 | 0 | 0 |
| D c1 | 139,480,049 | 1 | 0 |
| D c3 | 109,458,052 | 0 | 0 |

All 484,076,462 preliminary survivors fail before exact common-v checking. The extra run-length condition has zero joint survivors as well. This conclusion needs only the space position in the alphabet, not any other named letter. [freespace.py](../../scripts/work/W728/freespace.py) compares freespace.cpp (four parallel capacities by packed integer arithmetic) and freespace_check.cpp (capacities tabulated directly from digits, both orders in vector lanes). The three count columns above and two final joint counts agree for each arm. Tests include 16 plants and 24 short-input origins, followed by 8,388,608 pilot states. Full CPU 397.065 / 309.563 s, [elapsed 402.289 s](../../results/work/W728/freespace.json).

### Follow-ups 11 and 12 — conditional passage results

[copies.py](../../scripts/work/W728/copies.py) verifies the 18 isomorphs in the allowlisted atlas and compares union-find projections to graph reachability with bit masks. Both literal runs pass the necessary tests in every cell. Each of P01, P06, P07, P09 and P10 fails even allowing **any** starting deck. The four-card cover first fails after 6, 7, 7, 6, 6 fully compared glyphs at c1 and 6, 8, 8, 6, 6 at c3, respectively. All five groups containing any of these pairs fail, including all 8,192 combinations of roundings of the 18 windows per trace. Certified subcontradictions prune supersets. Among the remaining pairs, P11 on D9 c1 alone loses both roundings. [Counts by window](../../results/work/W728/copies.json), 132 plants, 13 projection checks, 0.687 s.

[nearcopy.py](../../scripts/work/W728/nearcopy.py) gives the following lower bounds on unequal letter comparisons. The joint column uses **158** distinct comparisons at c1 and **160** at c3 after merging overlapping comparisons. The last two columns bound simultaneous exact copies out of four early and nine late nonintegral pairs. Each permits a skip and either of two shifts, giving 81 and 19,683 choices before pruning.

| Start and deck | P01 | P06 | P07 | P09 | P10 | Joint | Early | Late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| c1 D9 | 15 | 17 | 16 | 20 | 15 | 76 | ≤2 | ≤3 |
| c1 D | 13 | 16 | 16 | 20 | 15 | 75 | ≤2 | ≤3 |
| c1 any | 5 | 7 | 7 | 9 | 7 | 34 | — | — |
| c3 D9 | 15 | 17 | 17 | 20 | 16 | 76 | ≤2 | ≤3 |
| c3 D | 15 | 17 | 17 | 21 | 16 | 77 | ≤2 | ≤4 |
| c3 any | 6 | 7 | 7 | 8 | 6 | 35 | — | — |

The all-deck joint bounds use 4,883 and 5,079 distinct effective choices of exceptional endpoints. An unused endpoint never helps. Direct label-set enumeration agrees with unions of observed pairs. Greedy interval covers and maximum disjoint interval counts agree. Nonintegral tests traversed subsets in opposite orders. [Receipt](../../results/work/W728/nearcopy.json), 480 tiny exhaustive comparisons, 100 altered plants, 3.553 s. These results concern **letter equality at specified alignments**. They neither identify copied passages nor count independent mutations.

### Follow-up 13 — letters without spaces

Take two different positions at random in the nine decoded panels. The chance their letters match is the pooled index of coincidence. The table shows two **separate upper bounds** and the lowest observed value for each source and sampling law. Each numerator counts ordered pairs. Independent / copied refer to matching samples before and after copying the opening letters.

| Start | Ordered pairs | Full generator cycle | Six maps, all trit permutations | EN minimum independent / copied | FI minimum independent / copied |
|---|---:|---|---|---|---|
| c1 | 1,864,590 | 79,124 (.042435) | 81,600 (.043763) | .061062 / .060153 | .061238 / .061386 |
| c3 | 1,802,306 | 76,286 (.042327) | 76,794 (.042609) | .060658 / .060815 | .062365 / .062052 |

[icc.py](../../scripts/work/W728/icc.py) treats every letter touching code 81 as free, even when some trits of that letter are known. Adding a letter to a bin of size n gains 2n pairs, so giving every free letter to the largest bin is an upper bound. The two traversals agree on the maxima and all 17,857,661 loose padding passes in the [full-cycle counts](../../results/work/W728/icc.json). The 32 boundary states, 16 variable-spare plants and 8,388,608-state pilot passed. Full CPU 474.973 / 344.516 s, elapsed 482.873 s.

[unspaced.py](../../scripts/work/W728/unspaced.py) and icc_partition.cpp agree on all 972 map, frame and duplicate cases, each covering 15,400 partitions. Permuting the three trits within a letter just renames the bins. Sorting the four histograms together maximizes the cross terms because swapping two out-of-order counts increases their scalar product with an ordered histogram. All 21,600 miniature permutations and four positive packets pass. The first run stopped at the first sample check because the verifier indexed a tuple with a language name. Passing the matching alphabet directly fixed that check. Both counting routes agree on the unchanged draws. Elapsed 8.630 s.

In [all eight comparisons](../../results/work/W728/unspaced.json), zero of 9,999 samples fit either upper bound. The plus-one fraction is .0001 throughout, meeting the stated source-tension rule for both scopes. The independent and copied packets are paired, so the 79,992 comparisons do not represent that many independent draws. This argues against these unspaced sources under each test's assumptions.

## Limits

The fixed failure needs no assumptions about how Finnish or English looks. It uses the two specified starts within a panel, the three shuffle continuations, the code numbering, canonical lengths and zero padding. The shared opening and the deal confirm the indexing. They do not prove that the generator supplied the body shuffle.

The wider tests relax different conditions separately. For instance, the generator-wide spacing check fixes space at rank 26 when padding is free. The arbitrary-rank version keeps padding. Neither gives a 10% exclusion for a completely arbitrary slot permutation. Different framings, changing maps, other encodings of words and nonlinear mixing of trits remain open.

Exact excerpt failures concern two specific normalized editions. The sampled source results depend on these books, panel lengths and copy laws. All nine panels were already exposed, and the follow-ups were chosen after earlier results. Their thresholds assess those sources only. Coincidences in relaxed format counts give no readable text or cipher identification. No unknown key was fitted, no gate was run and no capped search is counted as a failure.

## Next

The requested map and bit menus are exhausted. If there is a separate reason to expect trit mixing, test a fixed invertible linear transform over the three trit values within each 12-trit block. First check whether frequency bounds still distinguish planted English and Finnish from shuffled bodies before testing any proposed transform on the panels. Estimated cost 60–90 minutes.

WORK_SUMMARY id=W728 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
