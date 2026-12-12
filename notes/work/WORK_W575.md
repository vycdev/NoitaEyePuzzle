# W575 — Screen verse under ordered letter-pair spelling (Codex worker, GPT-6, 2026-12-12 22:52:25–23:16:55 UTC)

## Result

No full payload matches continuous English or Finnish Kalevala verse under any of the 16 pair spellings. All 39 word shuffles also give zero.
On every panel, repeated signs contradict a one-to-one spelling of overlapping pairs, ordered or unordered, over any source alphabet. Alternating the sign on repeated pairs does not rescue the rule.
Even allowing several signs per pair, the two books would require at least 371 sign changes across 1,018 payload positions.
No plaintext emerged. Other context-dependent encoders remain open.

## Test as fixed before running

Use batch 28 E, verify JSON against corpus.triangles, an independent row reading and CSV, rank all 83 body labels ascending, remove raw index 0 and the body head 66. Test each complete payload separately. Use W372 boundaries (W214 source regexes and W372 samples.audit_books line rules), both named K files, NFC uppercase maximal alphabetic words joined per runo. No crossing or wrapping. Earlier I2147-2 proposes a partial dictionary and I2228-2 discusses pattern ambiguity. Targeted IDEAS and research-map searches found no identical complete overlapping-pair test.

For n signs test every n+1 letter span. Menu of 16 common modes = EN/FI × forward/reversed letters × ordered/unordered adjacent pairs × plain/C. C appends parity 0,1,0,… within each identical pair run, reset at span start after choosing direction and pair convention. Reversing ordered pair fields globally is just renaming. Count each start once per mode, no separate reversed-sign trial. Flagged and plain can coincide but are separate hypotheses. Demand equality iff equality, independently per panel. Index by required repeat distances ignoring flags (necessary), check surviving spans by first-use codes and pair constraints. Independently replay with a rolling dictionary. Compare all panel counts and intersections against 39 full-menu random word permutations within each runo (Python Random, SHA256 W575|words|1 through 39 as big-endian integers, EN then FI in runo order). No statistical lead from counts alone.

For each mode require 24/24 admitted injected spans and 24/24 rejected forced binding errors with both methods, covering source edges. Use ≤83 types, no adjacent equal signs, a repeated type and a single-site change breaking a repeat. Draw with W575|plants|mode using the same seed convention. A common mode requires positive counts on all nine panels, compatibility only. Empty intersection with controls and replay passing excludes precisely these complete encodings. Missing checks or caps leave affected scope UNKNOWN. No key fitting or recovery claim.

Control construction correction before any scan counts were returned (22:55:16 UTC). I stopped the initial sampler during control generation. It had already loaded E and processed earlier modes internally. Finnish unordered plain has no no-double 97-sign span at a printed runo edge (ABA gives consecutive identical unordered pairs). Sample 24 distinct full-length starts per mode, including first/last positions of cropped verse extracts where printed edges are unavailable. Also test each injection at its true offset in the full runo and add shorter printed-edge probes. No change to E, criteria or null.

### Follow-up 1 — Can the source itself matter?

Fixed before testing structural obstructions. Drop K entirely and allow arbitrarily many abstract letters. For each panel and O/U × P/C ask only whether its equality constraints contradict each other. No letter names, key or text will be selected. Repeated signs imply equal endpoint pairs (up to reversal for U). For P, distinct signs imply distinct pairs. For C use a necessary relaxation first. A sign at the first site or with multiple predecessor signs must have parity zero, since an odd copy always follows the unique even sign for its pair. Enforce distinctness between such signs. UNSAT suffices to rule out even non-verse sources. If unresolved, enforce exact run parity recursively and same sign iff same pair and flag. Check both by two routes, logical equality of endpoint variables and independent Boolean relations with transitivity. Validate on all restricted-growth sign strings through length 5 against exhaustive source partitions, plus the 24 planted positives per mode. Cap each full decision at 30 s, no key output. Only concordant UNSAT earns exclusion, satisfiability is structural compatibility only.

### Follow-up 2 — Error tolerance under homophony

Fixed before measurement. Allow several signs for one pair, retaining only that equal signs require equal pairs. For each panel, language and direction compute the minimum number of sign positions that must be discarded for that necessary condition, over every unshuffled full K window. For a fixed sign its cost is multiplicity minus its largest same-pair subgroup. Use plain unordered pairs as a relaxation of all four rules, and plain ordered as a stronger bound on O. This is a count of contradictions, no sign dictionary recovered. Bound sign substitutions below by this cost, and source letter replacements by ceil(cost/2), since each touches at most two edges (ignore flags). Positive minima exclude the corresponding relaxed exact model. Check every minimum by independent enumeration using a different distance calculation and test a zero, one and two forced defects on constructed spans. No p-values or claim about unrelated sources.

