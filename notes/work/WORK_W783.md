# W783 — Undo a final clock shuffle before testing the copied passages (Codex worker, GPT-6, 2026-12-14 22:36:55–23:34:19 UTC)

## Result

Every one of 196,608 final shuffle settings broke at least six of the 15 repaired stretches. None of the tested shuffles passed on any of 16 null packets. The unshuffled control and all 96 true-mask practice packets passed.
Two W4/E5 stretches together rule out the entire original menu. Adding one W1/E2 stretch rules out three direct shuffle rules at every generator start and both fresh rank rules for the first 67,108,864 delays.
Even allowing a new card mapping after each excused position, the original settings need at least six distinct positions excused.
These exclusions depend on the named stretches being uninterrupted plaintext copies under shared letter-driven slot changes. The test did not establish the copies or read any text.

## Test as fixed before running

Fixed before scoring any packet. This is a Tier 1 necessary-condition test on nine previously published panels. It attempts no letter or key recovery. The opening tree, copied-window selection and subsequent repairs already used the eyes. No holdout or discovery probability is implied.

* Read both files in `data/derived/{messages.json,trigrams.csv}` in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Check every digit conversion, the 36 opening lengths including 66,5 and the 24/20 splits, and the nine external c0 cards against slots 74..82. Replay `results/work/W671/deck.json` from 234899046, multiplying by 16807 mod 2147483647 before each draw, swapping i descending with nearest integer to i·s/p. B is D9 after nine draws, D after 82, or D after 83 including the singleton. Keep fields before c1 or c3 intact and reset every panel at t=0. Both bars begin at B[0] or 5 respectively. Use B unchanged as the starting deck.
* Expand the 18 trim_windows in `results/schedprice_2027_20261128/TIES.json` and require exact set equality with the 246 distinct trim_edges. Use raw c = body index + 1 and t = c − start. Within a panel pair and signed offset, merge exactly consecutive pairs, splitting at every gap. Require a separate partial bijection per resulting stretch. Indeed, relative to their two starting decks the same letters address the same slots and apply the same permutations of slots. One card relabelling therefore relates the two internal readouts throughout. Equal card pairs must repeat together in both directions. Count every pair of columns violating that equivalence, distinguishing repeated left from repeated right. Record first failures in stretch order and local column order. No implication in reverse.
* Cross three matched stops × two frames × 4,096 delays (0..4095 raw draws discarded) × two output rules × four schedules = 196,608 declared masks before aliases per packet. At width w, shuffle fresh identity by w−1 rounded calls per clock. Cache by width and absolute pre-shuffle draw number including the deal. Use W735's W (fresh Q), I (inverse), C (Q after previous cumulative map, initially identity), CI (inverse of C). SD uses w=82. Take the rank of the printed card in B without its printed predecessor, invert the mask, then read the resulting rank in B without the **internal** predecessor, updating both. Direct uses w=83 on card labels, so invert the mask on each printed label. A direct print can double. Reject an internal first read equal to its bar or any internal adjacent double anywhere. Count map failures even on direct traces with doubles and report legal counts separately. Include no-shuffle identity separately as a positive geometry control. Count legal all-stretch and leave-one-stretch-out survivors. Report aliases including the shifted singleton stream.
* Controls first. Use W767 NC100 and independent uniform Kalevala excerpts (batch 46 NFC uppercase, space last, EN27/FI30, both full local reference texts), imposing the opening tree and repaired copies by equality components, checking opening differences. Use Python Random with separate W783-labelled streams. Run one full packet per stop/frame/output/schedule **per language** (96, covering at least the requested 48), including delay zero, nonzero and the far endpoint. Redraw forbidden initial reads. Require exact recovery of internal cards, no conflicts and exact forward replay at the true mask. Also test delay +1 modulo 4096. Check conflicts by first-occurrence codes and forward replay independently, including every exclusion. Run batch 47 X₄ on 2,000 paired edits for each k=1..4 and language per output rule, rotating through stops, frames and schedules with random delays. Use W767's 20-character common start and 60-character continuation, censor beyond 40. Direct permutations preserve the same-clock fork pattern. For SD, once both predecessors agree and the internal cards continue to agree, prints agree, but a predecessor mismatch can shift ranks. Record the empirical difference.
* Run the same menu on eight global body relabellings (c0 unchanged) and eight random permutations of the 74 undealt cards fixing the dealt tail. Keep literal initial bars under each rule. Report invalid printed SD starts separately. Descriptive only. NOTHING if every nonidentity-menu setting fails at least one stretch or the no-double constraint. State separately whether copies alone suffice. Any legal all-stretch survivor gives UNCLEAR. A failed check or incomplete run leaves that scope UNKNOWN. No reading, fitted key, or recovery gate is part of this test.
* Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for clock shuffles, output permutations, stable deletion, masks and partial bijections found no matching screen. W735 measured repeated triples under short history. W766 followed a fixed map after forks. W726 used plaintext history and clock differences. W773 simulated the original windows. Step 2013 (`notes/WINDOWIMPLY_20261128.md`) repaired the geometry using the observed labels. Here the second shuffle is removed before comparing internal cards, allowing arbitrary shared letter-dependent slot actions. W785's search for new windows is outside this item.

