# W792 — Let the previous printed card change the spelling draw (Codex worker, GPT-6, 2026-12-14 23:37:56–2026-12-15 00:33:32 UTC)

## Result

A fixed correction from the last printed glyph fails in **all 12** seeded clock settings.
Two calculations found contradictions before the ranks even had to be grouped into letters.
Even letting each glyph permute the three digits in any of six ways fails in every setting.
A separate test combining corrections with repeating words ran out of time in all 12 settings.
No reading emerged. Other clocks and deck rules remain open.

## Test as fixed before running

Fixed 2026-12-14 23:39:12 UTC before any W792 practice or Eye test. Tier 1, W792 only. All nine panels have been studied together before.
This is a test of necessary equations, with no attempt to name letters, fit a reading, or run a recovery gate.

* Prior overlap. Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for predecessor glyph, previous printed, spelling draw, moving rank, Park–Miller, homophones and the work numbers found no identical test. [W738](WORK_W738.md) left five ternary cells with a free common clock open. [W762](WORK_W762.md) tested seeded digits plus periodic words. [W764](WORK_W764.md) turns an ordered book using the predecessor's slot. Here one arbitrary correction per **printed glyph** is shared across clocks and panels, even with no prescribed spelling groups. The queued W786 instead specifies pools.
* Inputs. Use W713 `frames.py` with W701 and the W671 deal `results/work/W671/deck.json`, checking both `data/derived/messages.json` and `data/derived/trigrams.csv`, native order E1,W1,E2,W2,E3,W3,E4,W4,E5. Use every eligible clock including rejoined passages. Reset per panel. D9 and D take 9 and 82 rounded descending swaps starting at 234899046. Start at c3 with card 5 exchanged to the top (F2), or c1 with the original top (F3). Read slot r>0 of glyph g, record y=r−1, swap with top and rotate the 82-card tail left by r (M U1).
* Menu of 12. D9 F2 and F3 each with j=1,2 from state 1465118639. D F3 j=1 from 278659395 and separately 1914101305. Each uses both R=floor((2s+floor(p/2))/p) and F=floor(3s/p), p=2147483647. Before every digit set s=16807s mod p, including t=0,1. Those two tags are free. All remaining events require
  `T(y[t]) − H_b(y[t−3+j]) − G(g[t−1]) = d[t] (mod 3), b=L(y[t−j])`.
  G has 83 arbitrary entries. Each of 27 letters has three ranks with all three tags and one letter has a fourth rank duplicating any tag. Each letter shares one profile (L,H0,H1) across its ranks. Profiles can repeat.
* Branch on rank selector bits in a fixed order favouring frequent, overlapping events. Complementing every bit while exchanging H0,H1 preserves the rule and grouping, so fix the first bit to zero. A adapts W762 elimination with explicit G. B independently differences decided events sharing the same printed predecessor against a reference, eliminating G. This is reversible since one event then defines each used G. Check the same branch space both ways. Track combinations of the original events. For every linear closure recombine the events, require decided selectors, zero T,H0,H1,G coefficients and nonzero digit sum. Check disjoint coverage of the entire first-bit-zero half including any complete leaves. No pruning by probability or letter frequency.
* Require at a surviving leaf that each profile has equal tag counts except one with counts (k+1,k,k) in some order, k≥1. Fill unseen ranks freely. This is sufficient by dealing one of each tag into triples and assigning the extra copy to a triple in its own profile. Check any surviving assignment by explicit grouping and physical re-emission. A surviving relaxation alone is no reading. Any uncertified closure, incomplete enumeration or traversal discrepancy stays UNKNOWN.
* Controls first. Compare against exhaustive tiny packets with 4 and 7 ranks, both lags, including feasible and inconsistent examples. Include explicit clashes where only using the same previous card forces a contradiction. Make 36 full-length EN27 practice cases (three per clock cell, seeds 792000–792035) from the public local English Kalevala, A–Z and space, using W713 windows and W762's plant conventions. Per cell use one constant G and two varying G, random letter profiles, and visit both copies of the repeated tag. Check the true branch, all supplied tables and physical round trips, and test the other digit function at the same stop as a wrong-stream control. No true case may be rejected. Check an opening- and length-matched random rank packet per clock cell, physically emitted without adjacent repeats. Report control survival separately. No statistical claim.
* Budget per traversal across cells is 1,500 CPU seconds on Eyes and 600 on nulls (including wrong streams). Reserve time within each pool for unfinished cells. Any cap is UNKNOWN. NOTHING requires all twelve cells certified empty by both traversals. Otherwise UNCLEAR. No readable text is predicted or sought, no positive claim from mere feasibility. Owned paths are this note, `scripts/work/W792/`, `results/work/W792/`, `generated/work_W792/` only.