### Follow-up 3 — Solver-free certificates

Seek one compact contradiction per panel for each pair convention, valid with and without flags. A collision of two distinct signs requires one of them to occur ONLY immediately after the other (odd copies need their own even partner). Forbid every other collision. Select a subset of repeat links by removing redundant premises. Check the subset by enumerating all endpoint flips with equality closure, rejecting branches only for forced forbidden collisions. An empty tree of surviving branches certifies impossibility, including for any larger alphabet. Failure to find a certificate leaves the preceding logical checks unchanged. Replay on natural controls and tiny partitions, retain indices and forced collisions or branch counts for inspection.

### Follow-up 4 — Longer overlapping spellings

Fixed before testing. A width w, stride s ordered window for w ≥ 2s is already an ordered pair of its prefix and suffix of width w−s. Those cover the window and consecutive ones share a site. This transfers the O proof to every such width. For whole-window reversal identification, however, reversal also reverses each endpoint. Generalize U to an arbitrary common involution R on abstract sites, comparing (a,b) with (R(b),R(a)). Test only the forbidden-collision relaxation of Follow-up 3. Use equality logic with explicit involution mates and replay each contradiction by independently merging signed endpoints under each flip, synchronizing mates. Check positive controls with a genuine nonidentity reversal and compare tiny strings against enumeration. Only fully verified contradictions extend the exclusion. No partial chart, letter assignment or key output.

### Follow-up 5 — Could jumps in the verse account for the mismatches?

Fixed before measuring. Permit splits anywhere in a payload. Give every piece its own runo, language, direction, independent spellings and unrestricted homophones. Require only repeated signs within a piece to name identical unordered letter pairs. Compute the minimum number of pieces covering each panel. Use a distance index over K and greedy longest feasible prefixes, exact because feasibility is hereditary on subintervals. Check independently with a raw sliding scan and dynamic programming, including synthetic exact panels and constructed splits. A minimum above two rules out any single reset or book jump even under these concessions. A feasible cover is only a bound on this relaxed problem.

### Follow-up 6 — Arbitrary sign errors without a verse assumption

Fixed before testing. Keep all source edges, but allow up to d = 1, 2, 3 observed sites per panel to impose no sign binding. C flags still run through ignored sites. For each of OP, OC, UP, UC decide if an exact equality partition on all other sites is possible, with unlimited letters. Use guarded equality logic and independent Boolean transitivity with cardinality bounds. Stop at first compatible d or inconclusive decision per panel and mode. No model extraction. Each solve gets 30 s, timeout UNKNOWN. Only two agreeing UNSAT decisions increase a lower bound. Check all length-four sign partitions against enumeration at one erasure, plus one deliberately damaged known-good natural span per mode. This tests isolated substitutions, not missing signs or loss of alignment.

### Additional implementation check fixed before execution

Because natural verse supplies few long runs of identical tokens, separately replay every five-sign pattern on all 256 binary eight-letter source strings in each O/U × P/C convention. Require identical positions under local parity from scratch and the rolling implementation, including windows starting on the second member of a run. Verify the distance filter on every pattern with a repeat, the precondition used on E. This checks implementation only.

### Follow-up 7 — Compress many pair types into 83 signs

Fixed before testing the opposite relaxation to Follow-up 2. A total deterministic spelling may map several pair types to the same sign. Require only that identical source tokens give identical signs. Scan every original K span in all 16 modes, C reset locally. Count compatible spans by panel and intersect as before. Independently compare a previous-occurrence test with a direct mapping check. Check the same 24 supplied placements per mode, deliberate merges and forced splits of one token. A conflict at every placement excludes all deterministic many-to-one tables on that printed source. A match is compatibility only. No fitted table is output.

## What was run

From repository root, using the existing eyeloop Python 3.12.15 (the system python3 lacked NumPy), NumPy 2.5.4, Z3 5.3.2 and python-sat 1.9.dev17. The installed clang++ emitted an xcrun cache permission warning but produced all five executables under generated/work_W575. I recorded and removed those local builds after verification. No installs.

```sh
d=scripts/work/W575
b=generated/work_W575
mkdir -p "$b" results/work/W575
export TMPDIR="$PWD/$b" CLANG_MODULE_CACHE_PATH="$PWD/$b/cache"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=~/eyeloop/venv/bin/python
for f in rolling tree distance pieces compress
do
    clang++ -O3 -std=c++17 "$d/$f.cpp" -o "$b/$f"
done
for f in screen structure certificate verify distance signed signed_replay pieces compress audit
do
    "$p" -B "$d/$f.py"
done
"$p" -B "$d/errors.py" OP OC
"$p" -B "$d/errors.py" UP UC
```

