# W573 — Decide read depths measured from either end (Codex worker, GPT-6, 2026-12-12T21:57:58Z–2026-12-12T22:59:04Z UTC)

## Result

On 83 cards, counting from either end reduces the minimum from 59 absolute positions to **33 shared depths**. Both 27 and 30 fail.
Just 79 return demands from four panels certify the bound. The optimum alternates insertion ends without using the visit flag.
Four shared states permit 30 depths, but even five states cannot reach 27. With separate three-state rules per panel, 27 fits.
Keeping two states would require at least three exceptional updates for 30 or eleven for 27. These are capacity decisions. They supply no language, plaintext or actual key.

## Test as fixed before running

Use W539's checked E sequence from data/derived/messages.json and trigrams.csv in natural order, dropping raw index 0 only, keeping 66. Each panel starts with its own arbitrary permutation of 83 distinct cards and one bit. One common table in order 0-new, 0-repeat, 1-new, 1-repeat chooses F0,F1,B0,B1 (remove emitted card, insert front/back and set next state). Reset visit flags per panel. Enumerate 256 tables × 512 vectors, lexicographic ties. Each draw independently counts from either end using a common bank of zero-based depths. No language or key recovery.

Use W553 last-clock masks and W539 interval projection, force return depths then greedily stab remaining intervals by increasing right endpoint. Independently simulate piles, project by listing all positions, and hit from the other direction. Require agreement per setting, disjoint lower witnesses and explicit depth/end choices with legal positions at the optimum. Replay absolute demand (W553 minimum 59). For each cap 27 and 30 exclude iff strictly below the global complete minimum, otherwise report capacity alone. Both excluded gives NOTHING. Incomplete enumeration or failed checks leave the decision UNCLEAR. No statistical claim.

For each n=3..9 generate 24 physical sequences from random initial permutations and nonempty banks (Python seed 573, include constant tables). Exhaust every folded subset under the supplied rule and start, checking feasibility by actual removal and reinsertion with initially unnamed slots, branching on allowed sites for new cards. Compare every verdict and optimum. Include 24 nine-panel physical packets at 83 with alternating 27/30 banks. Require compatibility with supplied banks and replay selected choices.

Targeted checks of notes/IDEAS.md and data/research-map.json for move-to-front, 1163-MTFRANK27, either end and folded ranks found no identical test. Printed rank support differs from this hidden read depth. WORK_W539 Follow-up 3 already folds clock schedules. WORK_W553 supplies first-visit feedback with absolute positions. Here feedback and free counting ends apply together.

### Follow-up 1 — private feedback and small obstructions

Before testing, allow an unrelated two-state table on each panel with the same shared depths. For all 511 nonempty subsets of panels find the exact minimum union of forced depths, then check whether first visits change any decisive crossing. Search private choices by subset dominance on unions of return masks. Independently search by recursively extending a bank to satisfy a missing panel, dropping supersets only on return-only searches. Require full witnesses for capacity and exact empty searches for exclusion. Identify smallest panel subsets forcing >27 and >30 for private and shared tables. Validate using small Cartesian searches and supplied physical walks. Cap at 2 million distinct unions per stage or 300 seconds per traversal, leave unfinished decisions UNKNOWN.

### Follow-up 2 — shared feedback with more states

Test the next shared first-visit machines with 3, 4 and if needed 5 states, arbitrary private starts, unchanged folded bank. Keep disconnected machines. Seek the first state count permitting each cap, or exclude through the last fully checked size. Prune only by necessary conditions including smaller panel subsets or forced unions. Check survivors with all first visits. Validate against direct enumeration on small sizes, planted machines and independent replay of any decisive lower bound or positive witness. Allow 900 seconds per search pass. Stop per cap at first witness or last size, any incomplete negative is UNKNOWN.

### Follow-up 3 — how many off-bank reads?

Before running, keep true visits, updates, two states and starts. Allow arbitrary off-bank read depths on individual draws. Find the minimum total exceptions for 27 and 30 common depths over all 131,072 settings. An exception can still choose either end and the card still updates normally. Reject an exception budget only below a certified minimum. Optimize by interval coverage DP on increasing selected points. Independently lower-bound by the least frequent forced returns and, if insufficient, replay coverage in reverse. Require explicit attaining missed events and legal reads. Check on exhaustive small depth subsets against direct missed counts and on full supplied walks. No inference about plaintext or error probabilities.

### Follow-up 4 — test whether the counting end needs a separate choice

