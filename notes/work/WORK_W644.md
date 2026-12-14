# W644 — Use book pitches to choose feedback delays (Codex worker, GPT-6, 2026-12-14T00:28:56Z–2026-12-14T01:49:26Z UTC)

## Result

The music book’s two five-note rows did not decode the Eyes when their pitches chose delays into earlier plaintext or ciphertext.
None of 54 distinct readings produced connected English or Finnish. Printed order tied two reversed controls at ten letters or spaces, with a menu-level shuffle p of .72.
Even allowing note reuse, all twelve pitch origins and an arbitrary shared additive mask, no rule put all nine panels inside the 41-character prose alphabet.
That last exclusion depends on the alphabet and common reset. It does not rule out feedback ciphers in general.

## Test as fixed before running

Fixed 2026-12-14T00:29:44Z. Batch 31 L. The printed rows in G2265 F2265-37 and CHECK_2265 give G D# G E A / E C B G# F. Targeted searches of notes/IDEAS.md and data/research-map.json for pitch classes, Kantele, music motif, pitch row, feedback delay and two-tap feedback found music work but no matching delay trial. W037 had lag one, W255 used pitch shifts and sorting, W300 circulants. Here pitch itself addresses history.

Rebuild E from JSON physical rows, compare corpus.triangles and CSV, omit only raw index 0 from ascending rank chart, keep body rank 66 external. Natural nine panels. W060 ALPHABET, mod 83, reset payload t=0. Encrypt y[t]=x[t]+H[t-1-u[t%5]]+s H[t-1-v[t%5]], H=x or y, negative indices 66. A=(7,3,7,4,9), B=(4,0,11,8,5). Each independently forward, reverse or constant at own median (7,5), both assignments, both signs and histories. This includes mixed constant controls. Merge identical affine maps via zero and every basis vector through maximum length. Compare best forward/forward including exchange strictly against best other distinct control by longest within-payload run of ranks 0–29 (uppercase letters including ÅÄÖ and space). Also report original assignment separately. Read all distinct actual decodes and highest null fully, ties by earliest replicate then declaration then panel then start.

199 N packets, Python Random seeded per replicate 1..199 by big-endian SHA256(W644|N|replicate) with decimal replicate. Shuffle each payload independently rejecting doubles including join to 66. One upper-tail menu maximum test at .05, ties included, plus one. Require significance, strict attribution, sustained clauses in two panels continuing on a third, independent exact replay and no comparably readable null. A control reading would merit separate reporting. No fit or gate. Miss closes only this menu, failed checks leave affected result unclear.

Before target, compare circular and full-history encrypt/decrypt at every length 0..136, check coinciding taps, all ranks, both K languages (W372/W214 boundaries, first nine runos truncated to panel lengths), changed wire against known input. Independently invert and re-encrypt all panels, including physical frame. Recount null maxima by independent implementation.

Before decoding, the length assertion caught that W060 LENGTHS counts the retained 66. Subtract one for payloads including K. Keep the 136-cell synthetic check.

### Follow-up 1 — shared structure control and unknown starting histories

Fixed 2026-12-14T00:34:00Z after the primary miss. Repeat the fixed 54-map maximum on 199 global label permutations fixing 66 (same seed rule, arm R, shuffle ascending other ranks once). This preserves all equality relations and openings up to renaming. Descriptive sensitivity only, no second route to significance. Recount N and R maxima by a different route (affine response vectors from single pulses, scored by separator gaps), read strongest R fully. On EN and FI K packets check whether the ordinary-run statistic can distinguish the exact forward key from controls, including whether the opposite exchange is distinguishable.

