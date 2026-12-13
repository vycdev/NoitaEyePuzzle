# W607 — Read four variants of a reduced Finnish alphabet (Codex worker, GPT-6, 2026-12-13T05:38:36Z–2026-12-13T06:26:44Z UTC)

## Result

Neither way of grouping the ranks reads as Finnish. All six variant rules fail on every panel by the fourth payload cell.
The longest correct run is six letters. Of 199 shuffled packets, 122 matched or beat it (p = .615).
Even allowing the text to change, the closest rule requires 367 substitutions among 1,018 payload ranks.
Changing the common rank chart cannot rescue these updates. Freely chosen variants also fail for unedited, continuous passages of this Finnish edition.
This leaves other Finnish sources and different state rules open. No fitted recovery or gate was attempted.

## Test as fixed before running

Fixed 2026-12-13T05:39:17Z. Batch 29 literal trial. F2253-9 in G2253 motivates the nine exclusions, but CHECK_2253 qualifies D outside verse. W557 tested consonant classes and W532 vowel clocks. Targeted searches of notes/IDEAS.md and data/research-map.json for reduced Finnish, 20-letter alphabets, four homophones, cycling and variant counters did not locate this literal test. All nine panels were already known. No key fitting.

* Reuse eyes() and books() from scripts/work/W532/prepare.py with W372 boundaries. Check JSON against physical triangles and CSV, discard raw index zero for ranking, retain rank 66, decode from raw index two in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Use ascending body labels. Count B C D F Q W X Z Å separately and any other unsupported alphabetics over NFC uppercase PG7000 verse letters, distinguishing headings and prefatory matter.
* Index A–ZÅÄÖ minus those nine from zero. Read ranks below 80 as A = 4x+v or B = x+20v. Read 80–82 as space, comma and period. For each panel reset to zero. Test v before each letter, then advance by 1+x (X) or 1+immediately preceding physical wire rank (P, head 66 included), or increment just this letter's counter (C), modulo four. All three special signs hold state but remain wire predecessors. Continue on errors without resynchronizing. Independently generate canonical ranks from decoded text using generated predecessors. Also replay observed variants without constraints and reconstruct all physical rows, restoring the untouched raw cell and head. Report both kinds of equality.
* For each of six rules check 24 supported Finnish K extracts at cycling payload lengths, no runo joins, preserving single interword spaces and intervening commas and periods. Add supported English K controls for L. Change one variant by +1 mod 4, require identical projected letters, first fault there and failed canonical replay. Test every rank in both layouts and punctuation edge cases.
* Read both complete projections. Score maximum consecutive correct letters, breaking on any special sign, error or panel boundary. Compare the six-rule packet maximum with 199 N maxima (uniform independent within-panel shuffles rejecting all doubles including head join). Read the whole strongest null projection. First tie in AX AP AC BX BP BC order then panel order, earliest start, first replicate. Seeds are big-endian SHA256 of W607|arm|replicate, 1-based, Python random.Random. Inclusive plus-one upper tail, one menu test at .05. Require exact variants across nine under one rule, exact physical replay, sustained Finnish clauses on two panels continuing coherently on a third, no comparable null and significant excess. An unrestricted projection alone cannot pass. A miss closes only this menu. Controls or replay discrepancies leave affected conclusions unresolved.

Control correction before E, 2026-12-13T05:40:35Z. The added English control exhausted 100,000 attempts. Exhaustive maximal supported letters-only spans in PG5186 top out at 93, below 97. Use the 24 longest EN spans (60–93, stable book order for ties), leaving all Finnish lengths unchanged. Correct the physical field name to row_pair per corpus.py before use.

