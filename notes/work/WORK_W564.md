# W564 — Use four minutes thirty-three as a feedback period (Codex worker, GPT-6, 2026-12-12T20:16:05Z–2026-12-12T21:06:28Z UTC)

## Result

None of the eight 4,33 feedback rules produced sustained English or Finnish.
The longest letters-and-spaces run was 15 characters. It ended before the 33-step delay could use a single message rank.
Both shuffled payloads and wrong delay pairs frequently tied or beat it.
With one source per tap, even arbitrary shared clock offsets failed to keep every late character inside the tested 53-symbol alphabet.
Allowing both sources per tap left one late-only alphabet fit. It failed with the fixed seed and even a sum of two periodic offsets.
This closes the literal readings. Other interpretations of the title remain open.

## Test as fixed before running

Fixed 2026-12-12T20:17:02Z. Batch 27 E and L, all nine known panels. Use scripts/work/W558/trial.py packet (JSON physical triangles via scripts/corpus.py plus separate CSV/digit reconstruction), verse (first runo EN/FI letters, NFC uppercase), legal shuffle, damage and W060 ALPHABET. Other reads limited to queue, instructions, current brief, data README, targeted IDEAS and research-map, G2259 and checker, analogous work notes, derived messages.json/trigrams.csv and the two K books. Writes limited to W564 note, scripts and receipts. IDEAS October 11 two-tap crib test uses previous plaintext and ciphertext at lag one. Map third-order-feedback uses three short lags. IDEAS prototype survey and CHECK_2259 F2259-20 concern the game catalogue. No exact duplicate found. The title motivates the numbers only.

Rank by ascending body glyph. Preserve raw 0 and clock 0 (66), restart at payload t=0. In order C then P, a then b each −1 then +1, c[t]=p[t]+a X[t−4]+b X[t−33] mod 83 with X=c or p respectively, any negative index of X gives 24 (273 mod 83). Eight fixed rules. Independently expand forward and inverse by signed lattice paths, verify seed, every impulse through 70 steps and the full panel lengths, reconstruct every raw wire. Test legal all-rank and K positives and one legal corruption per panel against known text. Arithmetic basis probes are linear differences, not synthetic messages.

Score the longest contiguous alphabetic (including lower case) or space run in a payload, maximize over all rules and panels. Ties by setting, natural panel, start, case. Python Random seeded by integer big-endian SHA256(W564|arm|case). N1 cases 0..198 independently shuffle fresh payload copies in panel order until no doubles including the join. Delay case 0 samples 199 distinct pairs without replacement from lexicographic combinations of 1..40 excluding (4,33), apply each to actual wires with the same eight rules. Require both inclusive plus-one upper tails passing Holm .05 over two. Read all actual outputs and the strongest nine-panel null of each type in full. Require coherent EN or FI clauses under one rule on two panels continuing on a third, including text after t=65, exact replay and no comparably readable null. Complete miss NOTHING, failed validation or incomplete test UNCLEAR. No fitted keys or gate.

### Follow-up 1 — Specificity and independent score replay, fixed 2026-12-12T20:18:33Z

The winning W4 run precedes t=33. Replay the two full control draws, ties and all peak records by manual Fisher–Yates, direct digit chart, forward scattering of contributions, predicate scan. Measure the same maximum restricted to t≥66, and the third-largest panel maximum under one common rule there. Compare all three scores descriptively with N1, 199 shared chart permutations fixing 66 (Chart, same seed convention), every one of the 779 other delay pairs (including separate counts sharing exactly one title delay), and 199 packets retaining the repeated openings (Prefix, shuffle t≥23, no doubles including the join). Report ties and read strongest full-run settings for additional controls. Identify the exact interval of long delays producing the same winning text at the same place with a=1,b=−1,C,short=4. Verify all numbers by separate decoding and independent run lengths. Sensitivity analyses can only weaken attribution. They supply no new significance claim.

### Follow-up 2 — Inventory certificates, fixed 2026-12-12T20:19:27Z

If the letter names are wrong, a one-to-one renaming still preserves the number and multiplicities of the required ranks. Without naming any ranks, count distinct outputs and the minimum number of exceptions outside any bank of size 30 (FI uppercase and space, also covers EN), 45 (L) or 53 (L plus eight punctuation), pooled and by panel, over full payloads and t≥66 separately. Check by sorting frequencies and by occupancy layers. Extend the full-payload bound to every common constant seed and to arbitrary panel-specific seeds by using only universal lower bounds, never selecting keys or printing alternative decodes. C is seed-free at t≥33. For P group positions by their seed coefficient and retain a common bank within the panel. Use exact union/intersection bounds over all constant shifts of the seed line, versus independent symbolic propagation. Check all eight legal EN and FI positives and full-rank controls. A lower bound above zero excludes just that strict alphabet. No claim about actual prose or arbitrary preprocessing.

### Follow-up 3 — Cancel arbitrary common history, fixed 2026-12-12T20:20:25Z