### Follow-up 1 — hide all practice tables and keep exact printed repeats in a second null

Fixed 2026-12-14 23:45:37 UTC, after the main closures. Run the same two unrestricted walks on all 36 practice packets, without supplying any selector or letter profile, up to 10 CPU seconds per walk per case. Require a balanced, physically replayed witness for FEASIBLE. A different legal witness counts for existence only. Failure to find one by the cap is UNKNOWN. Also permute the printed alphabet once per clock cell across all panels together (seeds 792700–792711), keeping 66,5 and the held top fixed, leaving c0 alone. Recompute the moving ranks. This preserves even late equalities and exact letter-free repeat shapes. Same decision and checks, 12 additional nulls, allocate at most 180 of the remaining null CPU seconds per walk. Test that changing coefficients, dropping a branch or duplicating one fails certificate checks. These are control and proof checks only.

### Follow-up 2 — any permutation of the three digits per predecessor

Fixed 2026-12-14 23:47:15 UTC. Same 12 clock cells and free first two tags. Replace d+G by any permutation of d selected by the previous printed glyph. Every permutation of three values has the form G(g)+A(g)d over GF(3), with A(g) either +1 or −1. There are 6^83 choices. Test a relaxation by allowing even zero slopes except for a required nonzero slope. A contradiction is now a linear combination cancelling T, H, G and all slopes except one, forcing that slope to zero. This disproves a permutation assignment. One may choose a frequently occurring anchor and normalize its slope to 1 by scaling T,H,G,A together. Allow any rank tables as in the main linear test. A prefix of the selector order suffices if all branches already contradict the relaxation. Order may use event density and repeated digits, with no change to the tested rule.

Require two checked walks again (explicit columns and taking differences), original-event recombination including the slope coefficients and complete symmetry coverage. If a walk cannot close, report that cell as UNKNOWN for this extension, without changing the main rule. Use at most 1,425 more CPU seconds per Eye walk, 350 more per null walk, aggregated, including any pilots on those packets. Work on at most two walks concurrently. Check tiny known cases and nonconstant random sign practice packets with both signs used, plus wrong streams on practice data. First check the known selector branch and the signed physical encoder. No fitted reading or claim from a surviving relaxation.

### Follow-up 3 — do the practice messages determine the predecessor corrections?

Fixed 2026-12-14 23:52:37 UTC, synthetic only. A successful round trip need not distinguish two possible G tables. In the 36 original EN27 packets check whether every assignment satisfying the rank equations has the same 82 differences G(g)−G(82), without supplying selector bits or using the grouping constraint. Adding a constant to all G and subtracting it from both H tables is invisible. Branch again, this time retaining G last. Close each path either with a checked contradiction or with 82 independent equations on G alone, each checked from original events, whose unique normalized solution agrees with the known practice G. Require complete symmetry coverage, and a known valid full book in each case. Test reduced packets with one predecessor removed, where that G entry must remain undetermined even if all selectors are supplied. Allow 10 CPU seconds per full packet. An incomplete proof leaves uniqueness UNKNOWN unless two distinct balanced books can be replayed. This tests identification of G on practice data only.

### Follow-up 4 — carry surviving permutation prefixes through all selectors

Fixed 2026-12-14 23:53:53 UTC while Follow-up 2 was underway. Both walks reached at least one undecided 32-bit prefix (D9 F3 j=1 S9 R). For every such cell retain the first result and repeat from the root with all 82 selectors in the same order, all distinct equations and the same required nonzero slope. The first 32 bits were a sufficient-condition test. No selector restriction is added. Check the same proof conditions. A full branch surviving the relaxed system stays UNKNOWN for permutations. Keep **all** extra runs inside Follow-up 2's aggregate allowance, dividing remaining CPU between unfinished cells. Do not retry a CPU cap.

