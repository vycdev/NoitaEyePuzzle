# W754 — Test verse openings with a separate feedback value for every letter (Codex worker, GPT-6, 2026-12-14 15:01:26–16:01:35 UTC)

## Result

Neither Kalevala book supplies openings for E1 and E4 under the tested letter-feedback rule.
Of 31,321,872 individual starts across settings, 31 reached 40 characters and none reached 64. The longest reached 42.
Even seven changed letters per 80-character excerpt cannot resolve the primary contradictions.
A repeating key allowed some passages to fit separately, but none worked together.
The result concerns these sources and rules. It gives no reading of the Eyes or exclusion of other texts.

## Test as fixed before running

Tier 1, W754 only, batch 45. All published inputs and opening relationships already exposed. This is a decision problem about supplied excerpts. No fitting of Eye keys, reading of uncribbed letters, gate, statistical discovery test or literal decipherment. The only write paths are this note, scripts/work/W754, results/work/W754 and generated/work_W754.

**Overlap.** Targeted searches of notes/IDEAS.md and data/research-map.json for plaintext/letter feedback, feedback tables, bipartite graphs, verse openings and W720/733/735 found no matching test. IDEAS 1054-QROW uses quadratic shifts in an accumulator. [W733](WORK_W733.md) used linear taps with a free common clock and its scattered-letter join had differences between current letters. [W720](WORK_W720.md) fixed the shuffled rows. [W735](WORK_W735.md) counted repeated triples under clock permutations. Here a free entry of a second table depends on one previous plaintext letter. Its values need have no arithmetic relation to the spellings. W746 uses the previous glyph instead.

**Inputs and masks.** Verify every digit triple in data/derived/trigrams.csv against data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Replay results/work/W671/deck.json from identity with s = 234899046, p = 2147483647, advance s = 16807s mod p before R(n) = floor(((n−1)s + floor(p/2))/p). Swap i with R(i+1) for i descending from 82. Use D9 after nine draws (1465118639), D after 82 (278659395), D again after the singleton (1914101305). Check external c0 from slots 74..82, c1,c2 = 66,5 and common prefixes of 24 and 20 from c1 on the first and last triples. Use W733/shared.py and W721/w721lib.py. Keep earlier fields. For start c1 or c3, SD reads y from the fresh deck with the previous glyph removed, initially B[0] or 5. Reset per panel, t starts at zero. Verify by inverse positions and forward operations.

For each matched stop reset the stream too. W735/w735lib.py fresh shuffle Q of 0..81 at each event with 81 rounded draws, i = 81 down to 1. Use P = Q (W) or Q inverse (I) consistently, z = inverse P at y. Separately subtract one R(82) per event from y (R). Independently check positions, draws and masks. Record trace aliases.

**Sources and cells.** Separately take data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt including front matter, NFC uppercase, runs outside A–Z (also ÅÄÖ for FI) replaced by a single space, trim ends. Space last, EN27 and FI30. Every word start with at least 80 characters available. Use W733 source and scatter conventions, retaining every offset even for repeated excerpts. For each of 3 stops × 2 frames × 3 masks × 4 delays × 2 books = 144 cells require

    z[t] = X(x[t]) + H(x[t−d]) mod 82, d in {1,2,3,4}.

One sentinel for all negative indices in both openings, H unrestricted including collisions, X injective. Screen E1 and E4 separately through 40 then 64, join the two survivor lists at 64 under one X,H and extend those same pairs to 80. Ordered pairs in one book, including identical offsets. Record first failures and counts. No inferred table retained.

**Decision algorithms.** A uses a difference graph on X and −H. Propagate offsets within components. Reject a nonzero cycle or duplicate X value within one component. Fix one component translation globally and branch exactly on disjoint placements of the remaining X sets. B independently eliminates sparse equations over 2 and 41, back substitutes in terms of free variables and combines residues before testing injectivity. Use a second placement search. A connected component has precisely one free additive translation since every edge fixes a difference. Across components the only remaining constraint is disjointness of the translated X sets. Unseen X entries fit unused ranks because the alphabet size is at most 82. Unseen H entries are free. Thus passing is sufficient for these prefixes alone. Both methods must agree on first failures and tiers. For common failure labels prioritize a cycle, then forced X equality, then packing at the first infeasible length.

**Checks and rule.** Exhaust tiny tables and compare both algorithms, including joined constraints and infeasible placements. Python Random(754) for bilingual full-scale plants through masking and stable deletion, repeated and identical offsets, wraparound, noninjective H, disconnected components and join-only cycle conflicts. Include changes detectable in just one prime field. Two million attempted 64 joins per cell, 1,500 CPU seconds per traversal. Count capped work, disagreements and unverified negatives as UNKNOWN. Fully verified empty joins mean NOTHING only for those supplied passages, starts and laws. An 80 pair warrants follow-up only, with no table recovery or SIGNAL from compatibility. No adjustment of this decision after seeing results.