Relax to any shared prehistory plus arbitrary shared additive forcing at each payload clock, with c=p+aX[t−4]+bY[t−33]+f[t] in F83. Also allow mixed tap sources CP and PC. Across panels differences eliminate history and f, giving known relative plaintext ranks for specified coefficients. Test containment of each clock column in a translate of S=0..29, L or L plus .,!?'":-. Count minimum exceptions summed over clocks for the four sign pairs per mode and t≥66 separately. Independent checks by cyclic bit intersections and by enumerating translated set sizes. Then prove or leave open simultaneous strict containment for **all** a,b in F83 (including zero) and arbitrary common nonzero scaling of the relative plaintext, by intersecting scale masks. No estimate, decoding, key selection or survivor details. Test full and late domains separately. Independent replay via pair differences against a reference row and rotated bitsets, verify against legal EN/FI samples with random common forcing, scales and coefficients (arm Force, case 0..23, cycling CC,CP,PC,PP and alternating language per four). Reject only on zero survivors, report exceptions for supplied signs only. This is a deterministic implication for restricted alphabets, with no readability inference.

### Follow-up 4 — Let each panel start independently, fixed 2026-12-12T20:22:02Z

Drop all common history assumptions. Keep the two supplied taps and signs, include both mixed sources, drop extra forcing and scaling. For PP, even an arbitrary primer cannot change c[t]=p[t]+a p[t−4]+b p[t−33] after t=32. With one or both taps on C use observed ciphertext instead. Work on 0..26 (EN A–Z plus a consecutive separator surrogate), 0..29, L and L with punctuation. Also use actual W004 EN A–Z plus rank 29 separately. Use only internal constraints, propagate rank domains by enforcing support in each equation, never branch on or recover text. Empty domain excludes. Nonempty is inconclusive. Extract disjoint contradictory windows by cutting at the earliest contradiction and restarting, both forward and reverse, recording a lower bound on exceptions and checking each witness independently by direct tuple supports. Validate on supplied positives including legal private histories and compare with small exhaustive enumeration for soundness. Measure full and t≥66 separately. For fixed charts count deterministic violations directly when both taps use wire. No rescoring.

### Follow-up 5 — Small contradictions and substitutions, fixed 2026-12-12T20:23:25Z

The 30-symbol private-primer result survives on every panel but interval cuts waste unaffected positions. For the two original modes, quantify wire substitutions and alphabet exceptions separately. For P cut down contradictory equation sets by deletion until irreducible under propagation. Pack disjoint equations (wire errors) or disjoint plaintext supports (alphabet exceptions) by removing each extracted core, trying chronological and reverse order. Add a direct two-equation certificate scan, including a hand-checkable witness per sign if available. For C use individual failed equations, exact count for plaintext and a packing of disjoint wire triples plus ceiling(count/3) for wire. Repeat on t≥66 (wire positions can precede the test). Verify all packed cores via independent finite supports and disjointness. Confirm necessary costs on legal first-runo controls with injected substitutions. Report lower bounds only, no repair or changing the primary rule.

### Follow-up 6 — All short/long pairs and affine charts, fixed 2026-12-12T20:24:41Z

Two equations already conflict on E1 for each PP sign. Quantify all 780 pairs 1≤s<l≤40 and four signs in CC and PP under arbitrary private histories, one common affine rank map and alphabet 0..29. Permit the RHS of every fully internal equation to become u times the observed rank plus v (u=1..82,v=0..82), with observed signed wire residual in CC. This covers any affine numbering of the wire or arithmetic progression of 30 plaintext ranks, even with constant bias. PP projects each triple of allowed ranks onto each operand separately. Intersect the projections at shared positions. Ignore higher consistency. CC needs only a single membership. Count uncontradicted tuples on full and t≥66 domains, requiring every plaintext operand in the tested region, with observed earlier wire usable for CC. Include original-delay counts separately. No parameters or readings returned. Only zero excludes. Independent replay by modular sumset membership versus direct tuple loops, order reversed and all counts cross-checked. Validate on legal affine K plants for each pair/mode/sign with varied scales, shifts and private histories. No statistical reinterpretation of the wrong-delay screen.

Follow-up 6 control generation correction, 2026-12-12T20:25:50Z, before the affine Eye calculation. A 135-letter contiguous K positive failed to generate in 10,000 attempts for PP ++ delays 1,2. A double occurs whenever a letter equals the one three earlier. Keep those attempts, then use a K subsequence skipping letters causing a wire double, recording skips. This changes no Eye test or success rule. These are domain checks only.

### Follow-up 7 — Sensitivity to genuine text, fixed 2026-12-12T20:26:19Z