Separately test a necessary condition, without selecting keys or outputting decryptions. Allow arbitrary prehistory per panel and arbitrary permutations of each five-note row (also either row constant as above), 61 × 121 pairs, plus and both subtraction orders, either history. Keep one schedule per panel. For any proposed all-ordinary interval ignore equations whose taps precede its start. For y history count direct violations. For x history propagate possible ranks 0..29 in each ternary modular equation until stable or a domain empties. Treat coincident taps as one variable. A contradiction proves at least one exception in the interval. Count disjoint contradictions greedily at first failing ends and bound the longest possible ordinary interval by testing all windows at fixed lengths 20, 30, 40, 50 and 60. Report per-panel minima and counts of schedules not ruled out on three panels for each length. A zero excludes only those uninterrupted spans, a survivor is inconclusive. Validate on supplied K, small brute force and independent verification of decisive failures. This tests whether the printed-order miss can be blamed solely on order, phase or initialization. No language or significance claim from feasibility.

### Follow-up 2 — resolve surviving 30-cell windows

Fixed after the interval screen, before checking the survivors. For x history, recheck every surviving 30-cell interval under every permutation schedule (not just the three with three surviving panels). Use exact finite-domain satisfiability on the same within-window equations, branching only on ordinary character domains, stopping at first feasible assignment and retaining only feasibility, never a key or text. This is a relaxation allowing all crossing equations to be discarded. Recheck satisfiable/unsatisfiable counts by a second solver with opposite branching preference, test tiny enumerated controls and supplied K windows. Cap each at 100,000 nodes per window and count any unresolved case as possible. If fewer than three panels remain possible for each schedule, exclude a common schedule yielding ordinary runs of 30 on three panels. Otherwise leave open. Independently recheck Follow-up 1 with support masks and reversed disjoint-interval packing.

### Follow-up 3 — punctuation budgets

Fixed 2026-12-14T00:41:10Z. An isolated punctuation mark can split a long run. Bound the total number of nonordinary ranks under the same permutation and arbitrary history relaxation. Charge one exception per disjoint contradictory set of plaintext positions, allowing interleaving by shrinking conflicts. Keep the stronger of interval and set counts per panel. Verify the charged sets independently with the reverse implementation. For ciphertext history each equation with both taps nonnegative directly determines membership in the ordinary palette. Count these exceptions, check independently, skip earlier equations. Test necessary conditions for at most 5% and 10% exceptions pooled and per panel (floor by length), reporting how many common schedules remain possible overall and on at least three panels separately. No statistical or readability inference, no claim of optimal packing. Validate with K plus sparse artificial exceptions and independent tiny checks.

### Implementation note for Follow-up 2

The two Python enumerators passed the 322 development controls but do not expose intermediate timings on the full panel run. Add a compiled replay of exactly the same two branch orders and fixed point using the independent sumset and intersection implementations. Same 100,000-node cap per search. A replay earns no extra search budget or second chance. Compare decisions and peak counts where available. Treat disagreements as unresolved.

### Follow-up 4 — reachable ordinary windows

Fixed 2026-12-14T00:46:43Z. All three triple survivors have locally feasible windows. Check all 30-cell windows passing arc consistency on any of those three schedules, including any capped local windows. Retain the entire causal prefix, arbitrary twelve starting cells per panel and arbitrary pre-window ranks. Eliminate all latent variables by linear equations mod 83. Independently obtain the same constraints by impulse response from twelve unconstrained history entries. Compare reduced row spaces. Test the projected equations only for Boolean consistency with 30 ordinary domains. No seed selection, text or key recovery. Use modular support propagation with natural and reverse pivot orders and at most 100,000 branch nodes per window per direction. Count caps as possible. On supplied K windows include nonconstant initial histories, and compare tiny analogues with exhaustive enumeration. If no common schedule can have such a window on three panels, exclude that specific property. No inference about punctuated text. Earlier capped searches retain their status.

The Python projected-domain run was interrupted in K development before actual windows, to compile the same mask operations, branching and caps. Check node-for-node agreement on tiny controls. For K verify the projected equations on the known window as well. A capped search stays UNKNOWN even if the supplied solution verifies.

### Follow-up 5 — one history shared across panels