### Follow-up 1 — Remove the choices of start, delay and row shape

Fixed after both primary traversals agreed (31 starts reach 40, none reach 64). Keep E1/E4, 80 characters, both books and matched stops. Use **every** contiguous offset including spaces, separately repeat after deleting spaces. Allow any fixed positive lag, represented by d = 1..80 since d ≥ 80 uses only the sentinel. Alongside W,I,R include W735's C,CI (cumulative Q[t] composed on the left, and inverse) and U (identity), collapsing the duplicate D identity at the singleton stop. This gives 34 distinct named trace pairs before checking for further aliases. Allow a completely arbitrary injection from current letter to z per previous letter including sentinel. A previous letter shared by two events must have matching equality of current letter and z. Conversely this pairwise check guarantees that each row is a partial injection and can be completed independently. This contains the primary sum law, as well as shifts with arbitrary arithmetic and even unrelated rows.

Test singles and then both openings together under shared rows, including equal offsets. Also test the original X + H condition on all individual 80 survivors and on any surviving joint pairs. Use (A) lists of events by previous letter, testing many traces in parallel and (B) differences between equal-letter and equal-z occurrence pairs, excluding delays with matching contexts. Use direct row construction and pairwise replay on joins. Compare all survivor identities and counts. Check synthetic reset, repeated and lagged inputs, arbitrary injective rows outside the additive family and incompatible joins. Cap at 2,000,000 cross pairs per book, treatment, trace and delay and 1,500 CPU seconds per traversal. A verified empty result applies to this larger supplied-source model alone. Compatibility earns no positive inference and would localize the dependence on the extra freedom. No change to the primary rule.

### Follow-up 2 — Is the stream position the problem?

Fixed after the arbitrary-row exercise. Return to the primary word starts, spacings, SD, W/I/R and d = 1..4. Allow **0 through 65,535 extra raw calls** after each matched stop, fixed for the pair. For D and D after the singleton, test the union of skip counts 0..65,536 relative to D and restore multiplicities. Keep D9 separate. This yields 144 × 65,536 named cells, 96 × 65,536 + 48 after exact state aliases. For both sides at 80, first require equal residuals whenever the supplied current and lagged letter pair repeats, including sentinel edges. For survivors require the full additive decision from the primary test. Join any remaining offsets in their original cell. Check the no-skip slice against the primary. Retain counts, no table values.

Index the phases by equal unmasked events, intersect the required equality sets, then test cycles and injections. Split the phase range into blocks as necessary. Independently use a second draw/permutation construction, a second intersection or inverted list search and the other additive decider. Compare all candidate counts and identities. Include planted phases at the boundaries and the singleton seam, both languages, both orientations and the rounded draw, and tiny direct agreement. A cap of 1,500 CPU seconds per traversal and two million joins per cell applies. Only fully checked phase ranges count. An empty result concerns the stated delays and books, with no inference about the rest of the generator orbit.

### Follow-up 3 — How many changed letters could the primary negative tolerate?

Fixed before computing error bounds. Primary 144 cells only, both individual sides of every 80-character eligible start. Seek a uniform certificate that even **seven arbitrary plaintext substitutions per excerpt** are insufficient. Allow an edit at i to erase the constraints at i and i+d entirely when in range. Ignore injectivity. This relaxation includes every substitution of the text holding the clock fixed. It also covers a changed residual at i alone. It does not cover a displaced clock, insertion or a changed ciphertext glyph before SD inversion.

A contradictory alternating cycle must lose an edge, so some position in the cycle or d before it must be changed. Pack contradictions with pairwise disjoint sets of such positions, and where that bound is insufficient, branch on every possible change hitting one contradiction. Prove a failed budget by verified disjoint supports or exhaustive branch coverage. Independently validate the negative certificates against the original text and residuals using incidence cancellation and direct sums, checking remaining edges and every branch. Test by brute force on tiny erasure instances, planted bilingual passes and changes at both ends. Record failures to certify separately from successful proofs. A surviving relaxation gives no changed passage or positive evidence. Cap at 1,500 CPU seconds including replay, no more than 100,000 branch nodes per individual proof, with unfinished cases UNKNOWN. No extension into uncribbed letters.

### Follow-up 4 — Could two earlier letters explain the failures?

Fixed after the seven-edit proof. Use the same word starts and 18 trace pairs as the primary. Keep 80 characters. Permit a different unrestricted lookup at each of **any two positive delays simultaneously**. Include zero or one effective delay. A delay of 80 or more contributes a constant and equal delays combine, giving 1 + 79 + 3,081 = 3,161 effective delay sets. Drop even X injectivity. Subtract each table's sentinel value from its entries and add that constant to X, so its contribution is zero before the delay. This tests a superset of every such additive rule.