### Follow-up 5 — could a repeating word and the previous glyph work together?

Fixed 2026-12-14 23:56:29 UTC. Neither the additive predecessor alone nor W762's original short words alone worked. If the preceding tests leave at least 320 CPU seconds per Eye walk, check their combination on the same twelve cells. Add to d[t]+G(g)+H_b(o) the sum of an arbitrary shared ternary word of **each** period 1 through 12 and a separate arbitrary ternary multiple of each of W762's eight literal streams (Unicode code point modulo three, index t from zero). No independent panel shifts. Include simultaneous sums, not just one word at a time. This extension is separate from signed multipliers. Keep the two walks, the original-event and selector checks, and require cancellation of every extra coefficient. A certificate using only events from the first 32 selector ranks suffices. Any open prefix remains UNKNOWN. Test 12 new EN27 practice packets with nonconstant G and simultaneous random words, both spare copies and supplied selectors. Check the other digit stream with selectors hidden. Redo the same test by differencing. Charge both to the remaining aggregate limits, with no repeat after a CPU cap.

### Follow-up 6 — eliminate both history tables before checking identification

Fixed 2026-12-14 23:59:23 UTC, practice only. Follow-up 3 timed out on seeds 792023 and 792028. Retain those results. Independently test all 36 with the same 10 CPU seconds per case. First require a common residual T(a)−G(g)−d within each observed pair (selector rank, other rank). This is necessary even if every selector gets its own table. Then whenever two selectors choose the same bit, equate those residuals for their common other ranks. Use an affine parametrization of T and G, with G(82)=0 and one T fixed by translation. Record how many other G entries are individually determined by repeated pairs alone. Branch on selectors, preferring forced bits, and require either an inconsistent equation or a proof that all G entries are fixed at their practice values over every remaining free variable. Check the first-bit symmetry and all child branches. The known legal books supply existence. A cap, a variable correction at a complete path or disagreement leaves this independent uniqueness test undecided.

### Follow-up 7 — stress the check when every rank appears

Fixed 2026-12-15 00:12:30 UTC, practice only. The natural EN27 packets used 69–76 of 82 ranks, and repeated pairs alone identified almost all G entries. Test whether that result relies on frequent letters. Make 12 packets (one per clock cell, seeds 792980–792991) using uniform EN27 symbol draws with the exact panel lengths and opening tree. Keep the main additive rule and use a varying G. Require all ranks used in each history role, all predecessors visited and both copies of the repeated tag. Share choices within identical opening histories. Record any redraws. These are deliberately flat practice texts, with no readability claim.

Keep all selector bits and letter profiles hidden. Check both full traversals, continuing after each feasible leaf to measure ambiguity. Require complete checked coverage, explicit grouping and physical replay for every reported witness. Separately count G entries fixed by repeated rank pairs alone. At each complete selector leaf eliminate H by subtracting residuals within each (bit, other rank) group and test whether the remaining linear space forces all relative G values. Require agreement with the practice G after normalization for a uniqueness claim. Any missing coverage or variable relative G leaves the all-assignments conclusion UNKNOWN. Allow 30 CPU seconds per packet per implementation. No further Eye runs.

### Follow-up 8 — change exactly one required correction with no later disturbance

Fixed 2026-12-15 00:19:46 UTC. Practice only. Switching the entire stream is a strong mismatch. To isolate one event, take all 36 natural and 12 flat practice packets. In each of nine panels separately substitute each of the two other tags for the final letter, keeping the letter and book unchanged. If the replacement has twins, use the lower rank. This is equivalent to changing G just for that occurrence by +1 or −1. With no subsequent clock, one rank, one printed card and one event change. Check that the previous glyph also occurs elsewhere as a predecessor. The supplied book must now fail. Let the original additive test choose all selectors and groups freely, without the book. Require full closure for rejection. If a legal assignment survives, construct groups and reproduce every printed card. Count such alternatives separately. A surviving alternative means the spelling check cannot distinguish that example. This is a finite sensitivity test, with no error-rate inference for the Eyes.

Menu 648 natural and 216 uniform cases. Perform both walks, compare paths and decisions. Use up to 535 more CPU seconds per null traversal including generation. Natural cases first, reserve at least 460 seconds for flat cases. Process flat packets from cheapest intact case upward by the slower walk, with a 10-second ceiling per test and the aggregate cap taking precedence. Record all caps as UNKNOWN. These controls do not reopen any Eye test.