Four shared states permit 30 depths with free counting ends. Before counting survivors, enumerate every four-state table and start vector with at most 30 forced depths, then require full coverage. Also test 29 and 28 to pin the exact four-state minimum. Test whether one counting end per pre-update state and visit flag suffices, then the stricter one per state (known before reading). These tests must allow asymmetric depths 0..82, because reflecting one depth would otherwise change its prescribed counting end. A folded rejection remains necessary. Compare direct orientation covers with independent lower bounds from returns. Test supplied walks with prescribed directions. Stop at capacity, no text inference. Extend to five states at cap 30 if tractable (900 seconds per pass). A positive only requires a verified witness. Also resolve the exact three-state minimum with 31/32 by the existing two traversals. Report any cap hit as UNKNOWN.

### Follow-up 5 — can a common clock supply the counting ends?

For all four-state and if feasible five-state folded survivors at 30, require one arbitrary shared counting end per draw number. Separately test one per emitted label and one per (panel,current state,visit flag). The latter two are generous consistency tests since the label or novelty might only be known afterwards. Allow asymmetric depth values. For a return at folded depth d<41, a single bank representative forces an XOR equation between its reflection and the direction variable. Test consistency while allowing at most 30 minus the number of forced depths to use both representatives. Check by two independent parity procedures. Inconsistency on returns rejects, consistency only gives return capacity unless a complete witness is verified. Test controls with known directions and brute small graphs. 900 seconds per pass. If time runs out report untested survivors as UNKNOWN.

### Follow-up 6 — change the deck size

Test whether unused cards change the two-state decision. First allow any common n≥83, then even panel-specific n≥83 while retaining a shared table and bank. A return obstruction suffices to reject. Check all finite sizes through stabilization and replay by simulated piles. For private sizes use necessary subsets E3/W3, then W4, E2 and remaining panels as needed. If returns survive, test complete coverage or leave UNKNOWN. Include smaller common n from the largest panel inventory to 82 as a separate relaxation with independent panel alphabets. Require supplied-walk controls and independent lower certificates. 300 seconds per pass.

### Follow-up 7 — private state threshold with a single depth bank

The private two-state minimum 31 and shared four-state witness at 30 leave a narrow question. Test independent three-state machines per panel at 27 and 30, then four if needed for 27. The bank stays shared, deck size 83. For exclusion enumerate all reachable rooted actions up to state renaming and reflection, join feasible return masks of the hardest panels and require independent replay of any decisive obstruction. For capacity require full covers including first visits and an explicit per-panel replay, stopping at first witness per cap. Compare with two-state and supplied cases. Allow 600 seconds per traversal and 5 million intermediate distinct masks per stage. An incomplete negative remains UNKNOWN.

### Follow-up 8 — a small independently checkable lower certificate

The subset table gives E2,E3,W3,E4 as one of five smallest complete obstructions at 33 and E3,W3 as the unique pair at 31. Using trigrams.csv directly, try to certify 33 on that quartet, 31 on the pair, and 28 on E2,E3. Use returns alone where possible, then singleton or wider first visits as needed. For each target, allow progressively larger panel sets up to all nine if necessary. Check all 256 rules, quotienting identical return traces per panel and globally redundant insertions, and require a disjoint lower packing per setting. Greedily delete events to give a short checkable core. Claim inclusion minimality only if verified, no cardinality optimality. Delete demands only, never events from the machine history. Verify independently with the existing pile simulator.

### Follow-up 9 — how many distinct rules does private capacity cost?

Three-state independent tables fit 27. With m=3, n=83, fixed folded readers and free starts, enumerate all complete banks of exactly 27 and minimize how many distinct tables cover all panels for one bank. Also compute the exact private minimum and test sharing by east/west or by panel number at 27. Each table may serve any subset with independent panel starts. Enumerate E3/W3 compatible complete masks and expand their unions to 27, filter all panels, then solve exact set cover over the nine panels. Check smaller sizes by deletion from feasible banks. Independently generate candidates in reverse order and check table masks or selected witnesses with pile replay. Use supplied 27-bank controls. Cap 5 million distinct banks per stage, 600 seconds per traversal, any unfinished decision UNKNOWN.

### Follow-up 10 — are the exceptional reads local?

The minimum-total witness at 30 spends two exceptions on W3. Test whether a uniform allowance of one per panel can suffice and whether two per panel suffice at 27. Minimize the maximum misses per panel at each cap through the existing witness upper bounds. Keep a single two-state table and all its updates. Search banks by enumerating excluded mandatory depths subject to panel frequency bounds. Permit additional nonmandatory depths, using remaining slots on first visits whenever needed. Cross-check decisive negatives by a separate traversal of the omission choices, and replay every positive. Test on supplied packets, cap at 300 seconds per traversal.

