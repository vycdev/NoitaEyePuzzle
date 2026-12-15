# W827 — Can five readers each choose a permanent swap partner? (Codex worker, GPT-6, 2026-12-15 04:42:18–05:41:09 UTC)

## Result

* **No.** W814's four earlier exclusions checked out. The new search ruled out all eight remaining settings with up to five permanent changes.
* The whole bank can have any size and the contradiction still holds. Raw positions c1…12 suffice, while c1…11 admit a legal path.
* Even six marks with strict landings fail. Five marks still fail if one reader slot can also be a landing.
* E1 through c15 and W4 through c22 give a shortest contradiction at 37 glyphs. All 192 full comparison settings also fail.
* This rules out the tested shared rule on the three deals. It yields no plaintext and leaves separate-panel rules unresolved.

## Test as fixed before running

Tier 1, W827 only. This is a feasibility decision for anonymous reader slots. No letter assignment, fitted text recovery, gate run, or fresh holdout. All nine panels, their fork lengths and W814's conclusions are already public. The new question is whether any of W814's unresolved settings works with up to five permanent changes. Targeted searches of notes/IDEAS.md and data/research-map.json for permanent marks/partners, Q[r], sparse swaps, slot indices and reader-anchored moves found related fixed shapes (1865), shared-action checks (1106-CONTROL), near-class studies and shared partner streams (I2143-2). [W773F](WORK_W773F.md) tested statistics. [W791](WORK_W791.md) omitted original shuffling steps. [W814](WORK_W814.md) Follow-up 12 tested this exact family with a chronological split and left eight five-mark settings open. Its common-distance exclusions alone do not decide these. Here conflicts on different panels constrain the same small set of changes.

* Use W814 setup814.py, sparse.py, sparse.cpp and practice.py as the reference. Check data/derived/messages.json and trigrams.csv by base-five digits in order E1,W1,E2,W2,E3,W3,E4,W4,E5. Rebuild results/work/W671/deck.json from identity with state 234899046, multiplying by 16807 modulo p=2147483647 before each exchange of descending i with floor((i state + floor(p/2))/p). Stop after 9, 82 or 83 draws (D9, D or D with singleton). Check c0 from slots 74…82, then 66,5 and the opening tree. From each stop shuffle two fresh identities consecutively with 82 draws each, S then Q. At raw c1 and separately c3 reset the original stop deck on each panel. Preserve skipped fields externally. No boundary condition.
* Use S or its inverse consistently as gather G. Print at r, gather new[j]=old[G[j]], then exchange slots Q[r] and J[r]. J[r]=Q[r] except at up to five readers. All other partners in 0…82 allowed, including overlaps and reuse. No pre-exchange restriction. At most 37 distinct readers across all panels. Every printed card must land outside that entire bank, even on the last read. A used bank suffices. There are 3 × 2 × 2 = 12 settings per packet.
* Repeat W814's 500,000-split five-mark first pass, compare every count with results/work/W814/sparse.json, independently check the completed exclusions and take only the open cells forward. Use the same procedure with each packet's own open set on W814's eight common c1-on label permutations and eight common 74-slot head permutations with tail, S and Q fixed. Run comparisons before the new eye decision. These are descriptive controls. No p-value or language inference.
* Commit reader-partner pairs, default other rows to unchanged. Use simultaneous panel prefixes, extending as needed to full length. Collect landing vs reader conflicts and excess-bank conflicts (38 distinct readers suffice). For each retain the union of possible first departures on its contributing prefixes plus changes to the offending landing. Include all earlier requests even if the endpoints are unchanged directly. Require one partner per reader. Check if these lists can be hit within the remaining budget. If possible partition on the first chosen repair in a shortest list, exclude earlier alternatives and recompute. A contradiction on any subset of prefixes suffices. Treat committed marks as used, since unused ones can be deleted at the outset. Verify every negative by independent physical replay of the lists and partition, including the reasons for pruning. Fully replay any compatible packet in memory. Stop on a verified eye witness and report comparison compatibility.
* Exhaust tiny decks against direct enumeration, checking both chronological and new decisions, including caps. Make 48 full nine-panel practice packets, 24 each from the repository Kalevala EN27 pg5186 and FI30 pg7000 under W814 normalization. Use Python Random with labelled W827 streams. Cover all settings, five and fewer marks, repeated use, shared partners, overlapping exchanges and conflicts requiring earlier reader changes. Check full paths, guided branches and unguided short inputs. Include deliberate earlier-only examples.
* New search limit 5,000,000 splits per cell, 1,800 CPU seconds per route on eyes, 600 on comparisons. A cap, failed check or unresolved branch is UNKNOWN. NOTHING requires all twelve checked exclusions. Compatibility alone is UNCLEAR. No readable text is predicted or sought by the anonymous decision. Keep all writes within the four W827 locations, at most two heavy processes. Use date -u for UTC readings.