Fixed 2026-12-14T00:51:48Z. Only group 1 survives full-prefix reachability on three panels with independent histories. For each of its three window triples test the shared-initial-history restriction. First use the difference recurrence on overlapping positions (two ordinary ranks can differ only by −29..29 mod 83). If necessary, jointly eliminate a single common 12-cell prehistory and all latent prefixes, independently via impulse columns and direct equations. Test ordinary-domain consistency with both projection orders as before, 100,000 nodes per direction and triple. Cap or disagreement stays possible. Validate on supplied K triples and tiny common-history enumeration. A complete contradiction excludes three 30-cell ordinary spans under a common reset for the permutation menu. No history or text is estimated.

### Follow-up 6 — eliminate all common additive history effects

Fixed 2026-12-14T00:53:02Z. Use only panel differences, allowing an arbitrary additive mask shared across panels at each payload tick as well as a shared arbitrary prehistory. Neither mask nor history may be fitted. At every tick ordinary positions must fall within a 30-point cyclic arc in the difference coordinates. Bound nonordinary counts by the number outside the densest such arc, summed over ticks. Also check every panel triple with the same argument. Keep only minima of certified lower bounds and threshold counts, never shifts, rules or readings. Report for C=0 permutation menu and for its extension to 12 possible common pitch-class origins (recompute constant medians after transposition). For both histories ask whether any declaration permits ≤10% nonordinary pooled over all nine, or pooled over any three. A larger lower bound excludes only this palette budget. Check counts independently via direct pair differences and endpoint counts, including ragged tails. Validate with K plus sparse exceptions under nonconstant shared history and masks, and tiny exhaustive arc counts. This deterministic bound has no null or key-search implication.

### Follow-up 7 — can the exceptions be punctuation?

Fixed 2026-12-14T00:59:18Z. Keep the 12-origin difference menu. Require membership in W300's 41-character palette (ordinary 30 plus period, comma, exclamation mark, question mark, both straight quotes, hyphen, colon, semicolon and parentheses). Check all nine jointly without any punctuation budget. For every schedule/triple surviving the previous 10% pooled bound, classify each time column by which subsets of its three members could be punctuation. Precompute possible patterns by enumerating the palette triples and verify using cyclic set intersection or independent difference membership. Test 10% pooled again with these restrictions and also ≤10% in each individual panel by exact count DP, with no backtracking to positions or characters. Independently check DP via Pareto-frontier enumeration. Report declaration counts only, no shift recovery. Validate on supplied punctuation injections and malformed synthetic columns. Failure excludes exactly those palette conditions. Feasibility does not imply connected prose.

### Follow-up 8 — arbitrary note reuse

Fixed 2026-12-14T01:02:46Z. Last extension within the delay question. Keep the 41-character necessary condition, shared prehistory and arbitrary shared additive mask. For plaintext feedback take any one printed pitch class from A and any one from B per phase, independently with replacement. Keep global addition or either subtraction order. Test lexicographically by pitch origin starting with C=0, 3 × 20^5 declarations per origin, 12 origins, fixed 1,650 elapsed seconds for the main compiled pass. Count only fully checked origins, incomplete work UNKNOWN. Reject only on a column with empty palette intersection, verify each decisive failure independently using another anchor and arithmetic. For ciphertext feedback, eliminate arbitrary delays 1..12 and either sign independently per phase by intersecting the feasible choices across times of the same phase. Recheck all phase counts by direct enumeration of permitted alphabet endpoints. Check all nine panels, no claim for fewer. Use supplied K with repeated notes and shared masks as positive controls, also force impossible columns. No ranking or decoding.

### Follow-up 9 — close the gap between histories

Fixed 2026-12-14T01:05:30Z. I had expected to finish with reuse. Its unexpectedly early contradictions (all by payload offset 27) suggest a way to remove the remaining row restriction for x too. Keep the 41-rank palette on all nine panels, arbitrary shared additive mask and prehistory. Allow both delays anywhere in 1..12 at each of five phases, with a single global plus or minus. For plus collapse exchange per phase (78 choices), for minus collapse all equal taps (133 choices). Group choices that still read only common history on a given tap. Split on later visits, weight every rejection by its remaining completions. Independently validate the partitions and differential arithmetic with another reference, tiny direct checks and supplied masked examples. Exhaustion requires the exact weighted denominator and no live leaves. Cap at 1,200 elapsed seconds for the main pass, plus controls. Incomplete signs stay UNKNOWN. This extends only the range of the two delays, without changing the alphabet, framing or success rule.