### Follow-up 9 — what can absorb a single changed spelling?

Fixed 2026-12-15 00:21:40 UTC. The natural controls in Follow-up 8 already show paired alternatives for common ranks. Try a constructive explanation on every feasible or unresolved natural example. Leave **all 83 planted G entries unchanged**. First change just the affected H entry of the original letter, retaining all letter names and tags, if it is used only there. Next allow regrouping with unseen ranks free. Try setting the new final rank's tag to the original tag, or changing the affected H entry of the input rank alone. Finally try flipping the affected selector rank and changing that H entry as necessary. Require the complete profile counts and a full physical replay, including every correction, for each claimed explanation. Failure of this short list gives no negative decision. Preserve earlier caps. Charge at most 12 additional null CPU seconds. This diagnostic uses known practice books only.

### Follow-up 10 — match partly specified profiles for the three remaining examples

Fixed 2026-12-15 00:28:14 UTC. Practice only. Follow-up 9's short edit list did not explain 792010 panel 1 (both signs) or 792007 panel 0 (−1), numbering panels from zero. Keep the planted G. Use the same two selector walks but a new completion test. At linear leaves equate T−G−d for each (bit, other rank). Enumerate free T values after fixing one common shift. Every observed H entry now follows, and unobserved entries are free. Match the ranks to compatible tag slots by increasing profile capacities only where some set of ranks lacks sufficient slots. Allow one repeated tag in a nonempty profile. Check every positive witness by constructing triples and a quartet, verifying all equations and replaying the cards. Require agreement of the two walks. A construction establishes feasibility independently. Retain the original timeout. A failure only concerns the supplied G. Use no more than 12 extra null CPU seconds per walk. Test the matching criterion separately against exhaustive completions on small profiles.

### Follow-up 11 — separate the two selector classes in the last unresolved practice case

Fixed 2026-12-15 00:29:26 UTC. Follow-up 10 found both missing unchanged-G witnesses for 792010, but left 792007 panel 0 (−1) undecided. Final practice calculation, now with arbitrary G. At each complete selector leaf eliminate H by differences, parametrize T and G, fix the two translations and check every projected solution. Separate the two selector classes. Within each there are only nine (H₀,H₁) profiles. For every subset of these nine, a tag needs at least as many slots inside the subset as ranks confined to that subset. For a fixed number of triples per profile and one designated extra copy, these inequalities are sufficient by bipartite matching. Test the exact capacity problem, joining the two class minima with precisely one spare and at most 27 triples in total. Check the criterion against exhaustive small books. Require both walks, complete coverage for rejection, and reconstruct and physically verify any positive witness. Allow at most 35 additional null CPU seconds per walk. Keep the two previous incomplete checks visible. No further widening.

## What was run

Python 3.9.6 standard library and Apple Clang 21. From the repository root, with assertions enabled, use the commands below. Each pair of long walks can also run sequentially. Results are compact JSON under `results/work/W792/`. The only large intermediate objects are matrices in memory. Temporary executables, drafts and console logs were confined to `generated/work_W792/` and removed after verification.

```sh
s=scripts/work/W792
g=generated/work_W792
mkdir -p "$g" results/work/W792
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/module_cache"
for prog in explicit difference enumerate dense signed
do
  c++ -O3 -std=c++17 -Wall -Wextra "$s/$prog.cpp" -o "$g/$prog"
done
python3 -B "$s/practice.py" tiny true nulls
python3 -B "$s/eyes.py"
python3 -B "$s/extra.py" hidden permuted
python3 -B "$s/plan.py"
python3 -B "$s/permutation.py" practice
for b in 0 1
do
  python3 -B "$s/permutation.py" "$b"
done
python3 -B "$s/permutation.py" check
python3 -B "$s/identify.py"
for b in 0 1
do
  python3 -B "$s/finish.py" "$b"
done
python3 -B "$s/finish.py" check
python3 -B "$s/repeated.py"
c++ -O3 -std=c++17 -Wall -Wextra -DPERIODS "$s/signed.cpp" -o "$g/periodic"
python3 -B "$s/words.py" practice
for b in 0 1
do
  python3 -B "$s/words.py" "$b"
done
python3 -B "$s/words.py" check
python3 -B "$s/audit.py" extended words
python3 -B "$s/flat.py"
for b in 0 1
do
  python3 -B "$s/terminal.py" "$b"
done
python3 -B "$s/terminal.py" check
python3 -B "$s/explain.py"
python3 -B "$s/matching.py"
python3 -B "$s/hall.py"
```

