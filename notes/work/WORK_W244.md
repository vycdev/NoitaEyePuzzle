# W244 — Bound finite first-return extinction after a transposition fork (Codex worker, GPT-6.2 Sol, 2026-12-04 04:16:41–04:34:34 UTC)

## Result

The proposed `2N−1` bound holds. The exact finite maximum is lag 8 on five sites and lag 11 at every admissible size from six sites up.
The proof counts the differing-site pairs that can keep a shared suffix alive. Independent physical replay verifies both boundary cases and a connected family that attains lag 11 as sites are added.
The bounded sweeps found eight lag-11 keys at N7 and three at N8. Exact counts and certified witnesses establish that lag 11 also occurs at N9 and N10, where the samples missed it.
The result applies to supplied synthetic keys under the declared three-reader action law. The Eyes and the owner recovery gate were unused.

## Test as fixed before running

Recorded at 2026-12-04 04:17:47 UTC. The targeted ledger and map check led to the step 590 audit and W225. W225 already exhausts N5, exhausts the transposition subfamily at N6, and proves `3N−5`; its open question is the uniform `2N−1` bound. Replay the two saved maxima as controls, then constrain the successive live edges and test new keys. [W225](WORK_W225.md) · [I2242-26 audit](../check/CHECK_2242.md) · [Step 590](../STATIONARY_A3_FIRST_RETURN_REPLICATION_20261030.md)

- Synthetic only. Use the fixed readers `(0,2,4)`, emit before update, reset to the identity and fork on `(0,1)`. Action rows `U_c` are permutations taking a new slot to its old slot. The no-double condition is `U_c⁻¹(r_c)` outside the reader set. Use `U_1=U_0∘τ` for one site transposition `τ`, and permit every shared suffix letter at every step. Lag 1 is the first shared emission. Terminal return lag is one more than the maximum number of live mismatch edges if the reachable graph is acyclic. A reachable cycle allows unbounded survival even if some prefixes return.
- Derive the exact two-site law, replay the W225 agreement-mask route and physical card movement, then bound a simple path by counting the sites that can occur after reader-incident edges. Check the W225 bound on the two historical maxima and every finite new case. General proof requires a bound valid for all legal keys and deck sizes in this reader convention. A refutation requires a legal finite witness above `2N−1`, a longest suffix and a complete independently constructed topological upper bound on its reachable graph, with physical no-double and emission replay. Finite tests alone leave the general claim open.
- Replay the saved N5 and N6 maxima, expecting terminal lags 8 and 11. Use W225's N7 outside-only transposition control for immediate extinction, N7 rotation control for unbounded survival with no possible return, and all three saved late-first-return controls for unbounded survival despite first returns at lags 5, 6 and 7. Check a stem and loop by comparing physical agreement supports at their endpoints and replaying two laps. For late controls, use the general physical agreement graph because they are outside the transposition subfamily.
- Enumerate all `6³=216` combinations inserting new site 6 into one directed edge per action of the recorded N6 maximum. Inserting in a row replaces the edge `s→U_c(s)` by `s→6→U_c(s)`. Check all three permutations, no-double legality and a single transposition in the fixed fork pair. Retain every legal combination. Also stream exactly 24,000 accepted keys per size `N=7,8,9,10`, cycling W225's lexicographically sorted seven orbit representatives, with `random.Random(24420261204 + N)`. For each fixed transposition, repeatedly draw a uniformly shuffled `U_0` until both `U_0` and its forced partner are legal. Draw `U_2` independently by rejection from uniformly shuffled permutations. Sample with replacement and count duplicate keys. Record attempts, fork-type counts, distributions, and a digest over the ordered keys and horizons. Use one process and at most 1,200 CPU seconds across the two sweeps and their inline verification. A cap leaves its uncompleted scope UNKNOWN.
- Compare the pair-route terminal lag and reachable support against an independent full-deck route for all retained insertion cases, the first 32 streamed cases at each size, each finite maximum representative, one streamed cycle per size if present, and every proposed counterexample. Verify every edge of selected graph certificates, including return edges, after emitting and moving physical cards. For cyclic keys retain the stem and loop; for finite keys retain the longest prefix, append all three possible terminal letters and verify their emissions. Keep all sampled distributions descriptive.