### Follow-up 2 replay check

The extra Python full replay had not finished after an hour. Check exact agreement on Boolean decisions and search-node counts for every window where both compiled searches visited at most 50 nodes. No revision to any search budget or verdict.

## What was run

Run from the repository root with the system Python 3.9.6 standard library and Apple Clang. No packages installed. All paths below are local. The compilation directory and temporary files are under generated/work_W644.

```sh
export TMPDIR="$PWD/generated/work_W644"
mkdir -p "$TMPDIR" results/work/W644
S=scripts/work/W644
python3 -B "$S/test.py"
python3 -B "$S/control.py"
for p in bound audit pack fast project arcs punctuation reuse tree
do
  clang++ -O3 -std=c++17 "$S/$p.cpp" -o "$TMPDIR/$p"
done
python3 -B "$S/bounds.py"
python3 -B -c "import sys;sys.path.insert(0,'scripts/work/W644');import test;[print(len(p),*p) for p in test.physical()[0]]" | "$TMPDIR/audit"
PYTHONPATH="$S" python3 -B -c "from local import controls; print(controls())"
# Optional slow duplicate of the local searches, interrupted during this job
# python3 -B "$S/local.py"
python3 -B "$S/fast.py"
python3 -B "$S/compare.py"
python3 -B "$S/pack.py"
python3 -B "$S/reach.py"
python3 -B "$S/shared.py"
python3 -B "$S/arcs.py"
python3 -B "$S/punctuation.py"
python3 -B "$S/reuse.py"
python3 -B "$S/tree.py"
```

Receipts under results/work/W644. test.json and control.json include sizes and SHA-256 for read.txt and control.txt. bounds.json and packing.json cover table.txt and packing.txt. These generated files can be regenerated by the commands above. Seeds use the Batch 31 rule with Python Random, arms N, R, tiny, local, pack, reach, shared, arcs, reuse and tree, replicate 1 for the last eight. No normalization across panel boundaries.

## Results

### Literal read and independent replay

The payload lengths were 97, 101, 116, 100, 135, 122, 117, 118 and 112, totaling 1,018. The 1,027 body cells include the nine fixed 66s. All physical rows, directions, digits and values reconciled. The W214 loader used by W372 joins alphabetic runs by spaces and excludes rune headings. K plants take each rune separately. The 12-slot circular implementation reads before overwrite. A separate full-array route reconstructed distances from the letter names. All 72 declarations passed 137 lengths each, covering every rank and repeated taps, and 1,296 K panel round trips. For each of 146,592 single-cell +1 wire changes, every earlier output stayed fixed and the matching character changed by +1. All 648 actual panel decodes reproduced the original values and physical rows with both framing cells restored.

The maps are affine by induction on t. Zero and 136 impulses therefore suffice to identify them, including the offset. Addition made the 18 exchanged pairs identical. No further aliases among functions or actual outputs. In test.json, F/R/C refer to forward, reversed and constant in A then B order, 1 means exchanged, and x/y denote plaintext/ciphertext history. Each table cell is the longest run over signs, histories and exchanges.

| A / B | F | R | C |
|---|---:|---:|---:|
| F | 10 | 10 | 8 |
| R | 9 | 10 | 8 |
| C | 8 | 7 | 7 |

Original assignment FF0 peaked at 9 (minus, plaintext, W4 offset 35). The three joint maxima were FF1-y at W1 payload offset 58 (`SNÅOELÖQXA`), FR0+y at W1 offset 73 (`TZYCVUAXMY`) and RR1-x at E3 offset 92 (`JJQRGDIQVO`). The 54 packets had only 329–411 ordinary cells each. I read all 486 actual panel outputs and both strongest nine-panel controls in full. They mix letters with digits, punctuation, symbols and fragments of lowercase. No connected clauses, even in one body. Shared starts repeat the same garble.