Implementation fixed before the new traversal. For each distinct slot use its earliest occurrence as the certificate that it is needed, preferring forced membership (committed rows or first reads). One requesting prefix per slot suffices. For each distinct unsafe ordered pair use both of those certificates. Include the first excess-bank set when present. Try a short common horizon, extend it when no conflict appears. Stop early on an empty list. Remove candidates already barred, committed, unsafe against the committed and first readers or themselves, or that require a reader forbidden by an already committed landing. Check residual coverage exactly. Count each attempted child even for singleton lists, and track internal list tests separately. The independent replay may share the traversal if it checks the lists, every closing reason and branch coverage at each node.

### Why the repair lists are necessary

Call the provisional gather G and write P=G⁻¹. A card at x arrives at z=P[x] before any exchange. At an uncommitted row r let a=Q[r]. If z=a, **every** nonidentity partner can change that path. If z≠a, only partner z can. Already committed rows have their exact moves. For the offending landing, use x=r itself and the same test. No row may choose two partners.

Suppose a legal completion exists. Delete all its marks on unused readers. This leaves every read and exchange intact. Follow this reduced solution through the tree. Each commitment on that branch is used in the solution, regardless of whether it is used provisionally. The first readers and committed rows must therefore be in the bank. A change landing in that forced set or on the changing reader itself is impossible. A slot reached by an already committed reader's printed card cannot itself be a reader.

Take any one certificate of excess size or unsafe landing. With the contributing reads unchanged it still fails, unless the offending landing itself changes. Otherwise take a first different read on a contributing prefix. Every preceding reader on that panel agrees with the provisional one. Trace the glyph requested at the different read from reset. At its first changed position, both paths enter the same gather at the same slot and the same reader acts. The new pair must therefore be in the list above. An earlier read can change which row will act later. That is why the list includes the paths of **every request** up to each contributing read. It can include changes that subsequently cancel. Hitting a list is necessary only.

Every completion must hit every such list with its remaining marks. Select a shortest list. The completion belongs to exactly one child according to the first of its pairs in the list. That child keeps the selected change and forbids earlier pairs in this list. Unrelated commitments elsewhere do not erase those prohibitions. The search recomputes all conflicts at the child. Conversely an actual legal provisional replay suffices, even if it uses fewer than five changes.

The independent check builds the live decks from slot contents. For each earlier move, work backwards with the set of all later glyphs requested on the prefix. Include each allowed exchange having one of those glyphs at either end. Check equality of the whole repair list, not just its size. Physical gather tables check the landing filters. On a claimed failure to hit the lists, a second recursion covers bits representing the unhit conflicts and removes a row once chosen. At a branch a separate copy of the list loses each tried pair exactly once, with the earlier pairs checked absent down the branch and restored on return. A budget-exhausted leaf checks the collision or size directly. Assertions are enabled.

## What was run

Commands from the repository root use Python 3, the standard library and the existing Apple C++ compiler. The original sparse.cpp is built unchanged into generated/work_W827 and imported through W814's sparse.py using that location. W814's input helpers supply both independent constructions of the deal and subsequent shuffles, and its Random(814) comparison streams. Slots and model numbers start at zero. Models 0…5 are D9, D, D plus singleton, each in forward then inverse gather order. The frame number is the index of the first included glyph. The first check counts binary splits. In the new traversal a split counts one committed child, including a forced singleton. The exact list tests select no new deck settings and their option counts are separate. The first horizon is 12 reads, doubling as needed. Internal counters and CPU times are in results/work/W827.

The scripts are under `scripts/work/W827/`. From the repository root the primary test alone is

```sh
sh scripts/work/W827/build.sh
python3 -B scripts/work/W827/first.py
python3 -B scripts/work/W827/practice827.py
python3 -B scripts/work/W827/decision.py
```

For the full sequence use `sh scripts/work/W827/run.sh`. With the existing receipts, run just build.sh, verify827.py and receipt_checks.py to check counts and replay the lower covers. The source files and compiler options specify which additional checks are enabled. All named JSON files below are relative to [results/work/W827](../../results/work/W827/).