### Follow-up 1 — sensitivity to the copy premise

Fixed after the main run. All settings failed several stretches. Independently reconstruct every mask and all pair counts on the eyes using a second implementation. Enumerate all subsets of the 15 stretches by superset sums and verify the smallest excluding subsets directly. Report both the copy-only relaxation and the test with the bar and doubles. On all 16 nulls check the same subset profiles. For a stronger error model allow a wrong aligned letter to **break** the map and remove that column. The map may restart for free on the far side. For each mask find the minimum number of wrong aligned letters needed across the 246 distinct edges. A conflicting pair i,j forces a break in the closed interval [i,j]. Count the shortest hitting set, certify by disjoint intervals and independently by optimal substring partition. A source position shared between alignments may invalidate multiple edges, so also compute a lower bound in distinct physical positions. Exhaust tiny strings for the interval rule. Report these as robustness measures only, without selecting inferred letters. Retain the original decision.

### Follow-up 2 — remove the delay bound for direct masks

Fixed before the new scan. Test every nonzero Park–Miller phase for **direct W, I and C**, using the same repaired stretches. Ignore all bars and doubles, a relaxation. For direct W and I the transformation depends only on the current shuffle. For forward cumulative C, define A at successive clocks by A[t] = A[t−1] ∘ Q[t]⁻¹. Starting this recurrence earlier with any permutation changes every inverse read by the same outer permutation. This cancels in the equality checks. Thus both frames and all three deals reduce to one orbit per schedule by anchoring the phase at a single raw c. The reduction does not work for CI. Do not extrapolate to it or to recursive SD.

Run the same orbit for the eight relabelled packets. The random heads are exact aliases here, check this explicitly. Start with stretches 14,15 then the others in decreasing length. Keep cumulative pass counts after each stretch. Check complete phase coverage by the order of the multiplier, jumps, seam tests and a second reverse traversal with independent shuffle and equality checks. Test positive full-length bilingual NC100 controls including shifts across the period boundary, comparing to literal inversions. Verify progress through every layer. A verified empty layer excludes those direct laws for arbitrary common delay under the copy premise. All other outcomes are inconclusive. Time allowance 3,600 CPU seconds per route, at most two heavy processes, no extension of a cap. If an initial timing check on practice packets projects beyond 3,300 seconds, prioritize W and I together, then C if it fits. A partial orbit is UNKNOWN.

### Follow-up 3 — charge shared positions only once

Fixed after Follow-up 1, while the two orbit traversals run. The gap between five physical positions and eight aligned errors may reflect positions shared by several copied stretches. Compute the exact minimum for the physical relaxation on the original menu, separately for SD and direct before imposing doubles. Excusing one position deletes every incident copy link and allows each incident stretch to restart after that column. Form one constraint for each conflicting interval, with the positions on both sides as its possible hits. Use the disjoint-interval lower bounds to focus on masks that could improve the edge optimum. Decide the residual hitting sets by two different recursions, verifying deletions directly against the surviving runs. Test tiny intersecting copies by exhaustive subsets, check the same sensitivity on the nulls. Stop after 300 CPU seconds per route and keep only bounds in any unfinished scope. This measures a relaxed necessary test. A feasible deletion does not construct consistent plaintext.