## What was run

Python 3.9.6 on PATH ran with `-B`. The primary graph consumes W225's sink-peeling routine, and the independent verifier builds the reachable graph with explicit card movement and ranks it by forward topological order. Archived W225 controls also ran through the agreement-mask layer recurrence. All action words and key rows in the receipts are synthetic. [Pair graph and physical verifier](../../scripts/work/W244/graph.py) · [Main runner](../../scripts/work/W244/run.py)

| Stage | UTC on 2026-12-04 | CPU seconds | Coverage |
|---|---|---:|---|
| Primary freeze and run | 04:20:28 | 11.536 | W225 controls, 216 insertions, 96,000 accepted keys |
| Exact quotient | 04:24:42 | 1.268 | 189,464 partial-row pairs in 1,532 count cells |
| Direct comparison receipt | 04:25:47 | 0.840 | 30,460,896 canonical keys at N5–N7, 21 orbit histograms |
| Lag-11 templates | 04:28:08 | 0.561 | 288 candidate cuts across four roots, 720 concrete minimum-size keys physically checked |
| Cycles and connected construction | 04:30:53 | 0.991 | 56 unbounded-count cells, 43 connected sizes |

The first quotient-freeze command stopped at an import-path collision with W225's `run.py`. The corrected runner names its input paths directly. The failed command produced no freeze or outcome and the fixed protocol governed the completed run. The two exact counting processes ran concurrently. Other science stages ran one at a time. [Primary freeze](../../results/work/W244/FREEZE.json) · [Quotient freeze](../../results/work/W244/QUOTIENT_FREEZE.json) · [Template freeze](../../results/work/W244/TEMPLATES_FREEZE.json) · [Cycle freeze](../../results/work/W244/LASSOS_FREEZE.json)

For a fresh build, run `scripts/work/W244/run.py` with `freeze` and `run`, `quotient.py` with `freeze`, `count` and `compare`, and `templates.py` and `lassos.py` with `freeze` and `run`. Supply a start from `date -u '+%Y-%m-%dT%H:%M:%SZ'` to each stage. Between quotient `count` and `compare`, generate the direct replay in `generated/work_W244/` using the following commands. The compact replay receipt embeds the raw histograms and their hash. [Quotient](../../scripts/work/W244/quotient.py) · [Direct enumerator](../../scripts/work/W244/direct.cpp) · [Template check](../../scripts/work/W244/templates.py) · [Cyclic and connected checks](../../scripts/work/W244/lassos.py)

```sh
clang++ -std=c++17 -O3 -Wall -Wextra -Wpedantic scripts/work/W244/direct.cpp -o generated/work_W244/direct
(ulimit -t 300 && /usr/bin/time -p generated/work_W244/direct > generated/work_W244/direct.json) 2> generated/work_W244/direct_cpu.txt
```

## Results

### Edge law and sharp bound

Write `p_c = U_c⁻¹` and `b_c = p_c(r_c)`. If the two decks before a shared letter differ exactly on the pair `D`, reading letter `c` returns precisely when `r_c` is outside `D`. Otherwise both decks undergo the same update. A destination `s` disagrees exactly when its source `U_c(s)` disagreed, so the next support is `p_c(D)`. The initial support is the pair of transposed sites because `U_1 = U_0∘τ`. Legality puts every `b_c` outside the reader set `R`.

Every live edge therefore takes one of the two differing sites, the selected reader `r_c`, to the outside exit `b_c`. Its target contains at most one reader. A target that can continue has the form `{r_d,b_c}`. For the set of distinct exits `B={b_0,b_1,b_2}` there are at most `3|B|` such states. Any acyclic path has at most `1+3|B|` live edge sources, allowing one exceptional initial pair. A longest path must end at a support with no reader, where all three next letters return. Its terminal lag is one more than its number of live edges. In particular,

\[
L \le 3|B|+2 \le \min(3N-7,11) \le 2N-1 \qquad (N\ge 5).
\]