How sensitive is the required maximum to the timing and length of a readable region? Synthetic only. For each original supplied rule and K language, make full nine-panel letter packets, and legal packets with 24 letters starting at 0, 24 letters starting at 66, or 66 letters ending at the last position, in E1,W2,E5 only. Use independent random rank filler elsewhere, reject the complete panel on a wire double. Compare matched all-filler controls. Use the same exact maximum over eight settings, both 199-draw contrasts and Holm decision per packet. Record unique correct-rule maxima, wrong-delay ties and numerical passes. Recompute all actual and a fixed subset of null maxima separately. No readability grading or fitting on these controls. Case i=16*condition+8*language+rule, conditions Full, Early, Late, Long, Noise in order, languages EN then FI. Arms Plant, N1-i and Delay-i (latter two use inner draw numbers as before). Record generation and draw order in code.

### Follow-up 8 — Late plaintext under affine charts, fixed 2026-12-12T20:27:22Z

Follow-up 6 leaves 90 PP tuples for delays 4,33 on t≥66 because its operand projections ignore interactions. Restrict to those two delays. Run full domain propagation on all 83×82 affine RHS maps per sign for that suffix. Count survivors requiring all nine panels, no exceptions, all plaintext ranks in 0..29. Check by independent reverse propagation with explicit pair tables on initial projection survivors. For the full region count how many panels necessarily fail even if each panel gets its own arbitrary private history, using single-step projections and stronger propagation. Confirm every new test admits legal affine first-runo cases. Do not recover any chart or text. If survivors remain, report UNKNOWN. No new attribution claim.

### Follow-up 9 — Are the last late cases genuine? Fixed 2026-12-12T20:28:44Z

Two PP −− affine tuples survive late propagation. Without selecting or revealing any parameters or text, count assignments satisfying every internal equation on the nine suffixes for these tuples. This answers only the relaxed question with the first 33 letters of each suffix free, everything before t=66 unrestricted. Use exact factor elimination with no backtracking, report only aggregate cardinalities or bit lengths. Cross-check via independent residue counts with a different elimination order and prime(s), and by direct tiny enumeration. Zero contradicts that suffix-only relaxation. Positive counts establish feasibility only, with no implication of language. Reflection p→29−p pairs RHS maps, so distinguish reflection duplicates from other freedom. No extension into any recovery task.

### Follow-up 10 — Does any delay in the control range rescue a common offset? Fixed 2026-12-12T20:30:29Z

Follow-up 6 varied the delays but required a small alphabet. Follow-up 3 admits punctuation and arbitrary common time-dependent offsets but fixed the delays. Combine them with shared prehistory, taking all 780 pairs, CC,CP,PC,PP, 83² coefficient pairs including zero and all 82 nonzero scales, using the Follow-up 3 banks. Count simultaneous containment of all columns separately for t≥66 and full. Check by two independent implementations (relative coordinates and common zero initialization, forward and reverse column scans). Validate legal supplied examples for every pair and mode with random coefficients, scales and forcing. Do not retain any passing parameters or rank sequences. Require two complete agreeing counts for exclusion. A positive count establishes alphabet feasibility only. Incomplete enumeration UNKNOWN. This is a deterministic stress test, no statistical credit or expansion of the supplied literal readings.

### Follow-up 11 — Both sources at each title delay, fixed 2026-12-12T20:35:06Z

Return to 4,33. Permit a separate constant coefficient on each of c[t−4], c[t−33], p[t−4], p[t−33] in addition to the current plaintext, plus shared per-clock additive forcing and any nonzero scale as in Follow-up 3. This covers mixtures that none of CC, CP, PC and PP alone implements. Count containment for each bank in full and late domains over 83⁴×82 nominal tuples without recovering keys or text. Check the original two-source restrictions against Follow-up 3, 96 legal random K positives including schedules with both sources at each lag, and independent arithmetic via the inverse filter versus direct substitution. Report only aggregate counts, no recovery or language claim. Zero excludes for that bank. If the two enumerations cannot finish, mark this extension UNKNOWN.

### Follow-up 12 — Can one or two errors hide a passage? Fixed 2026-12-12T20:39:48Z

Return to exactly the eight supplied rules and seed. For each panel and L or L plus eight punctuation marks, test whether any 66 consecutive characters, or separately the entire suffix t≥66, could belong to that bank after at most 0,1,2 arbitrary ciphertext substitutions in the payload. Permit even edits causing doubles, so a failed relaxation excludes legal edits too. Use the entire impulse matrix including edits before the window. For every position pair intersect the permissible delta pairs over the window. Independently verify by reversing the two variables and scanning constraints in the opposite order, using a distinct construction of impulse responses. Check tiny exhaustions and legal corrupted EN/FI positives. Return only threshold counts or lower bounds, no edits, readings or adjusted score. This is a robustness bound for alphabet membership. A survivor does not establish language.

### Follow-up 13 — What does late alphabet feasibility buy? Fixed 2026-12-12T20:44:41Z