### Follow-up 11 — direction consistency for the nine private banks

Apply the three counting-end tests of Follow-up 5 to the nine feasible private three-state banks. The exact minimum of 27 means one representative per folded depth, so there is no slack for duplicate orientations. Re-enumerate all compatible private rules, including reflections. Join their return XOR constraints by panel until inconsistent or a complete choice survives. Inconsistency excludes. A positive conclusion requires a first-visit replay, otherwise record only necessary return capacity. Cross-check with direct parity propagation, test a supplied-rule positive and allow 300 seconds per pass.

### Follow-up 12 — allow a single exceptional update in each panel

W553's exceptional updates affected absolute readers. Here restore shared two-state feedback and a strict folded bank, but allow one arbitrary substitution of the action (end and/or next state) per panel, with actual downstream state consequences and unchanged visit flags. Determine the minimum number of panels requiring an exception to fit each cap, or exclude even nine. Enumerate panel-level substitutions and join sufficient depth masks, with an independent pile replay and a second enumeration order. Check the no-error baseline and supplied positive walks. Cap each traversal at 600 seconds or five million cached states per table. Incomplete negatives remain UNKNOWN.

### Follow-up 13 — two exceptional updates per panel at 27

One per panel fails at 27. Raise only the per-panel update allowance to two. Test existence at 27, stopping at first verified capacity witness. Reduce table enumeration by simultaneous state permutation and global insertion reflection, with independent starts. Use the same mask join, reverse traversal and physical replay. Check the original one-error controls. Allow 900 seconds per complete traversal, at most five million cached states per table. An incomplete negative remains UNKNOWN. No claim about the minimum total number of exceptions at 27 unless proved separately.

### Follow-up 14 — bound total exceptional updates at 27

A first 27-witness uses two substitutions per panel. Under the same two-per-panel limit minimize the total number of action substitutions. Obtain a lower bound even for unlimited substitutions by charging two to ignore a panel completely, but still testing every zero- or one-change panel exactly. Match the upper and lower if possible. Use the same two traversal orders, one-error plants and independent walk verification. Test all table orbits even after a witness unless the lower bound is attained. Cap at 1,200 seconds per pass and five million cached states per table. Incomplete passes supply only verified witnesses or already established bounds.

### Follow-up 15 — close the unrestricted exception gap

The first completed traversal gives lower 9 and upper 11. If the second agrees, a true cost below 11 would need a panel with at least three changes, since the two-change minimum is 11. Replacing such a panel by cost two saves at least one, so only cost 10 is possible. It must have exactly one panel with three changes and its table must have relaxed minimum 9. On precisely those table orbits, charge three to omit any panel and keep the exact two-change search on all others. If the lower bound rises to 11 this proves unrestricted optimality. Otherwise retain 10–11 unless a full three-change witness is verified. Use both orderings and verify with the supplied one-error packet. Allow 600 seconds per traversal and five million cached states per table.

### Follow-up 15 completion check

The cost-three relaxation first returned cost 10 for table 104 with W3 ignored. For each returned cost-10 bank, test the omitted panel by actual enumeration of all exactly three exceptional actions and both starts under that table. Retain all other choices from the witness, allowing another bank only if it still covers the other eight. Replay all nine if successful. A fixed-bank failure alone cannot exclude all alternatives. If needed, collect all cost-10 candidates on the remaining table by exhaustive union with one omitted panel at a time and test the corresponding three-change walks. Cap 600 seconds per pass and 5 million distinct unions, otherwise leave 10–11.

## What was run

Run from the repository root using system Python 3.9.6 with bytecode writes disabled via `-B` (assertions remain enabled). The C++17 builds use the installed compiler with -O3 and local temporary storage.

```sh
mkdir -p results/work/W573 generated/work_W573
d=scripts/work/W573
python3 -B "$d/screen573.py"
python3 -B "$d/private.py"
sh "$d/build.sh" states
python3 -B "$d/states.py" 0
python3 -B "$d/states.py" 1
python3 -B "$d/exceptions.py"
for name in direction checkparity parity size independent groups local privateclock update total gap complete
do
    sh "$d/build.sh" "$name"
done
for r in 0 1
do
    python3 -B "$d/direction.py" "$r"
    python3 -B "$d/parity.py" "$r"
    python3 -B "$d/independent.py" "$r"
done
python3 -B "$d/size.py"
python3 -B "$d/core.py"
python3 -B "$d/core.py" --verify
python3 -B "$d/groups.py"
python3 -B "$d/local.py"
python3 -B "$d/privateclock.py"
python3 -B "$d/update.py"
for r in 0 1
do
    python3 -B "$d/double.py" "$r"
    python3 -B "$d/total.py" "$r"
    python3 -B "$d/gap.py" "$r"
    python3 -B "$d/complete.py" "$r"
done
python3 -B "$d/audit.py"
```