### Follow-up 4 — two ways to implement the final shuffle

Fixed before testing these variants. A program that reshuffles an existing list in place produces C[t−1] ∘ Q[t], whereas applying a new permutation to the old output values gives W735's Q[t] ∘ C[t−1]. Also a final call at list size one changes no card but advances every subsequent row. Use the same three matched starts, both frames, both widths and 0..4095 raw delays for eight additional schedules. Add in-place cumulative and its inverse at the original stride. Then spend the extra singleton draw every row for fresh, W735 cumulative and in-place cumulative, each in both directions. This adds 393,216 declarations per packet. Require a second construction of each schedule, forward replay and first-occurrence checks, one fresh W767 NC100 packet per language per cell at the true mask with wrong-delay checks, and the same full null menus. Repeat the fork controls on these additional schedules. Apply the same decision to this extension separately. Any pass stays inconclusive.

### Follow-up 5 — fresh SD with unknown earlier internal cards

Fixed after both full direct traversals agreed. Test W and I on both B for the first 2²⁶ discarded-call counts and all 16 null packets. Use the same order of stretches as Follow-up 2. At raw c32 (one before the earliest copied position) take every pre-shuffle phase number from 0 through 2²⁶ + 2593 relative to the deal seed. This covers both frames and all three stops, since the latest origin is 83 + 31·81 = 2594 draws. The small excess is a deliberate relaxation. For each column let r and s be two successive unmasked ranks on one panel. The previous internal slot in B is either r or r+1. If s differs from r, the current slot is forced to s + [s>r]. Skip a column if either panel has s=r. Retain the same bijection across skipped columns. No initial internal state is needed. A disagreement on retained columns is sufficient, agreement is inconclusive.

Run independent descending and reverse-swap implementations with opposite comparison directions. Check both against full W767 EN/FI packets with the supplied delays and physical predecessor deletion, including the last delay. Exhaust the local rank lemma over all bars. If a practice timing projection exceeds 420 CPU seconds per route, halve the number of delays until it fits. Cap at 540 CPU seconds per route. Require full traversal and agreement on counts and phase sums for any exclusion.

## What was run

From the repository root, with Python 3.9.6 on PATH and Apple Clang 21.0.0, use the following commands. The Python available here lacked NumPy. `core.py` loads just the standard-library portions of W720, W721 and W735, and imports W766 and W767 unchanged. All new code is in `scripts/work/W783/`. The only temporary files needed are local build products in `generated/work_W783/`.

```sh
sh scripts/work/W783/build.sh
python3 -B scripts/work/W783/controls.py
python3 -B scripts/work/W783/screen.py
python3 -B scripts/work/W783/replay.py
python3 -B scripts/work/W783/orbit.py controls
python3 -B scripts/work/W783/orbit.py orbit
python3 -B scripts/work/W783/orbit.py verify
python3 -B scripts/work/W783/orders.py
python3 -B scripts/work/W783/positions.py
python3 -B scripts/work/W783/fresh.py controls
python3 -B scripts/work/W783/fresh.py rank
python3 -B scripts/work/W783/fresh.py rankcheck
python3 -B scripts/work/W783/check_orders.py
python3 -B scripts/work/W783/check.py
```

Each pair of wide traversals ran concurrently. The smaller follow-ups used at most one other process once the reverse direct run ended. Times below are measured seconds, elapsed unless marked CPU. All receipts are in [results/work/W783](../../results/work/W783/). No large data files are needed. The Python seeds are strings of the form `783/arm/...` with explicit arguments in the scripts. The fork trials reuse each text, edit and key across both output rules. No hidden or historical answers enter.