The first mixture enumeration counted one late-only 53-symbol survivor. Check the entire family again for the following necessary conditions without returning any parameter, offset, reading or rank sequence. For each column retain the set of allowable common translations only for calculating aggregate bounds. Count the number of possible late vectors by multiplying allowed translation counts, minimum total non-L positions and minimum outside 0..29 under those translations. Separately count compatibility with two simple style constraints on every panel, no consecutive spaces and no lowercase immediately followed by uppercase. These are narrow diagnostics. Finally check whether actual forcing f can be periodic. At t=99..134 all RHS operands lie in the late region. Project the permitted translation triple at t,t−4,t−33 onto f[t], intersect by phase for each period 1..36 and count rejected periods, including 4 and 33. Empty intersection excludes, nonempty is inconclusive because projections forget consistency. Check all diagnostics via independent masks and explicit loops, and test the style and phase calculations on constructed small positive and negative domains and the 96 legal mixture controls. No score, language judgement, key selection or fitting. A finite alphabet survivor by itself earns no lead.

### Follow-up 14 — Exact 33-clock offset check, fixed 2026-12-12T20:54:31Z

The late feasibility diagnostic rejects period 4 but leaves period 33. Check the latter exactly under the fixed title seed 24. Across the same whole mixture family, test if the allowable late translations lie in the affine image of a 33-periodic common forcing. Use F83 row dependence, independent elimination orders and exhaustive combinations of the smallest-domain independent rows. Keep only the number of compatible translation vectors, no fitted coefficients, schedules or text. Cap at 100 million combinations per order (if insufficient, UNKNOWN). Check legal periodic positives generated with the fixed seed, plus small rank-deficient positive and inconsistent image tests. In the separate free-common-history relaxation, if the lag-33 plaintext coefficient is nonzero, equality of f[t] and f[t−33] at t=132,133,134 gives three disjoint five-variable constraints. Count exactly by modular convolution and separate direct enumeration, checking that arbitrary earlier shifts can be supplied by backward recurrence. Otherwise retain just the necessary projection. Count vectors without estimating a key. This determines alphabet compatibility only. Do not select or decode a survivor.

In the scaled equation take missing c and actual plaintext ranks as 24. Also bound the alternate normalization setting missing q=24 (actual missing plaintext 24 times scale). Both tested as necessary image membership, with scale absorbed into the arbitrary 33-period forcing vector. Fix before running 2026-12-12T20:55:25Z.

### Follow-up 15 — Superpose the two title clocks, fixed 2026-12-12T20:56:51Z

The separate period test leaves one genuinely different counter-hypothesis. A sum of a 4-period and a 33-period forcing has 36 independent coordinates, exactly the length of the fully internal late equations. Prove what this implies with arbitrary history. With the fixed 24 start it is a rank-restricted family across the whole panel. Test that joint image on the full mixture grid, counting only simultaneous late alphabet feasibility and no parameter or reading. Use both seed normalizations of Follow-up 14, branching only on allowable output coordinates as an exhaustive counting operation. Check two independent row bases and early dependent-row pruning, legal two-period controls and rank identities. Cap at 500 million partial coordinate assignments per image order, UNKNOWN above this. This last test asks about joint periodic forcing, not literal reading. No further schedules.

## What was run

From the repository root with system Python 3.9.6 and Apple clang++, no installs. The PATH had python3 only and no NumPy, so the exact expansion uses packed integers. The initial compiler wrapper reported a denied xcrun cache write. Direct compiler commands below keep build files local. The first independent column comparison finished before its reference receipt existed and was repeated after the receipt appeared. These setup issues did not change test outputs.

```sh
export TMPDIR="$PWD/generated/work_W564"
mkdir -p "$TMPDIR" results/work/W564
src=scripts/work/W564
for unit in verify affine power residue sweep audit mix mixedcheck errors relax
do
  /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -O3 -std=c++17 "$src/$unit.cpp" -o "$TMPDIR/$unit"
done
for unit in trial replay inventory columns verify private cores affine power late count
do
  python3 -B "$src/$unit.py"
done
for stage in prepare sweep audit
do
  python3 -B "$src/sweep.py" "$stage"
done
for unit in mix mixedcheck
do
  python3 -B "$src/mix.py" "$unit"
done
python3 -B "$src/errors.py"
python3 -B "$src/relax.py"
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -O3 -std=c++17 -DPERIOD "$src/relax.cpp" -o "$TMPDIR/period"
python3 -B "$src/period.py"
/Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -O3 -std=c++17 -DPERIOD -DTWO_CLOCKS "$src/relax.cpp" -o "$TMPDIR/joint"
python3 -B "$src/period.py" joint
```

The generated sweep input was 9,175,901 bytes with SHA256 `72ed3365310461cce75f377a3fc18f75f43a7a6ed732ea87dfa5ee0c1d05a245`. The prepare command regenerates it. The audit scratch duplicate contains the same counts as sweep.json plus elapsed time. Local binaries and temporary inputs were removed after verification.

All receipts below are under results/work/W564. Times are elapsed seconds measured by the scripts, excluding compilation. Some jobs overlapped, with at most two CPU processes. In screen.json each setting row begins with length, negative zero-based rule index, negative panel index and negative payload start. All other case numbers are zero-based. The scripts use one big-endian SHA256 seed per named arm/case and natural panel order. K starts at lines 1242 and 98 of the two supplied books, respectively.

