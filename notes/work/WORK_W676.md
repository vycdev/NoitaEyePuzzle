# W676 — Write the encoder a Noita developer would write with this generator (Codex worker, GPT-6, 2026-12-14 06:21:22–07:09:13 UTC)

## Result

Ten programs used the posted generator, including one integer-draw comparison. Eight matched the dealt labels and shared opening, which were known when the programs were written.
Six of the eight failed inside every body. The other two re-encrypted all nine messages exactly, but none of the 18 complete readings was coherent English or Finnish.
With a common starting deck, exchanging each used card for one reserve card on a shared schedule requires at least 77 active cards. All 246 relative minimum-jump rules need at least 75 distinct table entries even with separate starting positions.
These results rule out specific ways of using the shuffle. They do not establish which generator or cipher produced the bodies.

## Test as fixed before running

This is a Tier 1 literal trial. The [queue](IDEA_QUEUE.md#w676--write-the-encoder-a-noita-developer-would-write-with-this-generator) supplies s = 234899046, p = 2147483647, D, final state 278659395, the ordered deal, the two shared labels, lengths and reuse of all deal labels. Those facts and the known repeated openings informed design. There is no held-out header evidence. The unexamined question is whether any complete program below directly reads a body. Use only `data/derived/messages.json` and independently `data/derived/trigrams.csv`, standard base-5 triangles, E1 W1 E2 W2 E3 W3 E4 W4 E5. Number symbols from c0. No framing changes after failure.

### Sources and overlap

* [Earlier puzzles](../DEVELOPER_PRIOR_PUZZLES_20261025.md) and `scripts/environmental_keys_cessation_20261025.py` show a literal codec. In Cessation the reader starts before a binary key, takes the minimum positive jump to the requested bit and resets on zero. Groups of eight bits give ASCII. This later puzzle motivates walking a shuffled ring and checking skipped symbols. It establishes no authorship or chronology for this hypothesis. The prior 2,886 calendar-key trials and subsequent artwork keys used a different key and event alphabet.
* [October RNG menu](../RNG_SEEDED_DECKS_20261024.md) completed 2,268 cells with keys generated before encryption. Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for the two states, Park–Miller, NollaPrng, Cessation, move-to-back and homophones found no exact match for this deal and these programs. IDEAS A51 grouped unshuffled triples, October 11 used a LUMIKKI deck and 83 ranks, and the map already gives negative cyclic-pool evidence. Here the actual permutation, changing access to reserve cards and exact stream calls matter. No credit for rediscovering the deal, finding a seed, running plain additive streams or constructing per-letter random permutations (W671–675). No W671–675 reports present at setup.
* The [Noita Lua API](https://noita.wiki.gg/wiki/Lua_api#SetRandomSeed) distinguishes coordinate seeding, real Random() and bounded integer Random(a,b). Start from the posted **internal state**, with no assumed world seed or coordinates. For the latter call adopt the repository's [NativeRng.draw](../../scripts/noita_native_rng.py) convention. These are short hypothetical offline programs, with no claim about shipped code.

### Ten programs

Use zero-based arrays. A draw first sets s = 16807 s mod p. Round(i) = floor((i s + floor(p/2))/p). R(n) is Random(0,n−1) using the port's trunc(n × (s × 4.656612875e−10)) in binary64, advancing even for singleton ranges. Shuffle 0..82 once by swapping i with Round(i), for i = 82 down to 1. Only A replaces Round(i) with R(i+1). For message m = 0..8 output D[74+m] as c0 **without** removing it. Start every message from a fresh copy of the just-shuffled deck and generator, with no further warmup or state carry. No draw for a deal. Indices below refer to the current deck. Emit the specified two-symbol prologue then one label per text character through the physical end, with no padding, conversion or end code.

Define P = space then A–Z. Q = P then ÅÄÖ. L = Q then a–z, åäö, 0–9 and `.,!?-` (74). M = L then the eight characters in `'":()/+*` (82). Letter index x is zero-based in the specified string. A fixed prologue means literal labels 66,5 and no draws. "Move last" removes the named card, closes the gap and appends the card. Swap indices simultaneously.

|ID|Opening after the deal|Encoder for the payload|
|---|---|---|
|A Lua shuffle|First two cards D[0],D[1] as a signature.|Q. Start at slot 1. Advance x+1 slots cyclically, emit the card reached, keep that position.|
|B Drawn signature|Take a copy of D[:74]. Twice remove and emit the card at R(current size). Keep the original D.|Q. Start at the second signature card. Advance 1 + ((x + R(82)) mod 82) slots cyclically per letter and emit there.|
|C Three faces|Encode space and N through the following rule, just like payload. Each letter starts with face 2.|P. Emit D[27 face[x]+x]. Set face[x] = (face[x]+1+R(2)) mod 3. Cards 81 and 82 by position are unused for text.|
|D Replace used face|Encode space and N through the following rule, just like payload.|P. Emit D[54+x]. Swap it with the card at index r in the ordered list of **slots** 0..53,81,82 where r=R(56).|
|E Steps|Write 66 as start mark and encode N with the payload rule.|A–Z then ÅÄÖ then space. Start on card 66 and advance x+1 slots cyclically in D, emitting the card reached.|
|F Queue|Fixed prologue. Move 5 last.|L. Emit D[x], move it last. The last nine cards wait in reserve.|
|G Turning wheel|Fixed prologue.|As B with alphabet M, starting on 5 and with no signature draws.|
|H Nearest match|Fixed prologue.|Q. Cursor starts at slot 0. Find smallest d ≥ 1 such that D[(cursor+d) mod 83] mod 30 = x. Advance cursor by d modulo 83. Output (previous output + d) mod 83, initially previous = 5. Every residue occurs at least twice.|
|I Twin jumps|Fixed prologue.|Q then 0–9 then period (41). Start on 5. Advance 1+x+41 R(2) slots cyclically in D and emit there.|
|J Held card|Fixed prologue. Swap card 5 into slot 82.|M. Emit D[x], exchange it with D[82], then rotate just the front 82 cards left by R(82).|

Motivation for C–E is visible **before** trials from the supplied D. Slots 54 and 68 are the third space and N in three blocks of P. Their forward difference also spells N with one-based A–Z. These are designed explanations, as are fixed frame bytes. A and B make independent signature conventions. All ten prevent equal successive payload labels by construction. The heading and body need only meet the stated rule on these nine messages.

### Decision and checks

Before Eye reads, check port vectors, full posted deck and state, known prose and alphabet coverage including repeats, and frame corruptions. Require all nine exact triples c0..2 before any body decoding. After that process all nine independently. Stop a partial inverse at its first impossible symbol. For every emitted prefix require literal forward replay from scratch including the frame, and for complete decodes require the entire ciphertext. Read every decoded output, including partials. A hit requires at least one complete body with sustained grammatical English or Finnish (at least 40 consecutive characters of coherent language), exact re-encryption and independent replay. Stop widening on such a hit. Isolated words, automatic inverses and supplied headers earn nothing. Failure closes just these ten programs. No statistical claim, no fitted key, no planted recovery gate. Controls use the two public Kalevala texts in `data/reference_texts/` and synthetic strings. Independent replay will use a separate implementation and the CSV.

### Follow-up 1 — independent replay, fixed before running

Read each CSV base-5 digit string and rebuild the value. Check ordering, all values against JSON, and the reported lengths. Recompute the draws with a Schrage step and real rounding. Use fresh code without the primary engine, representing the deck as label-to-slot and testing **every** permitted letter at every reachable position. Require the exact same singleton plaintext or empty choice set, rejected triples and first failures as the primary. Check synthetic positives with an independently traversed mixed string through each program and all nine deals, and compare the entire next-output set at every step including the rejected alternatives. Any disagreement suspends that result pending diagnosis.

### Follow-up 2 — can another shuffled letter table rescue H? Fixed before running

Keep the same dealt and literal frame. Use payload c3..end. A circular 83-entry key holds arbitrary letters. At each event advance to the first strictly subsequent occurrence of the desired character. The indicated distance d includes the endpoint. A full lap is legal. The cursor starts at one common slot each message (any rotation) or, in a weaker check, any message-specific slot. No language model or key construction.

Test three coordinates f(y) = y, slot of y in D, D[y]. For each, allow all 82 nonzero multipliers a mod 83. Relative distances are a(f(y)−f(previous)) mod 83, starting from 5 and interpreting 0 as 83. For direct distances take a f(y)+b mod 83 with every b=0..82. Direct zero means either 83 or a non-emitting reset of the cursor to its initial slot (two entire conventions). That gives 3 × 82 × (1+83+83) = 41,082 declarations. This tests jump syntax only. A compatible syntax does not supply a literal decoder or count as a hit. No unknown-key fit.

Let h[i] be the maximum observed jump ending at slot i, at least 1 even if unseen. Every other slot j strictly fewer than h[i] steps behind i must be a different letter. This is necessary even if many key locations share a letter. Equal letters around the ring have incoming gaps summing to 83, so require at least ceil(sum(h)/83) letters. All h ≥ 42 also form a clique. Strengthen by greedily discarding a highest-degree vertex of the compatibility graph until there are no compatible pairs (ties lowest index). The remaining slots form a certified clique. Take the larger of gap and clique bounds. Compute jointly with common reset and separately per message (max across nine permits arbitrary starting phases). For each setting rule out alphabets strictly smaller than the bound. Report minima and counts beating 27,30,41,74, plus H itself. No feasibility claim at or above the bound. Check every retained clique and jump record by a different path, exhaustive tiny keys and synthetic full-size walks including resets. This is a deterministic constraint test, with no tail probability.

### Follow-up 3 — one reserve draw per character, fixed before running

D could fail only because its active row, shuffle or draw adapter was wrong. Consider **any** initial set of k active cards, with a common reserve of 83−k cards. Each step emits one active card and exchanges it with one reserve slot. The reserve slot number at step i is identical in every message that reaches i. The schedule can be arbitrary. Active cards may be rearranged freely. Common permutations of the reserve are absorbed by tracking the slots. This covers one-draw replacements, rejection draws independent of text, and a queue with a fixed delay. Do not recover a schedule or active set on the Eyes.

For a zero-based prefix through t, count U(t), distinct labels across the selected messages. Count B(t), the number of earlier **column indices** i for which some message repeats its own label at i by t. Each such i needs a later draw of the slot written at i strictly before the repeat. Its first later draw cannot simultaneously be the first later draw for another index, or the first draw of an initial reserve card. At least U(t)−k initial reserve cards were needed. Only t draws precede column t. Thus k ≥ U(t)+B(t)−t. Also evaluate the exact demand with the initial bank fixed by D, replacing U−k by the number seen outside the bank. For different initial decks with the same schedule replace U by the maximum distinct count on any single row. Take maxima over t. No sufficiency claim.

Use all 511 nonempty subsets for two frames, c1 (D executes its prologue) and c3 (fresh start after literal header), through message ends, ignoring absent cells. Report bound for nine, extremes by subset size, first breaches for k = 27,30,41,74, and earliest D contradiction. Reject strictly smaller banks. Check via backward next-occurrence deadlines and a distinct forward calculation. Exhaust small common schedules and emitted choices, full-size synthetic common schedules and a counterexample to extending the rule to independent schedules. Deterministic implications only.

### Follow-up 4 — breaking synchrony, fixed before running

Let different messages use different (even previously unknown) decks, as well as different known draw streams. Preserve the single replacement after each emission. If a card occurs at i and next at j, the slot drawn at i must be drawn again strictly between i and j. A second necessary condition at each t is that distinct labels seen in this message through t cannot exceed k plus distinct slots drawn before t. Test every reserve size r=1..82 (k=83−r), both c1 and c3 starts. Report the full surviving sizes grouped by stream. A failure at either condition rejects even a separately chosen initial deck per message. A pass has no plaintext interpretation.

Six stream origins per frame, with m zero-based and all indexing over the selected frame only.

1. Common state after the shuffle.
2. Same, continuing across messages in natural order without inter-message draws.
3. Per-message saved state immediately after freezing deck slot 74+m in the descending shuffle.
4. Same final shuffle state advanced by c0 draws.
5. Native coordinate initializer with world seed 0, x=c0, y=m.
6. Same with world seed 234899046 (a convention only).

For each use either R(r) or Round(r−1), once per event. Select the reserve slot by adding one of zero, current output, its original slot in D, or the within-frame time index and reducing modulo r. Add the straight FIFO scheduler i mod r as a comparator. Total 2 × (6 × 2 × 4 + 1) × 82 = 8,036 declarations. No extension into other workers' seed searches, offsets applied directly to ciphertext or new alphabet trials. Independently check rejection by physical reserve occupancy starting with unnamed placeholders and verify stream steps, including native coordinate vectors. Positive controls use simulated physical deals. Also test the sharpness of the common-schedule prefix bound on tiny cases by exhaustive enumeration of all allowed outputs versus its predicted feasible set, without finding any schedule for the Eyes.

### Follow-up 5 — could an alphabet change rescue the complete inverses? Fixed before running

For G and J the entire no-double wire space after 5 is readable as ranks. The remaining question is whether short alphabets or a different ordering of M would suffice. Use c3 only. For G, record zero-based clockwise distances minus the R(82) draw (as in G, subtract 1 first), modulo 82. For J record the index just before the exchange. Add a J variant moving 5 last by closing the gap once at setup instead of by swap. In all three consider no draw (zero), or each of the six origins from Follow-up 4 with both integer and rounded draws in either direction. A negative draw in J rotates right. The first draw for J applies after the first payload emission. That is 3 × 25 = 75 rank traces including the originals. No candidate plaintext mapping is selected or fitted.

Count distinct indices per message and pooled. In a one-rank-per-character book, fewer entries than the support cannot work in any order. For fixed numbers of letter ranks q=26,29,52,58 report the lower bound on nonletters, total length less the sum of the q largest counts. The maximum possible count of a single space is the largest count. These are descriptive pigeonhole bounds, not definitions of language. Replay every rank by an independent physical implementation. Check the original two inverses directly against Follow-up 1. Positive controls use both Kalevala texts, with uppercase and single spaces, lengths as in the Eyes, and every trace. The second control uses the same message lengths with uniform random legal ranks. Do not select or grade a changed alphabet on the Eyes.

### Follow-up 6 — several ranks for a letter, fixed before running

All 75 traces used every rank. Test a developer's usual alternative to a larger alphabet. Choose among a letter's faces with one generator draw. For each plaintext character allow **any** disjoint set of ranks, any order, even unequal weights and an arbitrary cyclic shift of that character's probability intervals. Each rank gets one connected interval on the unit circle, with deterministic boundary ties. Different characters may reuse the same draw values. This includes choosing the lower or nearest index on a fixed list. It excludes dependence on the previous face (C's stateful transition), pool edits or variable draw counts.

Test five traces with the six Follow-up 4 stream origins. Use raw D slots from c1, and unshifted clockwise jump indices from c3 (I) with one face draw per observation. For G, J and J's close-gap variant from c3 use the positive integer turn with either the same draw for face and turn, face then turn, or turn then face. The two-draw rules consume two advances even on the last character. Serial origins count all consumed draws. Total 6 × (2 + 3 × 3) = 66.

If two ranks for the same character appear at the same random value, or interlace around the circle in order A B A B, their intervals cannot be disjoint. Make a graph of still-compatible pairs among observed ranks. Discard a highest-degree vertex (lowest rank on ties) until no edges remain. That many distinct characters are necessary. Check each conflict on that set independently using a cut in a gap between consecutive draws for one rank. Report minima and counts rejecting 27,30,41,74 letters. Also report linear (no wrap) interval overlap bounds. No alphabet fit or statistical inference. Check tiny exhaustions and planted cyclic intervals including both one- and two-draw traces.

### Follow-up 7 — remember the previous face, fixed before running

C changes the active face of a letter after use, unlike the independent interval draw. Generalize to arbitrary assignment of fixed disjoint face groups. No face may be selected on two consecutive visits to its letter. The map already documents ABA constraints for raw depth-one pools and separately cyclic and exhausted-pool negatives. Test **generator-dependent** changes here, including on the transformed ranks of Follow-up 6. No window correspondence assumption and no identification of any letter.

Between consecutive uses of a rank within one row, at least one of its letter's other ranks must occur. An empty gap excludes every such rule. Otherwise pairwise disjoint gap interiors for the same rank require at least that many different alternatives. Find the largest disjoint collection by exhaustive branch and bound on distinct gap sets per rank. Three disjoint interiors already reject a maximum of three faces per character. Separately, if the next face is a fixed function of the emitted rank and a bit R(2) drawn at emission, the interior sets after that rank and bit must have a common member. Empty intersection excludes the rule at **any** pool size. This allows separate bit-to-successor tables for every face. Initial faces are arbitrary, as are word contents. Include all 66 traces from Follow-up 6 (reuse its face draw, now for the next visit). Also test raw slots with c3 start and the same six origins for 72 declarations. C itself corresponds to raw c1 and common origin. Record witness event positions and verify them by replay. Synthetic controls include three-face dynamics, binary draws and independent tiny disjoint-set enumeration. This is a feasibility bound only.

### Follow-up 8 — arbitrary synchronized turns, fixed before running

Remove even the stream assumption from G and J. Keep c3 start and the three Follow-up 5 mechanical rules, including close-gap setup. Allow any common turn at each time, independently of other times. For G, the distance index is the text rank plus this turn mod 82. For J, run a second copy with no rotations. Inductively the current active list differs from this unturned copy only by the cumulative rotation. Replacing the observed card by the previously held card at its own position commutes with rotation. So the ranks on the unturned copy also differ from text ranks only by a shared shift.

At each column take all available unturned ranks. In a cycle of 82 the smallest consecutive block containing them has width 83 minus the largest clockwise spacing between successive distinct ranks (singleton spacing 82). The maximum width over columns lower-bounds the number of consecutive reader positions needed for any synchronized shifts. Also allow a common stride in the alphabet. A stride not coprime to 82 can only hit a single coset at a time. For the 40 units, test the same width inequality after multiplying ranks by the unit, with one unit for all columns or a free unit each column. Reject precisely alphabet widths below each lower bound. Keep no candidate turns. Verify widths by direct counting of empty cells and synthetically turn both mechanisms under all 40 units, with different random time schedules. These are necessary conditions only, with no attempt to recover a key.

### Follow-up 9 — different starting positions for H, fixed before running

The separate-row bound for the original H jump syntax leaves a gap for larger alphabets. Keep its actual positive differences starting from previous label 5, and a common arbitrary circular 83-entry letter table, but grant every message its own initial cursor. Test the 74-character ceiling suggested by the nine-card deal. No phase or letter selection. Count only subtrees excluded by a necessary condition.

Orient each pair of distinct slots along its shorter forward arc of length 1..41. For both endpoints to hold the same letter, that pair must be compatible in every rotated message. Each compatible pair has a terminal vertex whose h is at most 41 in every row. If at most eight distinct terminals remain, deleting them leaves at least 75 pairwise conflicting vertices. Also prune if an explicit greedy conflict clique already reaches 75. A common rotation is redundant, so hold E3 at zero and account for all 83^8 relative starts. Add E2, W3, W4, E4, E5, W2, W1, E1 in order. Every pruned prefix represents all of its remaining completions. A complete cover rules out every alphabet with 74 or fewer letters. Any uncovered leaf, timeout or unresolved branch is UNKNOWN for that extension. Do not retain or report phase assignments. Budget 480 seconds per implementation. Check masks from individual events and from maximum gaps, test tiny positive and negative instances exhaustively and independently replay a claimed cover. This is a lower bound, with no attempt to find starting positions for decryption.

### Follow-up 10 — all relative encodings with unknown phases, fixed before running

Four rows sufficed for H. Extend the at-most-74 test of Follow-up 9 to the other 245 relative jump declarations, carrying over the original certificate for H. This whole relative family automatically preserves no doubles when restricted to jumps 1..82. Order messages by ascending number of occupied terminal masks, then number of allowed pairs, then natural order, and exchange the second and third in the independent check. Same pruning, no retained phases, both independent proofs required. Allow 30 seconds per declaration per implementation and 900 seconds aggregate. Count exceptions as UNKNOWN. Leave direct distances with arbitrary phases at their separate bounds.

## What was run

From the repository root, with the system Python 3.9.6 standard library and the local NativeRng port. The executable on PATH was `python3`. Run each row as `python3 -B scripts/work/W676/<file>.py`, using `eyes` as the sole argument for `programs.py`. Its `test` argument runs only the controls. Wall times below include in-script checks and overlap for the long walk run. JSON timings vary with system load.

|File stem|Scope|Seconds|Receipt|
|---|---|---:|---|
|programs|10 programs × 9 triples, 72 attempted bodies|3.05|[literal](../../results/work/W676/literal.json)|
|replay|90 independently generated triples, full forward choices|4.87|[replay](../../results/work/W676/replay.json)|
|walk|41,082 jump conventions|1,920.90|[walk](../../results/work/W676/walk.json)|
|reserve|2 frames × 511 subsets|28.15|[reserve](../../results/work/W676/reserve.json)|
|schedules|8,036 schedules × 9 rows|56.40|[schedules](../../results/work/W676/schedules.json)|
|ranks|75 mechanical traces × 9 rows|7.35|[ranks](../../results/work/W676/ranks.json)|
|faces|66 full packets|18.53|[faces](../../results/work/W676/faces.json)|
|remember|72 full packets|6.78|[remember](../../results/work/W676/remember.json)|
|turns|3 traces × 134 columns × 40 units|9.10|[turns](../../results/work/W676/turns.json)|
|phases|H with independent starts, two checks|0.43|[phases](../../results/work/W676/phases.json)|
|relative|245 more phase tests|222.57|[relative](../../results/work/W676/relative.json)|

All [scripts](../../scripts/work/W676/) use fixed parameters. Pseudorandom control seeds are 67602 through 67608 for follow-ups 2–8 respectively. The phases time sums only the two phase searches, excluding input preparation and the tiny controls. The relative timer includes all its checks. Prose controls use `kalevala_english_pg5186.txt` and `kalevala_finnish_pg7000.txt`, uppercase with nonletters collapsed to a single space, starting at normalized position 60000 + 800m. For books without the Nordic letters, fold ÅÄÖ to AAO. Input hashes are in the literal and replay receipts. Independent replay used the CSV digits, a label-to-position table and Schrage stepping. Only synthetic tests imported the primary encoder into that comparison.

Corrections during setup and controls were confined to translating E1 etc. to JSON names like east1, removing an extra alphabet entry in the independent replay, and fixing a proposed negative control that had left one of the two active cards unseen. The respective checks stopped before primary decoding, before accepting the independent replay, and before the reserve measurements. No trial rule changed.

## Results

### Literal programs and Follow-up 1

The rounded shuffle reproduced all 83 supplied cards and the supplied end state. For B–J the nine c0 labels were 50 80 36 76 63 34 27 77 33. A got only the first of those nine wrong. All positions below use the original zero-based indices, including c0. Payload here means c3 onward, 1,009 labels, since the two common symbols in each usual body are prologue.

|Program|c0 correct|c1,c2|Full bodies|What happened|
|---|---:|---|---:|---|
|A|8/9|68,50|—|E1 begins 51. Frame rejected.|
|B|9/9|39,28|—|Both drawn signature labels wrong. Frame rejected.|
|C|9/9|66,5|0/9|48 and 49 both have inactive faces at c3.|
|D|9/9|66,5|0/9|First three messages give a space then 62 is unavailable. The others cannot emit 49 at c3.|
|E|9/9|66,5|0/9|First three stop at c3. Six give U then stop at c4.|
|F|9/9|66,5|0/9|7–16 symbols before the requested card is in reserve. Longest is W3, `Fq7lCJDÖÅZkIewF4`.|
|G|9/9|66,5|9/9|All replay. E1 begins `?J(S!y?u"3wKc3`.|
|H|9/9|66,5|0/9|First three give Å then violate minimum distance. Six violate it immediately.|
|I|9/9|66,5|0/9|First three give V then need the wrong bank. Six fail immediately.|
|J|9/9|66,5|9/9|All replay. E1 begins `tXöW:(0ÅgvKlnGhz`.|

I read all 18 complete strings and all the partial displays, stored verbatim in the literal receipt. None contains sustained English or Finnish. The 54 partial inverses yielded 104 characters altogether. Including the 18 complete readings and all 72 accepted triples, **2,338 labels** replayed exactly. G and J each offer exactly the 82 possible next labels other than the last one. Every no-double input continuing after 5 therefore round-trips. The large shared stretches of gibberish in these outputs are also expected because the machine resets identically.

Controls passed on 360 synthetic strings (60,462 characters), 1,080 changed header fields and 360 inserted repeats. The second implementation found the same first failing labels, every accepted character and the same rejected frames. At 11,700 additional synthetic states, the two forward images agreed on all 530,010 allowed choices. The remaining 441,090 labels were absent.

### Follow-up 2 — minimum jumps

Every declaration rules out 27, 30 and 41 letters even with an independent starting position per message. The separate lower bounds ranged from 45 to 67. None of those separate bounds alone exceeds 74. With a common start **all 41,082 exceed 74**. Of these, 39,746 require 83 distinct entries, 1,316 require at least 82 and 20 require at least 81.

|Jump coding|Count|Common-start lower bounds|Maximum individual-row lower bounds|
|---|---:|---:|---:|
|Relative|246|82–83|48–61|
|Direct, full lap at zero|20,418|81–83|45–65|
|Direct, reset at zero|20,418|81–83|45–67|

For H itself every pair of slots conflicts with a common start. Separate certificates in message order have sizes 40, 41, 49, 43, 52, 48, 46, 48, 46. A second traversal marked every intermediate slot of the indicated jump and verified every reported conflict clique and gap bound (410,820 certificates). Controls passed on 16,596 tiny and 384 full-size walks and eight extreme cases. Greedy clique sizes need not be optimal.

### Follow-ups 3 and 4 — reserve schedules

A four-column witness already rejects D for **any** shared reserve choices with its actual active row. Through c4 the synchronized rows have used 66, 5, 48, 49, 62 and 75. Of those, 48, 49, 62 and 75 start outside D[54..80]. Only three slots could have entered play before c4.

Even granting an arbitrary common initial bank, the required size reaches **77**. At t=98 counting from c1, 83 distinct labels have appeared and 92 earlier columns require a return. So 83 + 92 − 98 = 77. Counting from c3 gives 83 + 90 − 96 = 77. A bank size of 27 first fails through c15, 30 through c16, 41 through c22 and 74 through c53 in either frame. Different initial decks with the same slot schedule still require at least 59 active cards (67 + 102 − 110 counting from c1).

|Number of messages|1|2|3|4|5|6|7|8|9|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Range of bounds, arbitrary common initial bank, either frame|1|29–44|49–61|58–69|64–74|69–76|71–77|75–77|77|

Every eight-message subset exceeds 74. Even the least demanding pair exceeds 27. These bounds depend on synchronizing the exchanges across messages. For example, with initial active cards 0,1 and reserve 2,3, separate schedules can emit [0,2] and [1,3]. Treating these as synchronized would wrongly require three active cards.

Checks passed on 393,216 small physical packets, 224 each with common and different full-size decks, and D and F controls. Exhaustive achievable sets on tiny no-double packets agreed with the inequality for every tested k on 11,664 four-card two-row, 46,656 four-card three-row and 6,400 five-card two-row packets. No sufficiency result for the Eyes is needed.

For the known schedules only **98/8,036** declarations survive, exactly the 98 one-slot cases. With one reserve slot, all streams choose the same slot and return the previously used card at the next exchange. This merely enforces no doubles. In 7,833 declarations the first failure was a card still locked away, in 105 it was too few slots opened (earliest failing local index across messages, capacity first on ties). All 72,324 row decisions matched explicit slot occupancy. There were 820 positive and 820 forced-repeat controls. This does not exclude arbitrary different schedules.

### Follow-ups 5–8 — alphabets, faces and turns

**Every trace used all 82 ranks.** Across traces, even assigning space to the most frequent rank gives at most 26 spaces in 1,009 positions. Allowing 58 distinct upper/lower Nordic letter ranks leaves at least 168 nonletters. These are counts under a one-to-one code. They require no language threshold.

|Trace|Ranks per row|Most frequent rank|Minimum nonletters with 58 letter ranks|
|---|---:|---:|---:|
|G original|57–65|21|181|
|J original|56–66|22|206|
|All 75|51–73|19–26|168–219|
|English positive control|18–22|187|0|
|Finnish positive control|17–20|134|0|
|Uniform rank control|55–66|24|195|

All 2,025 positive row checks and 675 Eye rank replays passed. The two original rank sequences match the independent text replay. These rank counts and the following certificates do not use fitted names or a readability score.

With several faces per letter and a single connected draw interval per face, even allowing a separate cyclic origin for each letter, **all 66** require at least 80 characters. Minimum clique sizes were 80 for raw D slots, 81 for I, 80 for G, 80 for J and 81 for J with the gap closed. All therefore reject 27, 30, 41 and 74. On the line the minima were 81, 82, 80, 81 and 81. All 5,213 tiny comparisons and 66 planted packets passed.

Remembering the previous face changes the constraint. In the raw reading, label 13 occurs with four pairwise disjoint intervening sets in E3 c27–29, W1 c74–78, E2 c46–55 and W3 c71–83. Its group would need at least five faces. More specifically for C, E1 c7–21 and W1 c21–25 both repeat 29. At the earlier endpoint the respective states are 627786552 and 136146002, both giving bit zero. The first interval has no 13, 49 or 1 inside it, while those are the only interior values of the second. There is no common next face for (29,0).

All 72 declarations had an empty intersection even using nonempty gaps only. All 60 transformed traces also have an immediately repeated rank. The 12 raw declarations have a four-gap witness with no immediate repeat. All 640 tiny packing checks and 72 simulated three-face packets passed.

|Machine|Consecutive width required|Any one fixed unit stride|Unit may vary by column|
|---|---:|---:|---:|
|G|68|66|53|
|J|65|65|50|
|J, gap closed|65|65|53|

For G at c53 the unturned indices are 1,16,28,29,32,35,49,59,69. The largest spacing is 15, leaving width 68. For both J forms c47 gives 0,12,16,23,25,43,55,67 and width 65. All three already contradict every fixed nonunit stride at c3 by the coset test. Even arbitrary synchronized shifts with a time-dependent unit stride cannot implement an unbroken block of 41 or fewer positions. All 120 synthetic packets passed. Independently counted empty runs agreed in all 16,080 width checks.

### Follow-ups 9 and 10 — phase-independent jump bounds

The raw H convention needs at least 75 distinct characters even with arbitrary message starts. With E3 fixed there are 6,889 relative placements of E2 and W3. The terminal test removes 6,136. For all 753 remaining triples, every one of W4’s 83 phases also forces at least 75 mutually conflicting entries. That accounts for (6,136 × 83 + 62,499) × 83^5 = 2,252,292,232,139,041 relative placements of the nine messages. Neither implementation needed the other five rows. All 1,920 tiny positive and 83 tiny negative checks passed. These are counts of excluded subtrees, with no phase choices inferred.

All 245 additional relative declarations passed the same exclusion in both implementations. Including H, 128 proofs closed within four rows, 113 within five and five within six. For each declaration and each implementation the sum of the completions represented by closed branches is exactly 83^8 and each open branch has exactly 83 children at the next level. The largest timed individual extension took 3.72 seconds. No cap was reached.

## Limits

This is a negative for the ten written programs. The broader contradictions apply only to the stated update, timing and alphabet assumptions. In particular the 77-card bound needs common initial reserve contents and a synchronized schedule. Text-dependent extra exchanges and independent schedules outside the known menus remain open. The jump bounds concern the number of distinct character values assigned to the key table, including unvisited entries. They do not measure vocabulary. For direct rather than relative jumps with arbitrary phases, the 74-character case remains unknown. No statistical significance attaches to a frame used to design the test.

The work stopped after the tenth follow-up. Every program had either an exact failure or a full manual reading, and the natural changes to alphabet order, face choice, reserve timing, turns and skip origins had independent checks. More literal settings would require a new reason to choose a different program or would repeat the separate seed, offset or action-table items. No key, alphabet, starting position or plaintext was fitted on the Eyes. No recovery gate was run.

## Next

No further literal menu is proposed without a new source for a body rule. If a documented fixed encoder becomes available, allow about 20 minutes to replay its frame, all nine bodies and independent forward checks.

WORK_SUMMARY id=W676 verdict=NOTHING readable=no gate=none eye_data=yes minutes=48