The example shows the walks in sequence. I ran the paired permutation, word and final-spelling searches concurrently within each phase, with at most two CPU-heavy processes. Stops use CPU time. The exact branch counts in a timed-out run will vary with machine speed.

**Input and proof checks.** `eyes.py` compares W713, W738 and W762 conventions against a direct card list and generator states computed by modular powers from the original seed. It compares all event indices, glyphs and digits. F2 gives 1,009 body positions and 991 equations. F3 gives 1,027 positions and 1,009 equations. Both include all 83 predecessor glyphs and 82 ranks.

A uses W762's ternary row arithmetic and rollback. B uses a separate ternary adder, reverses event order within each selector and pivots from the opposite end after predecessor subtraction. Both hand signed event numbers to `proof.hpp`, which sums ordinary integers against the input. For a bit prefix of length h and value v, the covered interval is [v·2^(82−h),(v+1)·2^(82−h)). Each interval must start at the last one's end. An empty cell must tile [0,2^81) exactly, with no gaps, overlaps or undecided leaves. The complementary half follows by exchanging the two tables. Shortest checked examples and order, counts and path checksums are retained per walk. Each sample starts with the bit prefix, then signed one-based event numbers in panel and clock order. The checksums compare runs. The commands regenerate the recombination and coverage checks. As an additional sample audit, `audit.py` reads only the trigram CSV and compact receipts, rebuilds the moving tail on a ring and checks the signed sums without importing the solver or earlier work.

As another check, `common.py` passes the samples to W762's Python `checkcert.py` by giving event e index 83·d[t]+g[t−1]. Its quotient recovers the digit and its residue is the predecessor. W762's `plants.py` similarly checks full-size witnesses. `grouping.py` removes the two common translations of T and H against G, then enumerates remaining free ternary variables at complete selector leaves. For partial groups it adds the largest tag count in each known profile. At most one triple can be saved by placing the spare on a unique largest count of at least two. If the remaining minimum exceeds 27, completion is impossible. Otherwise at a complete assignment it builds the groups, fills missing ranks and checks the physical printout with both choices permitted for the twin. No Eye case needed this step.

**Follow-up 2 implementation.** Write H_b=H₀+bZ. Eliminate T, H₀, G and all slopes except the normalized one in selector order. The second version first subtracts the same-predecessor reference and changes the remaining column and row order. Both use the same second stage in `signed.cpp`, eliminating Z after choosing bits. Their common checker sums original events against each separate H table and checks that the only nonzero digit coefficient belongs to the designated glyph. A single such glyph suffices because every legal permutation has nonzero slope. The tree order comes from `dense.cpp` and `plan.py`, comparing candidate sets of 21, 23 and 25 ranks by estimated surplus of equations over used columns. The designated glyph maximizes pairs of unlike digits among the first 22 ranks. Only exact duplicate equations collapse. Neither estimated density nor a shortage of observed columns decides a case.

## Results

### Main Eye test

Both walks closed **all 12 cells** with the same paths. Each visited 4,409,780 nodes and checked 2,204,896 contradictions. A recombined 265,327,620 signed event terms, B 264,784,071. Zero linear leaves, surviving assignments, grouping failures or caps. All of this holds even if each rank is given its own selector and both table entries. There was no selected text to read.

| Clock cell | Closed branches per walk | Bits decided | Shortest proof in events, A / B |
|---|---:|---:|---:|
| D9-F2-j1-S9-R | 261,318 | 14–21 | 35 / 35 |
| D9-F2-j1-S9-F | 261,312 | 14–21 | 35 / 35 |
| D9-F2-j2-S9-R | 170,291 | 13–20 | 38 / 40 |
| D9-F2-j2-S9-F | 170,346 | 13–21 | 44 / 44 |
| D9-F3-j1-S9-R | 199,473 | 14–20 | 29 / 29 |
| D9-F3-j1-S9-F | 199,458 | 14–21 | 25 / 29 |
| D9-F3-j2-S9-R | 198,354 | 14–20 | 30 / 30 |
| D9-F3-j2-S9-F | 198,302 | 14–20 | 30 / 30 |
| D-F3-j1-S82-R | 136,441 | 14–20 | 48 / 48 |
| D-F3-j1-S82-F | 136,523 | 14–20 | 49 / 48 |
| D-F3-j1-S83-R | 136,604 | 14–20 | 49 / 45 |
| D-F3-j1-S83-F | 136,474 | 14–20 | 48 / 44 |