The [complete readings](../../results/work/W607/readings.txt) and [primary counts](../../results/work/W607/trial.json) are separate from the extensions. [Jump to results](#results).

<details>
<summary>Follow-up protocols, in the order fixed</summary>

### Follow-up 1 — Independent audit and a label null

Fixed after the primary trial. Use CSV digit strings and independent rank tables, direct prefix sums and occurrence indices, regex run lengths, and physical string reconstruction without stored triangle membership. Reproduce every menu score for E, the N winners/maxima, control texts, fault locations and physical distances. Independently parse source counts. In addition to N, permute the 79 letter labels other than 66 globally across all nine payloads (arm R, replicates 1…999), leaving punctuation and 66 fixed. This preserves exact copy structure, all boundaries, punctuation and no doubles. Use the same maximum, report the inclusive tail and read its strongest projection. Treat both tails with Holm .05 if interpreting jointly. No upgrade on a short run.

### Follow-up 2 — Is the rank order the only obstacle?

Before evaluating family bounds, allow an arbitrary common bijection between ranks and the 20×4 cells plus three special signs, without finding a key. Test necessary conditions only.

* X generalization. Every occurrence of a given letter rank fixes the phase of the next letter if the phase update is any deterministic function of that rank. For each of C(83,3) possible special sets, union all ordinary immediate successors of each ordinary rank. Even if specials reset arbitrarily, no component may exceed 20 ranks. Check by an independent route using the graph induced by shared predecessors and by disjoint witness cuts where possible.
* P. For ordinary consecutive r,s preceded by p, phase(s)−phase(r)=1+p mod 4. A difference contradiction on a cycle suffices. Seek four contradictions with disjoint rank supports, hence at least one surviving any special triple. If needed, enumerate special triples. Also test arbitrary constant plus multiplier times p mod 4, using phase capacity on forced equality. Do not fit phases to decrypt.
* C. Two ranks in a rotating quartet must alternate when restricted to that pair within every panel, even with arbitrary initial phase per panel and letter. Count compatible pairs, possible four-cliques and isolated ranks. Over three ranks outside all four-cliques excludes any such chart. Check by pair projections versus prefix discrepancies. Also assess the weaker condition of frequencies differing by at most one per panel.
* Check all bounds on 24 positive synthetic packets per rule, with permuted charts and specials and free starting states, and verify any universal exclusion independently. Report failures as deterministic contradictions only, passes as necessary conditions. No p-values or readability claims from bounds.

### Follow-up 3 — Remove the arithmetic from P

Fixed 2026-12-13T05:44:05Z. Keep an arbitrary common chart, initial phase unrestricted, no use of triples touching any of three specials. Relax P to phase(s)=F_p(phase(r)) for **any** four-state transition table indexed by preceding rank p on a contiguous p,r,s. If two middle ranks have equal phase and the left rank agrees, right phases must agree. Close these equalities to a fixed point. Report maximum class size distribution over all 91,881 triples of specials, failures above 20, and repeat with the additional reverse implication for bijective F_p. Separately test a transition depending on the exact pair p,r (no iterative closure, only literal repeat implications). Use two independent implementations on every triple. Check 24 fresh generated cases of each law under its own special set, small exhaustive label checks and known impossible cases. No positive inference from passing this relaxation. No chart enumeration for decoding.

### Follow-up 4 — Can unrestricted variants carry actual K?

Fix a text-only necessary test after seeing the state-rule failures. Allow arbitrary common letter order, variant choice, special-label set, punctuation placement and final transposition. Each panel's letters must come from a single contiguous within-runo K substring. They number at most the payload length n. Use the rarest k letters in verse for k=1…20 (ties by alphabet). Their combined count cannot exceed the maximum over length-n letter windows, since shorter spans can be extended inside a sufficiently long runo. Their 4k ranks must account for at least the sum of the 4k smallest aggregate frequencies. For fixed A,B also use exact letter counts and exact lengths after specials, bounding replacements by half L1 distance to every K count vector. Report the largest positive deficit as a lower bound, never add overlapping deficits. Check every nonempty panel subset with pooled rank frequencies. Test repeated generalizations with one to four dedicated signs per letter as **minimum** multiplicities, allowing all remaining rank assignments to vary, to see which minimum alone suffices. Where the source may have fewer letters, use only the monotone upper bound. Independent sorted-position and sliding-window computations, exact histogram replay via prefix counts, and 24 positive synthetic packets with arbitrary spaces, permutations and charts. No probability or language inference. No attempt to name any unknown chart.

### Follow-up 5 — Keep rare-letter counts together

The marginal bounds passed. Freeze a stronger necessary test for the arbitrary-chart, arbitrary-transposition case. Keep the per-panel count pairs of G and Ö together. From all length-n within-runo K windows form the downward-closed set (shorter crops or replacement losses allowed). Check disjoint anonymous groups of four ranks each for joint membership on every panel, reporting counts only. Prune by the individual coordinate ceilings first. For a lower bound with edits, also find the minimum total excess of a four-rank group over the G ceilings, and use the pooled nine-window downward set to bound joint deficits under sorted four- and eight-rank masses. Check by two independent counting routes, positive plants and explicit corrupted count controls. No completion of partial assignments or readability inference.

For the ordered version allow up to three arbitrary separators before removing punctuation, including long runs. Measure how many K Gs lack an immediately preceding N within a crop (including a clipped first G). For each candidate four-rank group lower-bound the corresponding anomalies by ignoring payload starts and granting the seven most frequent predecessor ranks as potential N or punctuation. Separately test directly how many ranks can even individually satisfy the resulting context condition. A positive deficit excludes that ordered model. Use direct slice checks and an independent count-table replay. Leave failures to exclude as open.

### Follow-up 6 — How robust is the two-letter obstruction?

The pooled bound is only one letter. Freeze the following tests before running. For each of the 1,837,620 four-rank groups (verify combinatorial count in code), compute the vector of nine counts. Find the exact minimum over disjoint ordered groups A,B of the total unit substitution cost to bring projected G,Ö counts down into the downward sets from Follow-up 5. For target counts a,b and allowed pair x,y the cost is (a−x)₊+(b−y)₊. Minimize over a whole panel's allowed set before summing. This is a relaxation allowing arbitrary filling of the other cells. Search by nonnegative bounds only, verify by independent threshold counting. Report a numerical lower bound with no bindings. It also bounds source insertions/deletions/substitutions if a deleted source letter can be charged for each extra letter of crop length over n (trim to n, at most one unit per deletion). Check using exact tiny enumeration and 24 positive packets.

Separately allow one break in an arbitrary panel's source. For each length n allow the union of two independently located within-runo letter spans with total length n, keeping each span inside the **same** runo, no crossing a boundary. Permit reuse. Compare joint feasibility at the pooled mass level for each of the nine single breaks, plus all panels broken, using maximum envelopes at each length and exact convolution. Replay by minimum lengths needed for given counts, including zero and all split points. This changes only the sensitivity analysis, not the original test. A pass here leaves the broken-source reading open.

### Follow-up 7 — Resolve which state assumptions matter

The exact-pair relaxation left 7,692 possible special triples and the per-letter test assumed cycling. Freeze two structural refinements. These do not modify any literal reading.

* Permit the phase after an ordinary rank r to depend arbitrarily on both p and r. Keep the actual W607 hold over any number of specials. Include p=66 on the first wire and p=special when appropriate. Also try p=previous ordinary rank, or 66 when absent. Among all 91,881 triples, link next ordinary ranks following identical contexts. Compare free versus common reset phase by additionally forcing each first ordinary rank into one component in the latter case. Count when component sizes can pack into four bins of 20 exactly. Verify using independent context projections and two packing procedures. This is just phase compatibility and supplies no letter key or language evidence.
* Replace C by any deterministic per-letter four-state transition (each state emits a distinct rank for that letter). For each 4-set require that the next member in its panel projection is a function of the previous member. Compare a common function and independent panel functions, with and without a common first rank across panels using that letter. Also test the weaker independent panel rotations with arbitrary phase and order. Report counts and number of uncovered ranks, excluding only if more than three ranks uncovered or fewer than 20 quartets. Check by direct projected strings versus successor sets and 24 positive synthetic packets per model. Never assemble a chart for the eyes.

### Follow-up 8 — Recheck the one-break exception

A single broken panel removed the pooled deficit. Use the same exact disjoint-pair test of Follow-up 6 for each of the nine one-break envelopes. Stop at existence for all-broken if necessary. Check witnesses anonymously by exact per-panel costs. A zero is compatibility with these two coordinate inequalities only. No ranking or reading.

### Follow-up 9 — Boundary and local spelling certificates

Fix after the one-break and state checks. Find the fewest broken panels needed to remove the G,Ö obstruction. Use dominance of the unbroken panel sets inside the broken sets, increasing number of breaks, compare every subset at the first successful level. Count via intersections of 9-bit violation masks over disjoint group pairs and independently replay first successes and all failures below that level by direct envelope tests. This changes neither the base evidence nor the one-break test.

Test whether all Gs in the verse (before cropping) actually follow N. Record every non-N predecessor and runo-initial exception. For any one letter's four ranks, at most seven distinct immediate predecessor ranks can denote a single fixed letter or punctuation. Compute minimum distinct predecessors, minimum excess cells beyond the top 7, and analogous successor results, ignoring panel edges, for all 4-sets. Thus an ordered model satisfying this orthography has to pay for each exception with an internal break or a genuine spelling exception (allow one of each for each such site, no addition to other bounds). If G has intrinsic exceptions, include them in the comparison. More generally derive lower bounds for one through four permitted neighbor letters and for all 20 letters together by accounting for disjoint rank groups. Verify by direct edge and position counts and plants. No word recovery or inference that every Finnish text follows this convention.

Independently audit the new pair-state exclusion. Report minima over special triples and the effect of restoring p even when special versus propagating through runs of specials, keeping the reset free. Use direct sorted contexts. In addition check predecessor-pair phases when the only forced consequence is an immediate ordinary successor, permitting special signs to change the state. Keep and report any surviving cases without seeking a letter key.

### Follow-up 10 — How much pooling is necessary?

Keep the anonymous X,P,C bounds of Follow-up 2, free phase and arbitrary specials. Compute necessary compatibility for all 511 nonempty subsets sharing a chart. For X fail if no triple of special signs keeps every shared-successor component ≤20. For P fail if for every triple there is a modular difference contradiction on consecutive ordinary r,s (including when p is special). For C require every rank except at most three in some clique of four pairwise alternating signs and at least 20 cliques. Use downward monotonicity of these tests and check the boundary with an independent representation. Report the minimum number of separate charts needed just to pass the tests, independently by partition and cover recursion. No attempt to find keys. Validate on 24 common-chart plants per rule. Singletons, all pairs and three natural groups of three are descriptive, no statistical selection.

### Follow-up 11 — Do punctuation resets matter?

The lag-pair minimum is only 21 under hold. For the 892 special triples surviving immediate ordinary successors, change special actions to arbitrary fixed additive shifts per special (64 possibilities), or a fixed reset per special (possibly different), while the phase after a letter may still be any function of p,r with p the physical predecessor. Reset free per panel, no initial constraint before the first letter. For additive shifts check difference consistency and exact capacity of four bins via independent modular propagation and component rotations. For resets after a special require all immediate ordinary successors of that special to share phase, test exact capacity. Compare also a common reset for every special. Report numbers of special triples passing, no key construction. These are structural checks on an expanded family, no alternate reading. Validate with 24 plants for each law.

For independent letter counters, allow arbitrary interruptions that restore a fixed starting phase per letter. Even discarding all later consistency constraints, the first observed rank per represented letter has to agree across panels. Test this necessary condition on all 4-sets and count rank coverage by two routes, with positive plants. Do not combine costs across assumptions.

### Follow-up 12 — Panel-specific X and common counter starts

All X singletons pass the pooled component check. Restore holding through specials and count possible special sets per panel. Also enforce that X has exactly five ranks mapping each input phase to each output phase (five values of x in each residue). For each used transition from one forced phase component to another count distinct sending ranks. More than five forces rejection, even if the two components eventually have the same phase. For each component the sum of ceilings of those counts divided by five over different **known distinct** destinations would need care because components may merge. Instead use the unconditional within-pair cap only. Compare the printed 80–82 set and all triples. Verify via independent edge and component routes on all triples, and with synthetic supplied charts. Any passing case is left anonymous.

The first-rank relaxation for C leaves many quartets. A nonleader rank needs an earlier leader on every panel using that rank. Count ranks without a possible leader. Also require an assignment of 60 followers to three slots per possible leader, relaxing the requirement that a follower cannot itself be a leader. Give 20 leaders plus three specials for the elementary source-count bound. Check the maximum number of followers by an independent matching and vertex-cover certificate. Additionally, with common resets triggered by a fixed subset of special signs, test the leader requirement inside every block. Enumerate one, two or three distinct reset labels without assigning the other special signs. Require ≤20+(3−number of reset labels) forced leaders among remaining ranks, verify by first-occurrence and running intersection. Report compatibility only. Check on 24 positive cases per reset count.

### Follow-up 13 — Distance to legal outputs, without choosing text

The direct canonical replay fixes the projected plaintext. Quantify a different question. Allow arbitrary text including punctuation, changing one wire rank at unit cost and keeping length. Impose no linguistic or no-double constraint. For X and P compute the **exact** minimum substitutions to reach a legal output by shortest paths over phase and preceding rank residue, starting from (0,66 mod 4). Verify by reverse dynamic programming on full ranks, with tiny exhaustive enumeration and all 24 Finnish positive and single-fault cases per rule. Do not recover minimizing strings. For C use a lower bound. On each letter's projected variant subsequence allow deletion or insertion for one unit, changing a variant for two units. Match a prefix of 01230123… of any length. A single physical rank substitution can repair at most two of those cost units across the letters, so round half the sum up per panel. Replay by independent sequence alignment and a finite automaton. Also record how many exact consecutive fragments (split at punctuation) would have been needed if free state resets were permitted immediately before any letter, for X and P with physical p preserved. No new significance test or key fitting.

For the common first-rank result, independently reproduce the matching bound for each nonempty panel subset via flow. Verify Hall deficiency using a concrete set of follower labels and its leader neighborhood for the full input, check positive controls including the 24 interrupted packets per reset count. Record how many panels at most can share even this necessary condition.

### Follow-up 14 — Close the distance gap for C

C alone has only a lower bound. Before running, fix a sharper keyless distance test on A and B. Keep the same unit substitutions, no doubles restriction imposed and no language constraints. Use exact integer slot prices (scale 4096) to upper-bound achievable matches. Grant each letter its own four-state path through all slots, either skipping or advancing once at a slot, earning a match only for the correct rank. Punctuation can earn a match on its slot too. Subtract the slot price for each use, add each nonnegative price back once. This relaxes slot capacity, so rounding the best dual score down bounds matches from above. Optimize the certificate for at most 4096 subgradient steps per panel with diminishing step size, retaining best prices. Verify prices by a second, reverse recurrence. No significance inference.

Independently lower-bound achievable matches by retaining a subset of positions. Between consecutive retained copies of a letter require the minimum number of filler uses to advance to the next retained phase, and likewise from initial zero to the first retained copy. These jobs need distinct nonretained slots in their open gaps. Check by earliest deadline and independent matching. Greedily grow feasible subsets in varying deterministic orders and improve by exchanges (at most 4096 starts per panel, seeds arm distanceA or distanceB). Keep only retained-position certificates, no repaired readings or keys. Compare on exhaustive length-three cases, 24 FI single errors per layout, and arbitrary tiny retained subsets. If bounds meet, report exact. If not, leave the optimum UNKNOWN within the proved interval. No extrapolation to recovery.

### Follow-up 15 — Certify the five remaining one-change gaps

A E2,W2,E3,E4 and B E5 each have adjacent bounds. Branch only on whether a position is retained. A kept cell is mandatory and unavailable to other letters. On a dropped cell any use is allowed but receives no match credit. Every solution of the target cardinality belongs to such a branch. At each node a new integer price upper bound below the target prunes, or interval matching on retained cells supplies a witness. Use scale 4096, at most 512 price steps per node, 15,000 nodes, 180 CPU seconds per case and 4,096 certificate leaves per case. Use source-independent branch choices from dual match disagreement. Validate independently by reverse DP at every certificate leaf and a binary tree coverage check or by matching a retained mask. Exercise tiny cases and artificial forced branches. Retain compact proofs, no variant assignments or repaired plaintexts. Caps or unverifiable proofs preserve the earlier interval as UNKNOWN.

### Follow-up 16 — Controls with the actual frame restrictions

The K controls required alphabet support only. Count how many also avoid equal wire neighbors including the 66 join. Since N conditions on this, add a stricter positive and negative control. For each of the six rules and each of 24 replicates independently draw one supported full-length FI extract per panel (same normalization, cycling replaced by the 9 exact lengths). Reject adjacent doubles including the head and require all 83 ranks in the packet including head. Use arm frame followed by the rule name, 1-based replicate. Limit 10,000 attempts per extract and 100 packets per replicate, leaving any missing cell unknown. Rotate one variant on each panel by a nonzero amount retaining full support and the no-double property across the packet. Decode and independently reconstruct all physical rows under the observed shapes for both. Require the exact clean letter stream and first-fault locations, all wrong variants rejected even though projected text is identical. Check the maximum run on the wrong and intact versions to distinguish the roles of the run and exactness requirements. No inferential tail or change to the Eye rule.

Follow-up 16 control note. The first AX replicate exhausted 100 packet attempts. Record any such missing cells and continue all other replicates without changing the sampler. Do not equate missing controls with counterexamples.

### Follow-up 17 — Can full-support controls exist?

The first capped control motivates a deterministic inventory check. Use all normalized Finnish extracts at the nine payload lengths. For each of six rules separately count admissible no-double crops including the 66 join, and inventory every reached rank before and after the adjacency filter. An absent rank even after adding the head is a proof of impossibility for this packet law. An individual rank in the union is only necessary. Verify by a separate encoding and direct replay of all relevant occurrences of any missing rank. Test 24 fresh packets per rule by choosing from admissible crops with preference for unseen ranks. Aim for all 83 ranks or all individually attainable ranks if the upper bound is lower. Use independent random choices among top-scoring windows from 128 candidates per length, half focused on G or Ö when available. Choose the lengths in random order. Try at most 512 packets per replicate, retain the first full union or the largest attained set. Check the same independent physical and variant controls even if the union is short, retaining the original rank chart. Arm cover followed by rule. Report this as a separate construction, no probability estimate and no change to capped cells.

### Follow-up 18 — Alternate certificate for AC on E2 only

The five-case search left E2 UNKNOWN at 43–44 after a 180-second cap. Preserve that result. Try a distinct way to generate a proof for this single residual interval. Replace the discrete path voting at a price vector by a forward/backward sum over all four-state paths, in log space at decreasing temperature. Optimize the smooth price objective with limited-memory quasi-Newton steps. Split on a position of high uncertainty in its match probability if needed. No floating-point score counts as evidence. Accept only the same independently verifiable exact integer upper-bound tree or a retained mask passing matching. Budget 180 CPU seconds, 1,000 proof leaves and 2,000 nodes, tiny complete reference checks first. If capped or inconclusive the original interval stands.

Follow-up 18 implementation correction. The first smooth search stopped on a forward/backward floating-point agreement assertion during line search, before producing a certificate. Clip all trial prices to [0,1], the same range already used by the integer checks. Keep the agreement assertion and subtract 30 seconds from the CPU cap to cover the interrupted attempt. No decision uses a floating-point score.

### Follow-up 19 — Minimal adjustment for a full counter control

The shortest four-G verse span is 156 normalized cells but 134 letters alone. Resolve the 82-rank ceiling for supplied-rule controls without adding text. Search all consecutive four-G spans in single runos and compute the minimum number of separator deletions necessary to fit any payload. A span with too many letters is impossible. For each of 24 new packets per C layout, require the E3 extract to reach that minimum, retain the original normalized form on all other panels, and seek all 83 ranks with no doubles including the head. Prefer previously selected full-union controls for the other panels, then sample from the same 24 packets independently by panel if needed. Cap at 4,096 attempts each. Use arm spliceA or spliceB, 1-based replicate. Check the original letter subsequence, deletion count and support, and independently replay all physical rows, first variant faults and full projected text. Record repeated reliance on any one span. This deliberately conditioned control leaves the 82-rank law unchanged.

### Follow-up 20 — A discrete test for the last AC uncertainty

Both price searches left E2 unresolved. The remaining gap to the putative 73 matches is only 812/4096 of one match in the saved root dual. Test a finite necessary condition that does not adjust prices or rerun the previous branch search. Enumerate retained subsets separately for each projected letter (plus each punctuation singleton). Each chosen retained subsequence needs specified numbers of intervening filler slots. Charge the cheapest eligible slots in its own open gaps, allowing other letters to reuse those slots. Its score is retained credit minus retained and filler prices. Keep only choices within the global spare 812 units of the letter's optimum. Require the exact sum of losses within the spare amount, and for partial combinations check interval-job feasibility, updating the price lower bound for shared fillers where practical. Branch by letter subset. Prove 43 with an explicit feasible retained mask or 44 by exhaustion with independent counting of viable cases. Maximum 5 million partial combinations or 180 CPU seconds per route. Tiny independent checks and agreement with the saved per-letter DP upper bound are required. If this leaves the one-cell ambiguity, retain UNKNOWN and stop distance work. This affects no primary comparison.

Implementation detail before combination search. A root count gave 6,368,525,066,000,147 independent retained-subset combinations under the price budget. All but the final slot have prices above 812. Any slot not needed by a retained position or minimal filler assignment pays its entire price from the spare. For each gap keep a superset of possible filler positions using its cheapest slots and at most the remaining slack. Propagate compulsory occupation, shared-slot conflicts and domain minima before branching. Validate against direct enumeration on tiny cases. If a positive mask is found, the independent matching test alone suffices.

</details>

## What was run

Run from the root with Python 3.9.6, standard library only. The literal experiment needs just `python3 -B scripts/work/W607/trial.py` followed by `python3 -B scripts/work/W607/audit.py`. For the complete sequence use `sh scripts/work/W607/reproduce.sh` (Apple clang 21, C++17, -O3, no assertion disabling). The wrapper lists the per-test calls in dependency order. I ran the stages individually. Use `python3 -B scripts/work/W607/verify.py` for the stored distance proofs without repeating the searches. CPU cutoffs can change branch progress on another machine. The recorded certificates are sufficient to check the reported bounds.

All paths below are relative to `scripts/work/W607/` and `results/work/W607/`. Companion C++ files have the same stem as their Python driver except runlag uses lag, rare uses both rare and rare_check, and broken reuses edits. Randomized C++ control selection draws a 64-bit seed from the stated Python RNG for mt19937_64. Rotor price and retention trials use 32 bits for mt19937. Follow-up 15 uses mt19937(607) for tie breaking. Chronology, fixes and all caps are in the protocols above. Stage times below are measured elapsed seconds rounded, excluding compilation. At most two single-thread jobs ran at once.

| Scope | Drivers in execution groups | Seconds in listed order |
|---|---|---|
| Literal and label check | trial, audit | 4.2, 14.8 |
| Anonymous states | bounds, runlag, states, contexts | 78.2, 53.5, 31.0, 41.5 |
| Source and boundary checks | verse, rare, edits, broken, breaks, neighbors | 39.6, 44.9, 12.8, 8.4, 1.2, 13.4 |
| Panel dependence and special signs | subsets, special, local, flow | 3.7, 115.3, 6.4, 54.7 |
| Distances | distance, rotor, branch, soft, discrete, verify | 8.3, 14.7, 255.9, 121.2, 152.7, 12.7 |
| Frame controls | frame, cover, splice | 80.8, 69.4, 6.3 |

The timing table covers completed driver invocations. It excludes development probes and compiler setup. A separate sizing probe counted near-optimal single-letter paths for the discrete check, with no case selection or decision from that count. The first SDK lookup was denied an external cache write. Builds used the direct compiler, explicit SDK and repository-local temp/cache thereafter. The final staged-budget check saw no staged files. Direct size checks passed on all 25 result files, 861,176 bytes total and 646,959 largest. Local executables were removed after use.

## Results

### Literal reading

The nine body lengths sum to 1,027 including nine fixed heads. I initially misstated this total as the payload length. The calculations use the correct **1,018** payload ranks throughout. Lengths are 97, 101, 116, 100, 135, 122, 117, 118, 112. Both projections have 983 letters, 14 spaces, 14 commas and seven periods. The reduced alphabet is `AEGHIJKLMNOPRSTUVYÄÖ`.

I read both projections in full and the complete strongest packet under each null. A opens with `ERUHÄLKUOYVUMH` or `ERÄS`. B opens with `JMGSUNIEGOKGRT` or `JNUT`. Even the Finnish-looking A opening of W2 continues `ERÄSYPMAOUKRR MKSUPHJHRSMKNHTSJGGUH`. Neither projection sustains Finnish clauses on two panels or continues a reading on a third. No null supplies such a reading either. [All 18 actual strings and the N winner](../../results/work/W607/readings.txt) are delimited to preserve boundary spaces. The [R winner](../../results/work/W607/audit.json) is under `text`.

| Rule | Correct / 983 | First fault, payload index from 0 | Longest | Changed ranks on canonical replay | Changed individual eyes |
|---|---:|---|---:|---:|---:|
| AX | 240 | 0 all | 4 | 743 | 1,051 |
| AP | 231 | 0 all | 4 | 742 | 1,065 |
| AC | 258 | 0 all | 6 | 725 | 1,027 |
| BX | 282 | 3 on E1,W1,E2 and 2 elsewhere | 6 | 701 | 1,348 |
| BP | 242 | 1 all | 4 | 741 | 1,396 |
| BC | 249 | 1 all | 4 | 734 | 1,381 |

The first payload rank is 5. A reads variant 1 instead of zero. B starts correctly, then P expects 3 and C expects 0 where both see 2. BX lasts slightly longer. P checks using the observed predecessor and re-encodes using the regenerated one. A fault can therefore change later predictions, explaining the difference between the fault count and replay distance. Unrestricted reassembly, which keeps the observed variants as extra input, reconstructs all 3,108 physical eyes including raw index zero and the heads. Canonical reconstruction fails on all 54 rule-panel combinations. Independent scatter and direct CSV string interleaving agree on every distance.

AC gives `VUERLH` at E2 [48,54), BX gives `PERJAE` at E5 [95,101). The six-rule maximum already includes all panels and starts. In N the counts at lengths 4 through 9 are 6, 71, 80, 32, 9, 1. The inclusive tail is 123/200. N107 AX has nine at E1 [12,21), `ARRRLÄMLÄ`. R gives 573/1,000, with R727 BX reaching ten at W2 [71,81), `EYÖLEPYGLR`. Neither comparison passes Holm. The independent replay agrees on every N maximum and winning rule. An exact common update would be mandatory even with a long run.

### Source and control audit

PG7000 has 450,747 alphabetic verse characters over 50 runos. All 20 included letters occur. B, C, D, F, Q, W, X, Z and Å each occur **0/450,747** times. No other alphabetic character occurs. The runo headings have 39 D among 845 letters (4.62%). The Finnish introductory segment following “Kalevala 1849” has seven D and two F among 967 letters (0.93% excluded). These counts explain why the qualification in CHECK_2253 matters.

Every rank round-tripped in each layout with supplied variants. Every rule passed 24 full-length Finnish extracts and the 24 supplementary English spans, plus all one-variant corruptions (288 clean and 288 damaged trials across the two languages). A corruption keeps every projected character but fails at its own position. These controls reuse the same 24 spans per language across rules. FI extracts join alphabetic runs by one space, retaining a comma or period directly following a run. EN spans use letters only. The no-double counts among the initial 24 FI crops were 1, 8, 24, 1, 10, 24 in AX AP AC BX BP BC order.

**Follow-ups 16, 17 and 19.** The extra unconditioned sampler filled 0/24 full-support packets per rule within its limits. All 144 attempts are uncredited. The exhaustive census below covers 4,780,246 windows per rule. It counts every length separately including overlapping windows, testing the head join too.

| Rule | Legal windows | Ranks missing from union with head | Packets achieving union |
|---|---:|---|---:|
| AX | 1,073,396 | none | 24/24 |
| AP | 2,092,892 | none | 24/24 |
| AC | 4,780,246 | 11 | 24/24 |
| BX | 1,073,396 | none | 24/24 |
| BP | 2,125,788 | none | 24/24 |
| BC | 4,780,246 | 62 | 24/24 |

Two encoders agree on every cell. Each inventory-directed packet used nine real extracts without a double. I changed one variant per panel with the support and no-double conditions preserved. All 1,296 clean panels and 1,296 damaged versions passed the respective projection, fault and physical replay checks. This controls the mechanics, with no inference about sampling probabilities. The capped sampler provides no paired run-length comparison. The replacement controls test mechanics and rank coverage only.

Both missing ranks encode the fourth G. The shortest four-G span occupies 156 normalized cells, above the 135 maximum. Its 134 letters alone fit. Only runo 46 [10566,10722) in normalized coordinates reaches the minimum 21 separator deletions for E3. The separate controls using that span reach 83/83 in 24/24 packets for each C layout and detect every damaged panel, with 1–9 attempts. All 48 depend on the same rare span. These controls preserve the letters and deliberately alter the separator law. None changes the primary trial or credits the capped sampler.

### Follow-ups 2, 3, 7 and 9–13 — Unknown rank order

These are necessary conditions. No stage turned an unnamed partition into a key. The 80 letter ranks each have one fixed phase and every phase has 20 ranks. These arguments therefore allow arbitrary letter order and independent permutations of the four variants within each letter.

**X.** A repeated ordinary rank determines the next phase. Link two immediate ordinary successors of the same ordinary predecessor, then take connected components. All linked ranks must have one phase. Of the 91,881 choices of three special signs, 91,801 force 80 ranks together and 80 force 79. Capacity is 20. This excludes every update where the next phase is a function of the emitted ordinary rank, even with arbitrary changes at specials. The component calculation was repeated as a bipartite graph traversal.

**P.** For consecutive ranks p,r,s with ordinary r,s the difference of the phases of s and r is 1+p mod 4. Four short cycles suffice for the standard P rule. In each row below, add the signed differences. The endpoints cancel and the sum must be zero.

| Signed (p,r,s) triples in the wire | Actual sum mod 4 |
|---|---:|
| −(3,36,5) −(17,5,36) | 2 |
| −(11,66,62) +(70,66,62) | 3 |
| +(34,75,54) −(49,75,54) | 1 |
| +(29,24,61) +(24,61,42) +(63,42,24) | 3 |

The four sets of ranks are disjoint, so three specials cannot invalidate all four witnesses. [bounds.json](../../results/work/W607/bounds.json) contains panel, middle index and direction for each edge, and analogous witnesses for all 15 nonzero coefficient pairs in a+bp mod 4. The zero update fails the X capacity bound.

Even with an arbitrary phase-transition table per p, ignoring every triple touching a special, equal middle phases under the same p force equal successor phases. Forward closure puts 79 ranks together for 316 special triples and 80 for the other 91,565. For bijective tables the corresponding counts are 82 and 91,799. Independent class recoloring agrees with the union algorithm. This closes the arbitrary-table variant under the stated phase interpretation.

**Allowing the exact pair p,r to choose the next phase** is more flexible. The following counts are special triples passing the size bound, with arbitrary starts. They do not measure Finnish readability.

| Included implications | Smallest forced maximum component | Passes / 91,881 |
|---|---:|---:|
| Only triples of consecutive ordinary payload ranks | 8 | 7,692 |
| Immediate ordinary successor, p may also be special or the head | 12 | 892 |
| Hold over specials to the next ordinary successor, physical p | 21 | 0 |
| Same hold, preceding ordinary p or head | 21 | 0 |

Neither hold row reaches bin packing, even before imposing a shared starting phase. Among the 892 immediate cases, resetting at specials works for zero triples with a common reset and zero with separate resets. Of 57,088 assignments of additive shifts to those specials, 48,559 contradict a modular difference, 8,105 fail capacity, and 424 assignments over 69 special triples pass. Independent offset propagation and rotation packing agree. This last result leaves a **different** punctuation rule open with an arbitrary pair-dependent update. It does not rescue P.

**C.** Project onto each of 3,403 rank pairs. Any two variants on one rotating letter must alternate inside each panel even with arbitrary initial phase. Only six pairs alternate across nine. There are no compatible quartets. Dropping order and checking only per-panel frequencies within one gives 113 pairs, nine quartets and 64 ranks in none. The full projection and prefix-discrepancy computations agree.

Across all 1,837,620 four-sets, a shared deterministic next variant with free initial states gives no quartet. Allowing a different function on each panel leaves 166 possible quartets but 37 ranks in none. Requiring a common starting rank in addition leaves one quartet and 79 uncovered ranks. Independent panel rotations give zero even with free starts.

The first use alone gives a short, stronger explanation for fixed starts. Every letter has one first rank and three followers. Each follower needs its first rank earlier on every panel using the follower. Individually, 205,791 quartets agree on their first rank and cover all ranks. Jointly the chart needs 60 distinct followers. A set of 67 potential followers has only eight possible earlier leaders in total, ranks 5, 29, 47, 48, 49, 54, 60 and 75. They can support at most 24 followers. Even granting all 16 remaining ranks as followers gives **40 at most**. Matching reaches 40 under this relaxation. See the [explicit cut and subset sizes](../../results/work/W607/flow.json). This proof allows unrestricted later choices. It requires the same first form for a given letter across panels.

Only one rank has no possible leader before considering resets. With one, two or three reset labels, the minimum numbers of forced leaders among the remaining ranks are 24, 48, 67, above allowances 22, 21, 20. Checking the simpler follower capacity on subsets, 9, 36, 84, 126, 110, 49, 6, 0, 0 subsets pass by increasing size. No eight panels can share even that relaxation.

**Panel dependence.** Over all 511 nonempty subsets, using the original anonymous tests with free initial phases, P and C already fail per singleton. X passes only the nine singletons, so even this necessary immediate-successor test needs nine charts. Restoring hold for X and limiting each input/output phase pair to five distinct sending ranks leaves the following numbers of special triples per panel.

| E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 67,553 | 2,179 | 0 | 91,589 | 0 | 1,756 | 185 | 3,876 | 11,650 |

With specials fixed at 80–82, only W2 passes the last necessary test. E2 fails on the transition cap, E3 on size alone. Thus the literal X update cannot cover all nine even with panel-specific charts. The phase proofs concern a single phase visible through the chart. They allow no additional hidden state.

Positive checks passed for the 72 basic chart plants, 72 lag-table plants, 240 pair/counter packets, 72 subset packets, 96 special-action packets and 120 panel/reset packets. The flow check also passed on the 96 reset controls. Lag tests included three forced violations and exhaustive two-color checks on 120 small instances. These are construction checks, with no frequency interpretation.

### Follow-ups 4–6, 8 and 9 — Verse with free variants

**Fixed projections.** For each layout the census covers 4,008,023 letters-only windows summed over the nine projected panel lengths. Even after arbitrary reordering, minimum letter substitutions to a same-length window in one runo are 19,25,27,25,24,27,24,18,24 for A and 19,20,22,20,28,24,28,23,23 for B. Totals are 213 and 207. The proof pairs the maximum possible number of equal letters by their counts and checks half the absolute histogram difference independently.

**Free common chart, ordered text.** Every one of the 221 Gs in the verse follows N. At the start of a clipped passage the preceding N need not be present. Ignore all first payload cells. Every other G must then have an immediate wire predecessor in the four N ranks or the three punctuation ranks. Even a clipped first G preceded only by punctuation satisfies this condition. Every possible quartet actually has at least **15** distinct predecessors, with at least eight incoming occurrences outside its seven most frequent predecessors. No choice of G ranks suffices. This argument also applies to other ordered sources obeying the same G convention. Internal breaks could excuse one offending position each.

The initial looser bound allowing one exception per panel left 81 individually eligible ranks, 29 quartets, one of them also passing G counts. The direct spelling check removes the clipping allowance after accounting for the edge and punctuation. Independent frequency and position calculations give these minimum excess counts when each letter may have up to k different letter neighbors plus three specials.

| k | One quartet, predecessor / successor | All 20, predecessor / successor |
|---|---:|---:|
| 1 | 8 / 8 | 233 / 238 |
| 2 | 4 / 4 | 149 / 155 |
| 3 | 0 / 0 | 69 / 75 |
| 4 | 0 / 0 | 15 / 16 |

For the last column take each rank's minimum cost over quartets containing it, sum the 80 smallest costs and round up after dividing by four. This grants different neighbor sets per letter. The all-letter bound applies only if that restriction holds for every letter. All 96 local-context controls passed.

**Even after arbitrary transposition.** Each payload's letter count is at most its length. Shorter within-runo spans can be extended for upper counts since the shortest runo has 4,658 letters. The marginal scan covered 4,006,273 windows. Testing every rare-letter prefix separately failed to exclude any panel subset for minimum multiplicities one to four. Keeping G and Ö together resolves the four-variant case.

* A four-rank group has at least 19 occurrences across the nine payloads. An eight-rank group has at least 45. Across the nine windows, at least 19 Gs permit at most 24 Ös at exactly 19 Gs, and increasing G only reduces the largest possible combined count from 43. The joint downward envelope is in [rare.json](../../results/work/W607/rare.json). Its pooled edit deficit is one because reducing G to 18 can allow 26 Ös.
* Checking panels separately, seven four-sets pass the G ceilings and 471,999 pass the Ö ceilings. **Zero disjoint pairs** meet the joint panel bounds. Counting shortages in the downward sets gives an exact minimum of five substitutions for this relaxed two-letter condition, attained by 21 anonymous group pairs. That is a lower bound for full readings. For source indels, extending a shorter original span costs nothing in the bound. If it was longer than n, trimming to n loses at most one useful letter per trimmed cell, chargeable to the net deletions. Insertions or substitutions each add at most one needed letter.
* One extra fragment in a panel removes the pooled contradiction. The separate minima when breaking just one panel are 4,4,4,3,4,3,4,3,3. Zero-cost counts for at most zero, one or two broken panels are all zero. With three broken panels, 14 ordered group pairs pass over seven triples of panels. All-broken also passes. [breaks.json](../../results/work/W607/breaks.json) gives the masks using bit zero for E1. Each broken panel uses two independent spans from one runo, allowing reuse. A pass establishes no spelling, alignment or plaintext.

These counts were checked with independent prefix/position indices and direct slices, envelope convolutions, full-group and partial-group enumeration, 24 planted histogram packets, 24 rare-context controls with out-of-range variants of the counts, 24 small exhaustive distance cases and 24 positive zero-cost packets.


### Follow-ups 13–15, 18 and 20 — Distance from the six rules

The physical replay above keeps every projected character. Here the question is how much wire would need to change **even with completely free replacement text**. A change costs one rank, including changes to or from punctuation. Head and length are fixed, ranks may repeat, and every panel starts from zero. The distances also lower-bound any stricter subset of these legal outputs.

| Rule | Minimum substitutions out of 1,018 | Letter fragments with free phase resets |
|---|---:|---:|
| AX | 433 | 744 |
| AP | 405 | 745 |
| AC | 382–383 | — |
| BX | 416 | 745 |
| BP | 367 | 748 |
| BC | 380 | — |

For X and P the forward recurrence tracks phase and previous emitted rank mod 4, charging a mismatch on every transition. A backward calculation tracks the entire previous rank. The fragment column instead keeps the actual letters and restarts wherever the next observed phase disagrees with the one implied by the previous ordinary rank. P still uses its actual predecessor. Each punctuation ends a fragment.

For C the first edit relaxation gave lower bounds of 336 and 332. Integer slot prices gave stronger certificates. At each slot the sum of letters' and punctuation's uses in a legal encoding is one. Giving each letter its own independent path, subtracting its use charges and adding the total slot prices once can only increase the best match count. A retained rank needs intervening occurrences of its letter to advance the counter from the preceding retained variant. Each such occurrence must fit in an unretained slot of that interval. Assigning the jobs to distinct slots certifies the retained mask, since remaining slots can use punctuation. No invented plaintext needs to be selected.

* The first pass bounded A at 380–384 changes and B at 380–381. In 13 of 18 panel-layout cases the two certificates already agreed. Tiny enumerations checked 23³ possible streams on length-three cases. All 48 Finnish single-variant faults in C were exactly one change from legality.
* The first branching run established AC on W2 at 31 and E3 at 58 by 1,259 and five proof leaves respectively. Retained-position witnesses established AC on E4 at 46 and BC on E5 at 41. E2 AC stopped after 6,678 nodes at 180.004 CPU seconds, with 43–44 still possible. The separate smooth attempt reached its 2,000-node limit (115.493 CPU seconds) without a certificate. No credit for either cap.
* The saved [price and retention bounds](../../results/work/W607/rotor.json) and [branch trees](../../results/work/W607/branch.json) replay independently in verify.py, using forward integer bounds at each leaf, checking both children of every split and testing masks by bipartite matching.
* For E2 AC, retaining 73 matches requires that all the per-letter price losses and unused slot prices fit inside 812 units of 1/4096. Enumerating retained subsets independently and summing by cost left 6,368,525,066,000,147 combinations before enforcing slot conflicts. A direct discrete combination check passed 64 tiny references, then capped at five million partial nodes (127.953 CPU seconds). Its empty mask in [discrete.json](../../results/work/W607/discrete.json) is a cap sentinel. E2 AC remains **UNKNOWN between 43 and 44 changes**. Either answer leaves BP uniquely closest among the six.

## Limits

This is a Tier 1 negative for W607. The two projections are fixed and the full exact variant rule fails early, independently of any run length, source match or subjective reading. The 367-change minimum is 36.05% of payload positions. It is a distance to the nearest legal wire under the six literal rules, with no readability condition. No estimate of natural transcription-error rates follows.

The chart bounds assume one rank per letter-variant cell with no additional hidden state. The K bounds depend on this edition, the indicated cuts and, for the histogram arguments, a common chart. A different edition, variable multiplicities, different update dependencies, or more fragmented text is outside those proofs. The exploratory extensions supply deterministic necessary conditions, with no new statistical claim. All nine panels were already public. The unconditioned full-support sampler and the remaining AC optimization gap receive no exclusion credit from their caps. No unknown-key fit, gate, download, software installation, commit or push.

The item ends here because all six predictions have been checked, independently replayed and falsified on each panel. The free-chart arguments test the principal alternative explanation for those failures. Further refinement of one distance by a single cell cannot change the nearest rule or any pass decision. Selecting a new variant law or trying to recover one would require separate work.

## Next

No further literal trials on these six rules. If a separate proposal independently specifies another four-variant mechanism, the rank-neighbor and first-use checks cost seconds to about a minute on this machine and can be applied before attempting any recovery.

WORK_SUMMARY id=W607 verdict=NOTHING readable=no gate=none eye_data=yes minutes=48