* `controls.py` took 3.52 s for practice packets and 10.29 s for forks. `screen.py` took 40.08 s for 16 null packets and 3.37 s on the eyes. `clock.cpp` uses absolute pre-draw offsets for both widths. It constructs forward and inverse fresh rows by opposite swap orders with two state and rounding calculations. On every packet it checks the first disagreement by matching first-occurrence codes. It also checks every forward print by physically omitting the barred card, retaining the original frame.
* `replay.py` and `replay.cpp` took 41.22 s including the tiny checks. This route uses the Schrage form of the generator, reversed swaps, inverse composition, physical rank lists and all unordered column pairs. Per-cell SHA-256 checks match all 196,608 records including both counts on each stretch, first failures and bar violations. The replay also agrees on per-cell survival and internal repeats for the nulls.

## Results

### Main screen

All 1,036 labels agree with the base-five digits, with 1,027 positions from c1 or 1,009 from c3. All deal, opening and indexing checks passed. There are 12 distinct panel-pair offsets. E4/W4 splits into two stretches and E4/E5 into three. Ignoring gaps would impose three extra continuations. Raw c ranges below are inclusive.

**Zero settings passed**, including at delay zero. Every SD trace was legal. Every direct trace violated the internal bar or a neighbour comparison, with 1,208,675 such violations overall. Even allowing all those violations gives zero passes. Identity passes all 15 stretches in all six start declarations. This is expected because the repair was chosen using these labels. Removing any one stretch gives zero survivors for each of the 15 choices, with or without the bar check.

Counts include aliases. Each stop at 82 with delay 1..4095 duplicates the stop at 83 with delay one smaller. This leaves 4,096 D9 and 4,097 D starts per frame and schedule for SD, or 65,544 settings. Direct uses B only for the initial bar. The c1 bars are 0 and 70, while c3 has one common bar, so direct has (8,193 + 4,170) × 4 = 49,452 settings after these aliases. In the copy-only direct test even the c1 deck choice is irrelevant. Across frames, shifting the start by two 82-draw rows also preserves the W, I and C copy checks when both starts are in range. No independence of settings is assumed.

| Output | Schedule | Left conflicts | Right conflicts | Fewest combined | Fewest failed stretches |
|---|---|---:|---:|---:|---:|
| SD | W | 578546 | 577278 | 18 | 7 |
| SD | I | 577848 | 575695 | 19 | 8 |
| SD | C | 575433 | 575740 | 16 | 7 |
| SD | CI | 576742 | 576438 | 18 | 6 |
| Direct | W | 644176 | 646949 | 22 | 8 |
| Direct | I | 640749 | 640204 | 24 | 9 |
| Direct | C | 644147 | 640419 | 22 | 7 |
| Direct | CI | 646726 | 645857 | 17 | 7 |

Each row covers 24,576 settings. Minima are separate. A left conflict means two columns have equal internal cards on the left and different cards on the right. Right conflicts reverse that test. The totals over SD are 2,308,569 left and 2,305,151 right, over direct 2,575,798 and 2,573,429. The next table gives individual stretch passes out of 98,304 per output and summed directional counts, before checking doubles.

