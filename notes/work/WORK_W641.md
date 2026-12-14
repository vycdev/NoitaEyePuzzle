# W641 — Use the two Hermetic titles as coupled running keys (Codex worker, GPT-6, 2026-12-13T23:58:33Z–2026-12-14T00:28:29Z UTC)

## Result

Neither pairing of the Hermetic titles produced sustained Finnish or English on the nine panels.
The best title pair reached 14 consecutive letters or spaces, exactly tied by a single title.
AEWAITE alone reached 17, which 108 of 199 shuffled packets matched or exceeded.
Every decode re-encrypted exactly. This rules out a reading under the printed rules, while leaving other uses of the books open.

## Test as fixed before running

Fixed 2026-12-13T23:59:29Z.
G2131 F2131-1 reports proposed passages and credits, not this cipher. Targeted searches of notes/IDEAS.md and data/research-map.json for the two titles, author keys, Hermetic and coupled running keys found the I2131-1 crib idea but no identical test. W001 tested local bijections. Here the title letters multiply feedback across a whole payload.

Use Batch 31 E, K, L and N. Rebuild all physical triangles from data/derived/messages.json rows, check scripts/corpus.py conventions and data/derived/trigrams.csv, rank the body inventory by value after removing raw 0. Keep raw 0 and the next glyph 66 intact. Use E1 W1 E2 W2 E3 W3 E4 W4 E5. Reset at each payload, t=0, p=q=66. W060 solver.ALPHABET ranks from zero. Encrypt y=x+u[t]p+v[t]q modulo 83 then advance to (q,x) or (q,y). Use cyclic A=1 letters CORPUSHERMETICUM and HERMETICMUSEUM, then GRSMEAD and AEWAITE, both assignments, forward or whole reversal independently. For each also zero u or v separately. Order by title then author, assignment as listed then swapped, forward before reversed for u then v, both/u-only/v-only, plaintext then wire. 96 declarations, 64 after collapsing unused directions.