| Calculation and driver | Comparison CPU s | Eye CPU s |
|---|---:|---:|
| W814 first pass, first.py | 19.221 | 1.264 |
| Independent chronological check, first.py | 4.801 | 0.202 |
| Repair lists, decision.py | 208.918 | 8.387 |
| Unlimited bank, horizons.py | 75.585 | 3.618 |
| Restricted minimum, minimum827.py | — | 5.742 |
| Independent rectangle check, shortcheck.py | 48.413 | 7.448 |
| Longer cover, longmin.py, completed trials | — | 897.101 |
| Resolve two tied pairs, refine.py | — | 120.773 |
| Earlier tie, tie.py | — | 58.882 |
| Pairs A and B, longcheck.py | 61.647 + 29.473 | — |
| Six changes, six.py | 115.816 | 49.384 |
| Simultaneous last partners, last.py | 52.385 | 47.302 |
| One-slot overlap, overlap.py | 177.344 | 93.370 |
| Individual panels, individual.py | 490.771 | 248.273 |
| Remaining E4 settings, individual_gap.py | — | 505.861 |

Times are process CPU seconds for the indicated decisions, including the in-search replay checks. Routes overlap in wall time, at most two heavy processes. Separate checks include 5.189 seconds for the chronological lower paths (check_old.py), 2.681 and 90.499 for the two independent lower covers (final build replay 2.412 and 89.473), and 57.029 for an exact counter replay of the tie after sharing its terminal code with the overlap test. Primary tiny and supplied checks took 0.771 + 0.848 + 29.224 + 0.969 seconds. Setup, compilation, aggregate receipt checks and untimed diagnostic work are outside the table. Practice and additional tiny timings are in the corresponding controls files. There is no combined statistical menu test.

## Results

### Controls

The tiny reference enumerates every partner table within the budget, both panels' reader strings and all safe outputs for every G,Q. The bank limit is n−1. The chronological implementations and the repair traversal with a one-read starting horizon agree with the entire output universe, including impossibilities. Split caps of zero also returned UNKNOWN when splitting was needed.

| Slots | Reads on each of two panels | Mark limits | Decisions | Feasible |
|---:|---:|---|---:|---:|
| 3 | 3 | 0…2 | 78,732 | 6,414 |
| 4 | 2 | 0…3 | 589,824 | 167,688 |

Practice uses Random on the string `W827/practice/{lang}/{i}`, lang 0 or 1, i=0…23. Each model and frame occurs twice per language. The first seven characters are shared. Banks are sampled from W814's safe unmarked banks. Two active rows share the third one's anchor as their partner. Every marked reader occurs at least twice. In each language six packets use three marks, six use four and twelve use five. All 48 full supplied paths agree on 48,864 characters, with the planted order tried first at each split on the full packets. All 48 unguided twelve-read trials succeeded too, using at most 544 splits. These are positive controls, with no claim of recovering the original choices.

For each of the six gathers a three-panel check uses first readers r=0, u=1 and Q[r]. The second panel next requests the first panel's card. By default that second read is at L=P[r]. Changing r directly to send its card elsewhere would land it at the forced reader Q[r]. Enumerating all one-mark changes to first readers confirms **exactly one** repair in each case, changing the earlier row u to partner L. A change at a later reader alone cannot affect the earlier conflict. Both zero-mark rejection and one-mark acceptance succeeded. See practice.json for the six physical examples.

### Primary decision

Per setting the unrestricted five-mark table menu has Σᵢ₌₀…₅ C(83,i) 82ⁱ = 107,725,207,686,459,979 entries. Select the nonidentity rows, then one of 82 partners for each. The twelve settings together cover 1,292,702,492,237,519,748 nominal choices before identifying duplicates on unused readers. No enumeration of letter names is necessary. For each full table the card at each requested position forces a unique reader. The union of these readers is the smallest possible bank. Enlarging it cannot fix a landing violation.

The original five-mark search exactly reproduced all recorded counts in W814 sparse.json. For a queried card that arrives at the anchor, every possible partner gives a distinct destination. For a card that arrives elsewhere, one partner can move it and the others leave it in place. The independent chronological check physically built every move, grouped partners by that card's destination and checked all completed binary trees. In particular it visited the same number of leaves without sharing W814's prefix compression.

The table reports binary splits of the first pass (cap 500,000), then committed children in the new traversal. The last column comes from the size-free follow-up and counts **successful reads starting at reset**. Add one for the first impossible read, or add the frame number for the first impossible raw index.