| # | Left | Right | Length | SD pass | SD left | SD right | Direct pass | Direct left | Direct right |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | E1 57–73 | E2 69–85 | 17 | 4335 | 140660 | 140111 | 3015 | 159050 | 159298 |
| 2 | W1 66–82 | E2 41–57 | 17 | 4321 | 141819 | 140312 | 3147 | 158152 | 159212 |
| 3 | W1 33–52 | E2 38–57 | 20 | 1096 | 200050 | 200648 | 711 | 223064 | 222144 |
| 4 | W1 64–82 | E2 74–92 | 19 | 1859 | 180144 | 179390 | 1124 | 200141 | 199962 |
| 5 | W1 36–52 | E2 76–92 | 17 | 4419 | 140137 | 140863 | 2974 | 159625 | 158820 |
| 6 | E3 82–86 | E4 91–95 | 5 | 85019 | 6980 | 6821 | 77026 | 11832 | 11620 |
| 7 | E3 67–86 | W4 79–98 | 20 | 1083 | 200272 | 200848 | 704 | 221788 | 221548 |
| 8 | E3 67–86 | E5 77–96 | 20 | 1044 | 200166 | 198559 | 659 | 222079 | 221759 |
| 9 | E4 72–89 | W4 75–92 | 18 | 2859 | 158993 | 159601 | 1863 | 179211 | 179812 |
| 10 | E4 91–101 | W4 94–104 | 11 | 31704 | 52050 | 53096 | 24752 | 64268 | 64518 |
| 11 | E4 61–73 | E5 62–74 | 13 | 18493 | 77026 | 77349 | 13378 | 91487 | 92186 |
| 12 | E4 75–89 | E5 76–90 | 15 | 9749 | 106078 | 105865 | 6975 | 123386 | 122115 |
| 13 | E4 91–92 | E5 92–93 | 2 | 98304 | 0 | 0 | 95969 | 1270 | 1065 |
| 14 | W4 72–98 | E5 70–96 | 27 | 13 | 381588 | 377935 | 3 | 410751 | 409199 |
| 15 | W4 38–62 | E5 37–61 | 25 | 74 | 322606 | 323753 | 51 | 349694 | 350171 |

First failed stretch in table order for SD was 1, 2, 3 or 4 in 93,969 / 4,142 / 180 / 13 settings. Direct failed at 1, 2 or 3 in 95,289 / 2,938 / 77. For example D9, c1, SD W with zero delay repeats the left card of stretch 1 at local columns 1 and 3 while the partner changes. [screen.json](../../results/work/W783/screen.json) retains the histograms, directional counts, delay-zero failures and replay checksums. Its zero rows give the violation count, first violating flattened position, first failed stretch, later and earlier local columns, side (1 left, 2 right), then left/right counts. Zero means absent in the first-failure fields. Indices in these records are one-based.

### Controls

All 96 true-mask packets reproduce their internal cards and pass every stretch. There were 32 zero delays, 32 at 4095 and 32 interior delays. Two direct keys needed a redraw at the first bar. All 48 direct packets contained printed doubles, 567 in total, and passed. Each wrong delay failed 10–15 stretches (SD range 10–14, direct 10–15). None passed. All eight global relabellings and all eight new deck heads gave **zero** whole-menu survivors even ignoring internal doubles, across 3,145,728 declarations. All null SD starts were valid. Six direct declarations passed the internal bar and neighbour checks on one relabelling and still failed copies. Identity passes all repaired maps in both null families by construction. See [controls.json](../../results/work/W783/controls.json) and [nulls.json](../../results/work/W783/nulls.json).

The table gives median X₄ and the count with X₄ ≤ 4 out of 2,000 per column and row. The first difference is at edit onset. A return requires four consecutive matches. Values beyond 40 are censored above the median. Direct agrees with the unmasked internal result on all 16,000 pairs, as any shared permutation preserves equality at the same clock. SD can delay a return because the two barred predecessors matter.

| Text | Edited letters | Direct median | Direct ≤4 | SD median | SD ≤4 |
|---|---:|---:|---:|---:|---:|
| EN | 1 | 1 | 1871 | 2 | 1752 |
| EN | 2 | 2 | 1583 | 3 | 1416 |
| EN | 3 | 3 | 1270 | 5 | 984 |
| EN | 4 | 5 | 961 | 6 | 421 |
| FI | 1 | 1 | 1873 | 2 | 1765 |
| FI | 2 | 2 | 1615 | 3 | 1433 |
| FI | 3 | 3 | 1269 | 5 | 992 |
| FI | 4 | 5 | 975 | 6 | 454 |

### Follow-up 1 results

Among all 32,768 stretch subsets, no single stretch excludes every setting by copies alone. **Ten pairs suffice individually**. Stretch 14 works with 1, 3, 5, 7, 8, 10 or 15. Stretch 15 also works with 1, 7 or 8. In particular, just the two W4/E5 stretches together reject all settings. The 2-column stretch 13 never fails for SD because neither side can repeat internally. The minimum failed-stretch count is six for SD and seven for direct. Thus dropping any five stretches still leaves a contradiction.