For each side and start, test the current indicator columns and lagged copies against z, first mod 2 with all 36 sides together and then mod 41. Failure before a new lag activates propagates to all later lags. Compare forward row elimination with clock-space column bases, including parity rejections and independent calculation of the odd-prime consistency of every survivor. Join any doubly consistent starts at 80 using both moduli and one set of letter columns across both sides. Check exhaustive tiny decisions, seeded bilingual controls with late and adjacent delays, noninjective feedback, one-prime conflicts and a join-only contradiction. No dependence on additive relations between neighboring letters. A verified empty result excludes the two-table feedback extension on those inputs. A consistent system would be only a relaxation, with no attempt to infer tables. Two million joins per cell, 1,500 CPU seconds per traversal. Keep caps UNKNOWN.

### Follow-up 5 — Remove the warm-up bound for the one-draw mask

Fixed after Follow-ups 2 and 4. This separate arm tests the primary 80-character word starts and d = 1..4 with y from each D9/D and c1/c3, for **every** nonzero Park–Miller state before the first rounded draw. No orbit assumption is needed to include every possible skipped continuation. Only R, no change to P. A complete contradiction on either side suffices for the pair, but attempt both. No search for uncribbed letters or extraction of a state or key. Here the number of phase choices makes an exact arithmetic cover preferable to sampling.

Take signed alternating cycles whose coefficients c cancel every letter and lag context. Write m for the cycle length, v = c·y mod 82, a = Σ c[t] 16807^(t+1) mod p. Then c·R must equal v+82k in [−81m/2,81m/2]. Rounding errors are at most 1/2 per event. Consequently a s/p, modulo one, must meet the interval from (v+k_min−m/2)/81 to (v+k_max+m/2)/81. This follows by reducing (v+82k)/81 modulo one. Use short cycles to obtain a box for the lifted coordinates u. Find short integer rows B with B a = 0 modulo p, using approximate lattice reduction for speed only. Then B u is integral. Certify the integer relations and the map from these integer coordinates back to s exactly. Enumerate an enclosing integer box by outward exact bounds. Test the actual rounded values on candidate states, then full consistency if needed. No pruning by floating point.

Check incidence, bounding arithmetic and phase projection independently. Compare two traversals with independent cycle or box and generator replay and both full deciders. Use exhaustive small prime control orbits comparing all legal states with direct trials, plus 82-rank bilingual plants including seam states and wraps. Keep per-side counts, no recovered state or letters. Require complete agreement before excluding any input. A complete negative concerns these R-masked excerpts only. Incomplete covers or disagreements stay UNKNOWN. Limit each traversal to 1,500 CPU seconds and each cell to two million joins as before.

### Follow-up 6 — Combine the two broad relaxations for E1

Fixed after the two full-state R traversals. Follow-up 1 removed the text alignment and delay assumptions only at the given states. Follow-up 5 removed the state assumption only on the short-delay word starts. Now combine them on **E1 alone**, necessary for every E1/E4 pair. Use all 80-character windows at every offset including spaces and again after deleting spaces. Both books, SD D9/D c1/c3, every positive delay (80 represents the whole tail), every nonzero state s. Test R(82) and also F(82) = floor(82s/p), each with one advance per event. No extra deck or unmasking choices. A negative in this arm says nothing by itself about the separate E4 support.

Use the same certified arithmetic cover. For F the lifting interval for a cycle is [v−m/2,v+m/2] divided by 82, since the positive and negative terms are equal in number and each floor error lies in [0,1). At large d the first d positions all use the sentinel. Once a prefix has nine independent repeated-letter edges, use those pairs for a shared cover of **all** delays at least that long. Replay any surviving state against every such delay at full length. Shorter delays use whole-window cycles. Inspect exact corner states, direct small prime orbits for both samplers and bilingual plants including non-word starts, stripped spaces, d = 79 and d ≥ 80. Check the two traversals independently, including every negative tail shortcut. A verified empty result excludes just these supplied E1 windows, without any warm-up or lag bound. Count any caps as UNKNOWN. Cap 1,500 CPU seconds per traversal, with whole treatments and jointly verified offset blocks recorded if interrupted.

### Follow-up 7 — Short replayable failure certificates

Fixed while the all-delay cover runs. The primary byte logs agree on 31 individual offsets that reach 40. For **all** of these, reconstruct the SD inputs and unmasking directly from CSV in plain Python. Confirm the last feasible prefix separately. For the very next event, record an alternating walk with nonzero sum around a closed cycle or zero sum between distinct X vertices. Verify cancellations and arithmetic directly. Select examples by greatest reached length within failure type, then language, mask tag, side, lag and offset. A discrepancy invalidates the affected primary negative pending investigation. This is a replay of the finite decision, with no ranking of source texts.