| Deal | Gather | Frame | First pass | New search | Longest legal |
|---|---|---|---:|---:|---:|
| D9 | forward | c1 | cap | 84,889 | 11 |
| D9 | forward | c3 | 64,666 | — | 8 |
| D9 | inverse | c1 | cap | 185,447 | 8 |
| D9 | inverse | c3 | 278,903 | — | 6 |
| D | forward | c1 | cap | 279,729 | 10 |
| D | forward | c3 | cap | 239,825 | 9 |
| D | inverse | c1 | cap | 74,938 | 10 |
| D | inverse | c3 | cap | 152,098 | 9 |
| D + singleton | forward | c1 | cap | 498,927 | 9 |
| D + singleton | forward | c3 | 382,409 | — | 8 |
| D + singleton | inverse | c1 | cap | 11,505 | 9 |
| D + singleton | inverse | c3 | 24,881 | — | 6 |

Across the eight open cells, 1,527,358 committed changes generated 1,527,366 nodes. There were 3,831,301 checked unsafe-pair lists and 18,117 excess-bank lists. Of the unsafe pairs, 905,463 had a nonempty list but no available direct repair. The first-departure rule is important even when it offers only indirect repairs. The solver closed 1,218,718 nodes on an empty list or a conflict with no remaining changes, and 231,451 on failure to cover the lists jointly. It considered 5,013,601 internal list options across the eight cells. No search needed more than twelve reads after reset. All verified failures are structural. There were no complete eye paths, named outputs or readability selections.

| Input | First-pass exclusions | New exclusions | New splits incl. caps | UNKNOWN | Compatible |
|---|---:|---:|---:|---:|---:|
| Eyes | 4 | 8 | 1,527,358 | 0 | 0 |
| 8 label permutations | 36 | 59 | 27,986,379 | 1 | 0 |
| 8 head permutations | 45 | 50 | 22,087,099 | 1 | 0 |

The primary comparison caps were label5 and head4, both D plus singleton, inverse, c1. Those searches stopped after five million committed children each. A negative on 190 of 192 comparison settings does not distinguish the eyes statistically. See first.json and decision.json.

### Follow-up 1 — is the reader limit needed, and how much of each opening matters?

Fixed during the comparisons before the new eye result. Remove the cap on bank size entirely, keep the same at most five permanent marks, all ordered landing conditions and the same deal and frames. Look for each setting's first impossible simultaneous read. A negative for this stronger test must come with a checked partition over all moves, and an exact depth needs a physically verified preceding legal prefix. The four previously closed eye cells can use their chronological proof if no size pruning was used. Keep new eye work to the eight open cells. Use the same rule for each comparison. Test small complete cases and the practice packets first. If necessary use a separate domain search that defers indistinguishable destinations and checks forced reads from other panels before choosing a partner. Count up to five million splits per cell, observing the same CPU limits. If no rejection by 24 reads, leave the longer question open. A successful short anonymous path is only a lower bound. Keep any caps in the primary traversal on record.

### Follow-up 1 results

All four earlier eye exclusions and 81 comparison exclusions had zero size rejections. An independent chronological replay with no size cut reproduced their splits and leaves, and physically checked the best preceding prefix. For previously open cells, front.cpp instead keeps the set of partners for each row and delays an uncertain request while advancing other panels whose requests are forced. With the mark limit reached, any still optional change must be absent. Each split divides a single row's domain into disjoint nonempty parts by the positions in the literal gathers. Every committed reader has its landing checked against the whole current bank in both directions. A branch only needs to reach one more common clock than the best known legal prefix. The program physically verifies each improvement with one partner per reader. Domains only shrink, so an earlier forced read cannot later become uncertain. On reaching a contradiction, the branch cannot improve that lower bound. On a completed negative, leaves equal binary splits plus one.

The full tiny truth sets agree, including checks of the prefix boundary against W814. All 48 full supplied and short unbound trials pass. All twelve eye settings are excluded even without any numerical cap on readers. The longest common legal prefix for D9 forward c1 is eleven, so c12 cannot simply be dropped everywhere. This is a minimum **uniform raw horizon**, not yet a statement about total length.

The extra traversal made 6,990,415 binary splits across the eight open eye cells, at most 1,779,170 in one. In the comparisons 184 settings closed with no size restriction and eight capped (label0/3, label1/5, label5/5, label6/4, label7/0, head3/1, head4/5, head5/5, all c1, slash followed by model index). The six additional caps affect just this stronger test. See front.json, check_old.json and front_controls.json.

### Follow-up 2 — minimum total number of glyphs through c12