## Results

### Exact reduction

Just before a draw the deck consists of the front pile, a contiguous untouched block and the back pile. Within each pile the most recently inserted card is nearest its end. This holds initially and survives each removal and end insertion. With pile sizes f,b and n cards, a first visit has positions [f,n−1−b]. A return last inserted at end e has exactly k more recent distinct cards currently in pile e above it. Its position from the front is k or n−1−k. Only the last insertion of each card matters.

For an inclusive interval [a,b] and D(p)=min(p,n−1−p), adjacent images differ by at most one. The image therefore contains every integer from min(D(a),D(b)) to min(floor((n−1)/2),b,n−1−a). A singleton folds both ways to the same depth. A bank is feasible iff it intersects each image. Necessity follows from the actual position. For sufficiency choose a preimage on each draw. Assign a newly drawn label to the corresponding still unnamed initial slot. All later pile orders depend only on the emitted labels and table. Unassigned slots can be filled arbitrarily at the end. Independent starts and independent initial permutations matter here.

Every return singleton is mandatory. Remove intervals already hit, then take the right endpoint of the earliest-ending remaining interval and discard all intervals it hits. Every surviving interval starts strictly later. Thus selected intervals and the mandatory singletons form a disjoint lower certificate as large as the constructed bank. Reversing the order and selecting left endpoints gives a second optimum. The implementation also runs the greedy sweep directly over all demands for the witness.

### Primary decision

All 1,027 draws (558 first visits and 469 returns) were included. W553 scans last-clock bit masks. The replay uses physical pile lists and explicitly enumerates every position in each interval before folding. Both agree per draw and the two covering procedures agree for all 131,072 settings on each axis. Even before first visits, every folded setting contains at least 33 distinct singleton depths. Picking one return at each such depth certifies the lower bound separately for every setting. This excludes 27 by six and 30 by three.

| Minimum needed in a setting | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 | 41 | 42 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Folded settings, returns alone and complete | 1,024 | 640 | 37,448 | 8,576 | 960 | 1,544 | 2,128 | 3,376 | 33,344 | 42,032 |

Only tables 90 and 240 (zero-based base-four indices) reach 33. Both alternate independently of the flag. All 512 starts work for each. The first optimum uses F1,F1,B0,B0 and all starts 0, with depths **0–28 and 30–33**. The [screen receipt](../../results/work/W573/screen.json) gives all 33 disjoint witnesses as [low,high,panel,draw,previous draw], zero-based, and all 1,027 counting choices in folded.witness.reads. Fd counts d from front, Bd from back, independently of insertion. The construction uses 792 front and 235 back reads. No initial permutation is inferred.

Absolute positions reproduce the W553 minima, 59 forced and 59 complete, with 24,676 and 4,096 settings respectively attaining them. Controls and input checks took 2.19 seconds, absolute replay 24.44 and folded replay 19.48. The 168 small walks used 3n through 3n+3 draws. Of 2,112 subsets tested, 441 were feasible. All decisions agreed with physical recursion, including even-size central pairs, empty banks and consecutive repeats. All 24 supplied full packets passed.

### Follow-up 1 results

Every panel fits alone. Their complete minima in natural order are 18,18,23,18,23,24,21,22,22. These are simultaneous constraints on a shared bank even when tables are private.

| Panels | Shared table, complete | Private tables, returns | Private tables, complete |
|---|---:|---:|---:|
| E2 and E3 | 30 | 28 | 28 |
| E3 and W3 | 31 | 30 | 30 |
| E3, W3 and W4 | 32 | 31 | 31 |
| All | 33 | 31 | 31 |

Among the 36 pairs, 14 shared and eight private cases exceed 27. Only E3 and W3 exceed 30 when sharing a table. No private pair exceeds 30. Just one private triple exceeds 30, and it already forces the full private minimum.