This also verifies W225's coarser `3N−5` bound. At N5, the replayed maximum under the normalized fixed fork has rows `(1,2,3,0,4)`, `(1,2,4,0,3)`, `(0,3,2,4,1)` and reaches lag 8. At N6, W225's original longest surviving word `2110012022` has three returns on its next letter, at lag 11. Fixing every added outside site in all rows preserves this path and proves sharpness for every N≥6. The connected construction below also attains the bound. [Physical maxima and W225 comparison](../../results/work/W244/CONTROLS.json)

### Prescribed experiments

The W225 outside-only transposition returned at lag 1 for every suffix letter. The rotation control had no possible return. The three historical late-return controls had first possible returns at lags 5, 6 and 7, with reachable live loops. The latter four controls use the general agreement graph. In a transposition fork at least one of the three letters returns at lag 1, even when other paths live indefinitely. [Controls and physical traces](../../results/work/W244/CONTROLS.json)

All 216 insertion combinations met the no-double condition. Forty-eight preserved a single-transposition fork, all were finite, and every retained graph agreed with the physical route. Three reached lag 11, using insertion edges at source slots `(4,2,5)`, `(5,5,1)`, and `(5,5,3)` in the three rows. [Insertion audit](../../results/work/W244/INSERTION.json)

| Sites | Accepted | Fork row proposals | Third row proposals | Duplicate draws | Cyclic | Sampled finite maximum | Lag-11 draws |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 | 24,000 | 81,145 | 41,643 | 9 | 1,755 | 11 | 8 |
| 8 | 24,000 | 65,895 | 38,198 | 0 | 965 | 11 | 3 |
| 9 | 24,000 | 57,039 | 35,874 | 0 | 627 | 9 | 0 |
| 10 | 24,000 | 50,822 | 34,496 | 0 | 363 | 10 | 0 |

The first 32 keys per size, improving finite maxima and the first cycle at each size agreed with the physical route. No key exceeded either upper bound. The exact conditional stream law yields expected lag-11 counts of 8.79, 3.02, 1.20 and 0.53 at these sizes under the declared orbit schedule. [N7 stream](../../results/work/W244/STREAM_N7.json) · [N8 stream](../../results/work/W244/STREAM_N8.json) · [N9 stream](../../results/work/W244/STREAM_N9.json) · [N10 stream](../../results/work/W244/STREAM_N10.json)

### Exact fork-type maxima

For the partial-row count, the distinguished outputs retain every possible reader hit and every value whose literal identity is required by the fork or by an exit. Any other output is outside the readers and unaffected by the swap in the tied row. Thus its identity only matters for injectivity. Canonicalizing the named outside sites gives a falling factorial for their assignments to actual sites. A row with `s` distinguished outputs, `w` anonymous outputs and `d` assigned inputs contributes `(N−s)_w (N−d)!`, using falling factorial notation for the first factor. The second row is forced by the first. For a fixed fork, the independently counted total number of keys is `[m(m−1)+I] (N−2)! · m (N−1)!`, where `m=N−3` and `I` is 1 on a reader–outside fork and 0 otherwise. All exact histograms meet those totals. Direct permutation enumeration independently matched all seven orbit histograms at N5, N6 and N7, including W225's N6 labelled histogram. Every projection type is realizable by N11. The earliest-size receipts and fixed-site extensions certify the maxima for all sizes. [Exact quotient and conditional maximum certificates](../../results/work/W244/QUOTIENT.json) · [Independent direct replay](../../results/work/W244/DIRECT_REPLAY.json)

| Initial transposed sites | Max N5 | Max N6 | Max N≥7 |
|---|---:|---:|---:|
| Both outside | 1 | 1 | 1 |
| `r_0,r_1` | 2 | 2 | 2 |
| `r_0,r_2` or `r_1,r_2` | 8 | 11 | 11 |
| `r_0` or `r_1` with an outside site | 7 | 9 | 11 |
| `r_2` with an outside site | 5 | 9 | 10 |

Across all labelled transpositions there are 432 lag-11 keys at N6, 11,520 at N7, 357,120 at N8, 14,515,200 at N9 and 769,305,600 at N10. The count takes all transposition placements at the fixed letter fork. The random sweep instead used nearly equal counts per canonical orbit. [Labelled and per-orbit counts](../../results/work/W244/QUOTIENT.json)