Fixed after Follow-up 1. Restrict each raw prefix to c1…12 and charge its length starting at c1, even for the c3 reset. Keep the primary rules. Test whether a contradiction for all twelve settings needs all five distinct openings. Minimize total charged length, breaking ties by number of panels and then lexicographic vector in natural order. A shorter prefix contained in another can be deleted. Reproduce the distinct requirement sets by two constructions. For a lower bound, a physically checked compatible setting for a larger requirement covers all its subsets. Cover every cheaper set this way, or report only the proved bounds. Verify a proposed contradiction with the repair lists on the shortened inputs and a second independent domain traversal where needed. A size-free rejection also suffices. Use earlier checks for any unchanged inputs. Check the optimization logic on tiny cases. This is deterministic compression of the contradiction, with no significance claim. Try the final requirement on the 16 comparison packets for context. Five million splits per distinct reduced decision, same route CPU ceilings. No credit for an unresolved case.

### Follow-up 2 results

Only five strings through c12 are distinct. Each prefix that is already covered by a longer one can be dropped, since replay is deterministic on equal openings. Keep the first panel carrying each retained prefix. All these changes preserve feasibility and can only reduce the cost. W814's tree enumeration and a separate enumeration of the five lengths agree on 14,115 distinct requirements. When a legal move table is found, the program replays every prefix on live decks and checks the moving-card positions. A set of prefixes is covered whenever the union of their reader sets has at most 37 members and is disjoint from the union of their landing sets. This also covers prefixes that were outside the original request. The check agrees with explicit partner enumeration on 2,808 small requirements from 32 tiny examples.

The first impossible requirement in this order costs **47 glyphs on four panels**. The first 11,499 distinct requirements all have checked witnesses. Across 51 trials, 32 witnesses covered 14,058 requirements. Both the domain and list traversals rejected the selection in every setting with no bank-size cap. The second verification took 2,077,239 committed children. For replay, start these at c1 or skip the first two in the c3 frame.

```text
E1  66 5 48 62 13 75 29 24 61 42 70
W2  66 5 49 75 54 69 46 32 1 42 60 26
E3  66 5 49 75 54 2 60 29 40 78 47 60
W3  66 5 49 75 54 23 74 11 13 28 26 19
```

Holding that selection fixed, 12 of 16 comparison packets admit some setting. Label3, label4, head1 and head2 fail in all settings. This uses a selection made on the eyes. It supplies no independent evidence for a cipher. See minimum.json and shortcheck.json.

### Follow-up 3 — can longer but fewer prefixes give a shorter proof?

Fixed after the 47-position boundary in the c1…12 rectangle and before testing other lengths. Keep the same cost, tie order, model and verification, but allow arbitrary c1-based prefix lengths totaling at most 47. Construct the candidate set from the prefix tree and independently from pairwise common lengths. Use one legal replay to cover all cheaper requirements it satisfies. Compare physically replayed prefixes to inverse trajectories. Seek the first requirement with no compatible setting. Use the independent repair route on it, or report only bounds if capped. Also check whether a single panel alone can give a contradiction at or below that cost. Same comparison procedure, controls, split caps and CPU ceilings. The 47-position solution remains an upper bound if verified. No statistical claims from the chosen subset.

### Follow-up 3 results

**The minimum is 37 glyphs, and two panels suffice.** This charges each raw glyph on each panel, including shared positions. These are the two checked minimum contradictions. Each setting still uses a single matching stop, orientation, raw start and bank. For c3 discard the first two labels on each line. The first pair wins the declared tie break.

| Pair | E1 length | Other panel | Other length | Comparisons admitting the same requirement |
|---|---:|---|---:|---:|
| A | 15 | W4 | 22 | 15 of 16 |
| B | 16 | W3 | 21 | 16 of 16 |

Pair A can be checked with just these values after generating the three deals. Each number counts as one glyph. For c3 remove the first two numbers of each line before resetting.

```text
E1  66 5 48 62 13 75 29 24 61 42 70 66 62 32 14
W4  66 5 49 75 54 2 60 29 40 2 55 9 15 59 18 68 3 36 5 47 60 21
```

The pair B proof finished first. Its domain traversal left two settings open, D inverse c3 and D plus singleton inverse c1. Independent list replay rejected all twelve in 7,361,215 branches. The pair A proof needed Follow-up 6 for its last setting. Both procedures checked all twelve as far as their individual caps allowed. Every comparison except head7 admits A in at least one setting. On head7 one capped domain decision was resolved by the simultaneous last-step test. These are comparisons to a selected requirement. No independent significance attaches to the counts.