### Follow-up 8 — Can changing the spacing rescue an excerpt?

Fixed after the two spaced/unspaced treatments and the substitution proof. Those results leave clock shifts open. Return to the primary 144 cells. Start at the original eligible word offsets. At **every** normalized space independently, emit one space or omit it without advancing the clock. All nonspaces stay as written, and an excerpt must have 80 emitted characters. Do not wrap at the end of the book. This covers mixtures of run-together words and preserved breaks, with an exponential number of potential treatments. Same shared sentinel, X and H as in the primary. Do not change clocks for any other reason.

Branch in reading order. Prune a subtree only on a proved cycle contradiction or exhausted source. At 80 require the full additive and injection checks. Compare independent traversals using rollback graph differences and sparse modular pivots, counting viable prefixes and comparing any 80 survivors. Check brute-force short sources and bilingual planted mixed choices with interactions across omitted spaces. Join surviving 80 paths within their original cells if needed. Cap at 1,500 CPU seconds per traversal and two million joins per cell. Unfinished coverage stays UNKNOWN. A verified empty result applies only to these spacing choices.

### Follow-up 9 — Is a repeating key missing?

Fixed before testing an extra clock term. The single-draw arithmetic cover does not address a hand-written key. Keep primary 80-character word starts, both SD frames and d = 1..4. For each of the 18 primary traces and four unmasked SD traces U, allow an additional arbitrary common digit per clock residue and a common additive advance per complete period. Specifically allow z[t] = X(x[t]) + H(x[t−d]) + C[t mod q] + b floor(t/q), mod 82, with arbitrary C, arbitrary b and no injectivity restriction. This includes b = 0 and arbitrary starting phase. Test all q = 1..32, using the maximal periods 17..32 because any multiple includes the smaller period by expanding C and scaling b. This covers 22 × 4 × 2 × 32 = 5,632 named cells, 2,816 sufficient. U removes the dependence on any seeded clock mask. No claim for unrestricted nonrepeating clock digits.

Compare subtraction one period apart to direct elimination with explicit clock columns. Check parity first and then mod 41. At 80 join the survivors with one common pair of tables and one clock, separately per book. Retain the cross-panel constraints at the first period when subtracting. Verify tiny table images, planted progressions and discordant panels, including nonunit multipliers of the period. Empty verified joins exclude only these augmented excerpts. Consistency alone gives no reading. Keep caps UNKNOWN at 1,500 CPU seconds per traversal and two million joins per cell.

### Follow-up 10 — Direct full-state audit of the rare exact cycles

Fixed after A of Follow-up 6 recorded five exact nine-cycle images and zero full matches. The replay is still running. Locate **every** window in the A blocks where an image passed all nine exact cycle constraints, by replaying only blocks with nonzero exact increments. Use the same rule for B, up to 16 distinct (text treatment, offset, frame, sampler, lag or tail) cases in total, A first and then B in log order. For each, check the selected nine cycles by direct enumeration of states 1..p−1, no lattice projection or interval filter. Compare distinct exact counts after confirming incidence and integer signs. Test the complete length and the entire indicated lag range directly for each nine-cycle survivor. Include the longest rounded-mask primary witness (EN E4 at 136,564, D c1 R, d = 3) as a separate stress test using its repeated pair first. Check states near 1, p−1 and the rounding seam, and exercise a full-prime positive control. A discrepancy invalidates the affected full-state claim until resolved. Limit to 1,500 CPU seconds including block replay. Keep the audit separate from the complete traversals. No state retained.

## What was run

All code is under [scripts/work/W754](../../scripts/work/W754/). Run from the repository root with the pre-existing eyeloop Python 3.12.15 and NumPy 2.5.4. The system python3 lacked NumPy. No installation. The primary inputs, their hashes and the exact cell-level counts are in [primary.json](../../results/work/W754/primary.json). The names D9, D and D1 in the receipts mean the three stops in that order. Time indices and book offsets are zero-based. The 80-character eligibility rule is applied before any prefix tests. References to offsets always use the corresponding normalized treatment.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
s=scripts/work/W754
g=generated/work_W754
mkdir -p "$g" results/work/W754
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/modules"
for prog in scan rows phase erase two orbit gaps period
do
  clang++ -std=c++17 -Wall -Wextra -O3 "$s/$prog.cpp" -o "$g/$prog"
done
python -B "$s/run.py"
python -B "$s/rows.py"
python -B "$s/phase.py"
python -B "$s/erase.py" 7
python -B "$s/two.py"
for prog in orbit wide
do
  python -B "$s/$prog.py" A
  python -B "$s/$prog.py" B
  python -B "$s/$prog.py" compare
