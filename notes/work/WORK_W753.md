# W753 — Advance the keyword once per completed word (Codex worker, GPT-6, 2026-12-14 14:55:22–15:54:23 UTC)

## Result

None of 1,152 keyword settings decoded even one complete panel. The longest prefix had eight characters.
All 108 tests with arbitrary shared word shifts also failed. Even a new 37-symbol alphabet at each word, with empty and unlimited-length words allowed, fails on every matched mask.
The [short proof](#follow-up-10-results) needs only 60 payload events from each of five panels. Independent checks also reject 71,555,910 settings in the wider mask test.
With separate starts on one cyclic key, the original 1..32-letter model would need a period of at least 36. That lower bound does not establish that any longer key works.
This rules out the stated word-index rules on these traces. It gives no plaintext and leaves other ways of building the masks open.

## Test as fixed before running

Initial protocol recorded from 14:56:08 UTC. Each follow-up was added before that test and is grouped here for reference. W753 and the batch 45 header only. Public, already exposed panels. No fitted Eye key recovery, naming, uncribbed text inference or gate. Work paths are this note, scripts/work/W753/, results/work/W753/ and generated/work_W753/. Read the queue, repository instructions, current brief and data conventions. Targeted searches of notes/IDEAS.md and data/research-map.json for word clocks, indices, shifts, advances, space counts and earlier work IDs found no exact match. The October 12 Space-word-clock83 entry (IDEAS line 27255) uses w **plus** the within-word run and a different alphabet and crib model. [W735](WORK_W735.md) uses position shuffles for a short-history repeat test. [W715](WORK_W715.md) and [W739](WORK_W739.md) restart on space, as does W749's within-word key. [W733](WORK_W733.md) allows a digit per character clock plus plaintext feedback. Here word number alone selects a common shift. Panels can enter the same word at different clocks.

**Inputs.** Compare data/derived/messages.json with every base-five digit triple and value in data/derived/trigrams.csv, natural order E1 W1 E2 W2 E3 W3 E4 W4 E5. Verify slots 74..82 against c0, then 66,5 and the first and last triples' common prefixes of exactly 24 and 20 from c1. Reproduce results/work/W671/deck.json with s initially 234899046, p=2147483647, s ← 16807s mod p before each draw, swapping i with floor((i s + floor(p/2))/p) from i=82 down to 1. D9 stops after nine draws at 1465118639. D stops after 82 at 278659395 or continues through one singleton draw to 1914101305 with the deck unchanged.

**Traces.** Reset each panel. c0 external, payload from c1 or c3, retain earlier fields. For both decks use scripts/work/W721/w721lib.py. SD reads index y from B deleting the previous glyph in stable order (initial B[0] or 5). M starts with B at c1 (F3) or swaps 5 to the top at c3 (F2), reads r>0, y=r−1, swaps r with top, rotates tail left 0 (U0) or r (U1). Top read fails. Check by independent forward operations. For each of these 12 traces use only matched continuations. At each event t from 0, scripts/work/W735/w735lib.py shuffles a fresh identity 0..81 with 81 draws, same stream for every panel. P[t] is this list throughout (W) or its inverse throughout (I). Check by jump-ahead and forward reconstruction. Compute z=P[t]⁻¹[y]. Thus 3 stops × 6 rules × 2 orientations = 36 packets. All rank arithmetic is mod 82.

**Literal.** Use EN27 (A–Z then space), FI30 (A–Z ÅÄÖ then space), all eight uppercase KEYWORDS in scripts/work/W709/w709lib.py. First put distinct in-alphabet keyword characters in encounter order, then unused alphabet characters in order. X maps keyed zero-based index j to j or floor(82j/A). z=X(x)+ord(keyword[w mod len(keyword)]), w the number of earlier spaces in this panel, initially zero. No word-length or space filters. Decode every panel separately to its first impossible character or end, record failures and aliases, independently check by explicit forward letter columns and re-encrypt valid prefixes through the frame. Read every complete panel. Require sustained English or Finnish in one common setting and independent exact re-encryption of all nine panels including frames for a solution. Stop widening on credible readable text. 1,152 settings, 10,368 individual panel trials.

**Decision only.** Drop keyword, chart and names. Test any shared b[w] and one arbitrary injection of A=27,30,37 symbols including space. Each word has 1..32 letters. Allow a final unfinished word or a terminal space. Test 108 cells. Subtract X(space) from X and add it to each b, so X(space)=0. At one depth every active panel is starting the same ordinal word. For each of 82 shifts the first occurrence of that residue must be space, every earlier residue must be a letter. Precompute next occurrences, take the suffix when absent, consume a hit, reject bad lengths, accumulate nonzero differences z−shift and reject above A−1. Drop exhausted panels. Memoize failed offset tuples with sets of used differences. A proved failure with a subset rules out a superset since later unions can only grow, and remaining shifts are free regardless of depth. Do not cache interrupted branches. A complete path suffices because each distinct difference can be assigned a different letter and unused letters can take any remaining nonzero ranks (A≤82). All first hits and all absences then agree with the resulting text by construction. Return decisions, counts and contradiction checks only.

**Controls and rule.** Independently traverse character by character, testing explicit space values on tiny instances against exhaustive injection/shift enumeration. Include empty/overlong words, both endings, capacity and joint-only conflicts. Use Python Random(753), both data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately, NFC uppercase, runs outside language letters to one space, ends trimmed. Plant literal settings and scattered alphabets with unequal word lengths, multiple shifts, a final space and an unfinished word. Check forward and reverse including frames. Up to 2,000,000 expanded states per cell and 1,500 CPU seconds per traversal. Failed checks, unverified negatives or caps stay UNKNOWN. Verified exhaustion rules out just that cell. Compatibility alone is inconclusive. No statistical selection. NOTHING if no readable literal and all decision cells verifiably impossible, UNCLEAR for unresolved decisions or unexplained survivors.

<details>
<summary>Follow-up protocols and development corrections</summary>

### Follow-up 1 — Discard all relationships between the alphabets of different words

Fixed after the 108 primary rejections, before testing this relaxation. The primary search never needed a fourth word. Is the obstruction even about additive shifts? Replace X+b[w] by a completely independent injection at every word number, still common to all panels reaching that word. This includes arbitrary permutations and freshly scattered alphabets. Keep the 36 packets. Test three conventions separately.

1. Starting with 1..32 letters, find the smallest possible maximum word length with **all 82** ranks available, searching 1..longest panel, to see if the word boundary test alone rules out 32. Equivalently test 32 first then bisect to the threshold. No letter limit other than space cannot be a letter.
2. With 1..unbounded letters, find the smallest feasible alphabet size A including space.
3. With even empty words permitted (leading or repeated spaces) and no upper bound, find the same minimum A.

For the last two test A=37 explicitly first. An all-82 chart and unbounded length always allows a choice since fewer than 82 panels are active. A shift which is absent counts as a reserved space rank even if that panel ends without a space. One fresh chart exists exactly when the union of residues before the first hit of the chosen space has size < A. All future possibilities then depend on offsets alone. For each boundary certify the feasible side and the impossible predecessor by independent traversal. Use first occurrences plus bit sets versus direct scan of events. Include tiny exhaustive tests and plants with independent charts. Retain the primary caps per cell (threshold probes combined) and per traversal, giving bounds only if capped. Infeasibility here excludes all narrower word-indexed injections with those grammar and size restrictions. Feasibility has no reading or significance attached. No change to the primary verdict.

### Follow-up 2 — Let the panels start at different word numbers

Fixed after Follow-up 1. Could a missing or extra opening word disturb the common key? Retain the original matched 36 packets, grammar of 1..32 letters with both endings, and the relaxation of fresh charts per word with up to 37 symbols. Permit every panel independently to start at global word index 0..d for d=1 and 2, normalizing the minimum to 0. No dummy shifts of the character mask. Count feasible start vectors out of (d+1)^9−d^9, also separately at exact span d. This covers any shared additive key and smaller alphabet with those offsets. Only if the relaxed chart admits schedules, test the survivors under W753's original shared scattered alphabet at 37. Return counts only. Unresolved cells are UNKNOWN.

Visit cohorts in order, inserting new panels at the start of their specified word. Once started they consume exactly one segment per word until exhausted. Check with an independent procedure using eventwise scans versus precomputed first occurrences, plus tiny exhaustive and staggered prose plants. Retain the caps per cell (packet, start vector, chart type) and per traversal. The primary decision remains fixed.

### Follow-up 3 — Several symbols can advance the word counter

Fixed after the phase checks. A space may share its role with punctuation or have multiple spellings. Keep one common start, the original 36 unmasked packets and the 1..32 grammar. Allow up to q terminal codes per word index, disjoint from at most 36 nonterminal codes. Test q=2,3,4 in order. **Fresh charts** first, independent both in the terminal set and in the letter set from word to word. Then on survivors **translated charts** with one fixed terminal set S and one fixed nonterminal set, both translated by b[w]. Search up to q observed terminal codes, with no requirement to use them all. Count at least one terminal code in the model even for a packet ending without any hit. The ordinary W753 A=37 is q=1. A failure at 36 nonterminals covers all smaller alphabets for that q. This is a question about separators that all advance the counter exactly once.

At a word start each panel consumes through the earliest member of the terminal set. For the fresh relaxation, enumerate only irredundant sets of terminals that actually occur as first hits. Equivalently branch on the next required hit while forbidding every earlier letter. If every unfinished suffix can be taken whole, allow that branch. At exhaustion of all panels with zero hits at this word a space rank is still available since 36 < 82. When charts are translated, fix the first shift at zero or normalize a terminal to zero. Retain the global disjointness and letter capacity, including future terminals that must never collide with earlier letters. A complete assignment suffices by unrestricted naming. Cross-check with separate delimiter enumeration or eventwise branching, tiny direct forward oracles, and planted scattered punctuation in both languages. Caps as before, 2 million word states per packet and q per model, 1,500 CPU seconds per traversal. Skip larger q where the smaller case is already feasible by inclusion, record any caps as UNKNOWN. If a level is impractical report that boundary, never project a negative. No effect on the original verdict.

### Follow-up 3a — Separate the common opening from the first split

Fixed after observing four-terminal c1 caps and before attempting a split. Preserve every capped 3 result as UNKNOWN. For unresolved translated q=4 packets with identical first two z across the nine panels, split on whether the second event is a terminal. If yes, all nine rows are now at a word start. Discard the first two residues and every constraint they imposed. A contradiction on the remaining z suffix suffices. Keep the original mask clock and original machine trajectory. If no, both first and second are mandatory letters in every panel. Require these explicitly as an initial letter mask. Preclude colliding terminals in the complete-set replay. Combine these two disjoint branches only if both searches independently disprove both. The yes branch is deliberately relaxed. Count the two branches together against the same 2 million states per new packet and 1,500 CPU seconds per traversal. Include small direct checks with each branch possible and plants with a common two-character prefix. No budget extension to the original search.

**3a implementation correction.** The first split driver capped each branch internally and checked the combined limit afterward. This gave no credit above the limit, but spent more states than intended on three of the four completed packets (2,113,981, 2,395,332 and 2,638,976 on B). I interrupted the next check and retained split_interrupted.json. No credit from that invocation. Correct the second branch to take the remaining budget at entry. Keep the two-branch protocol and flag every cap UNKNOWN. For an independent check where the complete-set method caps, also test the same decomposition with a distinct traversal that assigns terminal status event by event, in rounds across panels, undoing counts by value on backtracking. Freeze this alternate proof now. Carry the absolute status of each code from earlier words and prune a candidate shift when the first event of any active panel would be a known terminal. Check against tiny complete assignments and bilingual plants before use. Enforce the combined 2 million limit separately in each proof. An independent completed proof can resolve a case, never credit the capped replay itself.

### Follow-up 3b — Check the one two-terminal relaxation against a matched null

Fixed after 3 reported one feasible q=2 fresh chart (s82/F2U0/I), before any controls on the Eye null or smaller nonterminal limit. Find its exact minimum number of ordinary letter slots by bisection and independent replay. All other packets already fail at 36. On 199 randomizations repeat the **whole 36-packet menu** at q=2 and this minimum. Score a randomization once if any packet is feasible. Use identical randomizations across clocks and rules and the plus-one inclusive tail. This is post-selection context for a relaxation, no new SIGNAL or significance claim. Capped or disputed nulls contribute an interval.

For each draw of Python Random(753), randomly permute labels other than 66, 5 and the nine tail labels, consistently in all nine wires. This retains c0 and both body constants, all repeated patterns, no adjacent repeats, lengths and equality relations. D9 and D remain unchanged. Reject a top fault by the ordinary rule. Independently verify the traces by forward operations. Run the independent chart traversal on every positive and check a systematic sample of null negatives if needed for time. No change to the original decision. Keep 1,500 CPU seconds per traversal, 2 million states per cell.

### Follow-up 4 — What if the shuffled mask starts later or ticks differently at spaces?

Fixed before any extended mask run. The nine known swaps fix neither the deck stop nor the number of draws before the first mask. Try every stop after draws 9..83 inclusive (83 has the singleton), and skip 0..6,806 further draws before building P, independently for each stop. The gap bound is the cost of 83 full 82-entry shuffles including singletons. These are explicit finite generator histories, no fitting of an Eye key. All six W721 rules for each deck. At each mask step take the next fresh permutation of 0..81 by descending rounded swaps, advancing the generator by 81 or 82 draws (the latter includes the singleton). P is fresh Q, cumulative Q_t∘…∘Q_0, or the inverse of either. Test three clocks independently. With t earlier events, w earlier spaces and j earlier letters since the last space, index P by t, by t−w (space does not tick), or by j (restart each word). A space itself uses the current clock. Separately test no mask once per trace, which under independent word charts also covers every permutation constant throughout a word and common at its ordinal. Skip a trace on top read. Record aliases, with the original 36 as checks.

Use 1..32 letters, both endings. First ask only for a common space rank for each word number, **any** fresh chart of all 82 symbols. This length-only relaxation requires a delimiter within the next 33 events of each long active panel but never at the first event. Compute the candidate intersection, consume to first hits and recurse. If any pass, require at most 36 distinct ordinary ranks per ordinal. If still feasible test the primary common scattered chart at A=37 with arbitrary shifts. A verified rejection at an earlier stage implies all later rejections. Compatibility carries no positive evidence. Verify by a second traversal with independently generated ranks, mask operations and first-hit selection. Check both endpoints of the gap range, both stride conventions, cumulative order, the three clocks and literal word-ordinal plants. Preserve the 2 million state limit per cell and 1,500 CPU seconds per full traversal. Process gaps in increasing absolute continuation order. On any cap report only checked scope. This is separate from the primary matched-stop result.

### Follow-up 5 — Remove the word grammar over the entire extended mask menu

Fixed before the extended Eye computations. The thresholds from Follow-up 1 suggest dropping both the word-length bound and nonempty-word rule in Follow-up 4. Use exactly its gap, deck, orientation, stride and clock grid, including no mask. Allow any numbers of letters, leading spaces, repeated spaces and either ending. At each ordinal a fresh shared injection with up to 36 ordinary letter values and one space is allowed. No other constraints on text. This includes all keyword choices and arbitrary word shifts on these charts. At a given start compute hypothetical z until a space, assuming all preceding events since the start are letters. For any one panel with 37 distinct such values the delimiter must be among its first 37 distinct values. Intersect these constraints, then check the union before the earliest hits and recurse. Verify separately by accumulating prefix unions as each new panel is processed. If any pass, require at most 36 distinct nonzero **translated** differences globally, returning feasibility only. Enforce at most 2 million states per cell per traversal, 1,500 CPU seconds per traversal. Process ascending absolute continuations, report any incomplete range as UNKNOWN. On controls include long words, adjacent spaces and ranks that wrap, plus a direct reference on small packets. A failure at the fresh-chart layer includes every literal key in either language, without selecting text.

### Follow-up 6 — How much agreement across panels is essential?

Fixed before subset or horizon searches. On only the original 36 matched packets, take the grammar-free end of Follow-up 1 with fresh A=37 charts by word number. Measure how much published input is needed for rejection. First find the shortest common payload horizon h for which the nine prefixes each truncated to h events (or to the end of the panel) fail. Truncation preserves any legal solution because a partial final word or a terminal space is permitted. Verify the transition at h−1 and h. Then allow any subset of panels to use this common stream. Classify all 511 nonempty subsets per packet. Record the smallest impossible subset size, largest compatible subset size, and the minimum number of separate streams needed to cover all panels under the relaxation. This also asks whether dropping outlier panels could help, whether east and west can use separate streams, or whether the two opening triples can each carry their own stream alongside independent singletons.

Use two independent traversals. Exhaust all partitions or use exact disjoint subset recursion, checked separately by enumeration of unlabeled set partitions. A subpacket contradiction rules out any common stream on its supersets. Empty-word ambiguity and fresh alphabets make passes only lower bounds on requirements for a true shifted alphabet. No assignment, shift or string returned. Include tiny partition agreement and the original full-packet contradiction as controls. Same caps per subset and traversal. If necessary report bounds for unresolved cells. No significance inference.

### Follow-up 7 — Must the first hit really end the word?

Fixed after the length-only result of Follow-up 4, before running this test. If the key advances just **before** emitting a space, its code may coincide with some letter in the old word. More generally the delimiter code can be ambiguous. Remove all letter restrictions and retain only this necessary condition. At ordinal w all panels continuing beyond this word must mark the space by the same z value. They may take **any** occurrence after 1..32 letters, even when there were earlier hits. A remaining suffix of at most 32 events can always be taken as letters and retired. This includes both choices for when the shift changes and every ordinary rank table, even ambiguous ones. P still acts on the current event before its clock is updated.

Use the whole Follow-up 4 menu, with the original 36 checked separately first. A traversal carries, per panel, the union of possible starts after the same list of markers. For each of 82 next markers retain every matching end in the window from any current start. A panel with a possible short final suffix needs no further constraints. For a fixed marker list the choices in different panels are independent, so their Cartesian product is exact. Replay by explicit simultaneous tuples or independent interval scans of reachable offsets. Compare small packets with direct segmentation enumeration, include delayed duplicate hits that are essential, and plant bilingual cases using the next shift on the space. Cap at 2 million states per cell and 1,500 CPU seconds per traversal, processing increasing absolute continuations. Report only completed verified scope. This relaxed pass would say nothing about the existence of the actual shifts or readable text.

### Follow-up 7a — Can the ambiguous hits carry letters?

Fixed during Follow-up 7 after observing grammar-only survivors on the extended menu, including restart-clock cases. On all verified passes from 7 require at most 36 distinct ordinary residues per word number, still allowing a marker to coincide with an ordinary residue in that word. Test all segmentations with 1..32 letters and the same two endings. The suffix option remains available on every short remainder even if an earlier hit was possible. With a marker fixed, earlier hits give subsets of mandatory letters but can start a different next word. Branch on every allowed hit and prune on the union of actual ordinary residues across panels at that ordinal. This is a necessary condition even for a cipher with **advance before space**.

On any remaining passes test that specific neighbor. Normalize X(space)=0, try all 82 initial shifts, require nonzero z−b[w] on every letter and at most 36 such differences across the packet. Consuming the marker forces the next shift b[w+1] to equal the marker. Unused ranks can complete the chart. The checks are decision-only. Verify by independent segment generation versus individual events, using known-key next-shift plants, tiny full enumeration and the late-hit counterexample. Apply 2 million word states per cell and 1,500 CPU seconds per traversal. Keep 7's grammar-only results unchanged.

### Follow-up 8 — One missing or extra word anywhere, per panel

Fixed before testing internal skips. Follow-up 2 varied initial phases. Here test a phase change at an arbitrary point. On the 36 original packets and 1..32 grammar, retain Follow-up 7's generous rule that ordinary letters can use any code, including the marker. In each panel allow at most one exception, independently, anywhere. Test four laws. A skip ignores one digit of the common marker list without consuming events. An extra word consumes one whole 1..32-letter word and an arbitrary terminal code without using a common digit. A replacement consumes one digit and one word with an arbitrary terminal. The fourth law permits any one of these three exceptions, still at most one per panel. A trailing unfinished word or space is always permitted. This includes a single double advance, a repeated digit or an isolated exceptional boundary, as applicable. It asks for an ordered sequence of common word markers only.

Maintain positions attainable without or with the exception spent for each panel. For an extra word, close the no-cost set under one arbitrary word end before processing the next marker. A short suffix can retire. For each marker, ordinary transitions take every allowed occurrence. Add a skipped or wildcard digit from the clean starts if allowed. The same marker prefix reaches every combination of individual positions, because exception choices and boundaries are independent across panels. Check by a second dynamic program with explicit cost per position or interval unions. Check tiny cases by enumerating full marker strings, alongside positive plants with internal slips. Two million states per cell and 1,500 CPU seconds per traversal. Compatibility alone is inconclusive. These checks do not address a wrong glyph changing the subsequent physical deck.

### Follow-up 8a — Restore the shared alphabet under one local exception

Fixed after 8 yielded 14 skip, 18 extra, 36 replacement and 36 union passes out of 36 on ambiguous lengths alone. Test the survivors under W753's actual first-hit rule, common scattered chart A=37 and arbitrary shared b. A skip ignores one shared digit. An extra word uses one private digit before the next shared digit, and a replacement word substitutes one private digit for a shared digit. An exception digit can be any of 82 shifts but the same X must apply. Any panel may finish early. The empty suffix is never charged an edit. One arbitrary extra final word can equivalently be followed by an unused shared digit. A union rejection also rules out all three component edit laws.

For a fixed prefix of shared digits, each panel independently allows a list of offsets, edit statuses and mandatory letter sets. Generate all local alternatives, dropping only proved impossible options. A joint path must allow a choice of one support per panel with union at most 36. Using the union of per-panel intersections is a necessary filter. Branch exactly on remaining support options when needed. A complete cover of all ended panels is sufficient by the original completion argument. Try the combined law first, then component survivors if unresolved. Verify by a separate traversal with independently generated word transitions and a separate support consistency check. Include tiny exhaustive and one-edit bilingual plants. Cap each packet and edit law at two million expanded shared prefixes and separately two million support search states per traversal, with 1,500 CPU seconds per traversal across the menu. Report capped cells UNKNOWN. No actual keys or text inferred.

### Follow-up 8b — Shift the word alignment, then restore it

Fixed after 8a. A single missing word may be followed by a compensating extra word. Test all original packets at A=37 with both an optional skip and an optional private extra word per panel, once each in either order. The intervening interval can have any duration. This also covers a replacement when the two exceptions are adjacent. Keep the 1..32 grammar, one shared chart, first hits and all common shifts free. Any positive remains inconclusive. Use a two-flag version of the 8a search with independent insertion order and support checks. Test against direct enumeration on tiny cases and both orders on bilingual plants. Cap prefixes and joins together at 2 million per packet per traversal and keep the 1,500 CPU seconds per traversal. Prove only the completed scope.
**8b implementation correction before Eye testing.** The fourth prose control reached the state limit in A (236,064 prefixes and 1,763,936 support joins). B passed. Keep the A cap uncredited in rejoin_control_cap.txt. Before testing any 8b Eye cell, prune duplicate and dominated alternatives on A within a panel. A path at the same offset that has spent a subset of both the available edits and the required letters can reproduce all continuations of a dominated path. At a terminal join only the letter set matters. This is a solver change on development controls. Repeat those checks explicitly and add fresh plants. No change to the law, decision or caps.

Dominance alone still hit the cap on the same fourth control (rejoin_trim_cap.txt). Before 8b Eye testing add pair consistency for A. Each retained letter set for one panel must have a partner in every other panel whose union fits. Only delete an option proved incompatible. A capped positive control stays uncredited. Keep all eight controls including the four additional draws and report all outcomes. These are development controls, not blind tests.

### Follow-up 8c — Check the capped prose control with digits supplied

Fixed after 8b. Replay its eight positive packets through both solvers with the planted shared stream supplied, still leaving the two local exceptions and letter supports to the solvers. Verify the generator by a separate wordwise decryption under the supplied shifts. Check especially the last Finnish case. Require both implementations to accept all eight under the original state limit. This checks propagation on controls only. It cannot change any earlier cap, the unassisted counts or the Eye decisions.

### Follow-up 9 — A phase bound for an arbitrary cyclic keyword

Fixed after 8b. What if the panels can start at **any** place in a common cyclic keyword? At period d, panels starting at the same phase must fit one word stream. On each primary packet test all 36 pairs under the original 1..32 grammar with a single common X, arbitrary nonperiodic b and A = 27, 30 and 37. Test the largest capacity first. Every failed pair forces a phase difference. For each packet find the chromatic number of that conflict graph by both subset recursion and partition enumeration. This is a lower bound on d as well as on the number of independent word streams. Check the actual eight cyclic keyword digit strings as well, at all independent starting phases, unknown shared X(space), and a common scattered chart. Check each panel-phase deterministically. Then decide whether one option per panel suffices by a set union search under the shared capacity. No assignment output. Count keyword, packet and size cells, including aliases and direct decisions even if the graph bound suffices.

Two traversals, one by first hits, the other by scanning letters. Include tiny comparisons with direct encodings and full-length shifted-phase prose, arbitrary space codes and different endings. Two million states per cell and 1,500 CPU seconds per traversal. Omit unverified edges from the graph and treat capped keyword cells as UNKNOWN. A verified phase lower bound excludes all shorter periodic keys even with arbitrary digit choices, independent phases and arbitrary letter placement. It does not assert attainability.

### Follow-up 9a — Remove the shared prefix on capped pair searches

Fixed after 9 reached state caps on opening pairs, before testing any suffix. Equal z prefixes under one common phase force identical word boundaries and word number through the first unequal event. Drop the entire identical prefix without rewinding the z clock. The current shift is still common to both panels, even if the fork is mid-word. Permit zero through 32 letters before the **first** space in each suffix, then 1..32 as before. Discard the prefix alphabet constraints. This is a relaxation so a verified failure excludes the full pair. A suffix pass carries no credit. Apply once to all capped, nonzero-prefix pairs. Check tiny and bilingual same-prefix plants, including immediate space on one side at the fork. Two independent traversals, original limits, update the lower bounds only on two completed negatives. Preserve the original capped results.

### Follow-up 9b — How far apart must starting phases be?

Fixed after every same-phase pair was ruled out. On each primary packet test both orders of all 36 pairs with the second panel joining 1, 2 or 3 word numbers later. The leading panel takes that many words on its own if available. Thereafter use exactly the common-shift condition, one chart, 1..32 grammar. Allow arbitrary digits without periodic consistency. A negative at distance j rules out that directed separation on every periodic key. Test A=37 first, transferring negatives to smaller charts, then A=30 and 27 wherever necessary. At the first unresolved distance keep only the bound established by earlier contiguous negatives, stopping that pair and size. No classification of later distances based on a failure at a shorter distance.

For ordered pair i,j let g[i,j] be 1 plus the number of consecutive verified impossible positive gaps from 1. In a cyclic phase ordering, the positive clockwise spacings around all nine sum to the period. Their sum is bounded below by the shortest directed tour using g. Verify by subset dynamic programming and enumeration with one fixed start. Check small offset pairs directly and both languages with genuine phased digits. Same 2 million states per oriented distance cell, 1,500 CPU seconds per traversal, processing distances in order and retaining only completed paired blocks. This necessary bound makes no claim that any longer keyword fits. A cap cannot improve an edge.

### Follow-up 9c — Factor out synchronized branches on the capped distances

Fixed after 9b hit directed caps, before inspecting any synchronized search. When both panels start a shared digit at the same event index t at or before their first unequal z event f, their remaining equal prefix forces the same subsequent word boundaries up to f. A checked 9a-style suffix contradiction (zero letters allowed only before the first hit) then kills that branch regardless of the previous phase gap and used letter set. Use this lemma only where that relaxed suffix is independently impossible. Test each certificate at 37 first and use it at all smaller sizes. Run the new search on unresolved ordered distances from 9b with a common prefix, including subsequent distances through three where the earlier obstruction is now proved. Refine tours only with verified negatives. Include known feasible offset pairs as controls, and check agreement with the plain method on completed cases with a common prefix. Keep the original caps per new cell and traversal. If a pair cannot be certified, leave its current bound unchanged.

### Follow-up 10 — Short independently checkable certificates

Fixed after 6 and the directed searches. Use only data/derived/trigrams.csv and the fixed constants to reproduce the original 36 matched masks independently of W709, W721, W735 and the compiled kernels. Permit a fresh shared 37-symbol injection per ordinal, no grammar limits. How much tail damage can the exclusion tolerate if zero, one or two entire panels are also lost? For each number of erasures find the least common payload horizon h at which every retained subset and every packet is impossible. Use monotonicity and check the boundary at h and h−1. Also find the minimum rectangular input size k×h for a single chosen set of k panels rejecting all packets, allowing all 511 nonempty subsets. Use k×h even if a panel ends earlier, breaking ties by fewer panels then lower subset mask. The chosen subset is descriptive. Cross-check all full-subset classifications and full-packet horizons from 6. Emit count-only proofs with offsets, mandatory support counts or successor indices for the selected rectangle. No actual decoder, shifts or names. A verified rejection at horizon h holds regardless of all later input, assuming the same framing. Keep the existing caps.

</details>

## What was run

Run from the repository root with the pre-existing eyeloop Python 3.12.15, NumPy 2.5.4 and Apple clang++ 21. The default system python3 lacked NumPy. No installation. [Scripts](../../scripts/work/W753/) and [receipts](../../results/work/W753/) use assertions. Native checks use at most two active workers. Run sequentially as below. Times are CPU seconds measured within the scripts, per traversal where two are shown.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
s=scripts/work/W753
g=generated/work_W753
mkdir -p "$g" results/work/W753
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/modules"
python -B "$s/controls.py"
python -B "$s/trial.py"
python -B "$s/fresh.py"
for tool in phases separators gaps late before edits slip
do
  clang++ -std=c++17 -O3 -Wall -Wextra "$s/$tool.cpp" -o "$g/$tool"
done
python -B "$s/phases.py"
python -B "$s/separators.py"
python -B "$s/context.py"
python -B "$s/split.py"
python -B "$s/gaps.py"
python -B "$s/gaps.py" free
python -B "$s/cover.py"
python -B "$s/late.py"
python -B "$s/before.py"
python -B "$s/edits.py"
python -B "$s/slip.py"
python -B "$s/rejoin.py"
python -B "$s/witness.py"
python -B "$s/floor.py"
python -B "$s/cycles.py"
python -B "$s/fork.py"
python -B "$s/directed.py"
python -B "$s/sync.py"
python -B "$s/certificate.py" --compare --save
python -B "$s/audit.py"
python -B "$s/inventory.py"
```

[frames.py](../../scripts/work/W753/frames.py) uses W721 traces and W735 shuffles, with a second implementation by jump-ahead. For SD it checks the y-th surviving glyph by stepping over the removed position. For M it keeps the tail in a ring. The new origin in U1 is just after the selected slot. [decision.py](../../scripts/work/W753/decision.py) uses a difference bit set and a separate eventwise traversal with explicit space code 79 on the Eyes. The latter parks panels at their first decoded space until the rest catch up. The time limit includes both traversals for the primary Python run.

[inventory.json](../../results/work/W753/inventory.json) lists byte counts and SHA-256 digests of the code, compact receipts and 16 generated input packets. The commands regenerate the packets in generated/work_W753/. Temporary executables, logs and bulk inputs were removed after verification. The 29 result files including the inventory total 808,415 bytes, largest 168,458. Direct size checks apply to these files. The repository's staged-only checker saw zero staged files, as requested.

## Results

[Literal](#primary-literal-trial) · [Arbitrary shifts](#primary-feasibility-trial) · [Thresholds](#follow-up-1-results) · [Extra separators](#follow-up-3-results) · [Additional masks](#follow-up-4-results) · [Subsets](#follow-up-6-results) · [Local exceptions](#follow-up-8-8a-and-8b-results) · [Phase bound](#follow-up-9b-and-9c-results) · [Short proof](#follow-up-10-results)

### Primary literal trial

All 1,036 glyphs agreed across the two data formats. The 12 distinct traces yielded 36 different unmasked packets, still distinct after removal of a common translation. The 32 named rules per packet stayed distinct after normalizing the space value and reducing the keyword period. Frames and masks replayed exactly for all 324 panels. The externally retained fields leave 1,027 events from c1 and 1,009 from c3.

| Payload characters before first failure | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Complete |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Individual trials | 6,732 | 2,220 | 807 | 289 | 272 | 21 | 11 | 15 | 1 | 0 |

All 6,073 valid prefix events re-encrypted. The unique length-eight prefix came from W3, s9/F2U1/W, FI spread, EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE. It failed on event nine. No complete panels to read and no readable packet. [literal.json](../../results/work/W753/literal.json) gives first failure t as the accepted length in natural panel order for every packet and menu row. Runtime 0.354 s.

### Primary feasibility trial

| A including space | Excluded / 36 | No legal first branch | Deepest word index tried (zero-based) | Expanded states per traversal | Shifts tested by A |
|---|---:|---:|---:|---:|---:|
| 27 | 36 | 9 | 2 | 78 | 6,396 |
| 30 | 36 | 9 | 2 | 78 | 6,396 |
| 37 | 36 | 8 | 2 | 83 | 6,806 |

[decision.json](../../results/work/W753/decision.json) contains the input digests and both traversals. [root.json](../../results/work/W753/root.json) gives each first shift's minimum and maximum letter count and distinct mandatory letter count, in residue order 0..81. Ignoring capacity, 8, 16, 9 and 3 packets admit respectively 0, 1, 2 and 3 first shifts under the length rule. The complete searches agreed on all 108 negatives, 239 states each and no caps, in 0.338 s. The real trees never needed dominance pruning.

[Controls](../../results/work/W753/controls.json) took 5.239 s. Exhaustive forward encoding gave 6,100 possible and 6,032 impossible packets in 21 tiny menus, with all 45,612 explicit space checks agreeing. A further 3,000 random cases exercised 11 equal-state and two strict superset prunes. Nine panels with disjoint five-letter supports each work alone. In word zero at most one can meet the delimiter, forcing the other eight to use 40 distinct letters. All three capacities reject the joint packet. A length-32 constant run is legal, 33 fails, also with a separate final space. Both zero-budget sentinels returned UNKNOWN. A preliminary sentinel used bytes outside 0..81 and was fixed before Eye trials.

All 36 frames per language accepted scattered ranks and varying shifts on sampled prose with differing word lengths, terminal spaces and unfinished words (68,244 events total). All 10,368 literal plant panels decoded exactly through 1,091,904 events. Another 32 deliberately included leading and consecutive spaces, a 33-letter word and more than a full keyword cycle.

### Follow-up 1 results

The thresholds below are **separate** minima. With a fresh injection at every word number, the mandatory letter count at that word is just the size of the union of the residues preceding the first delimiters. There is no need to compare their names with another word. Even this freedom is insufficient.

| Quantity minimized | Range over 36 packets | Easiest packet(s) |
|---|---:|---|
| Longest word, 82 symbols, no empty words | 44–96 letters | s82/c3/I |
| Alphabet including space, unlimited length | 63–75 symbols | single/F2U1/W |
| Same, allowing arbitrary empty words | 58–75 symbols | s9/c1/I and s82/F2U0/I |

Here s9, s82 and single label the three continuation stops. c1 and c3 denote SD, F2 and F3 denote M. [fresh.json](../../results/work/W753/fresh.json) contains all 755 paired threshold probes. The second method collapses duplicate remaining suffixes, since they impose identical future constraints at the same ordinal. Both methods agree on 1,458 tiny forward cases and accept 48 independent-chart plants. Total 3.109 s. In particular **any keyword** and both literal alphabet sizes fail the full packet even without a word grammar.

### Follow-up 2 results

[phases.json](../../results/work/W753/phases.json) reports counts for offsets spanning exactly zero, one and two words. All 36, 18,360 and 671,760 cases respectively fail under independent 37-symbol charts. There were no survivors to test under a common translation table. These totals use all 19,171 normalized start vectors, counting the smaller spans once. A counts negative offsets up to zero, B inserts each panel by global word number and intersects the possible next delimiters before decoding. Both visited 11,623,006 states, maximum 2,752 per vector, in 2.487 and 2.256 s. All 486 tiny packet counts matched direct encoders. All 24 staggered prose plants passed both models. Controls took 0.600 and 1.024 s, Python 0.184 s.

### Follow-up 3 results

[separators.json](../../results/work/W753/separators.json) records the first traversal by panel, assigning delimiter status only as needed. Its independent check proceeds in rounds for fresh charts. For translated charts it enumerates all possible complete terminal sets in the first word's coordinates, then scans each event. Both agree on 2,534 tiny decisions and 12 planted bilingual checks. Control CPU 0.067 and 0.155 s. Main native CPU 216.92 and 255.11 s, Python 0.287 s.

| Up to q separators | Fresh charts possible | Translated charts excluded in first run | First-run UNKNOWN |
|---|---:|---:|---:|
| 2 | 1/36 | 36/36 | 0 |
| 3 | 36/36 | 36/36 | 0 |
| 4 | 36/36 | 18/36 | 18 |

These counts include implications from narrower positives and broader negatives. At q=2 the sole relaxed survivor, s82/F2U0/I, failed in 79 states under translation. At q=4 all c3 starts failed, while all c1 starts hit the limit in at least one traversal. Three terminals and independently reassigned letter charts let every packet through, so compatibility in that model has little specificity here.

### Follow-up 3a results

The corrected [split search](../../results/work/W753/split.json) disproves both branches in all 18 remaining packets. A delimiter at event two leaves all nine panels aligned, so even throwing away both opening events and all their constraints still gives a contradiction on the original z suffix. The other branch forces the second residue to be an ordinary letter in the initial coordinates. No mask clock was reset for the suffix.

A used 13,265,036 states in all, at most 1,070,355 per packet across both branches. B independently finished 13 of 18 within the combined cap. Its five capped outcomes remain UNKNOWN. The separate round-by-round traversal C proved those five, using 4,554,636 states and matching A's counts. Thus **each packet has two completed proofs**. The first, interrupted version described in the protocol earns no credit. [split_interrupted.json](../../results/work/W753/split_interrupted.json) records its four completed checks, including three combined overruns. The corrected driver supplies each second branch only the remaining states and tests a zero allowance.

All three versions passed 729 small constrained comparisons and two English plus two Finnish branch controls. With controls, A/B/C used 70.10/129.76/60.00 s respectively, Python 0.174 s. The resulting bound is for one translated set of up to four separator codes and at most 36 ordinary codes. Each separator consumes an event, closes a nonempty word and increments w exactly once.

### Follow-up 3b results

The lone q=2 fresh-chart survivor requires **all 36 ordinary letter values**. It fails at 35. In the 199 relabelings, 36 had zero passing packets and 53, 56, 33, 18, 2 and 1 had respectively one through six. Thus 163/199 matched or exceeded the observed one pass, giving (163+1)/200 = 0.820. Both traversals verified all 7,164 decisions with zero caps (130.298 and 605.871 s including threshold probes, 7.048 s Python). [context.json](../../results/work/W753/context.json) retains the successful packet IDs per replicate. This check is descriptive after seeing the two-terminal exception. The comparison covers the 36-packet menu. It does not account for choosing this relaxation after the fact.

### Follow-up 4 results

[gaps.py](../../scripts/work/W753/gaps.py) checks W721's partial decks and all positions with a separate inverse-position update and ring replay. It identifies exact aliases among the y packets. For identical y obtained after draws s and s′ the intervals of possible mask starts [s,s+6806] and [s′,s′+6806] overlap. Their union therefore needs just one search per absolute continuation, mask type, stride and clock. No claim that all remaining histories have distinct consequences. The original 36 no-gap packet digests agree exactly. In the native result tables, trace indices refer to the zero-based groups in gaps.json. Mask indices 0..3 mean fresh, inverse fresh, cumulative and inverse cumulative. Clock indices 0..2 mean t, t−w and j. Summary indices are 12 × (stride−81) + 3 × mask + clock, with 24 for identity.

[gaps.cpp](../../scripts/work/W753/gaps.cpp) generates the shuffles by sequential draws on A and by absolute modular powers and inverse positions on B. In the cumulative case forward composition appends on the left and inverse composition appends on the right. Controls compare a rolling 64-bit check of the full 136 inverse rows with independent Python shuffles. A tests the intersection of the next 32 ranks for all long remainders after excluding every first rank, then consumes to first hits. B fills first-hit indices by a backward scan of at most 33 events per panel, retaining an absent rank only on short remainders. In both, z for a candidate word is computed under the assumption that no earlier event in that word was space. The first hit makes that assumption exact through the next boundary.

There are 450 × (6,807 × 2 × 4 × 3 + 1) = **73,516,050** raw settings. No top reads. Stops 77 and 78 produce identical decks, as do 82 and 83, leaving 73 decks and 438 distinct y packets. Merging their shared continuation intervals leaves **71,555,910** checks, including 438 identity controls. Both methods found zero passes on length alone. They each visited 187,152,263 states. No later filter was needed on these inputs.

| Largest zero-based word index reached | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Checks failing | 18,683,204 | 32,967,424 | 17,965,037 | 1,878,316 | 60,990 | 935 | 4 |

[gaps.json](../../results/work/W753/gaps.json) gives results by mask, stride and clock. The two programs took 24.845 and 62.135 s, controls 0.073 and 0.076 s, Python 1.804 s. Both accepted 96 bilingual scattered-rank packets using keyword digits per completed word. Each rejected the intended 12 controls at each of the three stages. Those were constant 33-event runs, disjoint supports, and two words with forced delimiters and incompatible 36-letter supports.

### Follow-up 5 results

**Zero of 71,555,910** pass even the fresh 37-symbol charts without word grammar. All 345,677,043 reached states agree in total. The deepest checks reach word index seven. [free.hpp](../../scripts/work/W753/free.hpp) implements the two filters. In A, suppose the space code is absent from the first 37 distinct hypothetical residues on a panel. Then all 37 are ordinary letters, violating capacity. B updates the union before each candidate marker, panel by panel. Each surviving marker determines one successor. With no mask, any permutation constant throughout a word and shared at that ordinal can be absorbed in that word's chart. Even this case fails on all 438 y traces.

[free.json](../../results/work/W753/free.json) records 161.623 and 271.483 s, 2.383 s Python. The 210 paired controls took 0.065 s per traversal. These include 96 bilingual packets with leading and repeated spaces and a 34-letter word, 24 disjoint-support checks and 90 short direct scans. In total 98 fail at the independent-chart layer, 4 more at the shared-translation layer and 108 pass both. No caps.

### Follow-up 6 results

For the **original 36**, the first impossible common horizon under the same grammar-free 37-symbol relaxation ranges from 27 payload events (s9/F2U0/W) to 51 (single/c3/I). Each previous horizon passes. Hence the first 51 events of each payload always suffice. [cover.json](../../results/work/W753/cover.json) encodes the subset decisions by increasing mask starting at 1, bit 0 for E1 through bit 8 for E5.

| Number of panels | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Passing subset and packet pairs | 324 | 1,296 | 2,827 | 1,564 | 241 | 4 | 0 | 0 | 0 |

Every choice of seven panels fails, so discarding any two whole panels cannot rescue this model. Among quartets, **W2, E3, W3, E4** is the only one failing all 36. No smaller fixed subset has this property. The smallest failing subset within one packet has size three on 32 packets and four on the other four. The largest passing subset has size four, five or six on 1, 31 and 4 packets respectively. These subset choices are post hoc and make no claim of statistical rarity.

The optimum partition under this relaxation needs two independent streams on 20 packets and three on 16. Grouping by east and west fails on all 36. Keeping each of the two opening triples together with the other three panels on singleton streams is feasible on 34. This is only feasibility with independent charts and arbitrary empty words. Both traversals used 131,124 states each, maximum 68 for any query. Runtime 6.477 and 6.495 s plus 1.587 s Python including 54 disjoint-group and 120 partition controls. All 18,396 subset decisions completed.

### Follow-up 7 and 7a results

Allowing a marker to coincide with a letter changes the length test. On the original 36 there is **still no compatible segmentation**. On the expanded menu 5,806 pass, including 100 with clock t, 206 with t−w and 5,500 with j. [late.json](../../results/work/W753/late.json) lists the setting tuples. A unions the reachable panel offsets by chosen marker. B merges the overlapping event intervals for the first two clocks, retaining individual starts for j. Both treat a short finishing suffix as success for its panel. A two-panel control admits a shared marker at offsets 1 and 32 on the first panel. Only the later occurrence works. Removing it destroys compatibility. The programs also agree on 512 tiny direct cases and accept 96 next-shift prose plants. CPU 68.350 and 139.96 s on the menu, 0.263 and 0.260 s matched, 0.082 and 0.084 s on controls, 1.794 s Python.

**All 5,806 fail with at most 36 ordinary letter values per ordinal**, even if the space code can be one of them. A branches on all possible ends per panel. B consumes the word by letter number across all panels. Unlike the length-only screen, neither can automatically discard a short suffix because its letters matter. Their searches each visited 4,247,084 states with a maximum of 101,284. No Eye case needed the stronger global shift test. [before.json](../../results/work/W753/before.json) uses the same order as the case list in late.json. Each row gives the two decisions followed by A/B state and depth pairs for each stage. The 584 checks included 486 tiny direct pairs, the late-hit example and its negative, and 96 bilingual plants. There were 217 initial and 36 additional translated failures, 331 successes. CPU 1.103 and 55.340 s, controls 0.072 and 0.507 s, Python 1.700 s. No caps.

### Follow-up 8, 8a and 8b results

| At most one local exception per panel | Ambiguous markers, lengths only | Original first hits and shared A=37 |
|---|---:|---:|
| Skip a common digit | 14/36 | 0/36 |
| Add one private word | 18/36 | 0/36 |
| Replace one digit | 36/36 | 0/36 |
| Panel may choose any one of these | 36/36 | 0/36 |

In [edits.json](../../results/work/W753/edits.json) the permissive results agree by bit sets of reachable starts and by minimum exception cost for each position. The latter uses a sliding window over previous boundaries. The methods agree on 21,480 direct tiny packets and eight bilingual plant checks. CPU 0.143 and 0.739 s, controls 0.281 and 0.280 s, Python 0.300 s.

For the right column, [slip.cpp](../../scripts/work/W753/slip.cpp) uses ordinary first occurrences again. A expands possible private words just before the common digit. B does that at the preceding word boundary, scanning with reflected codes. Each option retains its own used letter set. If all options for a panel contain some code, every global solution uses that code. Adding these mandatory codes across panels safely removes alternatives above capacity. The final union test branches over sets of ended alternatives. A prefix never selects a name for a rank.

[slip.json](../../results/work/W753/slip.json) shows that the combined law itself fails on all 36, proving the three separate negatives by inclusion. A/B visited 23,646/23,182 prefixes, none beyond word index four. No Eye leaf needed a terminal support join. Both passed 37,925 tiny decisions and eight prose plants. CPU 0.363 and 0.449 s, controls 0.519 and 0.543 s, Python 0.556 s.

Allowing both one skip and one extra word also fails on all 36 ([rejoin.json](../../results/work/W753/rejoin.json)). The two traversals visited 44,976 and 43,389 prefixes, maximum depth five, with no Eye caps. They agree on 7,585 tiny cases. In the final eight prose controls B accepted all eight and A accepted seven. A capped on the last Finnish plant at 251,219 prefixes plus 1,748,781 joins, so that A result is UNKNOWN. It was an inserted word followed by a skipped digit. No inference of impossibility from any cap. Both orders and languages have completed positive controls. CPU 1.648 and 1.635 s, controls 1.225 and 0.478 s, Python 0.314 s.

### Follow-up 8c results

All 72 original synthetic panels replayed exactly by wordwise partition at the expected marker. Both traversals accepted all eight packets when given the shared digits. That includes the capped Finnish case, using 19 prefixes each and 18/79 terminal joins. [witness.json](../../results/work/W753/witness.json) records 0.055 and 0.026 s. Supplied digits make this a propagation check only. The original unassisted cap stays UNKNOWN.

### Follow-up 9 and 9a results

The common rank placement and nonempty-word rule matter here. Unlike Follow-up 6, even **two** panels cannot share their initial phase. [floor.json](../../results/work/W753/floor.json) covers all 3,888 pair, packet and size cells. Direct exhaustion rejects 3,804. The other 84 initially cap on a common opening. They contribute no edges from that search.

All 84 relaxed suffixes are impossible by both traversals ([fork.json](../../results/work/W753/fork.json)). An equal prefix forces the same word number by determinism, including the case where the first differing event is already a space in one panel. Starting the suffix with zero letters permitted accounts for exactly that possibility. The original capped runs remain UNKNOWN, with the separate suffix argument proving the full-pair contradictions. All conflict graphs are complete on nine vertices, giving a minimum of nine distinct starting phases. This lower bound does not require the key to be periodic. Python took 1.079 and 0.833 s for the two drivers. The two pair traversals used 38.119 and 100.665 s, controls 0.024 and 0.020 s, including 486 tiny and 24 prose packets. The fork checks used 0.105 and 0.352 s, controls 0.036 and 0.033 s with 729 tiny and 24 immediate-space prose packets.

None of the eight actual keywords gains a complete **single** panel at any phase, translation of the space value, or allowed size. The eight are distinct up to rotation, constant addition and period reduction. The 864 packet, size and keyword cells give 7,013,952 panel, phase and space checks. None needs a joint union search. The word and character methods agree on 729 direct cases and accept 16 differently phased prose plants. [cycles.json](../../results/work/W753/cycles.json) records 21.613 s including 0.470 s on controls.

### Follow-up 9b and 9c results

**The nine starting phases would need a period of at least 36 words.** Consider any ordered pair of panels and the number of word shifts from the first starting phase to the second. Even allowing every subsequent shared digit to be chosen independently, gaps 1, 2 and 3 fail on every pair. Gap zero already failed. In cyclic order each of nine spacings is therefore at least four. Since these spacings sum to the period, the bound is 9 × 4. No specific cyclic digit values were assumed.

[directed.json](../../results/work/W753/directed.json) reports 2,592 ordered pair and packet combinations per gap. At gap one with A=37, 2,496 were impossible and 96 capped. Of the 96, 62 were independently rejected at A=30, 34 capped there and were rejected at A=27. For every completed negative the next two gaps were also rejected at that size. The intermediate bounds were 30 or 33 at A=37, 33 or 36 at A=30 and 36 at A=27. No capped edge was credited. The two searches took 62.260 and 179.049 s including 2,187 tiny and 24 phased prose checks, plus 1.993 s Python.

[sync.json](../../results/work/W753/sync.json) certifies all 48 troublesome unordered suffixes with A=37. This enables an earlier contradiction whenever the two panels reach a common word start at equal offsets within the shared prefix. At that point they remain synchronized to the fork, where even a relaxed fresh start mid-word was proved impossible. Under this independent decomposition the 96 outstanding directed cases fail at **each** of the three distances. The bounds hold at 37, hence also at 30 and 27. Subset dynamic programming and enumeration of the 40,320 cyclic orders with one fixed start agree. The synchronized version agrees on 288 completed directed comparisons and 1,111 qualifying controls including 301 positives. Suffix certification took 0.079 and 0.244 s, directed checks including matched comparisons 1.279 and 3.489 s, separate controls 0.053 and 0.053 s, Python 1.851 s. These bounds concern the original 36 masks and 1..32 grammar.

### Follow-up 10 results

**The short proof uses only E1, E2, W2, W3 and E5, through the first 60 events of each payload.** For the 36 matched masks the least rectangular budget is 300 events, even when allowing a fresh shared 37-symbol chart for each word number, empty words and no length limit. A different criterion, requiring success of the exclusion whichever panels are missing, gives the following thresholds.

| Panels retained | Shortest horizon rejecting every subset and every matched mask | One example still possible one event earlier |
|---|---:|---|
| All nine | 51 | single/c3/I |
| Any eight | 61 | single/c3/I without E1 |
| Any seven | 93 | s9/F3U0/W without E2 and W3 |

For a quick reproduction run `python3 -B scripts/work/W753/certificate.py` from the repository root. This standalone search needs only the Python standard library and the base-five CSV. It independently reconstructs all decks, ranks and masks. [certificate.json](../../results/work/W753/certificate.json) gives a finite rejection tree per mask. At each offset vector, read the 82 entries in candidate space-code order. An entry 37 means at least 37 distinct ordinary residues are mandatory before first hits. A negative entry −j−1 points to the required successor node j. Offsets strictly progress, and no path reaches all panel ends.

The independent [audit](../../results/work/W753/audit.json) checked all 114 nodes and 9,348 branches by reading one character at a time. There were 9,223 immediate contradictions and 125 successor links, including shared successors. For every possible choice of panels it found a compatible packet at the largest horizon that would have beaten the reported optimum. By monotonicity no smaller rectangular budget can work. All 18,396 full-subset classifications and 36 full-packet horizons agree with Follow-up 6. The standalone search used 30,980 distinct queries and 8.444 s on Python 3.12. The system Python 3.9 repeated the check in 15.197 s. The audit used 3,470 paired decisions in 0.700 and 0.805 s, plus 0.216 s Python. The selected rectangle proves a deterministic contradiction. Its choice after inspecting the full packet is not an independent prediction.

## Limits

- The matched result assumes the specified physical traces, masks, reset, one deterministic code per letter and a common shift at the same word number. The larger menu changes only the stated dimensions. It does not cover every shuffle history, arbitrary per-panel masking or every way of encoding spaces.
- Follow-up relaxations are separate. For example, the period bound needs a shared translated chart, ordinary first hits and the 1..32 rule. The empty-word result uses common starting phases. Neither justifies combining every relaxation at once.
- A compatibility result does not name letters, identify an intended key, or demonstrate readable text. All nine panels were already public. The relabelings describe one selected relaxation. No finding is a fresh held-out prediction.
- Interrupted checks, caps and the combined-budget error in 3a have no exclusion credit. The completed independent proofs are identified above. The one unassisted 8b development cap remains unresolved for that solver. No fitted Eye key recovery, recovery gate, or claim of a solution.
- The reproduction commands generate the final tests. The preserved development receipts split_interrupted.json, rejoin_control_cap.txt and rejoin_trim_cap.txt document the earlier attempts. Timings are machine dependent. All seven C++ targets compiled with warnings treated as errors. After extending the shared code I checked unchanged phase counts, single-edit results, chart thresholds and fork decisions against the earlier receipts.

## Next

1. Test whether a **single common alphabet** can work even with a completely independent digit for each panel and word. Start with EN27 and use cross-panel constraints on the supports of possible segmentations. Estimated 60–90 minutes for a capped decision screen, with no guarantee of exhaustion.

WORK_SUMMARY id=W753 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