N menu maxima for lengths 8 through 14 had counts 7, 49, 72, 49, 15, 6, 1. Thus 143/199 at least 10, inclusive plus-one p = 144/200 = .72 for the only primary test. Strongest N was replicate 70, RC0-x, length 14. R had 131/199 at least 10, descriptive plus-one .66, strongest replicate 13, RC0-y, length 14. Each null repeated 54 distinct maps. test.py took 70.07 s and control.py 69.62 s.

For the third route, a pulse shifted by five places gives its response shifted by five after subtracting the zero-wire response. control.py convolves these five phase responses with the wire using base 2^24 integer multiplication (maximum coefficient below 136 × 82² + 83). Separator gaps reproduced all N maxima. For R the circular and pulse outputs and run scores agreed. Each of six distinct forward rules in each K language won with 135, against 10–21 for the best distinct wrong map. Addition admits no exchange attribution. Both subtraction directions were distinguishable on these samples.

### Necessary conditions for arbitrary starts

A span of ordinary ranks has to satisfy every equation whose three positions are inside it. Dropping all other equations gives extra freedom, including in the first twelve cells. For x feedback, repeatedly delete unsupported ranks from each variable in each equation. For subtraction use 29 minus the second tap and add 29 to the right side, reducing to a three-term sum. Two identical tap indices require doubling a single rank or canceling it. For y feedback check the ordinary range directly. Contradictions persist in larger spans. Taking the earliest failing end, charging one exception and restarting after it packs disjoint contradictory intervals. The reverse scan tests the opposite endpoints with pair-intersection masks instead of sumsets. Earliest finish and latest start are both optimal for disjoint interval counts by the usual exchange argument.

The following counts use 22,143 declarations per history (60 and 120 multiset permutations plus one constant each, times three sign/order choices). Multiplicities are schedule counts, not significance denominators. Each triple counts schedules with at least one, three or nine panels potentially reaching that length, with independent starts.

| Ordinary length | Plaintext history | Ciphertext history |
|---|---:|---:|
| 20 | 21,195 / 18,838 / 7,708 | 130 / 0 / 0 |
| 30 | 741 / 3 / 0 | 0 / 0 / 0 |
| 40, 50, 60 each | 0 / 0 / 0 | 0 / 0 / 0 |

The per-panel upper bounds in natural order are 36, 39, 34, 32, 35, 35, 34, 33, 38 for x and 22, 22, 22, 21, 23, 22, 25, 21, 22 for y. Best third-panel bounds are 30 and 18. Interval packing alone forces at least 49 and 87 exceptions pooled, respectively. All 398,574 panel/history/schedule pairs agreed on both counts and lengths in the independent reverse scan. 1,296 K tests and 1,000 tiny comparisons against exhaustive feasibility passed. Forward scan 44.90 s, reverse 70.96 s.

### Local feasibility and reset consistency

The interval scan left 773 schedule/panel pairs with upper bounds at least 30. Testing every start left 1,553 windows. The compiled replay (fast.json, 28.75 s) used minimum remaining domain size, earliest position and low ranks first for one search, latest position and high ranks first for the other. Both found 1,113 possible and 424 impossible. The first direction capped on 16, the second on 14 of those and rejected two. Count all 16 as possible. Node 100,001 is a cap sentinel, never expanded. The Python controls included 91 satisfiable and 159 unsatisfiable tiny examples and 72 K windows. With the conservative cap convention 537 schedules still had possible windows in one panel only, 16 in two and 3 in three. The same three had actual local feasibility on three panels without relying on a cap.

The three schedules had 17 windows in total. For each, the two eliminations gave the same projected affine space. One eliminated starting cells and intervening positions from the encryption equations. The other took the left kernel of the starting-cell responses. For each relation, prefix and suffix residue sets find support for each possible rank, followed by branching if needed. No cap in these projected checks. 107 negative and 13 positive tiny cases and 24 K examples passed (reach.json, 19.95 s). In order of the three schedules, 0/6, 5/5 and 4/6 windows were reachable from arbitrary independent histories. The four in the third group were all in W4.