done
python -B "$s/witness.py"
python -B "$s/gaps.py"
python -B "$s/period.py"
clang++ -std=c++17 -Wall -Wextra -O3 -fsanitize=undefined -fno-sanitize-recover=all "$s/direct.cpp" -o "$g/direct"
python -B "$s/direct.py" C
python -B "$s/direct.py" A
python -B "$s/direct.py" B
python -B "$s/receipts.py"
```

The two full-state traversals can run concurrently. All other commands can run singly. Each native traversal is single threaded. Counts include multiplicity. Apple clang 21.0.0 built the native code. The [manifest](../../results/work/W754/manifest.json) records script, binary, bulk and receipt sizes and SHA-256 digests. Wall and CPU measurements, generated logs containing times and build-specific hashes can vary on replay. The large files stay local. The inputs named above and W709, W720, W721, W733 and W735 support code are the scientific read set.

| Native test | First CPU seconds | Replay CPU seconds |
|---|---:|---:|
| Primary | 38.13 | 58.45 |
| Arbitrary rows | 4.89 | 13.54 |
| Extra raw calls | 25.75 | 27.46 |
| Seven edits | 17.95 | included |
| Two delays | 33.94 | 53.39 |
| All R states | 13.86 | 15.47 |
| Wide coverage | 703.19 | 1,052.44 recorded |
| Mixed spaces | 37.74 | 38.49 |
| Periodic clock | 11.07 | 18.73 |

These are search-process times, with the direct control costs separately in the receipts. No statistical threshold or sampled-null claim is involved. Contradictions test necessary identities, with positives and constructed negatives to check the implementation.

## Results

### Primary

No starts reached 64 on either side. **Every 64 join and every 80 extension is empty.** There were 1,902,753,395,208 nominal ordered offset pairs across the menu. The single-side tests decide them all without evaluating their product. No join cap, no plaintext output or candidate reading.

| Book | Characters | Eligible starts | Distinct 80s | Ordered pairs per cell |
|---|---:|---:|---:|---:|
| EN | 804,424 | 145,980 | 145,472 | 21,310,160,400 |
| FI | 539,802 | 71,533 | 70,988 | 5,116,970,089 |

The 18 unmasked trace pairs are distinct even modulo multiplication by any unit and a common additive offset. This holds for either side alone and for the pair at lengths 40, 64 and 80. The trace checks included SD physical replay from both starts, every raw glyph against the digits and the known deal, common c1,c2 and triple prefixes. Each clock permutation was checked against a jump-ahead construction.

| Book | Side | Starts × 72 | Reach 40 | Reach 64 | Longest | First failure on cycle | First failure on X collision |
|---|---|---:|---:|---:|---:|---:|---:|
| EN | E1 | 10,510,560 | 9 | 0 | 41 | 8,049,152 | 2,461,408 |
| EN | E4 | 10,510,560 | 20 | 0 | 42 | 8,305,712 | 2,204,848 |
| FI | E1 | 5,150,376 | 0 | 0 | 39 | 4,135,030 | 1,015,346 |
| FI | E4 | 5,150,376 | 2 | 0 | 40 | 4,257,442 | 892,934 |

All 31,321,872 first failures agree byte for byte. Of the 31 cases at 40, 23 stopped there, six reached 41 and two reached 42. A failed prefix stays failed on extension, so binary search locates the first conflict exactly. No first failure required intercomponent placement. The counts in each file's `fail_counts` run in pass, cycle, collision, placement order. `depth[i]` counts starts reaching exactly i characters before first failure. The empty joins have no observed depths.

In [decision.hpp](../../scripts/work/W754/decision.hpp) A traverses the labelled graph and rotates component sets as 82-bit masks, largest first. B eliminates differences in reverse order, pivots feedback columns first, and back substitutes. Each dependent X is one free variable plus a residue. The eliminated columns agree between fields because coefficients stay ±1. Of r and r+41 for r mod 41, only one has the required parity. A collision in just one field is harmless. B fixes the first nonsingleton component and branches on the fewest legal anchor positions using explicit occupied slots. Both defer singletons.

[Controls](../../results/work/W754/controls.json) include 155,520 tables on three letters and four contexts mod 6, all four-edge multisets and all label vectors. Both decisions agree with direct images on 1,769,040 instances, 646,704 feasible. For six letters with two triple components or three double components, all 46,656 labelings each agree with direct shift enumeration. Respectively 10,368 and 14,688 need a placement rejection after passing internal distinctness. All 728 planted checks pass, including 144 physical bilingual mask/lag cases, identical starts, two-component cases and conflicts introduced by +2 or +41. For instance, repeat each letter d times in ABB… and BAA… with distinct A,B. Alter all occurrences of the final A-after-A contribution on the right. Each side remains legal on its own. The first joint cycle failure arrives at clock 2d. A separate join fixture has three equal starts plus a near copy, 16 pairs at 64 and 10 or 6 at 80 depending on the last digit.

### Follow-up 1 results

[rows.json](../../results/work/W754/rows.json) covers 4 × 34 × 80 = 10,880 cells and 13,440,047,680 individual trials with duplicate offsets retained. Rows absent from the sparse `rows` object have no survivors on either side. The two scans agree byte for byte on survivor IDs and reasons. A walks the earlier events in each row, masking out incompatible traces in parallel. B computes the possible lags for each pair of times, then removes lags where exactly one of the letter and rank equalities holds in the same context. A direct grouped-pair oracle checks all 1,200 control cells. No additional unit/translation aliases.

| Source | Offsets | E1 row matches | E4 row matches | Cross pairs | Joint row matches |
|---|---:|---:|---:|---:|---:|
| EN | 804,345 | 2 | 4 | 0 | 0 |
| EN without spaces | 658,352 | 129 | 147 | 138 | 0 |
| FI | 539,723 | 0 | 0 | 0 | 0 |
| FI without spaces | 468,177 | 2 | 1 | 0 | 0 |

All 285 individual matches fail the original additive test. The 138 candidate pairs all fail even with unrelated injective rows. Thus the absence of matches at 80 extends to arbitrary row shape **for these sources and traces**.

### Follow-up 2 results

[phase.json](../../results/work/W754/phase.json) covers 9,437,184 named cells or 6,291,504 after phase aliases. The two full-deck starts differ by one draw, so shifts 1..65,535 measured from D have multiplicity two. Parallel edges alone reduce 1,368,483,909,552 distinct-setting single-side trials to 20,657. The counts by lag are 0, 1, 12 and 20,644. All 20,657 fail a cycle check. Restoring multiplicities gives 31,019 of 2,052,710,203,392, all rejected.

A intersects bitsets for equality to the first occurrence of a letter pair. B reverses the transpositions, reconstructs the generator by powers, and iterates the rarest list for consecutive occurrences of each repeated pair. Both produce the same candidate and failure records. All 12 planted phases including both ends and the singleton seam are found. There are 1,008 direct phase comparisons. In a separate no-skip check, my first NumPy encoding of an edge times 128 overflowed int16. The assertion stopped that check. I replaced the encoding with direct comparisons in sorted edge groups. All 31,321,872 no-skip checks then passed. The native logs had already agreed and retained the same hash on rerun.

### Follow-up 3 results

[erase7.json](../../results/work/W754/erase7.json) certifies **at least eight substitutions out of 80 per individual excerpt**, even without X injectivity. This is a lower bound. It gives no claim that eight suffice. The first structural packing certifies 30,398,458 negatives, alternative orderings handle 768,684 and the remaining 154,730 have individual proofs. The last group uses 2,824,200 nodes in total and at most 2,565 for one proof. No caps. The separate verifier checks incidence cancellation for every variable, nonzero residual, absence of erased positions, disjoint edit supports for a packing and complete child coverage for a split. The control checks include all six-character binary inputs against all 0/41 outputs, three delays and budgets 0..2, plus 2,000 random direct deletion checks and 96 full-scale checks. All 38,960 agree.

### Follow-up 4 results

[two.json](../../results/work/W754/two.json) covers 24,752,109,348 individual trials across 3,161 delay sets, two books and 36 sides. Prefix rejection reduces this to 2,809,691,280 parity tests with 36 right-hand sides packed together. Forward row and transposed column checks agree. Zero and one effective lag leave no parity survivors. Two effective lags leave 3,415 EN and 206 FI cases. **All 3,621 fail mod 41**, even allowing equal current spellings. No 80 pairs to join. The two traversals agree on the individual parity survivors, the odd-prime outcomes and the first contradiction that closes each delay suffix. The tiny mod-6 oracle agrees on all 124,416 checks, with 72,936 feasible. The 186 full controls include bilingual, late-delay and conflicting pairs.

### Follow-up 5 results and full-state certificate

For R, every primary word start on each side fails at **all 2,147,483,646 nonzero states**. This includes every possible common continuation and even unrelated states at the two resets. Across the four SD frames, two openings, two books and four lags there are 6,960,416 single-window tests, representing 14,947,379,529,356,736 combinations with states. There is no need to identify a continuation, to assume a full generator period or to loop over this product.

Here is the arithmetic behind [cover.hpp](../../scripts/work/W754/cover.hpp) and [orbit.cpp](../../scripts/work/W754/orbit.cpp). The certificate uses nine short cycles, with signed incidence checked on the actual X and H inputs. Write a for their vector of coefficients on the initial generator state, and B here for a 9 by 9 integer matrix of relations. For any compatible state s, the intervals in the protocol contain a vector u = a s/p + w for some integer vector w. The rounding errors bound each coordinate separately. Two exact checks turn this box into a finite state list.

1. Check B a divisible by p, so n = B u is integral. Project the interval box outward for each row and enumerate **all** integer n in the resulting product. An empty coordinate range ends the test.
2. Check a vector λ such that λᵀ B is divisible by p and g = (λᵀ B/p) a is nonzero modulo p. Then λᵀ n = g s modulo p, hence every possible s occurs as g⁻¹ λᵀ n modulo p. Check the inverse by multiplication. No claim about basis quality or real-valued inversion is needed. A loose box or a repeated image only costs time.

The first traversal uses forward spanning forests, tracks λ through integer row operations, projects signed endpoints, recurses over integer coordinates and advances the stream by multiplication. The replay reverses the forest order, enumerates allowed signed rounded sums, computes a new λ by eliminating Bᵀ mod p, projects by centers and radii, steps through a mixed-radix counter and jumps by precomputed powers. Floating point only suggests short relations. Before ruling out a state both use exact integer bounds and checked congruences. They can select different cycles, so the intermediate volumes need not match.

| Traversal | Integer vectors enumerated | Images inside all nine intervals | All nine exact rounded cycles | Full passes |
|---|---:|---:|---:|---:|
| [A](../../results/work/W754/orbitA.json) | 210,434,961 | 10,196 | 0 | 0 |
| [B](../../results/work/W754/orbitB.json) | 133,602,729 | 6,598 | 0 | 0 |

Counts of images here include multiplicities. All 288 controls agree, including 3,604,320 direct state checks at five small primes with 200 valid states, plus full-prime cases. At the large prime the generator starting states used for plants include 1, p−1 and both sides of the rounding seam. No state was selected from Eye data.

### Follow-up 6 results

[A](../../results/work/W754/wideA.json) and [B](../../results/work/W754/wideB.json) both reject all 2,470,597 E1 offsets over the four treatments in Follow-up 1, for all 80 delay classes, four SD frames, R and F and every nonzero initial state. That represents 3,395,562,658,148,263,680 nominal offset/lag/frame/sampler/state combinations. The repeated-letter prefix cutoff leaves 50,574,379 separate window and delay covers per frame and sampler. Each side of the replay finds the same cutoff histogram in every treatment.

| Traversal | Sampler | Integer vectors | Inside intervals | Exact nine cycles | Full passes |
|---|---|---:|---:|---:|---:|
| A | R | 11,504,578,378 | 548,270 | 0 | 0 |
| A | F | 116,578,837 | 6,554 | 5 | 0 |
| B | R | 19,788,551,171 | 925,553 | 3 | 0 |
| B | F | 183,395,754 | 9,973 | 0 | 0 |

All 224 plants passed, including 111 in the long-delay shortcut. The small-prime direct loop checked 2,406,100 state/lag cases, 2,202 feasible. The long-delay search uses only prefix equations to screen states. A state can survive that screening without matching any full window.

A transient interruption stopped B during unspaced English. [resume.py](../../scripts/work/W754/resume.py) continued the same executable from the last logged boundary, offset 491,520, through 658,351. The previous and suffix log hashes are in the receipt. The first 974.877 CPU seconds plus 77.5614 seconds on the suffix account for all recorded blocks. Any in-flight fraction of the interrupted block was discarded. No wall time is imputed to the gap. A fresh run uses the uninterrupted commands above. Both complete input hashes, offset counts, and verified decisions agree. I also replayed Follow-up 5 after adding the F branch and verified that all non-timing fields were unchanged.

### Follow-up 7 results

[witness.json](../../results/work/W754/witness.json) lists all 31 paths or cycles for the offsets reaching 40, with payload times and residuals. The standard-library replay (0.36 CPU seconds) reads CSV digits, deals via modular powers and integer remainder comparisons, reads physical deletion lists, checks the trace hashes and separately propagates X + H on each last feasible prefix. It verifies all 29 cycle failures and both collisions.

* EN offset 136,564 in E4, D c1 R, d = 3 reaches 42. The same ordered pair occurs at clocks 22 and 42. Its residual would have to be both 39 and 46.
* EN offset 684,762 in E4, D1 c1 R, d = 4 reaches 41. The path at clocks 9, 6, 25, 24, 10, 29, 41, 18 has alternating sum 24 − 68 + 49 − 13 + 49 − 20 + 9 − 30 = 0. Only two different X endpoints remain after cancellation. Their values would coincide.

The other length-42 case illustrates why checking identical input pairs alone misses failures. EN offset 310,165 in E4, D c3 I, d = 1 closes the cycle at clocks 39, 35, 7, 10, 32, 4, 38, 42. The signed sum 39 − 25 + 43 − 10 + 40 − 48 + 26 − 28 is 37 mod 82, where a cycle needs zero.

### Follow-up 8 results

[gaps.json](../../results/work/W754/gaps.json) gives 14,888,479,414 possible 80-character paths in EN and 374,784,195 in FI before looking at ranks. Counted by backward dynamic programming and independently by choosing the emitted spaces before each possible final character. No choices after the last emission count. Over both sides and 72 settings per book this represents 2,197,909,959,696 paths. Both traversals made 3,175,557,041 extension checks and agreed on the 2,735,566,730 prefix extensions passing the cycles, including dead ends near the end of the source. **No 80 paths pass even before enforcing injection.** Longest cycle-consistent lengths were 48/50 EN and 47/46 FI for E1/E4 respectively.

The first tiny test exposed a formatting error in my path-count output that reversed the decimal digits. I fixed the formatter before the Eye spacing run. The 384 tiny controls exhaust 2,990 spacing paths with 451 consistent and 188 injective, checked by direct table enumeration. All 192 bilingual mixed-spacing plants passed. A uses rollback weighted unions and tries an emitted gap first. B skips first and rolls back pivots in both fields.

### Follow-up 9 results

[period.json](../../results/work/W754/period.json) records 612,516,608 single-side tests across 2,816 sufficient settings. On replacing q by mq, copy the q-digit sequence m times with successive advances of b and use mb as the new advance. This works even when m is a nonunit. Subtracting clocks q apart removes C and leaves one b. Requiring agreement across panels for the initial q residuals then suffices for the same C everywhere. Direct elimination with explicit clock columns confirms these results.

| Book | E1 passes mod 82 | E4 passes mod 82 | Joined trials | Pass joint parity |
|---|---:|---:|---:|---:|
| EN | 815 | 858 | 7,298 | 0 |
| FI | 79 | 93 | 120 | 0 |

Only maximal periods 29, 30, 31 and 32 have single survivors. They yield respectively 4, 18, 36 and 7,360 pairs across 183 nonempty cells. The largest join is 224. Of all 7,418 pairs, 1,372 use U. **Every pair contradicts the shared equations already modulo 2.** This is where the requirement to share tables and the clock does real work. The mod-6 control checked 5,971,968 systems (667,008 feasible) by direct enumeration. All 288 full-size checks passed.

### Follow-up 10 results

[directA.json](../../results/work/W754/directA.json) and [directB.json](../../results/work/W754/directB.json) cover every rare case. The replay extracted and checked the selected signed cycles, then advanced two modular sums through every nonzero state to test the first repeated pair. It evaluated the remaining exact cycle sums directly and propagated the original 80 equations on each survivor. The enumeration used no lattice bounds. Each of the five F and three R cases had **exactly one** state satisfying the nine chosen cycles, and **none** satisfying the complete equations. All eight were individual delays, not long-delay shortcuts. In the extra E4 stress check 26,184,864 states passed the first repeated pair and none passed the combined cycles. The [full-prime plant](../../results/work/W754/direct_control.json) had one exact and legal state, recovered by the direct check.

My initial audit code iterated the capacity of an index array instead of its nine selected entries and stopped on an invalid index. I corrected both loops and used undefined-behavior checks for the final direct runs. The cover itself always used nine. The interrupted audit produced no credited result. The completed A and B direct checks took 36.13 and 27.21 CPU seconds including block location. The positive control took 4.18 CPU seconds.

## Limits

* This is a deterministic supplied-excerpt negative. It says nothing about whether the texts should have been taken from these editions in the first place. No key or uncribbed letters were recovered. No recovery gate, literal reading or statistical significance claim.
* The relaxations were tested separately. The all-state result applies to one rounded or floored draw per clock in the indicated scopes. The 81-draw permutation masks have only the bounded warm-up test. The tests do not combine every delay, clock, edit type and extra feedback table.
* No cap affected the reported exclusions. The interruption is included in elapsed minutes. Corrections and the resumed block are described above. All 17 compact result files including the manifest total 260,255 bytes, largest 98,214 bytes. No files were staged or committed.

## Next

1. Test the supplied openings with one arbitrary digit per clock shared between panels. Cancel it between E1 and E4, then test the two independent letter tables by parity before mod 41. The single-side filters vanish, so first benchmark an indexed join on one frame and one lag. Estimated 60–90 minutes for a feasibility pilot.
2. For the permutation masks, count surviving phase sets as the range grows and test whether a full-period intersection index is practical. Estimated 45–60 minutes for a memory and throughput pilot. The one-draw rounding proof cannot be assumed for shuffles.

WORK_SUMMARY id=W754 verdict=NOTHING readable=no gate=none eye_data=yes minutes=60
