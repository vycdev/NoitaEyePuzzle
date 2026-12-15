# W804 — Can the previous glyph choose a shuffled row with a shared clock? (Codex worker, GPT-6, 2026-12-15 01:25:44–02:17:14 UTC)

## Result

No literal setting completed a panel. The longest prefix was `ÅXFWJ`.
[Nine observed transitions](#the-direct-contradiction) at just three clocks rule out all 48 original settings, even if each predecessor at each clock can choose any row.
All 88,560 distinct settings with a fixed multiplier and offset for the letter columns also failed when the clock had to work across panels.
In the twelve requested settings even removing any one panel leaves a contradiction.
This excludes the stated generator tables and reading rules. It does not settle the earlier free-clock model driven by the previous letter or supply a reading of the Eyes.

## Test as fixed before running

Tier 1. W804, batch 53, with batches 46 and 47 for input and controls. All nine panels are exposed. A targeted search in notes/IDEAS.md and data/research-map.json for previous glyph/symbol, shuffled rows, clock, stable deletion and the three job IDs found no identical decision. [W756](WORK_W756.md) and [W790](WORK_W790.md) use the preceding **letter**. [W746](WORK_W746.md) shifts **columns** in a new permutation at each clock. Here a visible predecessor and a common clock choose among fixed rows. Every branch is a numerical feasibility test. No fitted text, key selection, held-out claim or recovery gate.

Reconstruct the digits in data/derived/trigrams.csv and compare with data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Replay results/work/W671/deck.json from identity with s=234899046, multiplying by 16807 mod p=2147483647 before each draw R(n)=floor(((n−1)s+floor(p/2))/p). Exchange index i with R(i+1) down from 82 to 1. Check slots 74..82, c1,c2=66,5 and the 24/20 body openings and breaks. Preserve c0 and all fields before the reset. Use D9 after nine draws at 1465118639, D after 82 at 278659395 and D after one R(1) at 1914101305. Reset at raw c1 and separately c3. SD rank y is the index after removing g from the original B, g initially B[0] or retained c2, thereafter the previous printed glyph. A forbidden first read fails separately.

Recheck all 48 entries of results/work/W756/split.json using inverse rows and physical forward emissions. At reset all panels require one row. Identical beginnings after reset imply equal printed predecessors at any later split, hence still one row, irrespective of how letters are named. Test the twelve remaining FI30 IDs 6,7,12,13,20,21,22,23,38,39,46,47 in W756 order. Take 31 fresh identity lists 0..81 each shuffled with 81 descending draws from the matched continuation, all direct or all inverse per ID. C(j)=j or floor(82j/30). Use y=Q[r][C(j)].

* Literal first. For each of the eight W709 keywords take distinct letters in encounter order then unused A–Z ÅÄÖ space. Start with r=30. Thereafter r=(H[g]+k[t]) mod 30 with H[g] the Unicode value at zero-based slot_B(g) modulo keyword length in the **original** keyword, reduced mod 30. k is R(30) after the rows, discarding k[0] at reset. Check all 96 settings panel by panel against direct forward trials and re-encrypt every legal prefix including earlier fields. Read every complete panel and the longest prefixes. One sustained Finnish or English reading with independent exact re-encryption of all nine panels is required for a solution.
* S and F. One common reset row 0..30 independently of later choices. Allow arbitrary H on the 83 glyphs, including collisions. In S keep the tape unchanged, intersect H possibilities across all clocks for each g and check every value directly. In F use any shared k[t]. Intersect possible rows for all observations of each (g,t). Treat each as a difference H[g]−(−k[t]) in Z/30. A common translation fixes one vertex per connected component to zero. Propagate differences and branch on smallest remaining domains. Check every rejection separately by forward lists and complete branch proof replay or a second exhaustive traversal relative to a reference vertex. A single impossible group suffices. Replay every feasible full witness physically in memory. Keep counts and proofs only. Limit each route to 1,500 CPU seconds on Eyes and 600 on nulls, including any follow-ups. A cap, failed control or unchecked proof leaves that scope UNKNOWN. NOTHING requires literal misses and checked rejection of all free cells. Mere compatibility is UNCLEAR.

Controls first. Python Random streams labelled 804 and arm. Compare tiny cycles with exhaustive assignments, include disconnected components and cycles with all edges nonempty but inconsistent. Check 36 full nine-panel FI30 practice packets, three per ID, with literal, arbitrary supplied-tape H and free-digit cases, noninjective H and varied resets. Check physical generation, row sets and feasible witnesses. Report X₄ descriptively, cycling the literal settings, 2,000 edits for each k=1..4 and language on normalized public Kalevala passages (data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt, uppercase NFC, collapse nonletters to a space, trim, retain front and back). Use matching EN27 tables only for the English diagnostic. After 20 shared letters substitute k letters with each changed, then resume identical text. One equal output after the edit restores the state. Measure one plus the last differing offset before the first run of four equal glyphs from the first difference, censored at 40. Compare eight common random permutations of all body glyphs keeping c0 and eight common slot permutations of 0..73 keeping the deal tail, for the same twelve IDs, holding the generator instructions fixed. Report invariants, forbidden starts and first failures. No statistical claim.

### Follow-up 1 — full-size controls with many repeated predecessors

Before Eye access. The first unassisted F searches on Finnish verse often reached the one-CPU-second practice cap. Preserve that diagnostic as UNKNOWN wherever capped, with separate known-witness checks. Add another 36 complete practice packets with the same three modes. Choose a legal first output as a recurring glyph. Stagger two panel groups so they return to it on opposite parities through the common length, choosing distinct legal intermediates whenever possible. Continue to the true lengths. This supplies many repeated-predecessor constraints, without fixing any variable for the decision. Verify every planted path and require F feasibility and physical replay on all 36 with five CPU seconds per practice decision. In addition, try changing a last glyph without emptying a local set. Treat a changed case as a challenge, never presume it impossible. Require checked exhaustion for any negative and replay for every positive. Keep the one-second diagnostic and these constructed controls separate.

### Follow-up 2 — can the contradictions be confined to a few wrong glyphs?

Fixed after the main decisions. Use all observed events from c4 onward, common to c1 and c3 when the clock is free. Drop each impossible (predecessor, raw clock) group **and every event using either endpoint of any transition in it**, separately per panel. Include the incoming transition and outgoing transition when present. Keep the originally observed predecessor for every untouched event. Test F on the remainder of each of the six table pairs. This is a relaxation only. A compatible result needs direct physical replay on every retained event. A checked contradiction means at least one further glyph outside the dropped endpoints must change, over and above the disjoint local lower bound. No replacement letters, ranks or key recovered.

For the local bound enumerate inclusion-minimal impossible subsets of panels per group and hit each with a changed endpoint. Verify the minimum again by enumerating retained subsets or an independent disjoint packing when tight. Compute the analogous minimum number of entire panels containing changes. Count aliases only after checking identical reduced inputs. On a forbidden start still use the c4 suffix. Include the 16 null packets. No p-value. Check the relaxation first on known practice paths with deliberate substitutions, verify lower bounds against the true number of changes, and use the same complete proof interpreter for rejections. Initially allow 60 CPU seconds per route per Eye table pair and 2 per null table pair. An uncompleted search stays UNKNOWN. No change to the main verdict.

### Follow-up 3 — any cyclic origin for the letter columns

Fixed before testing offsets. Change only the origin of the consecutive or spread alphabet on the 82 columns. Test Q[r][(C(j)+b) mod 82] for every b, on **all** W756 tables including the previously split-rejected ones. Same matched decks, orientations, reset row 0..A, A regular rows and modulus A, open H and k, both languages, both frames. A=27 or 30. One origin for all rows, any one-to-one naming. Count distinct column sets, including aliases from rotations and reflection when identical as sets. No inferred letters. A free row per (g,t) is a necessary filter. Use packed offset masks in the spirit of W746/joint.h, verified by independently mapping allowed columns to ranks. Count first failures. If anything passes locally, test the exact shared-clock difference system with complete proof checks, including the first events. The c4-on system can be reused across frames after checking that c1, c2 and c3 each have one group with a legal row, since each early free clock is private to one predecessor. Verify feasible settings physically in memory. Reported exclusions require both checks. A pass is only compatibility.

Controls before testing shifts on the Eyes. Check all tiny shifted sets against direct enumeration, and feed one shifted practice packet for each of the 48 cells through both local routes and the known-witness check. Apply the same decision to all 16 null packets. Allow 400 CPU seconds per route on Eyes, 200 on nulls for this follow-up, dividing the remaining search budget among surviving inputs. Timeouts stay UNKNOWN. The original stopping limits and decisions stay in force.

### Follow-up 4 — how many changes does the supplied tape need?

Fixed before computing these distances. Keep S with free H and free reset on the twelve cells. Measure the minimum number of unsupported transitions when read exactly as observed, allowing an exception to skip just that row test. Each predecessor can be checked separately. Compare the minimum by direct emission and inverse SD tables. This is a count only. A changed body glyph could affect two events in the same panel, its own and the following one. Thus half the exception count rounded up is a lower bound for substitutions at fixed positions. Strengthen it by restricting to disjoint observations, taking alternate events in each panel. Maximize over all 2^9 parity choices, minimizing over H and the reset **after** each choice. Also count the maximum size of a subset of whole unmodified panels that can work together, by testing all 511 nonempty subsets for common reset and H support. Check positive subsets in memory. An empty set of exceptions would require physical replay. The edit bound ignores how new glyphs would be encoded. It is not a distance estimate or a test of free digits.

Use tiny complete enumerations including changes that fix two adjacent violations, the 24 verse practice cases with a supplied clock (unchanged and with scattered edits), and the same 16 null packets. Allow 45 CPU seconds per route on each of Eyes and nulls. Earlier decisions are unchanged.

### Follow-up 5 — resolve the two open edit bounds

Fixed for the two capped suffixes of Follow-up 2 (12/13 and 22/23). Keep every edge and rejection rule unchanged. Tighten the search by choosing the translation anchor near the most restricted differences and favoring heavily constrained neighbours on equal domain sizes. Reuse repeated support calculations, with an independent opposite-sign checker for the complete tree. Recheck the small instances and full positive controls first. Validate on a second set of 36 verse packets using the same planted law, replacing short-budget conclusions only on the **new** cohort. Try all unresolved null suffixes under this decision rule too. Use up to 180 seconds per Eye pair per route, and 40 seconds per route total for the unresolved nulls. Require full replay. Keep the old capped counts and leave any new caps UNKNOWN.

### Follow-up 6 — unknown column spacing as well as origin

The rotation test needed no branches on the Eyes. Test every affine image a C(j)+b modulo 82 with a,b in 0..81 that keeps A distinct positions, including nonunit multipliers where possible. One multiplier and origin for all rows, with any naming. Keep both W756 alphabets, column rules, orientations, both frames, all three starts and the complete free H and k decision. This includes any A-term arithmetic progression of distinct columns. Deduplicate by actual column set across both rules per alphabet. Check aliases by direct enumeration of all images. Reuse earlier decisions on identical systems. Run local row tests with offset bits as before, independently checked in the forward direction. Each cell that passes the local test needs a full difference decision from c4 and checks of the independent first groups per frame. A complete branch cover is needed for rejection, and physical replay for any compatibility. No linguistic interpretation.

Before this extension check a fresh progression or spread-image plant per W756 ID, including nonunit multipliers and reversed spacing, and check the same early-filter counts as the previous scan on unit shifts. Use all 16 null packets. Allow up to 200 CPU seconds per route on nulls and 900 per route on Eyes for the new work. Visit survivors in order of increasing product of legal row counts among groups with multiple distinct outputs, allocating the unspent time equally among remaining decisions. Stop before the overall limits, retain all caps as UNKNOWN and report all coverage. No widening of the original decision rule.

### Follow-up 7 — a small proof independent of the search

Fixed before minimizing the evidence. Find the fewest observed transitions at c3 or later that already force a local contradiction for each of the 48 W756 entries taken together, allowing an unrelated row for every (g, raw clock) after reset. One observation means a predecessor and its successor in one panel. Count observations, without a discount for adjacent endpoints. Identical transitions within a group need only one representative. Minimize the union by exhaustive search over group subsets, and check the lower bound by a second covering search with different branching. Verify the selected transitions without W756 or W790, replaying only the published shuffle and actual physical lists. Do not equate local proof size with the minimum proof using cycle constraints. For all shifted settings from Follow-up 3 just give an inclusion-minimal certificate by reverse deletion. Repeat on the nulls wherever the local claim holds, reporting any incomplete coverage. Allow 25 CPU seconds per route on Eyes and 30 on nulls. Test on miniature set systems against complete enumeration.

### Follow-up 8 — complete the affine proof where possible

During Follow-up 6 at least two suffix systems reached their individual limits. Keep that record. For its open Eye cases only, select the single translation anchor by estimating search size on short reproducible trial paths, retaining smallest-domain branching. This chooses a proof order, with no pruning based on samples. Recheck all branches of any negative independently as before. Replay any positive in physical lists. Test the order selection on tiny controls, on all 36 repeated-predecessor cases and on a fresh set of 36 verse cases. Cap verse at five CPU seconds per case. Nulls have already undergone the identical decisions with a smaller overall allowance. Use up to 30 additional CPU seconds total per route on outstanding nulls, in original order while budget permits. Previously unresolved cases without a verified proof remain UNKNOWN. For Eyes reserve 35 CPU seconds per route for final checks, divide the actual remaining time per route among still-open systems in Follow-up 6 order. No new cipher settings or change to the original rule.

### Follow-up 9 — one entire panel set aside

The local panel bounds leave two original table pairs vulnerable to errors concentrated on one panel. Fix this last robustness check before the eight-panel decisions. For each of the 12 main cells omit each panel in turn, retaining all other observations including reset, arbitrary H and the free clock. If a recorded local contradiction avoids the omitted panel, it still excludes the subset. Otherwise rebuild the full eight-panel row sets both ways and check F, sharing the c4 suffix only after verifying early groups. Any survivor must replay all eight physical panels. A checked negative for every omission would preclude changes confined to one panel. Check directly on practice packets with each panel omitted before proceeding. Run the same 108 decisions per null packet, allowing 12 CPU seconds per route on nulls together after the earlier usage. For Eyes divide up to 1,200 seconds minus the actual Follow-up 8 Eye costs equally among the distinct remaining suffix systems. Preserve at least 35 seconds per route for closeout. No partial negative counts as a rejection.

### Follow-up 10 — portable proof replay

All original decisions and the three extensions needing branching on the Eyes have checked contradictions. Preserve small branch certificates so the result does not rely on reproducing a timed traversal. No new cells. Rebuild the 73 affine suffix systems, six disjoint-support systems and two eight-panel systems. Save only negative proof trees, anchors, menu indices and counts. Keep individual files under 1 MiB. Verify them independently from the CSV using the direct jump-ahead generator, explicit forward constraints and a separate proof interpreter without branching heuristics. Require complete coverage of every split and an empty domain at every leaf. Check the original local filter and column-set coverage without using its list of survivors as input. Include a deliberately damaged certificate. Cap the additional construction and verification separately at 1,100 CPU seconds, including the independent local scan. A missing or unverified certificate earns no additional credit and cannot replace an earlier cap.

### Follow-up 11 — can the free clock predict even one practice glyph?

Synthetic only. The Eye decisions are closed. To distinguish an exact compatibility check from a predictive one, measure the possible last glyphs of E1 in the 36 verse packets from Follow-up 8. This adapts W790's terminal check to visible predecessors and a free clock. E1 is the shortest panel, so eight other panels still constrain its last clock. Contrast E3, which ends alone. No comparison to an Eye letter or closing, no new real-input decision, no recovery gate.

First require a free witness to the unchanged packet, retrying just the two previous five-second caps with 60 CPU seconds each. Keep those original caps on record. Remove the terminal observation, keeping other observations in its group. The planted row supplies thirty possible outputs. Ask whether **any** remaining row can add an output outside the verified union. Replay each newly admitted output as a complete physical packet. A complete rejection of all rows that could add anything makes the union exact. Reaching all 82 also completes it. A cap gives only a lower bound with a local upper bound. At the final solitary clock of E3 any k is legal, so check the direct union over all thirty rows against exact physical emission. Test the algorithm on tiny exhaustive systems and compare supplied-tape possibilities separately. Use 30 CPU seconds per traversal per E1 packet and stop this diagnostic after 1,500 elapsed seconds. The question concerns the possible next glyph at the specified terminal event conditional on all other synthetic observations, not the glyph's probability.

### Follow-up 12 — what happens between those two endpoints?

Fix before testing the other seven panel endings. Practice only, same 36 packets. Hold out each ending **separately**, with 8 down to 0 other panels reaching its clock. For each ending form the exact set of outputs possible when only H[g] and k[t] may depart from their planted values. The remaining occurrences of g restrict H[g], the other predecessors at clock t restrict k[t], and any retained (g,t) group couples them. Check this by enumerating the pairs against all incident edges. Compare with the fully free answer. This distinguishes uncertainty due to the two incident values alone from ambiguity requiring coordinated changes elsewhere. Reuse earlier full results on E1 and E3. Give any earlier E1 cap up to 100 CPU seconds per route on the new restricted complement. For each new ending give 12 CPU seconds per traversal. Keep all earlier caps.

Begin with the physically verified union under the two-value restriction. Seek additional outputs by exact branch decisions until the union is complete or the limit is reached, replaying additions. Check tiny projected systems exhaustively. An observed addition establishes a difference, a complete decision with no addition establishes equality and all other cases stay UNKNOWN. Report numbers of exact sets, forced single rows, all 82 possibilities, extra outputs and caps by number of other panels. Stop after 1,650 elapsed seconds even if incomplete. No new Eye access or inference from a supplied ending.
### Follow-up 13 — one proof for several unfinished practice endings

The separate terminal searches left eight timeouts on one packet. This last synthetic check shares work across those queries. Keep the 12th follow-up's raw counts. For each completed packet with unresolved endings, join the remaining questions by relaxing the affected terminal edges together. All other edges stay fixed. A branch is useful only if one ending could add a new glyph while every other target ending could keep its original glyph. Equal raw clocks cannot occur among these nine terminal events because the panel lengths are distinct. Branch only on predecessor values, leaving the independent clock choices to the end. At every complete predecessor assignment the test of whether any new output is possible is exact. Require independent replay of any proof, including the additional leaf condition. Replay any extension physically on all nine panels, add that row's outputs and continue. Compare with complete tiny enumeration first. Count only complete proofs or the entire alphabet as exact. Give each packet 90 CPU seconds per route and the whole check up to 900 wall seconds, without extending the 12th follow-up. No further work on the real panels.

## What was run

All code is in `scripts/work/W804/`. Results are the correspondingly named JSON files in `results/work/W804/` (`run.py` writes `main.json` and `literal.json`). Use Python 3.9.6 with assertions enabled and clang++ in the repository root. No package installation. The existing W790 adapter in `model.py` is redirected to W804 before import. W746's Python bit counts use a compatibility substitution on Python 3.9. CPU limits are per route. The solver checks time every 1,024 nodes and again on return, and treats any overrun as UNKNOWN. No run reached the 100-million-entry proof storage guard. Every completed branch rejection is checked in memory. The portable negatives are saved separately. A rerun may differ at time limits. Run the full sequence in a clean W804 output directory. The last synthetic script, `bundle.py`, checkpoints by packet and skips completed packets on subsequent invocations. It ran as each batch of complete packets became available from `depth.py`.

```sh
w=scripts/work/W804
g=generated/work_W804
mkdir -p "$g" results/work/W804
export TMPDIR="$PWD/$g" PYTHONDONTWRITEBYTECODE=1
clang++ -O3 -std=c++17 "$w/rows.cpp" -o "$g/rows"
clang++ -O3 -std=c++17 -DFAST "$w/rows.cpp" -o "$g/fast"
clang++ -O3 -std=c++17 -DFAST -DANCHOR "$w/rows.cpp" -o "$g/anchor"
clang++ -O3 -std=c++17 -DFAST -DPRINTPROOF "$w/rows.cpp" -o "$g/print_fast"
clang++ -O3 -std=c++17 -DFAST -DANCHOR -DPRINTPROOF "$w/rows.cpp" -o "$g/print_anchor"
clang++ -O3 -std=c++17 -DFAST -DANCHOR -DJOINT "$w/rows.cpp" -o "$g/joint"
clang++ -O3 -std=c++17 "$w/count.cpp" -o "$g/count"
for job in practice repeated run robust offset distance refine spacing compact verify finish omit proofs check_proofs terminal depth bundle
do
  python3 -B "$w/$job.py" || exit 1
done
python3 -B "$w/audit.py" --manifest
```

The Python and compiled routes ran with at most two CPU-heavy processes. Independent jobs overlapped. `decision.py` sends both row-set constructions to `rows.cpp`. Search keeps H and −k domains. Removing an unsupported value can only remove assignments that violate some edge. A split visits every remaining value of the chosen vertex. The proof interpreter reads a variable index or a contradiction marker, uses −H and k instead, checks at most one anchor per component, recomputes support in a different queue order, verifies every empty domain and demands exact coverage of every split. A satisfiable leaf is checked directly by W746's difference verifier and by physical emission. No word score enters the decision.

W746's interval predicate in `joint.h` assumes additive shifts **within** a row. Here the allowed rows for a rank can be scattered. The offset scans instead pack all shifts as bits by row, checking the same sets by packing rows as bits by shift. The disjoint check follows W746's `cycles.py` idea of dropping groups, with adjacent transitions dropped too. FAST changes the anchoring and tie order, using degree weighted by reciprocal row counts, then prefers vertices bordering small remaining domains. It tabulates eight-bit blocks from rotations. The checker uses five-bit blocks from explicit allowed pairs.

### Runtime and artifacts

| Scripts or steps | Elapsed seconds |
|---|---:|
| practice, repeated | 34.90, 19.62 |
| run | 4.79 |
| robust, refine | 349.00, 70.50 |
| offset, distance | 160.51, 4.95 |
| spacing, finish | 362.60, 57.37 |
| compact, verify | 19.57, 6.28 (CPU on real and null decisions) |
| omit | 18.19 |
| proofs, check_proofs | 63.15, 495.05 |
| terminal, depth, bundle | 223.56, 986.06, 151.14 |

Adding common decision costs to each route gives 307.27 CPU seconds for search and 503.24 for checking on the Eyes. On the nulls the corresponding totals are 574.59 and 233.53 seconds. These include the follow-ups and the separate certificate runs. Practice costs are separate. See `audit.json` for route totals, file sizes and hashes. The 12 temporary copies and compiled programs were removed after their hashes were checked. The 21 results files total 2,251,564 bytes, with a largest file of 881,836 bytes. Nothing was staged. `python3 -B scripts/work/W804/audit.py` checks the saved receipts without regenerating the temporary files.

## Results

### The direct contradiction

All 1,036 glyphs agreed. Both split checks reproduced all 48 original records. First failing raw columns among the 36 rejections were c3 (2), c6 (14), c10 (4), c21 (14) and c25 (2). The key point for the other twelve is that **different histories can end at the same predecessor**. At the next clock these panels must also use one row.

Follow-up 7 found this shortest local proof using observations from c3 on. Panel names follow the order of the successors in each row.

| Raw column | Predecessor | Panels | Successors | Newly excluded settings |
|---|---:|---|---|---:|
| c23 | 21 | W2, E5, W4 | 12, 59, 80 | 20 |
| c25 | 1 | E4, W1, W4, E1 | 18, 29, 72, 80 | 26 |
| c87 | 15 | W1, E1 | 10, 16 | 2 |

In each still-eligible table, remove the predecessor from B. Each ordinary row offers only its A letter columns in this list. If none contains **every** listed successor, discard the table. These three steps leave zero of 48, even if a different unrelated row can be picked for every predecessor at every clock.

For example, the last two settings in this proof are IDs 6 and 7. After removing 15 from D9, glyph 10 has rank 10 and glyph 16 has rank 15. With the direct spread columns, W1 can use rows {2,5,7,15,21,27,29} and E1 can use {6,8,9,11,12,14,25}. The sets do not intersect. Both panels just printed 15 and both are at c87, so the proposed rule cannot give them different rows.

The nine observations are jointly minimal by group dynamic programming (104,694 final masks) and a separate recursion branching on an uncovered table. The standalone `verify.py` uses the CSV, the short proof and generator arithmetic, with jump-ahead draws and removal from a shrinking list. It confirms each step and checks that every selected observation is indispensable for that proof. The minimum refers to this local test alone. The 16 original null certificates required 5–11 observations. Five null packets admitted a local rejection certificate for every rotation using only c3 onward. In the rest there was no such certificate.

### Literal and free settings

The 96 literal attempts gave 864 panel prefixes. Lengths 0, 1, 2, 3 and 5 occurred 576, 192, 78, 15 and 3 times respectively. All distinct prefixes of three or more letters were read. They were `PJM`, `ÖKO`, `VKU` and `ÅXFWJ`. The last came from ID 23, SAMPO, E1/W1/E2. None is sustained language. No panel completed.

The 12 cells gave 831 nonreset (g,t) groups in c1, 829 in c3. Of these 55 and 54 respectively had multiple successors. There was no forbidden start or duplicate full literal setting. Each table pair below is c1 then c3. S gives the first raw clock at which any predecessor runs out of H values, then the total number of such predecessors. F lists **all** impossible groups by clock, identical for the paired frames. All common reset sets were nonempty. None of the original F decisions or 192 corresponding null decisions needed a split.

| IDs | Deck, stop, orientation, columns | Reset counts | First S failures | S empty H counts | F failures |
|---|---|---|---|---|---|
| 6,7 | D9, 9, direct, spread | 13,2 | 13,18 | 82,81 | 36,87 |
| 12,13 | D9, 9, inverse, consecutive | 12,2 | 18,17 | 82,82 | 21,25,36 |
| 20,21 | D, 82, direct, consecutive | 11,8 | 17,18 | 82,81 | 21,25,111 |
| 22,23 | D, 82, direct, spread | 8,2 | 17,17 | 82,82 | 21,25 |
| 38,39 | D, singleton, direct, spread | 15,7 | 14,17 | 80,81 | 21,25 |
| 46,47 | D, singleton, inverse, spread | 6,3 | 14,18 | 79,81 | 21,23 |

Every null preserved the equality pattern in the bodies and the deal tail. The 1,536 null literal settings had no complete panel. All 96 shuffled-head cells and 95 relabelled cells failed by row intersection. One relabelled cell failed at reset. Failure is common on unrelated packets, so this is a logical exclusion under the fixed rule only.

### Follow-ups 2, 4 and 5 — robustness

After reindexing clocks, the two frames have identical F constraints from c4 on. The exact local bounds count required hits on impossible subsets, allowing a changed glyph to disrupt both adjacent events. They agree with a separate adjacent-column calculation. The next proof then uses **none** of those glyphs. Since at least one of its positions must also change, add one to the local glyph bound. These are lower bounds on fixed-position substitutions. An extra position need not be on a new panel.

| IDs | Local glyphs | Local panels | Untouched events | Checked proof nodes | F glyph bound | S exceptions | S glyph bounds |
|---|---:|---:|---:|---:|---:|---|---|
| 6,7 | 2 | 1 | 985 | 701,197 | 3 | 316,319 | 158,160 |
| 12,13 | 4 | 3 | 961 | 138,703 | 5 | 307,310 | 154,155 |
| 20,21 | 5 | 3 | 964 | 15,782 | 6 | 313,314 | 157,157 |
| 22,23 | 2 | 2 | 970 | 73 | 3 | 319,320 | 160,160 |
| 38,39 | 2 | 2 | 970 | 61,144 | 3 | 325,327 | 163,164 |
| 46,47 | 2 | 1 | 979 | 75,757 | 3 | 322,326 | 161,163 |

First pass on the reduced F data checked four contradictions. IDs 12 and 22 capped at 2,283,521 and 2,178,049 nodes. The revised ordering completed both, for 992,656 checked nodes in the six final proofs. Of 96 reduced null pairs, 35 were checked immediately and 33 more on the revised traversal. The remaining 28 are UNKNOWN. The supplied-tape parity bounds of 125–138 were weaker than halving the minimum exception counts. None of the 511 nonempty subsets of panels was compatible in any Eye S cell, even with its own H and reset for that subset. In 7 of 192 null cells one panel worked alone, never two. The null S glyph bounds ranged from 144 to 170.

### Follow-up 3 — rotated columns

Of 3,936 frame settings before collapsing duplicates, 3,444 column sets with their frames and table choices were distinct. The FI30 spread set repeats after 41 steps. Reflection adds no new set after rotations. All 3,444 failed locally, the last first failure at c98. A separate 23-transition proof uses c6,21,23,25,36,69,98. Every observation in that proof is needed for it, with no global minimum claimed. The 16 null packets produced 33 locally possible suffix systems after merging paired frames. Of those 22 rejected with proof and 11 capped. All 17 packets had legal first reads.

### Follow-ups 6 and 8 — all distinct affine images

For each alphabet the two rules give 2 × 82² nominal column maps. Discarding maps with fewer than A occupied columns left 13,120 maps for EN27 and 9,840 for FI30. EN27 spread is just step 3 since floor(82j/27)=3j in the allowed range. Reversing a progression also gives the same set after shifting its origin. FI30 spread contains both lifts of each of 15 residues mod 41, so an even multiplier cannot be injective there. Enumeration by exact column sets agreed with enumeration by rotations.

| Alphabet | Distinct sets per table | With three starts, two orientations and two frames | Locally possible | After clock checks |
|---|---:|---:|---:|---:|
| EN27 | 3,280 | 39,360 | 0 | 0 |
| FI30 | 4,100 | 49,200 | 146 | 0 |

All 146 locally possible settings came in frame pairs. The early events only use one predecessor per clock, so a change of time origin merges the 146 into 73 systems. Seventy were rejected with 1,919,602 checked nodes. Three systems at IDs 20/21 with (step, origin) equal to (32,44), (12,68) and (7,59) capped on the first pass. The revised translation anchor selected by trial paths closed them with 3,004, 3,105 and 999 checked nodes. Each full traversal starts from untouched domains. No sampled branch is used as proof. The result also covers any arbitrary renaming of letters within the allowed column set.

Across 16 null packets, 2,736 frame settings passed locally, giving 1,372 systems. The first 823 complete rejections include 22 reused from the rotation test. The additional search order finished 25 more in R0, the first relabelled packet, leaving 524 UNKNOWN. There was no verified compatibility. The unequal CPU budgets and null caps preclude a comparison of success rates.

### Follow-up 9 — one panel omitted

Of 108 eight-panel decisions, 104 still contained a complete local contradiction. The exceptions were IDs 6/7 without W1 and 46/47 without W2. Both paired suffixes failed with 48,831 and 244,643 checked nodes. Thus no change confined to one panel suffices under the original twelve settings. Nulls gave 1,706 local and 14 checked search rejections, with 8 UNKNOWN among 1,728 frame decisions.

### Practice checks

The exhaustive four-edge cycle checks tested 256 and 4,096 row-set combinations mod 2 and 3. There were 160 disconnected cases, seven impossible single-value cycles and one parity conflict. Across those 4,520 cases, 187 had no empty local set but were impossible. W746's independent solver and both compiled modes agreed with exhaustive assignments. A separate four-vertex three-colour impossibility needed a split. Zero search and zero checking budgets both yielded UNKNOWN. The first Python 3.9 attempt stopped on the missing integer bit-count method. The compatibility adapter was in place before any Eye decision. An import of an older namesake of `robust.py` during development stopped before running its tests and was corrected to prefer W804 modules.

All 36 initial Finnish verse packets round-tripped, and every generating assignment passed. They use actual lengths and shared triple openings with distinct breaks. Literal and arbitrary supplied-clock cases also passed S. Unrestricted F found and physically replayed 7/36 within one CPU second per packet. The 29 caps were not rejections. Follow-up 1's separate 36 packets with frequent meetings passed 36/36 without supplied variables, with at most 113 visited nodes. When changing the final E1 glyph to one outside the generating row, in 22 cases no such change preserved local legality. Of the 14 remaining challenges, 13 failed with proof and one alternative replayed.

There were also 60 perturbation checks and 200 small adjacent-column examples, 42,666 tiny rotation checks, 48 rotated and 48 general affine plants, 500 tiny exception-count comparisons plus an adjacent-error example, 24 supplied-clock packets each at three perturbation levels, 400 small covering tests and 108 practice omissions. One new omission draw hit a coincidental border in the random tape. The generator now redraws that tape until the nonperiodicity condition holds. No earlier trial changed. The FAST and trial-path versions passed the small controls and all 36 repeated-predecessor cases. New verse draws gave 18/36 in one second for FAST and 34/36 in five seconds with trial paths. These are different cohorts, so the counts do not measure a speedup.

For the literal generator the first equal glyph at or after the last edit restores a common predecessor. Once the continuation agrees, all later outputs then agree. Each entry below gives median X₄, count at most four, and count censored at 40, out of 2,000. English uses the corresponding EN27 table, not a second literal Eye search.

| Edited letters | English | Finnish |
|---|---|---|
| 1 | 6 / 788 / 24 | 6 / 852 / 13 |
| 2 | 7 / 672 / 20 | 7 / 644 / 21 |
| 3 | 8 / 482 / 39 | 8 / 456 / 25 |
| 4 | 9 / 243 / 21 | 9 / 246 / 29 |

### Follow-up 10 — independently replaying the proofs

To check the results without compiling or repeating any search, run `python3 -B scripts/work/W804/verify.py` and `python3 -B scripts/work/W804/check_proofs.py` from the root. Both read the base-five CSV. The second enumerates the distinct column sets directly, checks the 88,560 settings and independently finds all 146 requiring branch proofs. It reads `proofs.json`, `proof00.json` and `proof01.json`. A number followed by a comma selects a vertex, with one subtree per remaining value. A dot requires an empty domain. The checker uses positive H and k and direct modular addition. It reconstructs the untouched events and omissions separately, checks each anchored component and rejects missing or trailing subtrees.

All 81 proofs passed. The independent Python replay checked 448,129 nodes on 73 column systems, 142,131 on the six untouched-event systems and 293,474 on the two omission systems. The saved trees use fresh traversals, sometimes with a shorter choice of anchor, so their sizes differ from the first-pass counts. A deliberately premature leaf failed as required. The short proof needs no compiled solver or timing assumptions.

### Follow-ups 11 and 12 — terminal glyphs on practice packets only

The two capped five-second verse controls, IDs 20 and 21 with supplied digits in the generator, passed free search and full replay in 7.78 and 8.87 CPU seconds on a separate longer allowance. All 36 unchanged verse packets in this cohort therefore have verified free witnesses without supplying the digit tape.

On E1, 30 packets allowed exactly 30 terminal glyphs. Four allowed 47, 48, 49 or 81. Two more had 30 demonstrated and up to 82 locally possible at the first 30-second limit. E3 allowed all 82 in all 36. With the generator tape supplied, the 24 packets made with it allowed 30 on E1, and 30 on E3 except for one case allowing 50. The 12 packets made with free digits were incompatible with the supplied tape even after hiding either one of these endings. All 300 tiny terminal-set comparisons and 400 additional comparisons of restricted and unrestricted possibilities matched complete enumeration.

### Follow-ups 12 and 13 — how much the other panels constrain an ending

Each row here covers the same 36 synthetic packets, one withheld glyph at a time. “Single row” means exactly the 30 outputs from one forced row. “Extra” counts decisions where allowing all H and k to change gave outputs beyond those possible by changing only the last predecessor value and clock digit. The single-row and full-alphabet columns are subsets of the exact column. The extra count can overlap the full-alphabet count.

| Panel | Other panels reaching its last clock | Exact | Single row | All 82 | Extra | UNKNOWN |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 8 | 35 | 31 | 0 | 2 | 1 |
| W2 | 7 | 35 | 32 | 0 | 2 | 1 |
| W1 | 6 | 35 | 30 | 0 | 1 | 1 |
| E5 | 5 | 35 | 22 | 0 | 6 | 1 |
| E2 | 4 | 35 | 15 | 0 | 5 | 1 |
| E4 | 3 | 35 | 4 | 1 | 5 | 1 |
| W4 | 2 | 35 | 1 | 4 | 3 | 1 |
| W3 | 1 | 35 | 0 | 19 | 1 | 1 |
| E3 | 0 | 36 | 0 | 36 | 0 | 0 |

The separate searches completed 299/324. On this traversal an open case was counted once per packet and withheld panel, even if several additional rows were found before the cap. On 600 tiny joint tests, 391 feasible and 209 impossible decisions agreed with full enumeration. The shared search then finished 17 of the remaining 25 cases. It can prune a branch if no single ending can change while all other endings stay supported. Once predecessor values are fixed the clocks are independent, so each surviving choice can be checked directly. The second traversal tries each candidate ending separately at those leaves.

In all, 316 sets were proved exact. In 291 of them, changing just the two incident values sufficed to describe every possible output. In 25, other changes mattered. For example, E2 on the free-digit ID 6 packet allowed 30 outputs by the two-value test and 50 jointly. The eight open cases were all on the same ID 20 practice packet generated with the supplied tape and tested with the clock free. They reached the joint cap and retain only their verified lower bounds. A forced row still leaves 30 legal last glyphs. This is a feasibility constraint, not a way to identify a missing letter.

## Limits

These exclusions use the matched deck and continuation, freshly shuffled rows, one orientation throughout, fixed columns, stable deletion, common reset and synchronized clock. The nine-transition proof does not even need addition, but the wider spacing result assumes addition modulo the alphabet size. Arbitrary scattered columns, different row generators, more predecessor history and the previous-letter free-clock model remain open. No presumed copied words or language statistic enter the proofs.

All original Eye decisions and the stated wider Eye menus finished. Null and synthetic timeouts remain UNKNOWN at their recorded limits. They do not enter any rank, significance test or gate. The terminal checks reuse the same verse packets and measure conditional support only. No fitted Eye key or plaintext was sought. I stopped after the independent proof replay and the practice checks because the remaining searches would repeat capped diagnostics or change the stipulated model.

## Next

A separate test could let the two previous glyphs jointly choose the row, first checking whether any incompatible groups remain at that depth. About 10 minutes for the local test and controls. This would require new work beyond W804.

WORK_SUMMARY id=W804 verdict=NOTHING readable=no gate=none eye_data=yes minutes=52