Use direct first-four expansion and independent full inversion and forward replay with state checks, including restored framing. Test all ranks and both K books (W372/W214 boundaries, NFC uppercase runs joined by single spaces, first payload-length sample in each of runos I–IX), alter a middle wire rank by +1 against known input. Read every distinct actual output and the strongest null packet in full. Score a packet by the longest contiguous run of alphabetic characters (including lowercase) or spaces inside one payload. Take the maximum across the entire menu for actual and each of 199 N controls. For replicate i=1..199 seed Python Random with SHA256 of ASCII W641|N|i as big-endian integer. Shuffle each original payload afresh in natural panel order until no adjacent equality including the 66 join. First in stated order breaks ties, earliest replicate first. Independently recount maxima. One inclusive upper tail (1+#null maxima >= actual)/200, Holm .05 for one test. Require significance, sustained Finnish or English clauses on two panels with coherent continuation on a third under one rule, exact replay and no comparably readable control. Title credit additionally requires only the double-title arm to read and strict score improvement over all single and author arms. No qualifying decode closes only this trial. Failed checks or caps leave affected results unclear. No fitting.

### Follow-up 1 — Preserve the shared structure and test attribution
Fixed 2026-12-14T00:02:18Z.
After the primary miss, keep its decision fixed. For sensitivity use 999 common random permutations of rank names 0..82 fixing 66 (shuffle the other 82 in ascending order with the same seed convention, arm R, i=1..999), external raw 0 unchanged. This preserves the opening tree, repeats, doubles constraint and all cross-panel equalities. Compare whole-menu maxima descriptively and read the first strongest control. Reproduce every primary score independently from CSV using another implementation, replay N with Fisher–Yates and compare all null cells. Positive control for title specificity, for each of the 16 paired title settings and both K languages, use all 50 runos in cyclic groups of nine consecutive runos, starting at I through L. For each panel take the first length-matched window encrypting without doubles including the join. Record any impossible panel separately, no resampling past that runo. Check exact recovery and strict advantage over every other arm, including wrong pairs, under full-menu scoring. Report ties, losses and the strongest incorrect score. These are supplied-key diagnostics only.

### Follow-up 2 — Could sparse wire damage hide normalized text?
Fixed 2026-12-14T00:03:03Z.
A single changed rank can spoil many decoded letters. For each of the 16 printed paired-title settings compute the exact minimum number of payload substitutions needed for *any* source over (i) ranks 0–29, (ii) all 45 letters or spaces, (iii) those 45 plus period, comma, colon, semicolon, exclamation mark, question mark, hyphen, apostrophe and double quote. Test with and without requiring the repaired wire to have no doubles including the join. Keep both heads, lengths, keys, directions, feedback and reset fixed. Use finite-state minimum-cost paths, with a second route checking the optimum and tiny exhaustive controls. No decoding of proposed repairs, no key fit or language selector. Report minima per panel and jointly under one rule. If even the most permissive lower bound exceeds 1, 5 or 10 percent, exclude that damage allowance for the corresponding palette only. Zero cost would establish character-set compatibility alone.

### Follow-up 3 — Necessary alphabet size under clock changes
Fixed 2026-12-14T00:05:13Z.
For a fixed title pair, check how many different plaintext ranks are forced, without assigning them names. This tests whether the printed plaintext chart alone could have concealed a normalized 30-symbol reading. Also cover every independent constant step and starting index on each of the same two circular titles, including non-coprime steps and zero. Keep both assignments, both feedback rules, reset and ciphertext chart. This is a necessary-condition count only, with no plaintext or key selection. Compute minimum distinct ranks per panel and for the union, and smallest union of any three panels under one schedule. Check thresholds 30, 45, 54 even if the subset can be arbitrary. Independently compute counts from the recurrence and from indexed lag equations. Test synthetic 30-symbol packets and compare the ordinary 16 rules to primary. A minimum above a threshold rules out that alphabet size for the corresponding frame, a smaller one gives no reading. No new statistical claims.

### Follow-up 4 — Could the printed titles also encrypt the reported passages?
Fixed 2026-12-14T00:07:11Z.
Use W001’s two fallback strings exactly as printed there, uppercased (the W060 chart lacks p–z), with spaces retained or deleted and commas retained or deleted, collapsing duplicates. The test here is conditional on both a title mechanism and a passage. Allow any alignment inside any one payload. Drop the first two equations of each placement so starting history is immaterial. On every subsequent tick allow any independently drawn letter from each title in its assigned slot, an overestimate covering arbitrary clocks, including the ordinary printed orders. Check both assignments and both feedbacks separately. Count impossible equations and maximum disjoint impossible triples as lower bounds on corruptions. A source change spoils at most its own equation for Y or a triple for X, a wire change vice versa. For a sharper bound on fixed-wire text edits also compute exact minimum substitutions to meet the relaxed equations over arbitrary W060 ranks. Cross-check with direct enumeration on tiny instances and forward plants. No fitted key, reconstruction or choice of letter schedule. A positive minimum in every placement excludes an exact quotation in that normalization, a zero minimum establishes only local possibility.

### Follow-up 5 — Shared but otherwise arbitrary title clocks
Fixed 2026-12-14T00:08:56Z.
Test a necessary condition across all nine panels even when both titles may skip, pause or restart arbitrarily but synchronously across panels. Keep one letter per title, fixed assignment, absolute ranks and p=q=66. For X use only the shared first 24 payload ticks and the normalized 30-rank palette. Propagate sets of reachable two-lag vectors with no predecessor pointers and discard every state violating the palette in any panel. Stop at first empty layer, or mark unknown at 8 million distinct states per layer or 2 billion transitions per assignment. Independently count paths from reset by depth-first expansion without merging, cap 2 billion transitions. Compare path counts by layer. For Y, history is supplied by the wire. Count infeasible columns for each of the three palettes on all payload clocks, also allowing a fresh assignment every tick. Independently intersect admissible letter-pair sets. Use K plants in both languages and tiny exhaustive checks. Empty frontier or impossible column excludes that synchronized schedule class and palette. Survival never establishes a reading. No schedule selection, traceback, fitting to language or recovery attempt.

### Follow-up 6 — Can frequent restarts or phase slips explain the miss?
Fixed 2026-12-14T00:10:44Z.
A constant clock starting at the head could miss locally restarted passages. Compute an exact upper bound for **every** payload substring, allowing arbitrary incoming p,q in 0..82 and arbitrary independent phases at its start, both title assignments and both unit directions independently, no other step sizes. Use all three fixed palettes of Follow-up 2. Keep the two feedbacks separate and then allow either. For each start record the longest locally possible fragment, then compute the fewest fragments needed to cover each panel if each break permits a full change of settings and history. Compare to fragment lengths 24, 40, 64 and full panels as deterministic compatibility conditions only. An impossible length excludes an intact fragment there, no inference from a survivor. Verify by independent forward and backward calculations and synthetic plants, including nonstandard incoming states. No key or plaintext selection. Separately inspect the shared-prefix fork as a direct check on Follow-up 5, and test whether any relaxed quote survivor in Follow-up 4 survives ordinary unit steps with free phases. Count survivors over all locations without reporting inferred taps.

### Follow-up 7 — Does forbidding doubles rescue the paired titles?
Fixed 2026-12-14T00:12:16Z.
The printed transform permits doubles. Test necessary palette conditions under two ways to suppress them, preserving title keys, both assignments, forward/reversed, arbitrary independent phases at unit steps, p=q=66 and the physical previous wire initially 66. First generalize the +1 repair in notes/COLLISION_BUMP_AMBIGUITY.md. Keep mod 83 and permit an arbitrary different output whenever the unrepaired rank would equal the previous emitted rank. No changes otherwise. This includes the +1 repair. With wire feedback store the emitted rank. Check both this relaxation and +1 exactly. Second, work mod 82 and use the emitted index into ascending ranks excluding the previous physical wire, or into the same list starting immediately after that wire cyclically. For wire feedback store the physical emission reduced mod 82 or the emitted index. For X store x. Use the same three source palettes as Follow-up 2 except rank 82 is omitted for mod 82. Determine maximum legal prefix per panel and number of full fits, by inverse reachability and independent forward enumeration of legal source symbols. Tiny exhaustive cases including actual repairs and full-length synthetic K controls must agree. Cap 20 million reachable (history, tick) expansions per variant and palette, count capped cells as unknown. Do not recover text. Failure on all panels even with panel-specific phase and settings excludes those restricted source sets under that repair alone.

### Follow-up 8 — Can any reversible repair explain the survivors?
Fixed 2026-12-14T00:13:39Z.
Follow-up 7 allowed arbitrary collision replacements. For each of its surviving X palettes (45 and 54), count full fits sharing one phase, direction and assignment across all panels. Find the minimum number of collision events among such fits and per panel by shortest path and independent budgeted feasibility or reverse distances. Require also, separately, that the emission be injective for every source symbol in that palette at the current state and unchanged on noncollisions. Then the only legal replacement outputs lie outside the ordinary image of the palette. Check the resulting forced inverse and forward legal image on every phase and panel. Enumerate tiny images and round-trip both languages under a reversible replacement. Also test a fixed bump by any common nonzero residue 1..82 (even if lossy), by checking displacements permitting each branch. Report panel and joint survivors. No language interpretation or selected repair policy. Zero full fits excludes the corresponding refinement. A surviving path is only feasibility. For unrestricted repairs compare the minimum cost to the expected count under a uniform independent wire target of 1/83 per tick only as scale, with no significance claim.

### Follow-up 9 — What if wire errors shift the title clocks?
Fixed 2026-12-14T00:16:08Z.
Fragment bounds allow breaks for free, whereas substitutions never shift alignment. Bridge these cases for the 16 printed paired-title settings. Determine minimum same-length Levenshtein cost per panel for all three palettes, allowing wire substitutions, insertions and deletions at unit cost and no cross-panel edits. Keep the original payload length on both sides, the two frame cells fixed, do not require a legal repaired wire to avoid doubles. The tap clock advances on generated cells only. Use the no-restriction Hamming distances of Follow-up 2 as upper bounds for exact diagonal bands, independently replay by backward optimal costs, and compare with tiny enumerated strings using ordinary edit distance. Report minima over one common setting by mode. Check the same 1%, 5% and 10% allowances as before. No reconstruction.

### Follow-up 10 — Can rank origin, scale or seed explain the large alphabet?
Fixed 2026-12-14T00:18:34Z.
For all 1,792 paired unit-step schedules (arbitrary phases, both assignments and directions), test a necessary condition allowing the observed payload chart to be any common affine bijection y↦a y+b and both incoming registers to be arbitrary independent ranks common to all panels. Divide by nonzero a, preserving distinctness. This leaves 83 choices each for normalized offset and each register. Do any combinations permit the union over all panels to have at most 54 plaintext symbols? Count at thresholds 30, 45, 54 without ranking or retaining parameters or texts. For X precompute the zero-offset, zero-seed per-clock rank masks and apply common rotations by the scalar recurrence. Recount independently by propagating affine responses to three unit inputs and looking up shifted sets in a different clock order. For Y, if clocks 2 onward already exceed the bound, count all incoming pairs eliminated. Check full-size supplied transformed 30-symbol plants with nonidentical registers and tiny brute-force support counts. A zero establishes a necessary alphabet-size exclusion within that class only. No fitted recovery.

### Follow-up 11 — Do the lossy survivors admit ordinary letter sequences?
Fixed 2026-12-14T00:20:39Z.
For X arbitrary replacement, the only surviving repair relaxation in Follow-up 7, keep all 1,792 paired phase settings. First allow ordinary uppercase letters and space plus all nine punctuation marks (39 ranks). Then allow all 54, fold case only for assessing text, and require every four consecutive letters after stripping punctuation and spaces to occur somewhere in the union of both K books (including across word boundaries, never runos). Allow up to three consecutive nonletters. This deliberately accepts arbitrary word breaks, language switches and mixed case. Report maximum compatible prefix per panel and count of full fits. A failure only excludes the stated palette or four-letter coverage. Verify by a forward source enumeration and a separate inverse test. Plant full normalized K panels and check all contiguous held-out runo starts for coverage by the other 49 runos of that language plus the other book, reporting the limitations. No criterion change, key selection or language fitting. Cap each panel/schedule search at 1 million states, unknown if exceeded.

### Follow-up 12 — Allow unfamiliar four-letter groups
Fixed 2026-12-14T00:21:50Z.
The zero-novelty condition in Follow-up 11 rejects many natural K windows. For each panel length in letters, compute the nearest-rank 99th percentile count of unfamiliar four-letter groups (occurrences, not distinct types) over all starts in each language against the same leave-one-runo-out union. Take the larger language cutoff. Permit that many unfamiliar groups against the larger full union on the Eye screen, even for windows with fewer letters, otherwise keep the 54-symbol, three-consecutive-nonletter rule and arbitrary X replacement. Use the same phases. Check compatibility by a minimum-cost state search, independently replay by varying the direction of generating allowed emissions and verifying with a second context representation. Compare exact feasible counts, simultaneous nine-panel fits and longest prefixes. Use known K paths and independently recalculate quantiles by sliding counts and prefix sums. Ceiling 5 million distinct states per schedule and panel per implementation, unknown if exceeded. No inference about general language beyond those conditions.

## What was run

All code is in [scripts/work/W641](../../scripts/work/W641/). Each driver writes a compact JSON receipt to [results/work/W641](../../results/work/W641/), named after the driver except main.py → primary.json. Reproduce from the repository root with Python 3.9.6 and Apple clang++, assertions enabled. Use at most two single-thread jobs. A serial reproduction is below. No installs or downloads.

```sh
set -e
mkdir -p generated/work_W641 results/work/W641
export TMPDIR="$PWD/generated/work_W641"
src=scripts/work/W641
python3 -B "$src/main.py"
python3 -B "$src/controls.py"
for tool in distance support quotes shared fragments repair injective edits affine words novel
do
    bin=$tool
    if [ "$tool" = distance ]; then bin=dist; fi
    clang++ -std=c++17 -O3 -fno-modules "$src/$tool.cpp" -o "$TMPDIR/$bin"
    python3 -B "$src/$tool.py"
done
python3 -B "$src/local.py"
python3 -B "$src/audit.py"
```

Measured elapsed seconds inside each driver, excluding compilation, overlap where two jobs ran together. audit.py cross-checks the receipts and writes manifest.json with sizes and SHA-256 values for the local reading file and binaries (Apple clang 21.0.0). The initial fragments build omitted an output argument for the swapped assignment. Corrected before execution.

| Driver | Seconds | Work |
|---|---:|---|
| main | 72.64 | 64 actual packets, 199 N packets × 64 rules, known-source checks |
| controls | 262.94 | independent replay, 999 common relabelings, 1,600 K packets |
| distance | 152.80 | 864 panel costs and 192 exhaustive tiny cases |
| support | 24.91 | 200,704 constant-clock declarations on each of three packets |
| quotes | 93.63 | 6,330 placement/assignment cases for each feedback |
| shared | 3.71 | shared-clock counts, two K packets per feedback |
| fragments, local | 219.27, 2.79 | 1,792 clocks per feedback per palette, fork and quote checks |
| repair | 5.72 | 30 variants with palettes, 16,128 panel settings each |
| injective | 250.75 | 32,256 panel settings, 82 fixed displacements each |
| edits | 186.29 | 432 panel distances and 64 tiny cases |
| affine | 519.47 | 1,024,642,304 normalized cases per feedback |
| words, novel | 3.57, 26.13 | exact and tolerant K coverage |

## Results

### Printed rules

I rebuilt 1,036 physical triangles and matched all CSV fields. The sorted body chart is exactly 0–82. After restoring the raw indicators 50, 80, 36, 76, 63, 34, 27, 77, 33 and the following 66, every independently re-encrypted record matched. The payloads contain **1,018** ranks, in lengths 97, 101, 116, 100, 135, 122, 117, 118, 112. The 1,027 body count includes nine untouched 66s.

Here X means the last two plaintext ranks, Y the last two emitted ranks. Every arrangement gives a unique inverse by subtracting the two weighted lags. For sign s (−1 inversion, +1 encryption) and input w, the four direct checks before reduction are

```
d0 = w0 + s 66 (u0 + v0)
d1 = w1 + s (66 u1 + h0 v1)
d2 = w2 + s (h0 u2 + h1 v2)
d3 = w3 + s (h1 u3 + h2 v3)
```

Here h is d when inverting X or encrypting Y and w otherwise. An indexed history replay matched the shifting registers at every tick. All 64 rank sweeps, 1,152 K panel round trips and 1,216 corresponding damaged wires passed. A changed middle rank in a paired-title K case changed 48–68 characters for X and exactly three for Y. Replay by itself cannot distinguish a good key because each rule is invertible.

| Active keys | Rules per feedback | X maximum | Y maximum |
|---|---:|---:|---:|
| Both titles | 8 | 14 | 13 |
| Title u only | 4 | 13 | 11 |
| Title v only | 4 | 14 | 12 |
| Both authors | 8 | 13 | 13 |
| Author u only | 4 | 13 | 17 |
| Author v only | 4 | 16 | 12 |

I read all 64 distinct nine-panel outputs and the strongest N control in full. None sustains a clause. The best paired title run, arm 6, forward Corpus and reversed Museum with X, was E4 payload [102,116) `KVRÖBiYKYiEPkQ`. The single reversed Corpus on v tied it at W4 [9,23) with `kVebVCmhHÅhPFT`. The whole-menu maximum came from arm 51, AEWAITE alone on u with Y, E4 [57,74) `D ChXÅkgcBeBUS KP`. The reading file generated/work_W641/read.txt has 69,910 bytes, SHA-256 `fef64c8ab97aa79f8e49de77f8b54dc9ae297b900566a92beef1bf71c0cc39ab`. The receipt gives the exact key strings, aliases, panel scores, damage counts and packet digests.

**108/199** N maxima reached 17 or more, inclusive p = **.545**. The first strongest control was N4 arm 8, W2 [70,93) `YRETjÄoO aKXCeBIUÄHkNBD`. Even a 21 would miss the .05 cutoff. Paired titles failed both attribution requirements.

### Follow-up 1 — Specificity

An independent CSV loader, schedule generator, lag decoder, byte-pattern scorer and Fisher–Yates replay matched the 64 packet digests, 576 panel scores and all 12,736 N scores. With the equality pattern preserved, 521/999 R maxima reached 17, descriptive plus-one fraction .522. R929 arm 50 reached 30. I read it in full and found no coherent continuation. In contrast all 400 K packets per language and feedback (1,600 total) achieved 135 and uniquely outranked all 63 wrong rules. The strongest incorrect scores were 23/25 for EN X/Y and 21/26 for FI X/Y. Every runo supplied a no-double window, latest offset 43. The windows overlap and all correct characters count toward the run. This checks clean normalized prose under supplied rules only.

### Follow-ups 2 and 9 — Damage

Minimum changed wire cells across the nine payloads under **one common paired-title rule**. In each column the first number is X, the second Y. The 45-symbol set includes lower-case a–o. The 54-symbol set adds the nine punctuation marks specified above.

| Source set | Substitutions | Substitutions with no doubles | Unit edits, equal lengths |
|---|---:|---:|---:|
| 30 | 178 / 285 | 179 / 285 | 173 / 251 |
| 45 | 98 / 238 | 98 / 238 | 95 / 190 |
| 54 | 68 / 205 | 68 / 205 | 66 / 151 |

The cost tables retain all panel values. For example, the best 54-symbol edit costs in natural order under arm 10 are 6, 7, 8, 7, 8, 8, 8, 7, 7. Even this permissive alphabet needs 6.48% edits. All three rule out 1% and 5%. At 10%, only the 30-symbol set is excluded for both feedbacks. Feasibility at a cost says nothing about grammaticality.

For substitutions, minimize the count of emissions unequal to observations while advancing the two lags. For X with no doubles, keep the cheapest and next-cheapest paths with different last emissions at each state. Only one emission is forbidden next. Different incoming older ranks give different emissions because u never vanishes. Reverse propagation uses the same property for distinct successors. For unit edits consume an observed cell, a generated cell, or both. An optimal equal-length alignment has at most floor(H/2) unpaired cells of either kind for substitution upper bound H. This certifies the diagonal band. Forward and suffix costs agreed, including tiny exhaustive comparisons.

### Follow-ups 3 and 10 — Rank labels

Minimum number of distinct plaintext ranks over the panel, any triple under a common rule, and the nine-panel union. Minima can come from different settings.

| Rule | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 | Any three | All |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Printed X | 53 | 58 | 61 | 56 | 64 | 60 | 59 | 60 | 57 | 76 | 83 |
| Printed Y | 55 | 54 | 59 | 52 | 63 | 63 | 57 | 59 | 55 | 76 | 83 |
| All steps X | 45 | 46 | 49 | 45 | 55 | 52 | 49 | 50 | 46 | 70 | 82 |
| All steps Y | 46 | 47 | 49 | 46 | 55 | 50 | 51 | 51 | 49 | 69 | 81 |

The step count is 2 assignments × 16² × 14² per feedback, including aliases. Both implementations agreed on every support mask. The EN X and FI Y controls gave union sizes 26 and 20. A source alphabet permutation preserves these counts.

Even allowing an affine change to the **wire** chart and arbitrary common seeds, no unit-step setting fit a source of 54 or fewer ranks across the nine panels. For a wire chart a·y+b, divide the recurrence and both initial registers by a. Distinctness is unchanged, and the normalized chart is y+b/a. Each schedule therefore requires at most 83³ checks. Changing the three inputs rotates each clock’s entire rank set by a common amount because the recurrence is linear. One evaluation advanced this difference directly. The second used three unit responses and checked the late clocks first. Once 55 ranks occur the thresholds are all impossible. For Y the incoming registers drop out after two ticks, so the remaining columns can eliminate all 83² register pairs together. Both counts were zero at 30, 45 and 54. All 83³ normalized settings matched direct support counts on two short rows for each feedback under the first schedule. Four EN/FI transformed K controls with unequal initial registers retained their small support.

### Follow-ups 4 and 6 — The passages and local restarts

The [W001](WORK_W001.md) excerpts are “There is no good that can” and “Sublime that which is the lowest, and make that which is the highest, the lowest”. Payload alignment uses E4 payload start and E1 payload end, with all other starts also tested. With spaces removed and punctuation retained, the minimum source changes at these alignments under arbitrary letter clocks are 6 and 11 for X, 3 and 8 for Y, minimizing over assignments. The two lag equations omitted at the start can always be met with free incoming registers since each u is nonzero.

For X, a transition from (p,q) to (q,r) is allowed when y−r occurs in the title product sums up+vq. Minimize changes to the given letters by prefix and independently suffix costs. For Y the history is fixed, so every impossible equation costs one source change. An independent check packed nonoverlapping impossible triples greedily and by dynamic programming. Six tiny exhaustive controls and 32 plants passed. Across **all** placements and normalizations the Waite passage still needs at least six source changes for either feedback. Mead needs at least one for X. Its unspaced Y form admitted five and four placements by assignment under arbitrary clocks, but zero under the 896 unit-step phase choices per assignment. A planted free-phase example passed. These checks do not address the poster's undisclosed method.

For any local fragment the first two source values are free, then every subsequent value is forced. X uses a table of lengths indexed by the initial two letters, checked by walking backwards from each final pair using the modular inverse of u. Y uses direct lag subtraction. Forward and backward interval envelopes agreed. All 32 shifted K plants passed.

| Palette | Longest X / Y | Starts reaching 24 / 40 / 64 with either mode | Minimum fragments X / Y / mixed |
|---|---|---|---|
| 30 | 21 / 16 | 0 / 0 / 0 | 68 / 115 / 68 |
| 45 | 36 / 24 | 807 / 0 / 0 | 41 / 73 / 41 |
| 54 | 51 / 32 | 811 / 239 / 0 | 30 / 55 / 30 |

Counts use all 1,018 starts without bridging panels. The minimum covers from greedy longest-prefix and independent interval optimization agree. Even with punctuation, no intact 64-cell fragment fits. Free resets allow substantial shorter fragments.

### Follow-up 5 — A five-tick obstruction

W2, E3, W3, E4, W4 and E5 begin their payloads with 5, 49, 75, 54. Their next ranks are drawn from {2,23,69}. All histories within that group are identical at tick 4 under any common deterministic schedule of this additive kind. The common shift would have to put all three values in a circular interval of 30 ranks. The largest gap is 46, so the shortest containing interval has **38** ranks including endpoints. Direct enumeration of all translations agrees. This obstruction is independent of the title letters.

For X the two assignment orders left 46,324 and 48,845 distinct reachable states after four ticks and none after five. Independent recursion counted 413,287 and 394,288 letter-pair paths before the final contradiction. For Y the 135 columns had 101/103 impossible columns for the two assignments at 30 ranks, 49/47 at 45, 6/4 at 54. Even allowing assignment changes every tick leaves 100, 45 and 2 impossible columns respectively, the last two at payload ticks 83 and 98. K controls passed and small two-tick enumeration agreed. The arbitrary-clock X test was restricted to 30.

### Follow-ups 7 and 8 — No adjacent repeats

Each cell gives the longest legal prefix on any panel over 16,128 phase/panel combinations. For mod 82, remove rank 82 (lowercase o) from the last two palettes. An index is the position in the 82-entry list. The physical feedback variants reduce the actual emission mod 82.

| Mechanism | 30 | 45 or 44 | 54 or 53 |
|---|---:|---:|---:|
| +1 on collision X | 9 | 14 | 22 |
| +1 on collision Y | 8 | 16 | 32 |
| Any replacement X | 34 | 135 | 135 |
| Any replacement Y | 18 | 50 | 74 |
| Sorted skip X | 11 | 15 | 24 |
| Sorted skip Y physical / index | 7 / 10 | 14 / 15 | 28 / 19 |
| Cyclic skip X | 8 | 13 | 22 |
| Cyclic skip Y physical / index | 7 / 12 | 15 / 16 | 21 / 22 |

Only arbitrary replacement with X completed any panel. At each tick either the ordinary emission equals the observation or it would have repeated the physical predecessor. Inverse branches matched forward source enumeration, with 1,097 tiny checks and 24 K panels. The two passing cells gave 4,625 and 12,577 complete panel settings. With one common setting over all nine, 54/1,792 and 1,108/1,792 respectively passed, requiring at least 327 and 165 replacements. Forward minimum costs and reverse distances agreed. For comparison, 1,018/83 is about 12.3 under an independent uniform collision model. The real inputs need not follow that model.

Even permitting a lossy rule, no fixed displacement 1–82 completed a panel, checked both by intersecting bit masks along paths and by following each displacement separately. To decode immediately and uniquely, a replacement must avoid every ordinary legal emission. At an observed rank inside the natural image the direct letter is forced. Outside it, the predecessor must have belonged to the natural image, and its letter is forced. This allows different legal replacements at every history. Even then no panel fits, with maxima 48 and 77. The forward image check agreed on all cases, including 483/6,724 reversible two-tick wires and four full K controls exercising two repairs. This does not exclude delayed decoding under a restricted language.

### Follow-ups 11 and 12 — Language sensitivity of the lossy paths

Uppercase plus punctuation alone gave just five individual fits (one E2, three W2, one E5), none spanning all panels. For the 54-symbol set, the union of K books gave 52,792 four-letter groups. Requiring no unfamiliar group gave zero fits and a longest prefix of 25, but only 20.7–32.0% of English and 35.0–46.5% of Finnish windows passed when withholding their runo. That condition is too strict for general prose.

Allowing 7, 7, 8, 7, 9, 8, 8, 8, 8 unfamiliar groups by panel retained at least 99% at each length in each language under that check. These are overlapping letter windows from the same books, not independent samples. Two context encodings, one enumerating sources and one inverting the possible emissions, agreed on every prefix. Longest prefixes were 46, 48, 46, 48, 66, 49, 51, 50, 54. **Zero full panels** in 16,128 trials. The 36 strict and 18 tolerant supplied K tests passed. No cap was reached.

## Limits

The 15 local receipts including the manifest total 145,277 bytes. The largest is 64,466 bytes. All results use the specified forward triangular framing. Only the 64 printed rules were graded for readability. The extensions ask necessary-condition questions and never select a repair, unknown key or text. None changes the primary decision. Atypical formatting, unrestricted source alphabets, nonaffine charts, other coefficients or a different cipher remain open. No result validates or discredits a book as a possible source under another mechanism. No owner recovery gate was attempted.

## Next

No further W641 run recommended. The printed keys, ablations and author comparison are exhausted. The follow-ups cover phase, reset, numbering, damage, collision handling and the disclosed excerpts. Testing a new key source or a different recurrence would need a separate hypothesis.

WORK_SUMMARY id=W641 verdict=NOTHING readable=no gate=none eye_data=yes minutes=30