With a free map restart after every wrong aligned letter the minima are **8 of 246** for SD and **10 of 246** for direct before checking doubles. For any conflict interval the endpoints must be separated or one must be removed. Choosing the first available right endpoint and discarding all intervals hit by it gives as many breaks as disjoint intervals selected. Independently, for a prefix ending at j, if the latest start of any conflict inside the prefix is i, a last break at i suffices and none earlier can be last. Add one to the optimum strictly before i. Both methods agree, including exhaustive deletion on 44,168 pairs of equality patterns through length six. Packing intervals with disjoint physical positions gives lower bounds of five and six respectively. Null minima for separate aligned letters are 6–9 across the combined menu. [breaks.json](../../results/work/W783/breaks.json) gives all counts.

### Follow-up 2 results

The three direct schedules read labels without reference to B. The head nulls have identical printed bodies and therefore identical copy-only tests. A phase is the number of advances from the initial state to **just before** the shuffle at raw c33, the earliest left or right endpoint. Adding the deal, arbitrary delay and 82 calls per prior event translates that phase bijectively modulo 2,147,483,646. For C, take any A at the left of a block of clocks and multiply on the right by each inverse shuffle in order. Relative to the exact inverse from the panel reset this changes all cards by a fixed relabelling within a given candidate. The same holds for a block worked from the right, using A[t−1] = A[t] ∘ Q[t]. No stretch crosses out of the padded block.

Trial division checks the prime, and the order test in [orbit_controls.json](../../results/work/W783/orbit_controls.json) checks the multiplier against every prime divisor 2, 3, 7, 11, 31, 151 and 331 of the period. Every nonzero state occurs. Each block groups consecutive phase numbers by residue mod 82, generating enough rows for the final candidate's last comparison. The two builds of `orbit.cpp` use blocks of 83,968 and 83,949 phases. One advances states, swaps down, builds C from the left and compares most recent visits. The other walks states backwards by multiplier 1407677000, swaps up to obtain the inverse, builds C from the right and compares first occurrences from the right. State jumps check block endpoints. The controls include 36 true phases across both languages, both frames, all three starts and all three schedules, and 86 adjacent phases crossing the wraparound checked by full per-panel inverse masks.

Both routes agreed on all counts and the sums of phase numbers at the first two layers, including the nulls. The forward run took 1,671.84 CPU seconds (2,369.00 elapsed), reverse 1,537.15 CPU seconds (2,235.20 elapsed). [Forward](../../results/work/W783/orbit.json) and [reverse](../../results/work/W783/verify.json) counts follow the order 14, 15, 3, 7, 8, 4, 9, 1, 2, 5, 12, 11, 10, 6, 13. Each receipt row records the starting count, counts after successive stretches and the two phase sums.

| Direct schedule | Starts | Pass 14 | Also 15 | Also 3 |
|---|---:|---:|---:|---:|
| W | 2,147,483,646 | 171974 | 60 | 0 |
| I | 2,147,483,646 | 172031 | 67 | 0 |
| C | 2,147,483,646 | 171403 | 61 | 0 |

So two W4/E5 stretches and one W1/E2 stretch suffice for these three direct rules **at every delay**, without even checking doubles. The 16 null packets all fail too. One relabelling reached five stretches. The eight random heads repeat the original copy tests exactly.

### Follow-up 3 results

Excusing a physical position wherever it occurs, **six positions are necessary and sufficient for the relaxed map tests** in each original output menu before enforcing doubles. For SD, disjoint supports prove the lower bound on 98,258 settings. Both exact searches reject all 46 remaining settings at five positions. For direct the packing alone covers all 98,304 settings at six. In both cases two independent searches find and check a six-position deletion in memory. One branches over positions in a shortest remaining interval, the other uses only innermost intervals and branches on including or excluding a position with maximum coverage. All 4,096 binary assignments on three overlapping four-position strings agree with exhaustive deletion. The 16 null minima are 4–6 for SD and 5–7 for direct. [positions.json](../../results/work/W783/positions.json) records the searches in 19.53 CPU seconds. Deleting positions breaks copy assumptions only. It need not give a feasible assignment of letters or moves.