| Script | Receipt | Seconds |
|---|---|---:|
| trial | screen.json | 13.60 |
| replay | specificity.json | 40.15 |
| inventory | inventory.json | 7.96 |
| columns + verify | columns.json, independent assertions | 48.49 + 2.48 |
| private | intervals.json | 19.44 |
| cores | cores.json | 24.95 |
| affine | affine.json | 38.46 |
| power | power.json | 176.10 |
| late | late.json | 30.29 |
| count + residue | counts.json | 2.94, replay 2.95 |
| sweep prepare / sweep / audit | sweep.json, audit.json | 19.98 / 255.60 / 332.17 |
| mix + mixedcheck | mix.json, mixedcheck.json | 472.65 / 966.68 |
| errors | errors.json | 11.91 |
| relax | relax.json | 477.80 |
| period | period.json | 502.03 |
| period joint | joint.json | 493.82 |

## Results

### Supplied readings and replay

All nine raw sequences agreed across physical rows, JSON and CSV. The bodies have 1,027 cells including the nine fixed 66s, leaving 1,018 payload ranks. I read all 72 distinct panel strings, including all continuations after t=65. None sustained English or Finnish. All reconstructed raw glyphs exactly. The strongest run was `KYTEoncAMBLDnJQ`. The W4 passage ends at t=21, before the second delay has seen any payload. A null can easily make longer strings of letters with no meaning.

| Source | a | b | Longest L run | Panel | Start |
|---|---:|---:|---:|---|---:|
| C | −1 | −1 | 8 | E1 | 81 |
| C | −1 | +1 | 10 | E4 | 51 |
| C | +1 | −1 | 15 | W4 | 7 |
| C | +1 | +1 | 8 | E3 | 49 |
| P | −1 | −1 | 13 | W3 | 79 |
| P | −1 | +1 | 9 | E1 | 8 |
| P | +1 | −1 | 10 | W3 | 112 |
| P | +1 | +1 | 8 | W1 | 19 |

N1 had 62/199 maxima ≥15, inclusive p=.315. Wrong delays had 61/199, p=.310. Both Holm-adjust to .620. I read the two strongest control settings across all nine panels. N1 case 143 gave `gIKXLWA GdeXWÖBEV fJVUÄO O` (26, W2), and delay case 93, (33,38), gave `GISFagEjÄnVJlWNSJbÄdJffVY` (25, E4). Both were incoherent. These are control comparisons, with no assumption that the title itself was sampled uniformly.

For an independent expansion let D=a z⁴+b z³³ and let g[t]=a·1(t<4)+b·1(t<33). Apply the following operators modulo 83, truncating to panel length. Here z is a unit delay and s is the seed.

| Operation | Input x mapped to |
|---|---|
| C decode | (1−D)x−sg |
| C encode | (1−D)⁻¹(x+sg) |
| P encode | (1+D)x+sg |
| P decode | (1+D)⁻¹(x−sg) |

For the inverse series sum the contribution of every i,j at lag 4i+33j, with coefficient binomial(i+j,i) times the two signed tap powers. The nonrecursive operators retain only i+j≤1. Packed base 2³² convolution cannot carry between terms since 135·82²<2³². All 16 operators agreed on 135 input impulses plus a seed impulse each, and every actual and primary-control panel in both directions. The first 70 impulse and seed coefficients in screen.json specify every linear row by shifting the impulse and appending the seed column. A wire perturbation changes three positions through t=69 in C and 29 in P, reversed for a plaintext perturbation. All 216 legal rank/EN/FI control panels passed and every single midpoint corruption changed the known text.

### Follow-up 1 — Specificity

All 398 primary controls reproduced their complete peak tuples. Entries below count strictly larger / tied maxima. Late means runs within [66,end), including for the third-best panel under a single rule. The observed late best was P −− on W3. The observed third-best late length was 8 under C −−.

| Comparison | n | Full 15 | Late 13 | Late third 8 |
|---|---:|---:|---:|---:|
| N1 | 199 | 33 / 29 | 39 / 25 | 34 / 80 |
| Sampled delays | 199 | 40 / 21 | 33 / 32 | 36 / 88 |
| Shared chart | 199 | 17 / 29 | 39 / 29 | 33 / 97 |
| Keep body clocks 0–23 | 199 | 30 / 169 | 37 / 27 | 33 / 81 |
| All other pairs | 779 | 110 / 87 | 147 / 123 | 134 / 335 |
| Short fixed at 4 | 35 | 5 / 17 | 6 / 3 | 6 / 18 |
| Long fixed at 33 | 31 | 3 / 1 | 4 / 9 | 6 / 17 |

Long delays 22 through 40 reproduce the entire W4 run with the other settings held fixed. This is forced because all 15 long-tap lookups still return 24. Preserving the opening makes the peak a guaranteed minimum. I also read all nine panels of the Chart winner (18, case 5), Prefix winner (26, case 92) and all-pairs winner (the same 33,38 control). No coherent text.