### Practice cases and controls

* `tiny.json` records 1,672 agreements with exhaustive letter-level enumeration in `enumerate.cpp`. For four ranks this includes every four-rank sequence, both lags and all three relative digit differences (1,536 packets, all feasible). There were also 64 longer packets per size, plus four targeted packets per size. Each packet checked all 36 or 7,560 tagged books up to letter names, all selectors and both tables. Used G entries follow directly and unused entries are free. Overall **1,607 feasible, 65 empty**, with 628 complete selector leaves rejected by grouping across the two sizes per walk.
* A small contradiction is visible by holding the same last rank five times in a row. The same two cards alternate on top, so t=2 and 4 have equal predecessors, the same rank inputs and equal tags. Digits 0 and 1 cannot both work. With rank zero held throughout, the previous cards at those two clocks differ, allowing G to compensate. Both lags and both sizes passed this pair.
* `practice.json` covers 36,756 characters from `data/reference_texts/kalevala_english_pg5186.txt`. All 36 known selector paths passed, including 12 constant and 24 nonconstant G tables. All 83 predecessors occurred in each case. Both copies of the repeated space tag were visited 24–40 times each. Every practice book and every returned assignment reproduced the printed cards.
* `nulls.json` records 36/36 wrong-digit cases empty (3–29 nodes) and 12/12 opening-matched random cases empty (171,955–672,969 nodes). Follow-up 1's `permuted.json` adds 12/12 relabelled cases empty (124,567–750,097 nodes). These failures are common under the controls. The results supply no statistical evidence favoring the proposed machine. The extra Python check rejected changed coefficients and duplicate paths, and detected missing coverage.
* Follow-up 1's `hidden.json` records 36/36 physically checked **existence** results without supplying selectors. Both walks found one feasible leaf per packet in 88–116 nodes. The grouping check had 7–27 free ternary variables. A spelling witness alone does not establish recovery of letter names or the original text.
* Follow-up 2's `signed_practice.json` records 48 tiny true paths, eight targeted clashes and eight consistent counterparts as expected. All 12 full-size cases (seeds 792900–792911) used all six permutations and both spare copies. All 12 supplied true branches survived. All 12 wrong streams closed without supplied selectors. In this necessary-condition test an expected surviving branch is recorded as a leaf, with no claim that the relaxed equations alone prove feasibility.

Development corrections before the corresponding Eye runs included remapping W738's nonconsecutive quartet name for tiny books and fixing reversed generator arguments in the permutation control. A preliminary ordering heuristic rewarded sets that lost all their rows when removing singletons. It was replaced before any permutation decision. The order only affects proof cost.

### Permuting digits by predecessor (Follow-ups 2 and 4)

The first 32 selector ranks sufficed in seven cells. In the other five both walks reached a consistent prefix and stopped, UNKNOWN. Starting again with all ranks available closed those five as well. **No cell admits even arbitrary per-glyph affine maps with the single indicated slope required nonzero.** In particular no assignment of six-way permutations can work. Each final traversal checked 120,710,144 closed paths, excluding the earlier partial trees from this count. The two traversals agreed on every completed tree. The glyph column below is the printed card whose digit multiplier the equations force to zero, conditional on any rank-table solution. It has no special status outside this test.