Here is the lower-bound calculation. Choosing nine nonnegative lengths totaling at most 36 gives C(45,9) = 886,163,135 vectors. Each has an equivalent or cheaper representative after removing contained prefixes and moving surviving ones to the first panel carrying them. A retained prefix must be assigned to its earliest possible carrier. Both members of a retained pair extend beyond their common prefix. The tree and pairwise enumerations yielded the same 135,500 representatives through total cost 47, including the empty requirement. Raw length never exceeds 47 in this enumeration. The first 22,241 representatives, including all cheaper ones and all single panels at cost 37, have compatible settings. Index 22,241 (zero based) is A, index 22,249 is B. This does not claim that these are the only minimum contradictions.

The search logged 1,469 domain trials on various prefix sets, 769 successful, 442 negative and 258 capped, with 2,043,341,051 binary splits in aggregate, each trial at most five million. Any positive trial suffices for its covered requirements even when other settings capped. Each replayed witness was checked again using the earliest read and landing of each slot per panel. For every ordered panel pair, this gives the earliest forbidden length on the second panel given a length on the first. Checking each length vector in reverse order reproduced all coverage counts, including the 93,800 covered representatives in the larger enumeration. The same check confirms the shorter rectangle.

The initial covering search ran concurrently with the independent checks. I stopped my controller during the next larger trial once B was proved. The last saved checkpoint at index 26,439 already extends to cost 38. No result or exact runtime is claimed for the interrupted trial. The other unresolved representatives at or after B are immaterial to the minimum. The script reproduces the saved boundary. See longmin.json, refine.json, longcheck_22241.json and longcheck_22249.json.

### Follow-up 4 — one more permanent mark

Fixed after the twelve five-mark exclusions. Test the next family member, up to six marks, retaining all other primary assumptions. This is a separate twelve-cell question. No six-mark result is needed for the W827 verdict. Use the same two independent ways to build repair lists. For a stronger pruning rule, a candidate in a chosen list needs a covering set including that candidate. An earlier tried option is barred in later branches, and any extra pair must be safe against committed readers and the candidate. Verify failed conditional coverage independently. When only one mark remains, the candidate must be in the intersection of **all** lists. Record both uncommitted tests and actual splits. Include a safety-only failure even with no bank-size bound where available. Check exhaustive tiny cases, full bilingual six-mark plants and the two primary capped comparisons under their stronger six-mark allowance. For context run the twelve new cells on label0 and head0, the first packet of each comparison type. This is a deterministic stress test, no sampling inference. Keep 5,000,000 splits per cell, 600 comparison and 1,800 eye CPU seconds. If caps remain, report only the proved subset. Stop on any full eye witness.

### Follow-up 4 results

The six-mark decision also closes **12 of 12**, covering 114,854,176,309,648,358,731 nominal tables per setting. All exclusions use at most twelve reads after reset. Of 17,257,472 choices in selected lists, 9,526,568 failed the extra conditional check, leaving 7,730,904 committed children. The largest tree was D plus singleton forward c1 with 3,836,265 children. The lists used 78,026 excess-bank checks in the c3 cells. This establishes a necessary minimum of seven marked readers if all other conditions hold. There is no sufficiency claim for seven.

The conditional test fixes the candidate on the first list, removes earlier choices, bans a second partner for its reader and checks the remaining lists. A further mark landing at that reader, or reading at the candidate's landing, is inadmissible. Positions and literal tables independently check a failed conditional decision. All 668,556 tiny decisions still agree, including 4,968 conditional removals at n=4. The 48 additional packets use W827/six streams, six active rows each and the same full and short controls. Among 26 six-mark comparison settings, 23 closed and three capped. The caps were label0 D inverse c1 and the two primary capped cases. See six_controls.json, six_comparisons.json and six_eye.json.

### Follow-up 5 — a simultaneous last partner and a bank of any size

Fixed after Follow-up 4. Check whether six exclusions still hold with the numerical bank limit removed. Also revisit the two primary five-mark comparison caps under this stronger condition. Keep all other safety and permanence premises. Use a separate exact final step when one mark remains. For each possible last reader propagate all still possible partners together. A bit for a partner survives exactly while its physical readings and landings remain disjoint. Check the bits by literal independent decks. Count the choices of last reader as splits and report the total number of distinct partner bits tested separately. Check the full tiny sets and supplied bilingual controls. A shorter contradiction is sufficient. Keep the 5,000,000 split and 600/1,800 CPU second caps, with the earlier caps recorded separately. This test makes no statement about a model lacking the compulsory landing condition.

### Follow-up 5 results

The last step keeps a set of partner bits for each possible position of a requested card. At each earlier move, intersect that set with the bits for each earlier reader, apply its gather and exchange and unite equal positions. Keep reader and landing bits separately by slot. Their intersection forbids those partners at once. Check the surviving bits against a full independent physical replay for each partner. A last row costs one branch. No further partner subdivision is needed.