### Follow-up 2 — Renaming and seed freedom

Every supplied rule uses all 83 ranks. For any one-to-one naming, at most the sum of the k largest frequencies can fit a k-symbol bank. Independently this coverage is the sum over frequency levels h of min(k, number of ranks seen at least h times). For any seed the rank at each position has form x+ys modulo 83. Accumulating its 83 histogram contributions agreed with direct arithmetic. Minimum exceptions below are componentwise, allowing different rules at each minimum.

| Domain | Bank 30 | Bank 45 | Bank 53 |
|---|---:|---:|---:|
| Fixed 24, common bank | 503 | 318 | 234 |
| Fixed 24, late only | 192 | 111 | 79 |
| Arbitrary common constant seed and common bank | 492 | 298 | 214 |
| Separate constant seeds and banks per panel, same rule | 248 | 86 | 18 |

Even the final relaxation needs ≥50 distinct ranks in every panel. This concerns plaintext naming after numeric inversion. Reordering the ciphertext alphabet can change the inversion itself.

### Follow-up 3 — Arbitrary common history and time offsets

Subtracting E3 at each clock cancels the shared start and additive schedule. An arbitrary shared shift of the resulting relative plaintext can be realized by changing that schedule, since the current plaintext enters with coefficient one. Given scale u, each relative value x permits offsets B−ux for bank B. Intersect within a clock, then require a common scale across clocks. A second implementation used zero history, tested all translations for the signed exception counts and matched the counts with E3 differencing. All 24 supplied random controls passed. Of 2,259,592 nominal mode/coefficient/scale tuples, zero fit even 53 characters on the late clocks alone. This includes mixed taps and zero coefficients. For the original signs and unit scale the minimum unavoidable exceptions across the four sign patterns were as follows (full / late).

| Source at 4,33 | 30 | 45 | 53 |
|---|---:|---:|---:|
| CC | 318 / 141 | 149 / 71 | 28 / 13 |
| CP | 320 / 141 | 150 / 67 | 29 / 12 |
| PC | 317 / 137 | 149 / 62 | 32 / 10 |
| PP | 317 / 134 | 149 / 57 | 39 / 16 |

### Follow-ups 4–5 — Private primers and compact contradictions

Discard all equations with t<33. A remaining equation needs only the indicated plaintext operands and known wire ranks. Drop a rank whenever it cannot be extended to even one tuple in an incident equation. Deletion is sound by induction. An empty domain refutes the window. A fixed point can still be globally inconsistent. Greedy disjoint failed windows use the first failing end, or symmetrically the last failing start. A wire substitution can invalidate many subsequent decodes, but in PP it can change just one internal equation's RHS. Thus disjoint **equation** sets lower-bound wire errors. For plaintext exceptions pack disjoint **operand** sets instead. CC wire errors affect at most the equations at offsets 0,4,33. All bounds below use the original fixed rank order and no added forcing.

| Mode | Panels failing 30 in each sign arm | Disjoint windows at 30, full / late | Full at 45 | Full at 53 |
|---|---:|---:|---:|---:|
| CC | 9 | 455–482 / 271–286 | 336–344 | 265–284 |
| CP | 9 | 22–24 / 7–8 | 9–10 | 0 |
| PC | 9 | 99–109 / 52–62 | 52–57 | 21–24 |
| PP | 9 | 15–18 / 3–5 | 0 | 0 |

Both 27-symbol tests also reject every panel for each mode and sign. Zero windows is inconclusive. The 256 tiny checks gave 128 feasible and 128 rejected with no false rejection. All 288 private-history verse panels passed. On 144 further legal paired verse panels the core check never contradicted clean text or exceeded the eight injected substitutions. Only 31 damaged panels forced a positive cost. Small rank changes can preserve alphabet membership.

For PP on E1, each pair below already fails. Both equations refer to the same indicated p, yet give disjoint possible ranges. For example at t=42 under −−, p[42]−p[38]−p[9]=19 mod 83 forces p[42]≥19 since −64 is out of range. At 46 the same RHS forces p[42]≤10. These checks use no guessed earlier ranks.

| a,b | t pair | Wire ranks | Shared index | First permits | Second permits |
|---|---|---|---:|---|---|
| −,− | 42,46 | 19,19 | 42 | 19–29 | 0–10 |
| −,+ | 33,37 | 65,70 | 33 | 0–11 | 13–29 |
| +,− | 33,66 | 65,71 | 33 | 0–11 | 12–29 |
| +,+ | 35,68 | 14,74 | 35 | 0–14 | 16–29 |

Every panel admits a two-equation contradiction for each PP sign. Counts of such pairs across panels in sign order are 118,102,98,77, with overlaps. After packing, bounds for the 30-symbol bank are as follows. Late bounds require all plaintext operands at t≥66. Earlier wire taps remain usable in CC.