| Clock cell | Glyph | Final closed paths | Maximum depth | Initial 32-bit pass |
|---|---:|---:|---:|---|
| D9-F2-j1-S9-R | 54 | 13,282,559 | 28 | Empty |
| D9-F2-j1-S9-F | 2 | 14,157,448 | 42 | Open prefix |
| D9-F2-j2-S9-R | 54 | 7,294,440 | 31 | Empty |
| D9-F2-j2-S9-F | 54 | 10,802,265 | 41 | Open prefix |
| D9-F3-j1-S9-R | 49 | 8,760,033 | 41 | Open prefix |
| D9-F3-j1-S9-F | 5 | 16,125,898 | 32 | Empty |
| D9-F3-j2-S9-R | 75 | 10,830,078 | 33 | Open prefix |
| D9-F3-j2-S9-F | 5 | 20,695,396 | 46 | Open prefix |
| D-F3-j1-S82-R | 54 | 3,327,510 | 25 | Empty |
| D-F3-j1-S82-F | 5 | 5,586,358 | 30 | Empty |
| D-F3-j1-S83-R | 54 | 4,349,027 | 25 | Empty |
| D-F3-j1-S83-F | 54 | 5,499,132 | 26 | Empty |

The per-cell orders are in `orders.json`. The two initial receipts are `signed_0.json` and `signed_1.json`. The five full repeats are in `full_0.json` and `full_1.json`.

### Combining periodic words with G (Follow-up 5)

**UNKNOWN in all 12 cells.** Each walk timed out at about 33.6 CPU seconds per cell after sharing the remaining budget. The two walks respectively verified 48,058,568 and 48,675,526 closed prefixes. Neither covered the selector space. The 12 positive control branches survived and all 12 wrong streams closed (`word_practice.json`, seeds 792950–792961). These results earn no exclusion for the combined word space. See `word_0.json` and `word_1.json`.

`words.py` and `words.hpp` require one arbitrary word at each period 7–12 and one multiplier per W762 keyword. Periods 1–6 already divide one of those six periods. Each word's phase-zero value can be moved into G after subtracting that constant from its other phases. This leaves 51 phase columns and eight keyword columns, without assuming independence. Each signed event sum checks all 59 columns. The sample checker additionally recomputes every original period 1–12. Runs started with the cheapest main cell by node count.

### Practice identification

In Follow-up 3, `identify.py` proved all 82 independent G differences in **34/36** practice cases with no selectors supplied. Those 34 proofs used 4,535 contradictions and 37 prefixes carrying a total of 3,034 checked rows on G alone. Each set of 82 rows has distinct leading entries, hence fixes all differences. Removing one predecessor from each packet left rank 81/82 in 36/36 with selectors supplied. The omitted value is then completely free. Seeds 792023 and 792028 hit the 10-second limit (UNKNOWN) in this traversal. See `identification.json`.

Follow-up 6 resolved **36/36** independently (`repeated.json`). In `repeated.py`, comparing two events with the same rank inputs cancels the table choice completely. Those differences alone forced all 82 relative corrections in 30 cases, including both earlier timeouts. They forced 81 in the other six. Equating the residuals under the two possible table choices fixed the final entry in every one of those six. There were 292–370 repeat constraints per packet before branching. The two implementations agree on all 34 cases they both decided. This is a result about the G differences, with arbitrary rank tables and unnamed letters.

**Full-rank stress (Follow-up 7).** On the flat packets, equal rank pairs alone fixed **zero** G differences in 11 cases and **one** in the other, with only 135–166 repeats. All 82 ranks occurred as both earlier inputs and as the current rank. Only seed 792990 needed a redraw (one). All 12 packets admitted legal balanced witnesses with no supplied tables. Both walks continued through the entire tree. Per walk there were 1,743,107 contradictions and 13 complete selector assignments, all with verified witnesses. One packet had two selector assignments after symmetry. Subtraction and affine substitution on each of the 13 assignments forced all 82 relative G values in every case. See `flat.json`. Thus the selector rule can matter even when the previous pair by itself gives almost no correction information.

### One wrong final spelling (Follow-ups 8–11)

A last-card change isolates one event because it never becomes the predecessor for a later draw. In each trial the replacement had the same letter, a different tag and the same two earlier inputs. Every affected predecessor was also used elsewhere. The original book would need two values of G at that glyph. The question is whether **another** book can still print the modified panels.

| Practice source | Single changes | Certified empty | Legal alternative | Initially unresolved |
|---|---:|---:|---:|---:|
| Natural EN27 | 648 | 625 | 22 | 1 |
| Flat EN27 | 216 | 216 | 0 | 0 |