This checked all 668,556 tiny decisions and 96 full and short practice packets. The six-mark eye test with no size cut closed all twelve with 3,219,497 branches, including 837,229 last rows and 5,348,636 partner bits. These numbers include all branch choices before the simultaneous step. All settings failed by raw c14. The label5 and head4 five-mark comparison gaps also closed with no size cut, in 1,960,094 and 2,259,753 branches. The last rows tested 5,177,411 and 5,231,894 bits respectively. Taken with the original decisions, all **192** five-mark comparison settings therefore have an exclusion. The earlier capped attempts retain their UNKNOWN status. See last_controls.json and last.json.

### Follow-up 6 — settle the earlier tie at cost 37

Fixed after Follow-up 3 established a 37-glyph minimum using E1 through c16 and W3 through c21. Among the earlier tied plans, only E1 through c15 and W4 through c22 is unresolved. Eleven settings have checked failures. D inverse c1 reached both caps. Use a hybrid decision on this gap. Impose all safety requirements and perform domain splits while there can be multiple extra changes. When the already forced changes are fixed and there is room for just one more, represent the extra change as one finite set of pairs. Take an unchanged continuation to the first conflict, keep every partner that could change an earlier query or the unsafe landing and propagate their exact outcomes together. Check the domain by independent physical replay. Count the number of binary splits and report the size of the terminal sets separately. Verify on complete tiny cases and full bilingual controls. A split or time cap leaves the tie UNKNOWN. A verified rejection would select the lexicographically earlier minimum. Check any newly selected plan on the same comparisons.

### Follow-up 6 results

The last setting for A is impossible. The domain traversal and the first repair traversal had each reached five million splits here. The hybrid used 3,398,191 binary splits and 3,398,192 rejected leaves. Of those leaves, 3,378,879 were terminal checks. They examined 181,215,389 candidate pairs in 4,133,593 groups of at most 96, at most 604 alternatives in any one terminal check.

Once only one more marked row is possible and all forced marks have fixed partners, any first departure from the unchanged continuation through the first contradiction must be caused by that sole change. Retain the union of changes on **all** the unresolved requests through that contradiction, including direct landing repairs. For each group, form a set of bits per possible card position and per earlier reader. Intersect the sets before moving the position. The bit's own row and partner determine the exchange. This directly computes the legal subset of the remaining domain without further branching. For every group the resulting bits agree with individually tracing the requested cards through precomputed literal deck movements. The full tiny and 48 bilingual checks passed. See tie.json and tie_controls.json.

### Follow-up 7 — may one reader slot also be a landing?

Fixed after the six-mark exclusion and the tie decision. Test a weaker landing premise while keeping five permanent marks, the original resets and the two generated shuffles. Permit one slot in the intersection of the reader bank and the set of printed-card landings. Multiple printed cards may land at that slot. This includes any one offending reader or ordered pair. Keep the 37-reader limit, with no restriction on which slot can overlap. This tests whether one exception to the no-double guarantee could rescue a full path. The earlier unlimited-bank results still require zero overlap.

For each partial forced bank, find the values still possible with a common exempted slot. Each domain must be able to land outside the bank or at that same slot. A blocked identity requires a mark except when the exempted slot is exactly its landing. As the unmarked gather is a permutation, exempting one slot can save at most one mark. At a last-change decision retain repairs that could remove either of two distinct conflicting slots. Check this by physical replay and exhaustive tiny decisions, plus 48 full supplied controls and deliberately positive one-exception cases. Use five million binary splits per cell, 1,800 CPU seconds on eyes and 600 on a comparison panel of label0 and head0, same twelve cells each. A contradiction at any prefix suffices. Stop on a fully checked eye path. Only an independently checked exclusion in all twelve extends the negative. Caps remain UNKNOWN.

Follow-up 7 control extension, fixed while the full decisions were running. Make 48 more independent nine-panel practice packets, one per W827/overlap stream with the same language, frame and gather balance. Use five repeated marks, shared and overlapping exchanges, exactly one slot in both the used bank and the landing set and no actual repeated adjacent print. Check both by direct and inverse replay. Requiring no overlap must fail for these particular supplied moves. This does not claim that a different table cannot encode the same outputs. On independent small packets with longer words, compare to enumerating every table by direct physical replay. No change to the tested eye rule.

### Follow-up 7 results