| Mode | Minimum wire substitutions, full / late | Minimum plaintext exceptions, full / late |
|---|---:|---:|
| CC | ≥197 / ≥130 | ≥455 / ≥271 |
| PP | ≥107 / ≥7 | ≥72 / ≥7 |

These are separate relaxations. They do not price simultaneous changes, insertions or deletions.

### Follow-ups 6, 8 and 9 — Affine charts and the late boundary

For each CC equation let y be the observed wire residual. For PP take y=c[t]. Test uy+v, u nonzero. An affine transformation of the wire, a constant bias and any common 30-term arithmetic progression for the plaintext can all be absorbed into these two constants. In PP the projection onto each operand asks which of its 30 values leave a possible signed sum of the other two. They fill 59 consecutive integers before reduction. Direct triple tables agreed with this interval calculation, intersection by equation agreed with intersection by variable, and 6,240 legal supplied controls passed (one subsequence as disclosed above).

**Zero of 42,469,440 nominal tuples** survive on the full payloads. On late clocks alone CC still has zero, but PP has 760,570 projection survivors across the entire delay grid. In particular late E1 is only 31 cells, giving no internal PP equation with long delay 33. At delays 4,33, propagation gives the following refinement for PP.

| Signs | Full tuples passing even one panel, projection → propagation | Late tuples passing all panels, projection → propagation |
|---|---:|---:|
| −− | 44 → 0 | 24 → 2 |
| −+ | 28 → 0 | 36 → 0 |
| +− | 54 → 0 | 14 → 0 |
| ++ | 40 → 0 | 16 → 0 |

Eight additional affine positives passed. The two remaining late maps are reflections under p→29−p. For each, the product over panels of exact assignment counts has 1,132 bits (about 4.586×10³⁴⁰ assignments). Sparse factor joins followed by summing out a minimum-neighborhood variable agreed with reverse-tie dense elimination modulo 1,000,000,007 and all 64 tiny whole-space counts. This many ways to satisfy the suffix equations with free entry states offers no specific reading. The product counts assignments of rank vectors, without weighting histories or testing language.

### Follow-up 7 — Synthetic sensitivity

All 64 positive packets selected the correct supplied rule uniquely by longest run. The table counts complete two-comparison **numerical** passes. Each packet was compared against 398 controls, 31,840 control packets total. The C++ scan agreed with the Python decoder on all 80 original packets and six fixed controls per packet. Verse starts were drawn uniformly among fitting offsets, with fresh filler and a fresh start on each rejected panel. Short and long fragments occupied three panels only.

| Plant | EN passes / 8 | FI passes / 8 |
|---|---:|---:|
| Full | 8 | 8 |
| First 24 | 3 | 4 |
| 24 at 66 | 8 | 8 |
| Final 66 | 8 | 8 |
| Noise | 0 | 0 |

Early misses all failed the delay comparison. In contrast, the late and long positives had zero wrong-delay ties. The experiment is small and uses letters-only text. It checks sensitivity under the announced framing, with no owner gate credit.


### Follow-up 10 — All delay pairs with a common clock schedule

Across 780 × 4 × 83² × 82 = 1,762,481,760 nominal tuples, **zero** passed the 53-symbol restriction even on t≥66 alone. The scale is shared, and every clock can use a separate common additive offset. The independent computation scattered signed contributions from each observed position with zero prehistory. It rotated alphabet masks instead of building lists of permitted shifts, and tested the common late clocks in reverse order. All 18,720 counts matched, including the 4,33 reference cells. Both programs admitted all 3,120 legal positive controls. Bank sizes are nested, so failure for 53 also certifies failure for 45 and 30. Counts include duplicates from zero coefficients.


### Follow-up 11 — Simultaneous feedback

Write z for delay and q for scaled plaintext. In the equation

`(1 + d z⁴ + e z³³) q = (1 − a z⁴ − b z³³) c − f`

a,b,d,e range over F83. Allow any common initial history and any common f. A nonzero scalar maps q back to plaintext. The leading 1 ensures an inverse for every finite panel. After removing shared terms, the two filters commute. One implementation applies the inverse to E3-relative wires once per d,e before applying the numerator. The other computes q in order on the original wire, starting from zero. The same translation test then applies. Both checks passed 96 legal controls, including 16 single-source and eight cancellation cases.

Both implementations counted **one late 53-symbol survivor among 3,891,582,322 nominal tuples**, none for 30 or 45 and none on the full payloads for any bank. No survivor sits in the one-source-per-tap restriction. This is a feasibility count only. There was no null test of that larger family for statistical excess, and the arbitrary offset at each clock is a large freedom.

### Follow-up 12 — Two arbitrary substitutions

For a fixed reading let h be its inverse impulse. Substitutions of magnitudes u and v at j and k change position i by u·h[i−j]+v·h[i−k], taking negative lags as zero. Each target position imposes an allowed set of (u,v). Intersecting them across each window answers feasibility exactly in the relaxed wire space. One scan used the binomial response and forward bit intersections. The other generated basis responses directly and inverted nonzero coefficients, reversing variables and constraints. Both agreed with eight tiny direct edit searches and accepted all 16 twice-damaged verse controls. Code 3 means at least three edits.