For shared rules the subset tree allows absent, state 0 or state 1 per panel. For private rules, expand each unhit first-use interval into all possible single additions. The first traversal applies dominance to these complete masks as well as return masks. The second keeps the raw intervals and does not apply dominance to them. A superset can always be replaced by its subset in a union minimization. A second traversal starts empty and selects an unsatisfied panel. Every legal extension must either add all missing forced depths of one option or, if already present, hit a remaining gap of that option. Branching on these necessities independently rules out any smaller bank. The supplied upper witness proves equality. All 511 subsets completed in 57.71 seconds including 48 brute products and four W553 physical packet checks. [Private records](../../results/work/W573/private.json) use a panel bit mask with E1 low. Fields give shared count, bank mask, table index, start bits, then private return count and mask, private complete count and mask and corresponding table/start pairs in included-panel order.

### Follow-up 2 results

For m states an action is coded next state plus m for back insertion. In [states0](../../results/work/W573/states0.json) and [states1](../../results/work/W573/states1.json) the bank is an integer bit mask, positions are zero-based from front. Use any point p by counting min(p,82−p) from its nearer end. Each positive was replayed on an anonymous deck.

The search first enumerates next-state graphs, keeping a lexicographically minimal representative over all state permutations. No reachability filter is imposed. Each representative has weight m! divided by its stabilizer size. At m=2,3,4,5 the respective 10,129,2,836 and 83,061 graphs sum with weights to 16,729,65,536 and 9,765,625. For each graph try all output bits except one fixed to front, since complementing every insertion just reflects the piles. Try roots independently, pruning a prefix only if its union of forced depths is too large. For decision alone, equal first actions (end and successor) give interchangeable roots because the first visit is always new. At a complete assignment hit the remaining first-visit intervals. The first traversal accumulates the change in each rank by transition cell. The second uses a different graph order, reverse gap scans and bit intersections of last occurrences with back clocks, starting the join on E3 instead of W3. They share the search driver and greedy routine. Both reproduced the two-state boundary and found legal reads for planted packets with one through five states (seed 57302).

Three states fail at 30. Four states suffice with table **B0 B1 / F1 F2 / F0 F3 / B3 F0**, starts **0 1 1 0 0 3 3 0 3**, depths **0–20, 22–28, 30, 35**. Thus 4 is the first state count admitting 30. At 27 neither four nor five suffice. For five, both traversals tested 42,527,232 graph/output representatives. Just 4,641 root combinations remain after E3/W3, and zero after adding both E2 and W4 in either order. The two five-state exclusion passes took 199.26 and 187.29 seconds. Small-state decision passes took under 2 seconds each. Five-state controls also involved full searches, with no separate control timer.

### Follow-up 3 results

A 27-bank requires **16 off-bank draws**. A 30-bank requires **five**. Both minima can be attained by F1,B0,B0,F0, starts 1 on E3 and E4 only. With 30 depths use 0–26,28,29,32. The five exceptions are E2 draw 95, W3 draws 117 and 118, E4 draw 88 and E5 draw 85, all zero-based. See [exceptions](../../results/work/W573/exceptions.json) for both banks and all read positions. Exceptional reads do not allow exceptional updates.

Keep the most frequent forced depths to lower-bound unavoidable misses. The smallest such bounds were 14 and five. Group identical demand multisets across starts and only run the DP where the lower bound can improve the incumbent. If x was the previous point, choosing y>x newly hits precisely the intervals with x<low≤y≤high. A reverse DP instead charges wholly missed intervals in the open gaps between consecutive points, including the two outer gaps. The two agreed on 1,011 and 184 distinct candidate multisets respectively. All 1,296 small subset optima and four W553 plants passed. Python seed 57303, 33.68 seconds.

### Follow-up 4 results

| States | Minimum complete | Labelled settings at 29 | At 30 | Smallest forced count with table-controlled read side among ≤30 survivors |
|---|---:|---:|---:|---:|
| 2 | 33 | 0 | 0 | — |
| 3 | 31 | 0 | 0 | — |
| 4 | 30 | 0 | 45,696 | 55 |
| 5 | 29 | 500,640 | 667,848,960 | 54 |

A three-state witness at 31 closes its gap above 30. For four and five, count every start vector, even equivalent roots. Multiplying by graph orbit size and two for reflection counts labelled settings, including redundant states. These are counts of table and start descriptions, not distinct decks or messages. Among folded settings admitting 30, enumerate all return directions by state, fixing one by simultaneous reflection of the directional bank. A return from front position p requires absolute depth p or 82−p according to that direction. There is only one return flag, so even these necessary counts exceed 30 before considering first visits. They rule out both state-only and state-plus-visit directions for these state budgets. They are conditional minima within folded survivors.