The five-mark rule still fails in **all twelve settings** when the reader and landing sets may have a slot in common. This implies that any five-mark fit limited to 37 readers would require at least two distinct landing slots inside the bank. It does not show whether any such fit exists. The search used 16,354,032 binary splits, at most 3,661,122 per eye cell. There were 285,969,472 last-change alternatives checked in 8,841,352 batches. A set of bits records which possibilities already have an overlap and the slot where it first happened. A second overlap at that same slot is harmless. Individual literal paths check the batch results.

For n=3 and n=4 the tests now include the n-mark budget. All 104,976 and 737,280 decisions match explicit tables, with 67,296 and 600,144 possible. Checks also cover 256 five-slot packets under six budgets, three-read versus two-read sets of first slots on all six gathers, and both sets of 48 practice packets. The extra 48 had exactly one shared slot with 2…106 uses of the offending reader. In the comparison packets label0 and head0, 22 of 24 settings closed. Label0 D inverse c1 and D plus singleton forward c3 capped. See overlap_controls.json, overlap_practice.json, overlap_comparisons.json and overlap_eye.json.

### Follow-up 8 — does the five-mark rejection need a shared setting across panels?

Fixed after the two-panel minimum proof. Return to zero overlap and at most five permanent marks. Allow each panel its own bank, marks, partners, stop, orientation and frame. On each panel use the chronological domain method to find its longest legal opening with **no** bank size cap. Compare all 108 settings and count separately any full witness requiring more than 37 slots. Check 432 supplied single panels and use label0 and head0 for context, same 600 comparison and 1,800 eye CPU second budgets and five million binary splits per cell. A complete exclusion needs all twelve settings on a given panel. If no single panel closes, take the panel with fewest unresolved settings, breaking ties in natural order, and check its unresolved settings with the hybrid exact last-change method under a separate route cap. No proof credit for caps. A single-panel path does not constitute a packet witness.

### Follow-up 8 results

A panel by itself is a much weaker restriction. All 432 supplied paths passed. The first single-panel traversal made 514,658,638 eye splits, excluding 17 settings and leaving 91 UNKNOWN. There was no complete single-panel witness. The two comparison packets used 983,504,673 splits and gave 34 exclusions and 182 caps. Each column has twelve settings tested separately.

| First traversal, exclusions | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Eyes | 2 | 2 | 2 | 0 | 0 | 2 | 3 | 3 | 3 |
| label0 | 0 | 0 | 0 | 3 | 2 | 2 | 3 | 3 | 3 |
| head0 | 3 | 3 | 3 | 0 | 0 | 0 | 3 | 3 | 3 |

E4 was selected by the stated tie break. Its first three exclusions were D9 inverse c3 and D plus singleton inverse c1 and c3. The second method closed both D9 forward frames, D9 inverse c1 and D plus singleton forward c3. It used 29,616,663 binary splits and tested 954,640,838 alternatives in terminal sets. All four D settings and D plus singleton forward c1 remained capped. E4 therefore has seven verified exclusions and five UNKNOWN. Across all panels 21 of 108 settings are excluded and 87 unresolved. There is no single-panel exclusion of the whole rule. See individual_eye.json, individual_comparisons.json and individual_gap.json.

## Limits

These proofs fix the three deal stops, generated G and Q, orientation, resets, the first exchange endpoint and permanence across every use. The main contradiction is for a shared table and a shared bank. Relaxing either sharing or the landing guarantee changes the question. The six-mark result uses strict landings. The one-overlap result uses five marks and at most 37 readers. Combining the two relaxations is untested. No result here rules out seven marks, arbitrary changes of partner, other shuffles or the possibility that the observed lack of doubles follows from the actual letter sequence alone.

The 37-glyph minimum counts initial segments starting at raw c1, including repeated positions across panels. It need not minimize isolated glyphs or other ways to charge a frame. All nine panels had been examined before. The checked comparisons show how often this finite menu fails on other inputs. I made no statistical selection claim, inferred no letter names and ran no recovery gate. The puzzle remains unsolved. The 28 compact result files total 304,668 bytes, largest 41,246 bytes. Compiled libraries and compiler cache stay in generated/work_W827. No answer files or private fixture were used. No commit or push.

## Next

1. Allow up to five permanent changes with the 37-reader limit but no restriction on landings. Bound how many different required readers a change can remove before attempting the full decision. Allow 75–90 minutes including new controls.
2. Test seven permanent changes under the original landing rule, using a joint set of possibilities for the last two changes and verifying each reduction on tiny decks. Allow 80–90 minutes. A cap would leave the corresponding setting open.

WORK_SUMMARY id=W827 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