### Follow-up 4 results

The in-place and singleton variants also gave **zero passes** with or without the internal bar. The 196,608 extra SD declarations all met the no-double condition, with at least 16 column-pair conflicts. Every extra direct declaration violated the bar or neighbour condition and had at least 21 conflicts. None of the 16 null packets passed the added menu. All 192 true practice masks passed and every wrong delay failed. These variants use `orders.py` and `orders.hpp`, with reciprocal composition for the two directions and a literal reshuffle for the practice replay. The scripts took 75.92 s including 9.73 s of controls. See [orders.json](../../results/work/W783/orders.json). A second pass with `check_orders.py` took 96.84 s and agreed on legality, minimum conflicts, first failed stretches and survival over all [6,684,672 declarations](../../results/work/W783/check_orders.json) across eyes and nulls. The same stop aliases apply within each schedule.

Paired X₄ checks on the extra schedules, again 2,000 per language, k and output, show the same tendency. Entries are median / count ≤4.

| Text and output | k=1 | k=2 | k=3 | k=4 |
|---|---:|---:|---:|---:|
| EN direct | 1 / 1872 | 2 / 1604 | 3 / 1305 | 5 / 935 |
| EN SD | 2 / 1757 | 3 / 1424 | 4 / 1012 | 6 / 384 |
| FI direct | 1 / 1870 | 2 / 1583 | 3 / 1258 | 5 / 948 |
| FI SD | 2 / 1768 | 3 / 1403 | 5 / 988 | 6 / 438 |

### Follow-up 5 results

The local SD test covers 67,111,458 phases per deck and direction, including **every delay from 0 to 67,108,863** from every matched stop and frame. Across the four rows that is 268,445,832 phase tests per packet. Ambiguous columns were omitted from the comparisons. A genuine copy must still preserve the equality pattern on every subset of its columns.

| Fresh SD | Pass 14 | Also 15 | Also 3 |
|---|---:|---:|---:|
| D9 W | 18921 | 26 | 0 |
| D9 I | 19023 | 15 | 0 |
| D W | 19220 | 26 | 0 |
| D I | 19150 | 19 | 0 |

All 16 null packets failed, with at most six successive stretches passed in this order. The [forward](../../results/work/W783/rank.json) and [reverse](../../results/work/W783/rankcheck.json) traversals of `fresh.cpp` agree on counts and phase sums for all 68 combinations of packet, deck and direction. They used 186.25 and 152.63 CPU seconds respectively. The former compares the two ranks and looks for matching last visits. The latter checks both candidate previous slots and compares first occurrences from the other end. The [controls](../../results/work/W783/rank_controls.json) checked all 558,092 previous-bar and rank triples, 24 full practice packets each printed at three delays (72 tests), and 204 phase comparisons with the slow local test.

## Limits

The repair used these eyes and the identity pass was known. The two null families preserve the original visible equality pattern. Zero passes on those packets show how restrictive this test is. There is no statistical claim that the eyes are exceptional. Fork frequencies describe the chosen NC100 practice source only.

The argument covers arbitrary fixed letter readers and slot permutations shared across copies, with the specified final shuffles. An interruption, different letter moves inside a copy, different clocks per panel or a different printing rule can evade it. The direct exclusions already hold before rejecting doubles. SD assumes the internal and printed predecessors are excluded. Only direct W, I and C with 82 draws have full-period coverage. Beyond the stated ranges, direct CI, the extra variants and the rank rules remain UNKNOWN. No plaintext, key fit or gate result follows.

## Next

1. Complete the remaining fresh SD phases with the local test in `fresh.cpp`. At the measured rates, about 80–100 CPU minutes per traversal on two processors in parallel, plus checks.
2. Test a slower printing change by holding each direct mask fixed for a block of 2–16 clocks. Distinguish intervals where a boundary falls inside either copy from those where both are automatically preserved. About 45–60 minutes.

WORK_SUMMARY id=W783 verdict=NOTHING readable=no gate=none eye_data=yes minutes=57