The second group's remaining triples had W1 starts 48, 49 or 50, E2 start 42 and E3 start 105. Common history implies the same homogeneous initial differences, all zero. For example subtracting the E2 equation from W1 and iterating the difference recurrence forces rank difference 51 at payload tick 51 in every triple. Its least absolute residue is 32. Two ranks in 0..29 cannot do that. The joint projection of all 90 positions also rejected all three triples at the root, with projected dimension 9. 52 positive and 68 negative tiny cases and four K triples passed (shared.json, 15.07 s). This closes the three-panel 30-cell condition throughout the C=0 permutation menu with a common history. The proof uses all arc-consistent windows including local caps. It needs no exclusion from a capped search.

Both compiled searches ran on every window. I stopped the additional full Python replay after roughly 70 minutes in by_values. It supplied no whole-menu result. The bounded cross-check (compare.json, 103.72 s) reproduced the decisions and exact node counts of both compiled routes on all 1,258 eligible windows, 986 feasible and 272 infeasible. This subset does not validate the harder windows. The three-panel exclusion above uses the entire interval-screen survivor set for those triples, independently of these Boolean search results.

### Independent history and punctuation

For x, pack.cpp scans up to the last 48 uncharged or charged positions by index, ignoring equations touching already charged positions. It deletes positions while a contradiction persists, then charges the surviving set. The reverse verifier checked 2,049,227 such sets and the implementation checked disjointness. Take the stronger of this count and the disjoint-interval count in each panel. For y, skipping equations with negative taps leaves a direct membership test, verified by looping over all 30 permitted ranks. The 696 checks covered 576 K tests with or without injected exceptions and 120 short cases with exhaustive first cells. The main scan took 151.14 s (packing.json).

| History | Pooled minimum bound | Minimum by panel, allowing different rules | ≤10% pooled survivors | ≤10% each in at least three |
|---|---:|---|---:|---:|
| x | 58 | 5, 5, 6, 5, 7, 6, 6, 6, 6 | 17,543 | 18,839 |
| y | 532 | 43, 40, 49, 41, 60, 51, 49, 52, 43 | 0 | 0 |

Neither history leaves a schedule at 5% pooled or on three panels individually. These are lower bounds on exceptions. A surviving count is not evidence that an assignment exists.

### Shared history and an arbitrary common additive mask

Subtract panels at the same tick. The common mask cancels. In the x case iterate the difference recurrence using zero initial differences. In the y case the two lagged differences are already known. At a given tick the ordinary positions must all lie on an arc of 30 consecutive residues. Thus the number of active panels minus maximum arc occupancy is a lower bound on exceptions even if a different offset is allowed at every tick.

arcs.cpp used sorted differences from E3, the longest panel, and independently computed every ordered circular relation from panel pairs using zero-padded histories. Triple occupancy by cyclic gaps agreed with counting occupied arcs from each endpoint. A synthetic mismatch caught a repeated first index in the triple sorter, fixed before target calculations. All 72 short exhaustive and 72 sparse-exception K controls then passed, each testing all nine and all 84 triples. The main run took 209.35 s. arcs.json rows alternate y then x within origins 0–11. Columns give declaration count, minimum pooled bound, least triple fraction numerator and denominator, pooled passes, declarations passing any triple and total passing triples.

| Origins and history | Declarations | Minimum forced outside ordinary / 1,018 | Least triple fraction | Declarations permitting any triple at 10% | Such triples including multiplicity |
|---|---:|---:|---:|---:|---:|
| C, y | 22,143 | 285 | 29/314 | 35 | 36 |
| C, x | 22,143 | 287 | 15/157 | 9 | 9 |
| All, y | 265,716 | 280 | 12/157 | 1,101 | 1,105 |
| All, x | 265,716 | 280 | 25/314 | 121 | 121 |

No pooled 10% survivors. The all-origin counts include C and count repeated declarations across origins. The rows use pitch minus origin modulo 12 before adding one.