Across 3,464 panel-rule windows, no rule could make a 66-cell window lie in L, or even in the punctuated bank, with at most two substitutions. When the test window is the whole suffix starting at 66, every reading still needs at least two. Exactly two can pass the relaxed L constraint in just one panel-rule cell and the punctuated constraint in seven. All seven are P. At most three panels pass under any one rule. This says nothing about a specific corrected wire or a shorter clause.

### Follow-up 13 — Why the late survivor is inconclusive

Under the punctuated alphabet the 69 late clocks permit about 7.196×10⁵¹ translation vectors. Only 17 clocks force a particular translation. At 13 clocks only E3 remains, leaving 53 choices apiece. Even with this freedom the 424 late characters require **at least 71 punctuation marks** and, separately, ≥166 characters outside uppercase and space. A path avoiding consecutive spaces exists. No path avoids all lowercase-to-uppercase transitions. That style test assumes conventional casing and can fail on names or abbreviations.

The independent checks used E3-relative and zero-history coordinates. Per-clock choices were counted with bit intersections and by enumerating shifts. A two-layer reachability calculation linked successive clocks when every still-present panel complied with the style constraint. Both traversal directions agreed. For the schedule test, project each fully internal late equation onto the allowed forcing values by sums of three translation sets. Intersect these projections at equal phases. Periods 1–14 and 16 fail, including 4. Period 15 and 17–36 pass this necessary test, which forgets the shared operands. Period 36 has no repeated phase in the tested region. All 96 legal controls and the constructed style and period checks passed.


### Follow-ups 14–15 — Restrict the added schedule

For each fixed prehistory write the late E3 vector as a constant plus a matrix times the forcing phases. E3 spans the full 135 clocks. Its allowed late ranks are precisely the per-column translation sets in the E3-relative calculation. Choose independent rows in increasing domain size, enumerate their allowed values and require every dependent row to take an allowed value. Any independent output coordinates can be prescribed by definition of row independence. This therefore counts image points exactly. Row insertion and column elimination used opposite tie orders and verified every dependence against the original matrix.

With period 33 the count is **zero** for both standard seed 24 and the alternate scaling. Under arbitrary common prehistory the same restriction instead permits about 1.2103×10⁴⁶ late vectors. To see the difference, the fully internal interval [99,135) contains only three repeated phase pairs. Equality of f[t] and f[t−33] at each t=132,133,134 links translations at t, t−4, t−33, t−37 and t−66. The three index sets are disjoint. Convolving counts in F83 and direct five-variable sums agreed. Multiply the three counts by the sizes of all untouched domains. The long plaintext term allows backward extension. Given a periodic forcing and the last 33 reference values, solve each earlier reference equation for its oldest unknown, moving backward. Other panels follow by their already fixed differences, which vanish before t=0. This uses unrestricted common history and unconstrained earlier plaintext.

For a sum of two periodic terms there are 37 phase coordinates but one redundant constant. On the first 33 of any 36 consecutive clocks all long phases occur once. The last three repeat the first three long phases one short phase later because 33 is 1 modulo 4. Their three differences specify a path through all four short phases. Hence **any** 36 consecutive values of f are realizable. Free history then imposes no extra restriction on the late translations. With fixed history the 36-dimensional image is constrained across all 69 late clocks. Its rank is exactly 36 because the last 36 forcing values can be read from the internal equations on those clocks.

The joint image has **zero** admissible points for both seed normalizations. The two elimination orders agreed without hitting either cap. Each schedule test admitted 16 legal K controls, skipping any letter forcing a wire double. The rank-deficient positive and inconsistent image examples also passed. All mixture passes loop over the complete nominal family so that no surviving parameter has to be stored between tests.


## Limits

The wrong-pair result measures specificity within the announced range. The title and all panels were already public. The test does not estimate how many ideas a researcher might have tried before choosing this one. Re-encryption is necessary but automatic for a correct inverse, even on noise. Readability was assessed on the supplied settings and the strongest controls. The other tests checked mathematical necessities only, without selecting a fitted key or text. No owner gate was run.

The strict alphabet arguments require their stated charts, resets, histories and linear laws. Late-only compatibility assumes no restrictions on earlier plaintext unless specified. The free-history counts, unrejected phase projections and nonempty domains do not establish that the actual source is prose. Arbitrary glyph permutations, other tokenizations, nonlinear feedback and different framing remain open.

## Next

No further W564 run recommended. The signed title rules, the whole wrong-delay range, both-source linear extension, fixed and free history, periodic offsets and two-error tolerance have been tested. Further widening would require a separate source for a new alphabet, framing or mechanism.

WORK_SUMMARY id=W564 verdict=NOTHING readable=no gate=none eye_data=yes minutes=50