### Why exactly these forks attain lag 11

Lag 11 needs three distinct exits and all nine singleton states `(c,d)`, with active reader `c` and outside site `b_d`. It needs an initial support outside those nine, either a reader pair or a reader with an unanchored outside site. The initial letter `i` and the nine subsequent active letters form a path traversing each ordered adjacent pair once. The complete directed graph on three letter labels has equal indegree and outdegree, so the last active letter is again `i`. The singleton edge missing at that last state is in row `i`. All other singleton edges lead to another singleton. The row at the root has used the missing reader output on the root partner. Restoring that output at the missing singleton edge gives a permutation on the nine states, `(c,d)→(σ_c(d),c)`. Its cut must be on a nine-cycle, since the path visits all nine states.

If the root starts with letter 2, both tied inverse rows map all exits onto the readers, so the transposition must preserve the reader set. The root must therefore pair `r_2` with `r_0` or `r_1`. If the root starts with letter 0 or 1, one tied inverse row maps all exits onto readers and the other misses one reader, so the swap crosses the reader set. It swaps that active reader with an unanchored outside site, and the two completed row maps on the exits are identical. In either case these conditions suffice when the restored permutation has a nine-cycle and the cut is transferred to the legal root edge.

The template check enumerated 18 cuts per permitted reader pair and four per permitted reader–outside root. For a fixed reader pair the number is `18 (m)_3 (m−1) [(N−5)!]²` for N≥6. For a fixed reader–outside root it is `4 (m−1)_3 (N−6)! (N−4)!` for N≥7. In the first count, the additional `m−1` choices are for the transferred edge's outside output, distinct from `b_2`; in the second count the forced outside output is the fork's outside site. All 720 concrete minimum-size keys were physically replayed. Four smaller-cycle controls gave shorter finite horizons and the invalid transfer failed injectivity. The formulas matched 56 exact count cells. [Lag-11 templates and controls](../../results/work/W244/TEMPLATES.json)

### Cyclic and connected controls

With distinct exits a singleton target determines the letter that produced its outside endpoint. A permutation then gives at most one predecessor, including any initial edge. A reachable cycle must therefore start at the fork. A nine-cycle would require both tied rows to send all exits to readers. This is impossible for a starting singleton, which has a reader–outside transposition. Thus the greatest possible period is eight. With fewer distinct exits, a cycle has at most `3|B|` states and the stem plus period is at most `3|B|+1`. The exact quotient and physical replay attained period eight on N6 with empty stem and loop `02211201`. They attained stem length six on N5 with stem `020011` and loop `2`. Hence the sharp maximum time to the first repeated support on a cyclic path is eight live edges. The corresponding physical cards can change over repeated laps while the support and mismatch status repeat. [Cycle certificates and exact unbounded counts](../../results/work/W244/LASSOS.json)

The N6 lag-11 witness has `U_1` as a single six-cycle. Inserting a fresh site on the incoming arrows to site 4 in `U_0,U_1` preserves their swap and their inverse rows on the exits. In the reader-pair root, the extra live branch under letter 1 still leads straight to an outside-only support. Inserting on the incoming arrow to site 0 in `U_2` changes an inverse readout unused along the surviving path. Each insertion preserves the nonterminal graph and adds one site to the cycle of `U_1`. Induction gives a connected sharp family for every N≥6. The 43 physical replays through N48 all reached lag 11 with the same longest survivor `2110012022`. [Connected family certificate](../../results/work/W244/LASSOS.json)

## Follow-up 1 — Exact counts by fork type and reader exits

Fixed at 2026-12-04 04:21:52 UTC. The main proof gives a constant cap and the sweep reaches it at N7 and N8, while larger samples miss the cap. Count the exact menu by enumerating partial inverse rows instead of sampling more keys. This will determine the sharp finite lag conditional on fork type and the number of distinct reader exits, and test whether the absent sampled maxima are truly absent.