Successful elapsed seconds by stage, some concurrent, excluding compilation and interrupted attempts. Screen including both routes 189.86, structure 76.37, certificate 28.09, verify 6.81, distance 26.30, signed 211.99 including 169.83 search, signed replay 34.62 pieces 47.17 and audit 0.71. I restarted structure after it sought screen.json before that file was finished. I stopped the slow Python-only orientation tree and moved the large enumeration to tree.cpp. I reran signed replay after correcting a Python module name collision. No scientific rule changed.

## Results

All nine payloads (97,101,116,100,135,122,117,118,112 signs) agree across the physical rows, JSON and CSV. The two verse parsers agree on 50 runos each, 129,261 words / 581,102 letters EN and 68,189 / 450,747 FI. Alphabetic words retain È and É. A runo of L letters contributes L−n starts. Each EN mode has 5,179,018 panel starts, each FI mode 4,005,823. That gives **73,478,728** tests on printed verse and **2,865,670,392** on the 39 shuffles. These are overlapping trials with shared filters.

Every panel × mode count is zero on printed verse and every shuffle. Even the filter requiring only successive occurrences of each sign to share the same raw pair leaves zero full candidates. Thus no selected output or text to read. The rolling replay independently compared all tokens by distance to their previous occurrence, zeroing distances outside the span and recomputing run parity for odd starts. All 384 positive and 384 conflicting injections passed, at the injected offset and in isolation. All 32 shorter printed-edge checks passed. This is a deterministic failure to match. The shuffled counts tie exactly and give no evidence of an unusual Eye statistic.

In results/work/W575/screen.json, scans[0] is printed verse and 1–39 are shuffles. Mode codes concatenate language, F/R, O/U and P/C. Each row gives legal starts, preliminary first-link matches in the storage buffer (including joins), valid all-link survivors, and verified offsets. Only within-runo spans are admitted. Controls store one-based runo, directed start, n, damaged link endpoints and distinct type count. Input hashes are included. The separate binary-run audit passed all 52 five-sign partitions per convention, including 51 with repeats for the indexed route. See audit.json for the totals and compiled file hashes.

### Follow-ups 1 and 3 — Why no book can fix the exact rule

The two solvers agree on all 36 impossibilities. Plain O/U both fail 9/9. Under C, just requiring distinct pairs for signs forced even rejects all nine O and eight U. W2 passes that relaxation but fails exact parity. The tiny exhaustive test covers 75 sign partitions per convention over lengths 1–5. OP, OC, UP, UC admit 49, 22, 67, 23 respectively. Boolean constraints also admit all 384 supplied positive spans. See structure.json.

The shorter proofs in links.json and verified.json need no solver. For each link i,j the source edges at i,j must agree. Merge like endpoints for O. For U branch also on crossed endpoints. If two distinct signs now have identical pairs they stay identical under any further merges. Even with C, one would have to be the odd copy, always preceded by the other sign. Reject when neither is possible. This also covers loops and arbitrarily many letters. The CSV-based replay closed all branches for every panel. It additionally checked 186,624 six-letter synthetic cases across the four conventions and all 384 natural plants along their true orientations.

Two examples use zero-based payload offsets and raw trigram **values**, so they can be checked directly after dropping the first two CSV records per panel.

* W1 has 68,13,9 at 75–77 and 68,62,9 at 96–98. The flanking repeats fix both endpoints of the middle ordered pair. Neither 13 nor 62 can be an odd copy of the other since both follow 68 here.
* W2 has A,B at 39–40 and C,D,B,C,A at 94–98, with A=60, B=53, C=63, D=14. The A,B,C links are (39,98), (40,96), (94,97). Write 1 for crossing the endpoints of a link. In binary order 000 through 111 the forced collisions include AD, BD, AC, AC, BC, BC, BD, BD respectively. A, B and C each have multiple predecessor signs in W2. D follows C, so D cannot alternate with A or B. This rules out unordered spelling too.

### Follow-ups 2 and 5 — How much slack would K need?

The table gives lower bounds on sign substitutions, allowing each panel to choose its own language and direction. O and U ignore flags and permit multiple signs per pair. Pieces is the exact minimum count for the still weaker independent-piece U rule. Link counts and pruned U leaves refer to the source-free proofs above.