The [first](../../results/work/W573/direction0.json) and [reverse](../../results/work/W573/direction1.json) paths have the same complete and restricted histograms. They count 1,624 and 6,151,104 final return-feasible representative leaves for four and five states respectively, before graph weights and checking first visits. Each path checked four supplied W553 walks with a constant front read direction, the exact two-state count at 33 and positive example replays. In W entries the initial three numbers are cost and the two direction masks (−1 for unrestricted), then 2m action codes and nine starts. Four-state runs took 2.03/2.23 seconds, five-state runs 541.56/553.51.

### Follow-up 5 results

None of the four- or five-state full survivors at 30 admits a counting side determined by the common clock, the emitted glyph, or even panel plus state and visit flag. These restrictions were tested separately. The common clock can be any direction sequence shared by absolute draw number, without any period assumption.

For a noncentral return let h=1 if its front position is above 41, otherwise h=0. Let x be the direction bit for the requested group and y the bit choosing the high representative of that folded depth. A single representative imposes x XOR y = h. The middle depth imposes no constraint. Keeping both representatives deletes every edge at that depth and costs one extra slot. Start with one slot per distinct forced depth, allowing all remaining slots for deletions, even those first visits might need. For an inconsistent chain, at least one of its depths must be duplicated. Branch over all depths used by that conflict until consistent or out of spare slots.

One traversal records dependency paths during parity unions, the other propagates binary values through the graph and traces contradictions. Both reject on returns alone. The [first](../../results/work/W573/parity0.json) and [reverse](../../results/work/W573/parity1.json) receipts match the unrestricted histograms and show zero passes on all three tests. Times were 1.80/1.89 seconds for four states and 574.90/602.69 for five. Of 256 random small graphs (seed 57305), 140 were feasible. Both procedures agreed with brute orientation search on every graph.

An initial extra search over *all* two-state descriptions on a supplied 27-bank packet timed out at 900 seconds before that path reached the eyes. That search remains UNKNOWN. The positive controls instead tested the actual supplied descriptions of four W553 walks in all three modes. All passed. The two complete Eye traversals used the original 900-second per-pass budget and unchanged return test.

### Follow-up 6 results

The two-state minimum is 33 forced and 33 complete at **every common n≥68**. At 68–82 this permits different panel alphabets, since the total alphabet has 83 labels. The largest panel has 68 distinct labels. At n≥137, every return is within 67 of its last insertion end. Every first-visit interval folds to [min(f,b),floor((n−1)/2)]. Replacing any larger depth by 68 therefore preserves coverage. It also works if only some panels have such large decks, because this change can be applied to those panels' choices while leaving all smaller required depths intact.

For arbitrary private sizes ≥83, the same table with arbitrary starts still cannot pass 30. After removing individually over-budget choices and exact duplicate constraints, both orders checked 9,320 E3/W3 combinations, with no union at 30. This is only a lower bound of 31 in the private-size case. The −1 row in the [size receipt](../../results/work/W573/size.json) uses 31 as a sentinel for both costs when there is no witness at 30. Last-clock scans and explicit piles gave matching minima, with a physical packet from W553 as a positive control. Eye scans took 28.95/6.87 seconds, controls 31.81/8.22.

### Follow-up 7 results

Private tables require **three states** for both caps. One 27-bank is 1–15,17–24,26,27,30,32. The [first](../../results/work/W573/independent0.json) and [reverse](../../results/work/W573/independent1.json) receipts include all nine tables with start 0 and absolute positions. At most three states give 7,010 rooted descriptions per panel after naming new states by discovery and taking one representative of global reflection. Here reflection can be applied separately per panel. Include smaller reachable state counts. Enumerate all ways to cover the first intervals left after returns, adding one point from each unhit gap. Joining the resulting sufficient masks is exact because each legal bank contains some such mask per panel. Both gap scans and direct piles, with opposite state discovery orders, recovered the previous 31/30 private two-state boundary and verified a W553 supplied walk. Each three-state pass took 0.42–0.82 seconds. No four-state private run was needed.

### Follow-up 8 results

The [small certificate](../../results/work/W573/core.json) lists the retained [panel,draw] pairs, both zero-based. Only return demands remain. To verify a row of this table, process the **full histories** on the listed panels. At each listed return count the cards with a more recent last visit on the same insertion side as the returning card, then fold that count. For every table and start vector the number of different counts after folding is at least the stated bound. Taking one event per count gives the requested disjoint singletons.