### Punctuation and note reuse

The 41-rank check asks whether a column of differences can arise from the permitted characters. It intersects translated sets and independently checks permissible first-panel ranks. This is purely a membership test. For triples passing the arc bound, enumerate palette difference patterns by punctuation subset, cross-check them by intersections and compare a packed count DP to reverse Pareto enumeration. Results below count schedule/triple combinations. The individual budgets imply the pooled one. No declaration had two individually passing triples.

| Origins and history | Eligible | All eligible cells can use the palette | ≤10% pooled | ≤10% per panel |
|---|---:|---:|---:|---:|
| C, y | 36 | 36 | 27 | 4 |
| C, x | 9 | 9 | 8 | 0 |
| All, y | 1,105 | 1,105 | 929 | 204 |
| All, x | 121 | 121 | 96 | 17 |

All nine together fail the 41-character test for every declaration even without a punctuation cap. punctuation.json records 91.96 s and 144 controls (72 K with punctuation and 72 with one impossible column).

With repetition permitted there are 4 distinct A pitches and 5 B pitches per phase. In x history all 115,200,000 declarations across origins failed an all-panel column by offset 27. The forward vector calculation was checked on every rejection by expanding that tick backwards into a weighted sum of wire differences, using a different reference. In y history every one of the five phases separately rejected all 288 signed ordered pairs from 1..12 (1,440 phase checks). Thus no five-phase y rule even with independent signs works on the 41-character palette. The reuse scan took 49.08 s. All 240 controls passed, including identification of each injected bad tick (reuse.json).

### Arbitrary five-phase plaintext delays

At a phase's first visit group each lag longer than the current payload index with all other unavailable lags. All have zero difference across panels. At each revisit split those groups as the corresponding lags become available. Sums allow unordered pairs. For subtraction all 12 diagonal pairs give the same zero adjustment. Each group was checked against its signed coefficient vector on past cells. At a rejected prefix every descendant shares that contradiction. Its weight is the product of the five remaining group sizes. Bin keys in tree.json are zero-based first failing offsets, with 136 reserved for complete survival. The vector route used differences from E3, the scalar verification used E1 with zero continuation. They agreed modulo 83 and the two palette checks agreed at each visited prefix. Direct enumeration agreed on all 1,944 two-delay control declarations including supplied masked text.

Addition finished in 76.96 seconds, visiting 527,176,348 grouped prefixes. The rejection bins sum to 78⁵ = 2,887,174,368. No survivors. One schedule reached the last contradiction at payload offset 29.

Subtraction reached the combined 1,200-second cap (1,200.08 s at the next block check). After 7,799,308,288 grouped prefix visits, the bins account for 40,514,240,466 of 133⁵ = 41,615,795,893 declarations. The remaining 1,101,555,427 are **UNKNOWN**. No full-family exclusion for this sign. The partial-bin counts depend on machine speed. This cap does not affect the completed note-reuse test.

## Limits

The literal verdict is NOTHING. Exact replay alone is expected for a triangular cipher with unit diagonal. The only significance test concerns the longest run, not the presence of language. Formal exclusions assume the W060 rank chart, synchronized phases, the specified histories and, where used, a precise character palette. In particular the 41-character test disallows digits and lowercase. Its failure does not rule out a mixture of prose and codes, different chart orders or panel-specific masks. Triple feasibility does not certify readable clauses. The extra tests used necessary conditions or projected consistency only. No fitted Eye key, plaintext claim or recovery gate.

The pitch menus, their structural controls and the independent projections were completed. The subtraction cap and duplicate replay are the two unfinished computations. Further delay changes would go outside the printed-pitch question.

## Next

A separate complete proof for arbitrary five-phase subtraction could partition the remaining delay tree by early symbolic differences and verify disjoint counts without a machine-dependent cutoff. Allow about 30 single-core minutes for a fresh full pass and verification. This would extend the family result beyond the printed pitches.

WORK_SUMMARY id=W644 verdict=NOTHING readable=no gate=none eye_data=yes minutes=80