| Panel | O links | U links | U leaves | O errors | U errors | Pieces |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 3 | 7 | 64 | 33 | 32 | 4 |
| W1 | 2 | 5 | 15 | 37 | 35 | 5 |
| E2 | 7 | 3 | 6 | 47 | 45 | 5 |
| W2 | 8 | 3 | 6 | 32 | 30 | 4 |
| E3 | 2 | 11 | 530 | 57 | 55 | 6 |
| W3 | 10 | 4 | 10 | 48 | 47 | 5 |
| E4 | 5 | 21 | 46,486 | 46 | 46 | 5 |
| W4 | 3 | 6 | 32 | 41 | 41 | 5 |
| E5 | 7 | 9 | 117 | 41 | 40 | 4 |

For the 1,018 payload signs, even U requires at least 371 sign changes or, for source-only substitutions, 188 letter changes summed after panelwise rounding. A common language and direction raises the sign bound to 374 (FI forward). O gives 382 with separate choices and 386 with common choices (EN forward). These bounds need no assumption about the number of homophones. Vectorized equality counts and C++ sorted subgroup frequencies agree on every histogram bin in distance.json, including the constructed zero/one/two-defect checks.

Taking a longest feasible piece cannot cost more pieces than any shorter first choice, since every suffix of a feasible piece is feasible. The bit index and independent C++ scan agree on all 1,018 longest lengths and greedy versus dynamic-programming cover counts. The 24 intact positive controls and three constructed split checks pass. Even a single arbitrary jump plus a fresh chart cannot suffice. See pieces.json.

### Follow-up 4 — What transfers to longer windows?

For ordered width w ≥ 2s the prefix/suffix reduction proves the same contradiction on every panel, including all unit-stride widths ≥2. For reversal classes the mate relation sends (a,b) to (R(b),R(a)). An arbitrary involution permits at least all genuine block reversals. Even that relaxation fails on W1, E2, E3 and E4, sufficient to prevent a common nine-panel explanation. The other five pass only this necessary test. Both equality logic and independent Boolean mate closure agree. For 25-link W1 and E2, explicit flip trees also close after 228,614 and 21,224 pruned leaves. For 48-link E3 and 40-link E4, Boolean transitivity checked all flip choices symbolically. The checks include 41 distinct short patterns from ternary width-three/four windows, 52 five-sign partitions compared to direct trees and 24 natural positives. See signed.json and signed_replay.json.

### Follow-up 6 — How sensitive is the proof to wrong signs?

The two exact guarded encodings were checked against all 15 four-sign partitions per convention with one ignored sign and four damaged full-size controls. `errors_O.json` and `errors_U.json` give the outcome pairs for successive d, equality logic first. Each ignored sign removes all comparisons involving it but leaves the overlapping source intact. A SAT result only means the remaining pattern can occur over some abstract alphabet. No assignment was read.

Here a number is the first compatible d, >3 means impossible through three, and ?d means UNKNOWN at d after all smaller values failed. Runs took 162.77 s for O and 593.00 s for U. All eight question marks are timeouts of the equality solver. The other solver alone does not determine the verdict.

| Rule | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| OP and OC | >3 | >3 | >3 | 3 | >3 | >3 | >3 | >3 | >3 |
| UP | 1 | 3 | ?3 | 1 | ?3 | ?3 | ?3 | 2 | 2 |
| UC | 1 | 3 | ?3 | 1 | ?2 | ?3 | ?2 | 2 | 2 |

### Follow-up 7 — Many-to-one spellings

All 144 panel × mode counts are zero again on the 73,478,728 printed verse placements. In compress.json the previous-occurrence comparison agrees with the independent local C++ dictionary. The 384 original injections and 384 five-sign mergers pass and 384 forced token splits fail. This rules out compressing the pair tokens by an arbitrary fixed function on each panel. The spelling may still depend on context under a different model. This additional scan took 78.39 s.

## Limits

The book scans assume these editions, normalization, payload boundary and continuous within-runo spelling. The source-independent contradiction requires one sign per overlapping pair and equality in both directions after any C flag. It says nothing about a general many-to-many relation, other changing state, nonoverlapping digraphs or reordered signs. The two one-way relaxations apply only to K. The eight optional error decisions above remain UNKNOWN. No recovery gate, fitted key, statistical signal or plaintext claim.

## Next

No further exact scan is warranted here. The direct and shuffled searches, two one-way relaxations, independent source-free proofs, longer-window test, splits and error checks exhaust the question of complete pair spelling. I stopped before an hour because another book or a larger shuffle count cannot change that proof. Resolving the optional noisy thresholds would only refine a different error model.

WORK_SUMMARY id=W575 verdict=NOTHING readable=no gate=none eye_data=yes minutes=24