| Panels | Minimum certified | Demands retained | Distinct interval traces checked |
|---|---:|---:|---:|
| E2,E3 | 28 | 57 | 118 |
| E3,W3 | 31 | 66 | 118 |
| E2,E3,W3,E4 | 33 | 79 | 466 |

These are inclusion-minimal cores for their respective bounds. Removing any one retained demand lowers that core's minimum by one. This does not claim shortest possible certificates. CSV digit decoding, signed last-use times and demand deletion took 17.20 seconds. The pile comparison and full deletion replay took 33.03. The panel subset enumeration separately shows that no three panels force 33 and five quartets do.

### Follow-up 9 results

With arbitrary private three-state tables, **27 is exact** and there are only **nine feasible banks at 27**. Of these, four require five different tables, one requires six, three require seven and one requires eight. None permits east/west grouping or a single table per panel number.

The E3 and W3 complete-mask join leaves 64 unions at or below 27. Expanding each to all 27-element supersets gives 84 distinct candidates. Seven-panel filtering leaves nine. No single deletion from any of them works. Any smaller legal bank could be extended to 26 and 27, so none exists. For each bank enumerate 6⁶=46,656 labelled tables with three starts available on each panel. Record the panel subset each table can serve and find the minimum cover of all nine by forward union and reverse removal DP. Reversed discovery, piles and table enumeration give identical banks and panel masks. [The receipt](../../results/work/W573/groups.json) gives masks with panel 0 low, representative rules, roots, panel choices and replayed positions. Eye checks took 7.53/13.93 seconds and the folded W553 plant with one shared rule took 9.53/14.38.

### Follow-up 10 results

The smallest possible worst-panel count is **four off-bank reads at 27** or **two at 30**. The minimum-total witnesses already attain these maxima. Enumerate omissions from all 42 depths, since smaller banks can always be padded. Exclude choices exceeding a panel's allowance on returns. Check all first-visit intervals against surviving banks. Frequency order and reverse depth order used different remaining-cost bounds and agreed. At 27 and allowance three, 1,024 return-feasible leaves remain but all fail once first visits count. At 30 and allowance one no return-feasible leaf remains. The [local check](../../results/work/W573/local.json) took 4.37 and 6.59 seconds over the eye decisions, with a separate zero-exception supplied control. Its first positive walks minimize the maximum alone.

### Follow-up 11 results

All nine feasible private three-state banks fail **all three** counting-end tests, even using returns alone. E3/W3 suffice in both orders. The first path computed return signs by the intervening last visits, the other by piles. Each tried all 46,656 labelled tables with the panel's initial state named 0. Because tables are private, this includes every initial state up to relabelling. The searches keep all covers and both reflections and check parity after each panel. The separate positive uses depths 3–29, random seed 57311 and alternating updates. Eye passes took 3.04/4.71 seconds, positive passes 3.32/4.41. See [private direction checks](../../results/work/W573/privateclock.json) for the per-bank option and branch counts.

### Follow-up 12 results

At 30 **three exceptional updates suffice and are necessary**. With outputs F1,B0,B0,F0 and starts 1 on E1,E3,E4,E5 only, change E3 draw 20 from F1 to F0, W3 draw 116 from B0 to F1 and E4 draw 86 from B0 to B1. The [update receipt](../../results/work/W573/update.json) gives the 30-depth bank and all positions. No seven panels can pass 30 unchanged, as the subset table shows. Thus three is also a lower bound with arbitrary numbers of changes per panel.

At 27 even one change in **each** panel fails. No five unchanged panels can fit 27. Thus at least five panels must change, and at least six changes are necessary in total. These are lower bounds only.

Both passes examined 1,582,080 local descriptions per cap, including unchanged starts, all clocks including the final one and all three alternative actions. One applies XOR differences and uses last-visit ranks. The other adds differences modulo four and uses physical piles. Each stores the cheapest local choice per sufficient mask, then searches unions in increasing local cost, remembering the cheapest prefix for each union. A mask already contained in the prefix dominates later choices of equal or higher cost. The code 10 is the no-witness sentinel. The W573 seed 57312 plant with one change per panel fit with eight changed panels in both passes. The unchanged 32/33 boundary also passed. Times at 30 were 7.84/12.26 seconds and at 27 were 7.81/11.44. The two positive controls took 7.60/12.26 seconds.

### Follow-up 13 results

Allowing two exceptional updates per panel suffices at 27. The [first witness](../../results/work/W573/double0.json) and [second witness](../../results/work/W573/double1.json) each use both exceptions on every panel. This gives a sharp maximum-per-panel boundary of two. Search stopped on verified capacity after 31,869,900 and 16,997,280 local descriptions respectively, taking 148.09/127.71 seconds. Both reran the single-exception plant and the one-per-panel exclusion at 27. A Python indentation error during extension was corrected before the first two-change run.