This table shows the initial two walks in `terminal_natural_{0,1}.json` and `terminal_flat_{0,1}.json`. Their selector orders keep the intact packet's ordering, dropping ranks that disappeared and appending any new final rank. The first hidden-book grouping search on seed 792007, E1, −1 hit its 1.5-second leaf allowance in both walks. A separate construction below resolves it. In total **841 changes were impossible and 23 admitted fully checked alternatives**.

All 23 alternatives can retain the original G. The following are sufficient explanations, with no claim of uniqueness.

* `explain.json` verifies 20 directly. Four changes need only one letter's table entry. Four use an unused final rank with its tag reassigned. Twelve change the affected earlier rank's table entry and regroup the profiles using unseen ranks.
* `matching.json` adds both changes for seed 792010, W1. Given G and selectors, equal table inputs constrain tag differences. Each known tag rank then needs a compatible profile slot. A failed matching identifies a set of profiles needing more capacity. Try a triple in each such profile in turn and check the spare separately. This matched exhaustive enumeration on 240 small controls. Both walks still timed out in grouping on 792007 at this stage.
* `hall.json` resolves that final case independently with G initially free. At each complete selector assignment, subtraction eliminates H. For each value of the remaining free variables, a rank may fit several of the nine profiles for its selector bit. For each tag and every subset of the nine profiles, count ranks confined to that subset. Those counts cannot exceed the available slots there. These are the matching conditions of Hall's theorem. Compute the minimum triples separately for the two bits. If their sum is 28, the only way down to 27 is to save one triple using the extra tag in one nonempty profile. If it is above 28 no single spare can help. The test matched 480 exhaustive small controls. Both walks found an explicit book at the fourth linear leaf in 110 nodes. After subtracting a common tag shift it replays the modified cards with the exact original G. This comparison was made after finding the witness.

The spelling check can therefore miss a localized change even when all other panels are unchanged. These are finite practice results. In particular a changed last tag can sometimes be absorbed by a different history table. They supply no estimates of how often the Eyes would tolerate edits.

### Run times and receipts

CPU seconds include user and system time. A and B are the explicit and differenced walks. The account below deliberately charges the entire short primary run, including input checks and both walks, to each Eye allowance. The five 32-selector stops are included in the cost of the initial permutation test.

| Eye work | A | B |
|---|---:|---:|
| Main test, both walks and setup | 40.578 | 40.578 |
| Permutation ordering | 1.462 | 1.462 |
| Permutation test, first 32 selectors | 376.294 | 376.934 |
| Five full permutation repeats | 653.750 | 639.232 |
| Combined words, including timeouts | 402.924 | 402.924 |
| Total charged before incidental overhead | 1,475.008 | 1,461.130 |

The main traversals themselves took 22.165 and 18.129 seconds. The 25-second reserve covered the discarded order calculation (about five seconds), input diagnostics and sample checks. The null allowance was 600 seconds per traversal. Charging all short control drivers to both, plus the respective terminal changes and follow-up diagnostics, gives 517.624 and 431.948 seconds before small checks. The long terminal runs include the natural cases. Other practice timings include 10.71 seconds for the main tiny comparison, 5.93 for the supplied selector checks, 7.36 for hidden selectors, 27.13 and 1.32 for identification and 43.29 for the full-rank stress test. Compact receipts total 1,122,386 bytes in 25 JSON files, largest 308,640 bytes.

## Limits

The negative result needs the specific deals, held card, rotating reader, clock starts, rounding rules, two preceding ranks and cross-panel table sharing. It covers the 3^83 additive corrections and even the 6^83 per-glyph digit permutations on each cell. It does not settle corrections depending jointly on the predecessor and the selected history table, free clock streams, other deck rules or the combined repeating words. The flatter practice packets show that repeated-pair evidence can be weak. No names or text were fitted to the Eyes and no recovery gate was run.

The requested cells and the permutation extension have complete proofs. The compound word test used the remaining assigned Eye time, and every single-change control now has a decision. Additional Eye trials would require a separate budget.

## Next

One 60–90 minute item could test whether **one** short repeating word can rescue G. For each selector branch retain the linear conditions on the clock, then test each W762 period 1–12 and literal stream separately against the same conditions. The simultaneous sum tested here gives many more degrees of freedom.

WORK_SUMMARY id=W792 verdict=NOTHING readable=no gate=none eye_data=yes minutes=56