- Let `b_c=U_c⁻¹(r_c)`. For each of the three reader-reader and three reader-outside fork classes, enumerate every equality pattern of the outside sites among `(b_0,b_1,b_2)` and the one outside endpoint of the fork when present. Fix that endpoint as the first outside site in reader-outside menus. The outside-outside class returns at lag 1 for every key. Retain all legal row restrictions on the outside exits, the fork endpoints, and each row's own reader inputs. The first inverse row also includes `r_1` because the second is `τ∘U_0⁻¹`. Record reader outputs, the fork endpoints and the two forced outputs for that first row, and reader outputs plus the forced exit for the third row. Each other output is an anonymous outside value, with injectivity enforced by counting ordered distinct assignments from the unused anonymous pool. Extension of each partial inverse row to a permutation contributes one factorial on its remaining sites.
- Count all seven canonical distributions for N5–N12, also aggregating over labelled fork locations. Check every count against the independently derived total number of legal keys per orbit. Require identical complete per-orbit lag histograms against direct permutation enumeration at N5, N6 and N7, and exact agreement with W225's labelled N6 total and summary. Keep the synthetic W225 controls unchanged. Verify that every concrete representative used for a conditional maximum attains the claimed lag by independent topology and physical replay. An exact quotient disagreement leaves affected exact counts unqualified. A missing sampled maximum may be called present only if a positive exact count and a replayed witness agree. CPU caps are 420 seconds for the quotient and 300 seconds for the independent direct enumeration.

## Limits

The bound quantifies over fixed legal permutations, three distinct readers, a single-transposition fork and unrestricted shared suffix letters. It is a support statement. A reachable cycle permits arbitrarily long mismatches; no claim about their frequency in natural text follows. The sample frequencies are conditional on the specified synthetic draw. The exact counts concern that model's legal key menu. Greater disagreement support, a different update law, and actual Eye mechanisms remain open. No Eye data, plaintext output or recovery gate was used.

### Follow-up 3 — Cycle bounds and a connected sharp family

Fixed at 2026-12-04 04:29:39 UTC. The finite bound and exact conditional maxima are settled. Check two related structural questions. With distinct exits each singleton target identifies its predecessor letter, so its live indegree is at most one. A reachable cycle must start at the fork, and a nine-state cycle would require both tied rows to send all exits to readers, impossible at a reader-outside fork. With repeated exits a stem is possible but the full path up to the first repeated support uses at most `3|B|+1` steps. Enumerate the same exact row restrictions to find the largest attainable loop and stem lengths, check all projected unbounded-key counts against Follow-up 1, and independently replay each extremum on physical decks. Also test whether lag 11 remains sharp while a single action visits every site. Starting from the W225 N6 key, insert each fresh site in the incoming edges to old site 4 in `U_0,U_1` and to old site 0 in `U_2`. Prove these insertions preserve the live portion of the bound witness and the single cycle of `U_1`; replay every size N6–N48. A physical disagreement or differing exact count blocks the affected conclusion. CPU cap 90 seconds.

## Follow-up 2 — Classify and count every lag-11 key by a nine-state permutation

Fixed at 2026-12-04 04:26:48 UTC. For three distinct exits, index each singleton support by `(c,d)` for active reader `c` and outside exit `b_d`. Classify every saturated path by completing its one missing singleton edge to a nine-state permutation and checking for one nine-cycle. Derive which root types allow such a cut and count the full keys by choosing the distinct exits, the one outside output where it is free, and completing the unassigned inverse rows. Independently enumerate the six permutations of three reader labels for the untied rows. Expect 18 cut templates for each reader-reader root containing `r_2`, and four for each reader-outside root at `r_0` or `r_1`, from the exact quotient's smallest positive counts. The template consumer must reconstruct and physically verify all minimum-size witnesses, match all per-root lag-11 counts for N5–N12, and reject controls with multiple smaller cycles and with an illegal root-edge transfer. No inference from mere membership in a nine-state domain. CPU cap 90 seconds.

## Next

The finite maximum, its attaining fork types, and the cyclic boundary are settled in this scope. Additional seeds or larger decks would add no information about the bound. A separate 60–90 minute extension could study a fork whose two actions differ by a 3-cycle, where an update can leave two readers on differing sites.

WORK_SUMMARY id=W244 verdict=TOOL readable=no gate=none eye_data=no minutes=18