### Follow-up 14 results

The exact minimum with at most two exceptional updates per panel is **11 in total**. One optimum uses F1,B0,B0,F0, starts 1 0 1 1 1 0 1 0 0 and depths 0–16,18–23,25,26,29,31. It changes two actions each on E3, W3 and W4, none on W2 and one each elsewhere.

Each of the 72 orbits under state renaming and global reflection is searched first with the cost-two option to ignore a panel. A genuine walk maps to a relaxed solution of no greater cost by ignoring every panel with at least two changes. The relaxation gives **9**. The second stage only needs tables beating its incumbent under that bound. It tries actual local actions through two substitutions and minimizes total cost with the same union search. Both methods agree on every orbit's relaxed bound after mapping back to all 256 tables, and on the global constrained optimum. Both replay the positive benchmark with the supplied rule and find lower and upper 8. [First](../../results/work/W573/total0.json) and [reverse](../../results/work/W573/total1.json) records give table, relaxed cost, incumbent before and after each table. Each pass examined 444,960 relaxed local descriptions, then 57,365,820 and 35,056,890 strict ones respectively. Eye times were 308.84/283.51 seconds, controls 5.18/8.49.

### Follow-up 15 results

Any cost below 11 must have exactly one panel with three changes and must attain 9 when all panels with at least two changes are charged two. Two such three-change panels, or four changes on one, would save at least two and contradict the relaxed minimum. This rules out 9 without a per-panel limit. Four table orbits attain the relaxed 9. On those tables, allow arbitrary omission at charge three and keep costs zero, one and two exact. Both traversals found only one orbit still admitting 10, represented by 104 and 211. Both omitted W3 in their first candidate. The [first](../../results/work/W573/gap0.json) and [reverse](../../results/work/W573/gap1.json) searches each examined 4,249,320 local descriptions in 185.02/161.99 seconds. The supplied controls returned 8 in 5.30/8.86 seconds.

For the surviving orbit, take each possible omitted panel in turn. Join sufficient masks from the others at total cost at most seven. A cheaper prefix with exactly the same union can replace a more expensive prefix. If a local choice adds nothing, later options of equal or higher cost cannot improve feasibility. Thus even when a dominated superset is dropped, any completion using it remains possible with the retained subset.

Only W3 can be omitted. Both orders reduce the other eight panels to the same single necessary candidate bank (mask 4622123007, already 27 depths). Recursively try both starts and every set of three distinct changed clocks with all three alternate actions at each. Reject a prefix as soon as the current bank cannot serve a return or an untouched interval. Both traversals reject after 143,738,855 recursion nodes apiece. The [first](../../results/work/W573/complete0.json) uses last-visit counts, the [second](../../results/work/W573/complete1.json) mutates and restores actual piles. They took 80.72/64.07 seconds. A preliminary last-visit replay tested the same candidate twice during discovery (76.86/54.37 seconds), before adding the independent pile check, bank logging and duplicate skip. Both final paths also accepted a supplied three-change W3 control (seed 57315).

Consequently **11 exceptional actions at 27 and three at 30 are exact minima even with no per-panel cap**. The actions may change the next state and the insertion end together. They cannot change visit flags, skip a draw, or introduce another deck edit.

### Final check

The CSV-only audit rechecked 6,144 uncompressed core settings and 4,860 panel walks against signed ranks, with all earlier and later branch checks passing. The 25 compact result files total 243,256 bytes, largest 55,934. No staging, commit or push.

## Limits

The main exclusion assumes one distinct card per glyph, independent initial permutations and starts, a common fixed depth bank, and immediate end insertion governed by a shared two-state first-visit rule. It allows arbitrary counting ends. The separate extensions change only their declared assumptions. The positive walks establish capacity only. They neither predict meaningful choices of readers nor identify a language. No text was generated or judged readable, no unknown key was fitted, and no recovery gate was run. Six or more shared states, repeated labels on multiple cards, moving readers and other update laws remain open. The extra timed-out synthetic search has no exclusion credit.

## Next

A six-state shared return test at 27 could start with E3/W3/E2/W4, using vectorized rank counts and checking disconnected graphs. Allow 4–8 CPU hours for a pilot and two searches, with no assurance of exhaustive completion.

WORK_SUMMARY id=W573 verdict=NOTHING readable=no gate=none eye_data=yes minutes=61
