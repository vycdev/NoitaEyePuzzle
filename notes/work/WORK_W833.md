# W833 — Mix two letters with the preceding pair of deck ranks (Codex worker, GPT-6, 2026-12-15 05:41:26–06:34:37 UTC)

## Result

No literal key completed even one panel. The longest legal prefix was seven letters.
For every invertible two-letter mixer with feedback from the preceding pair, the nine panels need **at least 77 distinct letter values** on these traces. The proposed limit was 37.
Even E3 alone cannot fit 37, so letting each panel choose its own key and alphabet does not rescue the rule.
Moving the feedback to any earlier adjacent pair or adding one rank from the pair before last also failed.
The comparison packets failed too. This excludes the specified rules and supplies no reading of the Eyes.

[36-setting index](../../results/work/W833/index.csv) · [Literal trials](../../results/work/W833/literal.csv) · [Main proof](#literal-and-free-trials) · [Correction and rerun](#correction-to-follow-up-3--check-the-restored-directions) · [Controls](#controls-and-comparisons)

## Test as fixed before running

Tier 1. W833 only, including batch 58 and the batch 46–47 conventions. All nine panels, forks and proposed copies are exposed. No new holdout. Only literal decoding and tests for impossibility. No fitted Eye recovery, reading from an anonymous decision, statistical claim or gate. Own only this note, scripts/work/W833/, results/work/W833/ and generated/work_W833/.

**Prior overlap.** Targeted searches of notes/IDEAS.md and data/research-map.json for Direct83, pair feedback, invertible pairs, rank pairs and mod-82 mixing found no exact match. IDEAS line 28323 uses pairs of raw labels over the field of 83 elements with supplied passages. [W716](WORK_W716.md) used single-rank feedback, [W733](WORK_W733.md) two older plaintext letters and a common running key, [W735](WORK_W735.md) clock shuffles and copy statistics. Here both current ranks and both preceding ranks act together after removing the clock shuffles. There are no text or copy assumptions in the decision.

**Inputs.** Check data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order against every base-five digit triple in data/derived/trigrams.csv. Check the first two body labels 66,5 and common prefixes of 24 and 20 from c1 on the outer triples. Rebuild results/work/W671/deck.json from identity with s=234899046, p=2147483647. Before every call advance s to 16807s mod p. Exchange index i with nearest integer to i s/p, descending from 82 through 1. Check c0 from slots 74..82. Pair D9 after nine draws with 1465118639, D after 82 with 278659395 and unchanged D after one further draw at i=0 with 1914101305.

**36 settings.** Reset each panel at c1 or c3, keeping prior fields including external c0. SD deletes the preceding glyph from fresh B each time, initially B[0] at c1 or c2's glyph at c3. Read zero-based y. M starts with B at c1 or swaps c2's glyph to the top at c3. Read slot r>0 as y=r−1, swap the top and r, rotate the tail left by zero (U0) or r (U1). A barred read fails the setting. Shuffle a fresh 0..81 at every clock from the matched stream with 81 descending exchanges. P is this list throughout or its inverse throughout. Set z[t]=P[t]⁻¹[y[t]], t=0 at the chosen start. Use scripts/work/W721/w721lib.py, W735/w735lib.py and W733/shared.py, check independently by physical printing, inverse positions and jump-ahead draws.

**Literal trials.** Pair consecutive z from t=0, resetting at every panel. In arithmetic mod 82 let x=M z+N zprev+b, zprev initially (0,0). At an odd end use x=z without any change. For each of W709's eight KEYWORDS, take the first six cyclic Unicode code points a through f of the original word. M is the upper shear by a times the lower by b, N has rows (c,d),(e,f), offset zero. Use distinct in-alphabet keyword letters first then unused letters in order. EN27 is A–Z with space last, FI30 adds ÅÄÖ before space. Use j or floor(82j/A) for keyed index j. Thus 1,152 settings and 10,368 panel trials per packet before bars. Record first illegal values, replay the numerical pairs forward and read every complete literal panel. Require sustained English or Finnish under one setting and independent exact regeneration of all nine panels including framing for a solution.

**Free decision.** Allow every M with determinant a unit, every N and offset vector, any common set of ≤37 letter values. Test 27 and 30 too. A row of M is nonzero modulo both 2 and 41. Normalize its first nonzero current coefficient to one in each field. Combine 3×42 directions by the Chinese remainder theorem and test all 82² preceding coefficients per direction (847,224 projections per setting). Stop on distinct value 38. Unit scaling and translation preserve the number of values within a row. Independently group all primitive current rows by unit multiplication, count forward occurrences from observed pairs and compare first failures at 28, 31 and 38 for every projection after undoing the representative change. If needed, restore all 40 scales and 82 translations per surviving row, require independence in both fields and bound the union of both supports and every unpaired singleton. Verify anonymous witnesses in memory only. First conflicts use panel order then pair order.

**Controls before the Eyes.** Use labelled Python Random streams rooted at 833. Exhaust tiny composite rings 6 and 10 for legal matrices, primitive directions and feedback rows, checking union decisions against direct enumeration with odd ends. Include determinants divisible by just one prime and primitive rows having no unit entry. Adapt W733/controls.py's planted packet and finite comparison pattern. Use the complete local data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately including front matter, NFC uppercase, runs outside language letters to single spaces and trim. Check 48 nine-panel practice packets split evenly between languages, cycling settings, with independent arbitrary N, invertible M, offsets, odd and even lengths and exact physical replay. Check literal round trips as well. Compare all decisions on eight common uniform body relabellings c1 onward (c0 unchanged, c3 uses the retained new c2) and eight common uniform permutations of slots 0..73 on both decks, preserving dealt tails and generator instructions. Recompute bars and projections each time. Descriptive only.

**Forks.** Under a shared suffix the rank difference follows −M⁻¹N per pair. If N is invertible a nonzero pair difference persists, though a moving deck may hide it. Expect mostly long forks, with short returns possible for singular N. Measure batch 47 X₄ on 2,000 edits per language and k=1..4. Cycle the literal settings, draw uniform 80-letter book windows, change each of k letters from offset 20 to a uniformly chosen different letter and keep the suffix. Count from the first different glyph to the start of the first four equal ones, censor beyond 40. Report median and share ≤4.

**Decision.** NOTHING requires literal misses and checked exclusion of every two-row combination at 37. Compatibility alone is UNCLEAR. Any capped, failed or unchecked decision remains UNKNOWN. Allow 1,800 CPU seconds per route on Eyes and 600 on comparisons, at most two heavy processes. No change of rule after looking.

Primary protocol recorded 2026-12-15 05:43:06 UTC before computation.

### Follow-up 1 — Can the longest panel alone rule it out?

Fixed after the primary Eye run, before the E3-only search. All primary projections failed early, but on a single panel the union of **two** rows might matter. Drop every other panel. Allow any M,N,b and chart just for E3. Keep the 36 settings, all pairs from t=0 and the reset. There is no singleton in either E3 frame. The question is exact feasibility at 27, 30 and 37. A negative for all 36 would also exclude independent parameters, charts, starts, clock directions and mechanical settings for each panel. A pass to this weaker test means only that E3 alone is insufficient.

Repeat both row enumerations on this panel. For any pair of normalized supports, factor out one common affine permutation. It suffices to leave the larger support fixed, apply each of the 40 units and 82 translations to the smaller and test the union. Require independence modulo both primes. No anonymous letter values or keys will be retained. Verify by two independent joins, one filtering by containment on part of a transformed support, one tracking all allowable translations together. Check both against direct finite comparisons, including a dependent pair, near misses, planted positives and random supports. Repeat on the same sixteen comparisons within remaining CPU budgets. No changed primary rule.

### Follow-up 2 — Drop parity, reset, end rules and common pair alignment

Fixed before testing this relaxation. A legal rank set of size ≤37 occupies at most 37 residues modulo 41. Ignore parity completely. In each of the 36 traces allow **each panel** to start its pairs at either t=0 or t=1, with no change to the deck or clock trace. Ignore the first pair output (so even independently chosen initial states are free), the possible leading single and every trailing single. Use every interior transition. Any row nonzero on the current pair modulo 41 has one of 42 normalized directions. Test all 41² preceding coefficients per direction. The unknown intercept and unit scale do not affect support. A setting fails if no direction and phase choices leave at least four of the 41 residues missing in common. This would exclude even forward laws z=A x+B zprev+c mod 41 for arbitrary A, including singular A. A nonsingular A can be inverted. A singular A has a nonzero left null row, yielding a projection constant on all the transitions.

Measure robustness by determining the **largest number of panels** that can jointly fit even one row at 37. Score arbitrary subsets of the nine and arbitrary phases on those subsets. Require two implementations agreeing on the maximum and a positive replay at that size, plus complete coverage above it. Use intersections of per-panel missing masks, checked by a different search order or independent counting of four missing residues. Check exhaustive tiny phase/subset choices and fresh legal examples with odd starts, scrambled parity and arbitrary initial states. Apply to the same 16 comparisons within the remaining budgets. This is a necessary test only. Any compatibility is inconclusive, and a negative applies only where the specified projection must exist.

### Follow-up 3 — How many distinct letters would the original family need?

Fixed after the E3 and phase tests, before measuring full support. Return to the primary pair rule and frames. No limit of 37 in this follow-up. For every cell compute the **exact minimum common alphabet size** over both rows, all scales, offsets and singletons. Consider a row by the ranks it never produces. To omit k ranks from the common alphabet, two independent rows must have k holes coinciding under a relative affine permutation, and some common affine placement of those holes must avoid the fixed singleton ranks. Search down from the maximum possible k with proof of impossibility above the best construction. Verify the construction in memory by forward replay without saving any key or letter stream. A size above 37 would quantify the primary exclusion. No inference about language or a different cipher.

Group the 12 possible binary rows per projection modulo 41 for efficiency. Compare two independent ways to tally every missing rank, and independent affine tests (relative placements versus canonical classes of subsets of holes). Check by direct enumeration on small cases, including singleton restrictions, singular and mixed nonunit rows. Repeat on the same comparisons within remaining budgets.

### Follow-up 4 — Could the feedback pair be older, or straddle two pairs?

Fixed before testing delayed feedback. Stay with the 36 traces and t=0 pairing. Test each row modulo 41 as in Follow-up 2, using any two adjacent previous ranks at an arbitrary fixed delay d≥2 **in letters**, possibly different for each row. For pair start t=0,2,… use (z[t−d], z[t+1−d]). If neither is available use one arbitrary constant vector shared across panels and early times. Ignore a transition with just one available delayed rank. Ignore singletons. Give the unavailable and available stretches separate offsets and even separate sets of 37 residues. Every full rank row must fit individually on both stretches. Thus finding no row is sufficient to exclude all these delays, including the pure no-feedback case. Longer delays past every panel are identical.

For each of 42 current directions check when the unavailable prefix already has 38 residues. For all shorter delays whose prefix can fit, test all 41² previous coefficients on the available suffix. Verify with a second implementation using a different ordering and independent construction of the two stretches. Compare exact direction/delay counts and test short and long delays, both parities, zero taps and planted rows against direct enumeration. Repeat the comparisons under remaining cumulative CPU budgets. Passing a row test says nothing about a reading. A cap, mismatch or incomplete check leaves that part open.

### Follow-up 5 — Why did any short practice forks return?

Fixed after the X₄ counts and before examining their causes. On the original 16,000 paired edits replay the printing by independent inverse positions, compare every first difference and return, and separate agreement of ranks from agreement of glyphs. With T=−M⁻¹N, after the last edited pair the difference evolves by T. On a two-dimensional space over a field the kernel of T² already contains every vector that ever reaches zero. Apply this separately modulo 2 and 41. The prediction is that SD cannot give four equal glyphs after the first difference unless the rank difference dies, since the last three imply equal ranks including a whole pair at or past the final edited pair. Do not assume this for M.

For every sampled original window and setting, also count **all** substitutions at those k positions (all k changed), keeping all other letters fixed. Count eventual disappearance of rank differences by joining contributions of the two edited pairs after two further steps, verify by independently sweeping the possible second-pair differences modulo 41 and checking parity or direct enumeration. Record conditional fractions, cancellations and nonreturns by reader, language, length and chart. This is practice arithmetic only. It supplies no Eye decision or evidence for a particular edit.

### Follow-up 6 — Add one more rank from the pair before last

Fixed before testing an extra tap. The nearest longer memory uses both previous ranks plus one of the two from the pair before them. In each original trace and each row, allow either older position independently. Drop the first two outputs in pair units and any final singleton, retain t=0 pairing. Test modulo 41, leaving parity entirely free. Enumerate 42 current directions, 41² coefficients on the immediately preceding pair and a nonzero third coefficient at t−3 or t−4, plus the zero case only once. This gives 42×41²×81 rows per trace after removing aliases. Stop when 38 different values are forced. No row implies exclusion of both positions, including mixed choices between decoder rows. A pass at this relaxation cannot supply a reading.

Check the two arms and zero case separately with independent enumerations over opposite ends of each trace and different direction charts. Validate known positive examples with independent preceding coefficients, both extra positions, zero, free initial pairs and odd lengths. Compare smaller direct instances and all sixteen comparison packets subject to the same cumulative caps. If the measured cost would exceed the comparison budget, keep the completed comparison cells and label incomplete coverage UNKNOWN. No change to the primary rule.

### Follow-up 7 — Are the short-return mechanics specific to the eight keys?

Fixed before any free-matrix fork calculation. Extend the practice question to **all** invertible M and unrestricted N, weighting matrices uniformly, with no change to the Eye test. Hold the same actual 16,000 edit differences fixed. In input coordinates let H=−N M⁻¹. For fixed M, H ranges bijectively over all matrices as N varies. Over each field independently, classify the two pair differences u,v as both zero, only v nonzero, only u nonzero, nonzero and proportional, or independent. In the first four cases reduce the differences to zero or the first basis vector, in the last to the two basis vectors. A nonzero ratio between proportional vectors is absorbed by scaling H, preserving the delay after the second pair. For a one-pair edit measure from that pair directly.

Enumerate every H over both fields and count when the state first vanishes at the last changed pair, one pair later, two later or never. Check by an independent rank and kernel count, with exhaustive smaller fields and direct changes of basis. Combine exact cumulative counts by multiplication and apply to the observed edits. Repeat batch 47's 2,000 edits per language and length on the same passages and substitutions, with fresh independently uniform invertible M and uniform N and offsets. Check the first-zero predictions, X₄ and physical replay. Fractions describe these substitutions and a uniform matrix law only. They are neither p-values nor Eye evidence.

### Follow-up 8 — Exhaust the rare printed returns

Fixed before the exhaustive glyph calculation. The sampled forks rarely return, and checking the hidden rank state does not settle a moving deck. Take every alternative substitution already counted algebraically in Follow-up 5, in the same 16,000 contexts under the eight literal words. Compute the exact X₄ distribution through the censor at 40. Separate returns with persistent rank differences from true returns of the rank generator, and count vanished rank differences without a printed return by 40. Do not equate four matching glyphs with agreement thereafter. For SD, once the rank difference is known to persist, the four-glyph condition is impossible by Follow-up 5. For M retain even those cases through censoring.

Compare the difference recurrence with direct inverse shears and two physical slot representations. Check against the original practice windows and the exact rank counts. Test both moving rules, both alphabet shapes and SD on fully enumerated short controls before the longer ones. Keep aggregate counts only. Stop the computation by 90 minutes from the job start if needed, marking any uncovered cells UNKNOWN. Practice only. No new Eye test or statistical conclusion.

### Follow-up 9 — Boundary checks on the full ring

Fixed before constructing additional practice cases. The original EN/FI packets are comfortably below 37. The E3 result instead depends on what happens at the limit when both rows fit separately. Construct 48 further nine-panel packets with **both** languages in each, fresh independent N, all eight literal keywords across the controls, and exactly 37 different ranks used in each pair position. Retain the actual panel lengths and a common rank chart in the valid case. Include supplied ranks as calibration characters to force exact coverage. Check physical encryption and both full scans. A valid 37-chart must be admitted. Then replace one symbol throughout the second row to change its parity counts up to exchange, preserving its size. This blocks an affine match of the planted supports but might leave another pair. Measure any such alternatives without assuming a negative. Check singleton handling separately with 37 even symbols and a final lone odd value in one panel while other singletons remain even.

Independently decide compatibility at 37 by matching canonical support orbits when every surviving row has exactly 37 values, otherwise use the complete lift and union test. Verify physical witnesses or any changed verdict. These additional boundary tests are validation only. They neither change the Eye rule nor count as a recovery gate.

### Follow-up 10 — Two successive edits and the long printed return

Fixed after observing transient four-glyph returns in practice. A single X₄ does not settle whether the pair rule can reproduce **both** early forks in order. Use the exposed batch 47 shapes as templates on fresh practice text only. One uniform 80-letter Kalevala window per shape and literal setting (all 1,152 settings per shape). For E1/W1 require differences throughout c25–28, agreement c29–32, differences c33–36 and agreement c37–49. For E4/E5 require differences c21–24, agreement c25–27, a difference c28 and agreement c29–31. Raw c means t=c−start. Change every plaintext letter exactly where a glyph difference is wanted, to any different letter. Keep every other letter the same. In particular c27 is coupled to c28 in the same pair. This is a deliberately conditional practice test, with no supplied passage or Eye reading.

Count joint substitutions and settings with at least one, partitioned by alphabet, reader and whether the first edit restores the preceding rank pair and printing state before the next edited pair. Compare direct continuation against reuse of equivalent states or a separate exact filter. Verify every counted setting by replaying a representative through the physical encoder. A pass establishes only that the shape can occur, a failure only that the specified substitutions in those windows cannot give that shape. No p-value, Eye exclusion or new settings after seeing the results. Stop this extension by 90 minutes from the job start, marking incomplete coverage UNKNOWN.

### Follow-up 11 — Does the short second fork force the SD word?

Motivated by the practice hits and inspection of the eight public transition matrices. This is a retrospective algebraic consequence, with the following verification fixed before checking all differences. Keep Follow-up 10's E4/E5 practice assumption (letters change exactly at c21–24 and c28 and the continuation remains common through c32), start c1 or c3, SD only. Forget the sampled windows, the clock permutations and all glyph values. Does matching the second fork force NOITA and a 41-step difference in the Finnish spaced chart? At c26 and c27 matching predecessors and glyphs force equal ranks. At c28 the common predecessor forces different ranks. At c30 and c31 both ranks must again agree. Enumerate the possible rank differences p at c25 and d≠0 at c28, with all four other constraints and a legal nonzero letter difference at c28. Independently drive the recurrence from each p and letter change. Any pair surviving is necessary only. Require a physically replayed practice example to establish that a surviving option occurs. The primary result and wider models are unchanged.

### Follow-up 12 — Exhaust the tiny input packets as well as the keys

Fixed before the all-input check. The initial tiny tests covered every legal matrix and feedback choice on selected packets. Now take **every ordered pair of length-five panels over modulus 6**, including the two trailing singletons. Check the full distribution of exact support masks over legal M,N,b for each four-pair input. Compare a normalized-row join with every scale and offset restored against a direct unnormalized enumeration using chart containment and subset inversion. Require exact agreement on all masks before applying the singleton union, then count every singleton assignment and record the least feasible size. Check the global counts against an independent count of words by support size. This is a finite validation of the decision method only.

### Correction to Follow-up 3 — Check the restored directions

The new modulus-6 all-input check stopped on its first discrepancy. I had mapped the final field direction to (0,0) by reducing its index modulo the prime. The correct direction is (0,1). Inspection found the same mistake in holes.cpp when converting a stored support back to its row for the affine joins. The two support scans themselves used the correct directions, but both joins shared the wrong conversion. The original upper bounds on missing ranks were therefore unchecked. The main 37-value test and E3 join use separate direction lists. Preserve the earlier minimum receipts as superseded and charge their CPU time. Before rerunning, require an exhaustive bijective round trip on the 847,224 row indices and direct re-evaluation of every candidate's missing mask from its restored coefficients. Repeat both joins on all 36 Eye traces and 576 comparisons, keeping the rule unchanged. Fix the two tiny field directions and rerun the all-input check from the beginning.

### Follow-up 13 — Regression at the corrected direction

Fixed after the corrected run, before the new regression packets. Test the repaired minimum routine on twelve nine-panel controls where one planted current row is (0,1) modulo 41. Include full-ring rows (41,42) with neither entry a unit. Require that just the two planted normalized rows fit 37 individually. Force all 37 letters into each pair position. In the companion change one value throughout one position so the two marginal parity counts cannot be matched and their union is 38. Require exact minima 37 and 38 by both joins, forward replay, and agreement with the separate 37-limit decision. Failure would reopen the affected minimum claim.

### Follow-up 14 — Group equivalent constraints to check ten billion small-ring inputs

Fixed before testing this compression. Extend the length-five panel-pair check to modulus 10. For each prime factor, W is the row space of the two previous-rank sequences and the constant sequence. V also includes the two current-rank sequences. Group inputs by the two nested spaces W ⊆ V, enumerating all prime-field packets before the final singletons. A pair of decoded rows must lie in V and span V/W after reducing modulo W. Conversely an invertible linear change of two rows reaches every such spanning pair, and the previous coefficients and offsets supply arbitrary W rows independently. All attainable ordered pairs therefore have equal multiplicity. Combine the two fields, count these outputs by their actual support, and compare with unnormalized row/key enumeration on a representative of every group. Then add every ordered pair of singletons. First require exact agreement with every aggregate from the full modulus-6 check. Verify the total and word-count identity at modulus 10. This tests the same projection, independence and endpoint rules, without applying a new test to the Eyes.

## What was run

[Scripts](../../scripts/work/W833/) and [results](../../results/work/W833/) are local. Use the existing eyeloop Python 3.12.15 with NumPy 2.5.4 and Apple clang++ 21.0.0 on arm64. The system python3 lacked NumPy. Nothing installed. Reproduction from the repository root uses the following commands. Do not disable assertions. The native programs exchange trial data through pipes. Binaries are disposable. No bulk text or key files.

```sh
set -e
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
s=scripts/work/W833
g=generated/work_W833
mkdir -p "$g" results/work/W833
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/modules"
for tool in crt orbits join phases holes delays extra all_edits shapes all_tiny
do
  clang++ -O3 -std=c++17 "$s/$tool.cpp" -o "$g/$tool"
done
python -B "$s/controls.py"
python -B "$s/screen.py" eyes
python -B "$s/screen.py" comparisons
for part in single phases holes delays extra
do
  python -B "$s/$part.py" control
  python -B "$s/$part.py" eyes
  python -B "$s/$part.py" comparisons
done
for part in forks uniform all_edits boundary shape_check shapes short_return all_tiny regression spaces check
do
  python -B "$s/$part.py"
done
```

[Manifest](../../results/work/W833/manifest.json) lists SHA-256 and sizes. [Primary receipt](../../results/work/W833/eyes.json) also pins input data. The commands serialize the drivers for convenience. In the actual work some independent runs overlapped, with at most two heavy processes. Durations and hence receipt hashes can vary. A module-name collision on first launching uniform.py was fixed before that calculation by putting W833 ahead of W733 on its import path.

| Decision | Eye wall s | All comparisons wall s | Eye native CPU s A / B | Comparisons native CPU s A / B |
|---|---:|---:|---:|---:|
| Main, including literal | 11.80 | 157.48 | 8.03 / 2.38 | 108.59 / 31.84 |
| E3 alone | 11.14 | 202.57 | 7.01 / 3.27 | 127.14 / 60.97 |
| Free phases modulo 41 | 4.35 | 54.84 | 2.26 / 1.69 | 29.15 / 21.94 |
| Unchecked first minimum run, superseded | 1.98 | 32.40 | 0.84 / 0.84 | 14.08 / 14.16 |
| Corrected alphabet minimum | 3.99 | 60.81 | 1.62 / 1.72 | 25.65 / 26.74 |
| All adjacent delays | 11.43 | 193.70 | 3.91 / 7.20 | 66.17 / 122.79 |
| Extra tap | 26.68 | 316.59 | 12.24 / 13.92 | 145.66 / 165.58 |

Counting Python and unattributed child CPU against **both** routes gives upper totals 40.85 / 35.95 seconds on Eyes and 573.94 / 501.53 on comparisons. This includes the superseded run, stored for audit only in [superseded.json](../../results/work/W833/superseded.json) and not repeated by the reproduction commands. No cap or unresolved cell. Initial practice and tiny checks took 25.30 wall seconds. Follow-ups 5, 7, 8, 9 and 10 took 13.59, 8.17, 284.71, 45.34 and 85.96 wall seconds respectively. All reported durations are measured, without summing overlapping runs as time spent.

All Python random streams use the string `833/` plus the arm, then slash-separated indices. See model.py, controls.py and the drivers. In particular labels/0..7 randomize every body label with one permutation per packet, heads/0..7 permute the same slot indices for both starting decks, and edits/EN/1 through edits/FI/4 reproduce the book draws. Main practice uses practice/0..47. No comparison changes the generator or c0.

## Results

### Literal and free trials

All digits, 1,036 labels, dealt slots, generator stops, opening checks, inverse ranks and physical reprints agreed. There were 36 distinct unmasked packets with no barred reads. Starting at c1 gave 511 full pairs and five singletons. Starting at c3 gave 502 pairs and five singletons. In the receipts W is the list, I its inverse, F2 means c3 and F3 means c1. J is the consecutive chart and S the spaced chart.

The eight words (NOITA, SAMPO, LUMIKKI, SALAKIELI, KIRJOKANSI, TAIVAANNUPPI, KORTITRIIMUJA and EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE) gave eight distinct matrix pairs and 32 named word/chart combinations. With 36 traces that gives 1,152 literal settings. [All 10,368 panel trials](../../results/work/W833/literal.csv) failed. The counts for legal lengths 0 to 7 were 7,068, 2,229, 722, 210, 82, 44, 12 and 1. The unique longest was W2 with s9-M-F2U1-W, KIRJOKANSI and FIJ. Value 57 failed at raw c10. The full numeric outputs were checked by composing and undoing the shears separately from the matrix calculation. There were **zero complete literal panels to read**.

A primitive current row (a,b) satisfies gcd(a,b,82)=1. Its residues are nonzero vectors in both fields. There are 3×1,680=5,040 such rows, including 80 with neither coefficient a unit, such as (2,41). A unit fixing the row must be 1 in both fields. Thus every orbit has size 40. Multiplying the *whole* row by that unit permutes the 82² possible preceding coefficients, so none can be lost when normalizing. A constant shift also preserves the number of distinct values. Either output row of a legal matrix must be in this enumeration. Conversely two current rows form a legal matrix exactly when they are independent in both fields. There are 6×1,680×1,640=16,531,200 legal current matrices before N and the two offsets.

Route A combined normalized field representatives. Route B marked all unit multiples of each previously unseen primitive row and used forward counts over the panel transitions. After multiplying the preceding coefficients by the inverse of the representative change, all three first-conflict indices matched for every one of **30,500,064 normalized rows**. [Index by setting](../../results/work/W833/index.csv) and [full histograms](../../results/work/W833/eyes.json) use a one-based pair count, skipping the odd ends. Each histogram starts at the reported first index.

| Limit | First possible conflict, attained on all 36 | Last failure range across settings | Surviving rows | Legal two-row combinations |
|---:|---:|---:|---:|---:|
| 27 | 28 | 62–74 | 0 | 0 |
| 30 | 31 | 75–83 | 0 | 0 |
| 37 | 38 | 93–114 | 0 | 0 |

All settings therefore fail within E1, W1 and the beginning of E2. Restoring unit scales, adding offsets, enforcing the second row or adding final singletons cannot rescue an already oversized row. No assumed plaintext, shared passage or word frequency enters this proof.

### Follow-ups 1–4 and 6 on the Eyes

* **E3 alone.** At 68 or 67 pairs the smallest individual row used 31 ranks. At 37 there were 18,591 surviving rows across settings, making 3,316,938 unordered independent pairs. With no odd endpoint here, undo the larger row's affine map on the entire alphabet. This leaves 3,280 relative maps, covering 10,879,556,640 alignments. For fixed support S the smaller transformed support may have at most 37−|S| elements outside S. One join filtered the first 14 bits then counted the union exactly. The other intersected masks of possible shifts, keeping separate masks for each allowed number of misses. [Neither found a single alignment](../../results/work/W833/single_eyes.json).
* **Free alignment and arbitrary parity.** For each of 2,541,672 normalized rows modulo 41, use a panel only if one phase omits the same four residues as the others. One route intersected missing sets while including or skipping panels. The other used the fact that any k selected panels contain two among the first 11−k in length order. It checked the four-residue subsets missing on the first two selected panels, then tested the remaining panels independently. The [exact maximum](../../results/work/W833/phase_eyes.json) for one row was five panels in 17 settings and six in 19. Even **any seven** fail, with arbitrary first pairs, endpoints and parity. This also excludes singular forward matrices modulo 41 by the left-null-row argument above. This result uses a common row across the selected panels.
* **Minimum common alphabet.** In [35 settings the minimum was 78](../../results/work/W833/hole_eyes.json). Only s82-M-F2U0-I reached 77. For each projection modulo 41, one scan recorded the 12 binary outputs directly at every residue, the other recorded the observed four input parities and converted their sets by a lookup table. They agreed on every missing value of every normalized row. One row could omit at most five, six or eight ranks in 22, 13 or one setting respectively. To omit k ranks jointly the rows must have k matching holes up to a unit and a shift. One test aligned a hole with a hole, the other grouped all k-subsets by translating a member to zero and taking the smallest mask over anchors and units. Each checked that a final common placement could avoid all singletons. Both proved the upper bound on missing ranks and a legal pair attained it with exact forward replay. The corrected run checked all 847,224 index round trips and reprojected each candidate directly. No reported minimum changed among the 612 Eye and comparison settings. These are counts only.
* **Earlier adjacent ranks.** [The delay test](../../results/work/W833/delay_eyes.json) covered 4,824 trace/delay cells through d=136 or 134, including all longer delays by identical prehistory. The opening eliminated all current directions beyond d=41–51 depending on the setting. The two routes agreed on all 83,925,606 suffix projections still requiring evaluation, out of 340,584,048 nominal directions with taps. Zero passed. A zero feedback term has repeated parameterizations here, not separate evidence.
* **Third older rank.** For each setting, 70,602 rows with zero extra coefficient and 2,824,080 per choice of nonzero extra tap gave [205,875,432 checks across the menu](../../results/work/W833/extra_eyes.json). Opposite scan directions and charts normalized on opposite coordinates agreed coefficient by coefficient. The implementations checked in batches of 16 observations, so a failed row can include up to 15 surplus observations in this extension. Zero passed, even discarding two starting pairs. The two possible older ranks were separate options, never simultaneous free coefficients.

### Controls and comparisons

[Tiny controls](../../results/work/W833/controls.json) tested all 1,296 matrices modulo 6 and 10,000 modulo 10 by mapping every input pair. Exactly 288 and 2,880 respectively were invertible. Every nonunit determinant collided. Five packets per ring exercised unequal lengths, repeated pairs and singleton restrictions. For each packet the oracle visited 13,436,928 legal lifts modulo 6 and counted 2,880,000,000 modulo 10 by multiplying counts for each containing set and inverting subset sums. All thresholds agreed. The actual-ring controls included determinants 2 and 41.

* **48/48** nine-panel practice packets passed the supplied alphabet bound and both forward checks. Each had 1,017 letters, 24 packets per language, 12 per chart, all 36 mechanical settings, 48 distinct N and 16 deliberately mixed nonunit M cases. The literal companions used six words under the fixed cycling formula. The edit trials covered all eight. All 48 free cases also fit 27 values on the sampled passages. Their success concerns only an allowed alphabet size. No key recovery was attempted.
* **[Boundary packets](../../results/work/W833/boundary.json).** All 48 mixed-language packets with exactly 37 values per output row passed. All 48 changed second-row charts failed even though both individual rows still had 37. The planted supports now had different counts of even and odd values even up to exchange. Every affine unit map preserves those counts up to exchange. Twelve additional all-even cases passed, then failed when only one odd endpoint was introduced among even endpoints. Both scans and a separate canonical-orbit join agreed.
* Further controls include six direct affine join tests, 18 hole-alignment cases, 40 direct subset/phase comparisons, 24 parity-scrambled packets, six direct arbitrary-delay cases and a direct three-rank comparison plus three active-arm examples. See the corresponding `*_check.json` receipts.

[Comparisons](../../results/work/W833/comparisons.json) used 16×36 distinct within-packet traces, with no bars. They produced zero complete literal panels out of 165,888, zero survivors among 488,001,024 primary rows and zero accepted E3 row pairs. The comparison cell format is three lists of surviving row count, feasibility bit, first and last conflict for limits 27/30/37, then the conflict digest. The same suffixes on the follow-up receipts identify the corresponding packets.

| Comparison | E3 surviving rows / independent pairs | Max panels fitting one row, counts at 5 / 6 / 7 | Min alphabet, counts at 77 / 78 | Adjacent-delay suffix rows |
|---|---:|---:|---:|---:|
| Eight label permutations | 153,029 / 28,080,496 | 169 / 118 / 1 | 1 / 287 | 671,061,924 |
| Eight deck-head permutations | 152,264 / 28,004,474 | 146 / 142 / 0 | 0 / 288 | 670,648,398 |

No comparison delay or third-rank projection survived, including 3,294,006,912 third-rank checks. An alphabet minimum of 77 also occurs on a relabelled packet. None of these descriptive comparisons identifies a special Eye setting.

**All-input control after the correction.** [Every two-panel input of lengths 5 and 5 modulo 6](../../results/work/W833/all_tiny.json) passed. This took 69.95 wall seconds. The reduced and unnormalized methods agreed on all 64 exact-mask counts for each of 1,679,616 ordered four-pair inputs. Adding the two endpoints gave 60,466,176 packets with minimum sizes 1/2/3/4 in 5,694 / 21,184,554 / 38,981,592 / 294,336 cases. Endpoints raised the minimum in 21,613,422 cases. A fixed legal key permutes the space of ten-letter inputs, so the aggregate count at size k must be the number of ten-letter words using exactly k of six letters times 13,436,928. All counts matched inclusion-exclusion.

**[Direction regression](../../results/work/W833/regression.json).** All twelve controls required the final modulo-41 direction to fit. The full-ring first rows were (41,42), (0,1) and (41,1), four of each. Both scans found exactly the two expected normalized rows per case. The corrected minimum was 37 on every original and 38 on every modified packet, matching the separate decision in 9.36 wall seconds.

**[Grouping by row spaces](../../results/work/W833/spaces.json).** The two previous-rank sequences for pair starts u,v,w,x are the coordinates of 0,u,0,w, with the reset zero a pair. For each of the 14, 21 and 41 possible nested spaces found over fields of sizes 2, 3 and 5, reduce both proposed outputs modulo W. If V/W has dimension 0 no condition remains. In dimension 1, at least one reduced output must be nonzero. In dimension 2 the directions must be nonzero and distinct. These tests are sufficient because the invertible two-row maps act transitively on spanning pairs in each dimension. The number of ways to fill each W component is constant by linearity. Thus a direct count by output pairs and a second count by legal input rows must give the same support distribution.

All 294 combinations modulo 6 matched, including every aggregate of the earlier ungrouped enumeration. All 574 combinations modulo 10 matched as well. For 10,000,000,000 inputs the counts at minimum sizes 1, 2, 3 and 4 were 78,130 / 3,776,621,550 / 6,205,296,960 / 18,003,360. Summing over the 2,880,000,000 legal keys per input again gave the independent word-count identity. Both rings together took 8.82 CPU seconds.

### Practice forks, including Follow-ups 5, 7 and 8

For each language and edit size the same 2,000 contexts were used for the literal and uniform-matrix samples. Every median X₄ exceeded 40. The first two numeric columns give counts and shares within four positions. The last three columns exhaust literal changes at **just those sampled starts**, keeping the original context and setting. A printed return is four matches. A persistent rank difference means the two rank sequences can never fully rejoin on the shared suffix. These events can coincide.

| Book, edited letters | Literal ≤4 | Uniform ≤4 | All literal changes | Ranks eventually rejoin | Printed ≤4 (persistent among these) |
|---|---:|---:|---:|---:|---:|
| EN 1 | 0 (0%) | 1 (0.05%) | 52,000 | 0 | 0 (0) |
| EN 2 | 0 (0%) | 1 (0.05%) | 1,352,000 | 0 | 0 (0) |
| EN 3 | 3 (0.15%) | 2 (0.10%) | 35,152,000 | 10,031 | 5,671 (0) |
| EN 4 | 0 (0%) | 1 (0.05%) | 913,952,000 | 255,930 | 140,657 (6) |
| FI 1 | 5 (0.25%) | 7 (0.35%) | 58,000 | 374 | 225 (0) |
| FI 2 | 0 (0%) | 0 (0%) | 1,682,000 | 253 | 166 (0) |
| FI 3 | 0 (0%) | 1 (0.05%) | 48,778,000 | 13,452 | 7,605 (0) |
| FI 4 | 0 (0%) | 1 (0.05%) | 1,414,562,000 | 393,639 | 216,748 (8) |

[The literal sample](../../results/work/W833/controls.json) had nine returns within 40, eight within four. Twelve edits erased the rank difference. In three of those the rotating deck still failed to return within 40. All nine printed returns occurred with a singular N modulo 2. All eight words have invertible N modulo 41. For a one-pair change, if any difference is nonzero modulo 41, the shared suffix can never erase it. A 41-step change is possible only on FI30's spaced chart here.

[Exact rank count](../../results/work/W833/forks.json). If the edited input differences are u,v, filling unused positions with zeros, the difference two pairs later is T³M⁻¹u + T²M⁻¹v. The two contributions were joined by matching opposites. Independently, the second change must cancel the first modulo 41 and leave one of the zero-reaching parity differences. Explicit parity orbits and the join gave the same counts.

[All printed alternatives](../../results/work/W833/all_edits.json). One route evolved rank differences and swapped physical cards. The other inverted the shears directly and followed initial slot labels with cumulative rotations. They agreed for each window and reproduced the sampled X₄ values. The conditional counts cover 2,415,588,000 changes. Of 454,550 printed returns within 40, **744** retained a permanent rank difference, including 202 U0 and 542 U1. All 14 such returns within four were U1. In the other direction, 219,873 erased rank differences had no printed return by 40, all U1. SD cannot hide permanent differences in a four-glyph return under this edit design. For SD the last three matches force matching ranks, including a complete pair at or beyond the last changed pair. That was used as an exact shortcut. The wide variation by reader explains why counting matching glyphs alone can mislead.

[Uniform keys](../../results/work/W833/uniform.json). Write w=Hu+v and work over a field of size q. With u=0 and v nonzero there are q² maps with Hv=0. Another q²−q send v to an independent vector then to zero. With u nonzero, q² maps give w=0. For Hw=0 with w nonzero, the q²−q choices independent of u each determine H. A nonzero w parallel to u contributes q² more maps exactly when v is a nonzero multiple of u. Reaching zero only at the next step requires a nonzero nilpotent matrix with Hv nonzero, adding q²−q if v is nonzero and none otherwise. Both inputs zero give every map. All 16 binary and 2,825,761 field-41 matrices matched the formulas for each tested representative. The two field counts multiply. Over the sampled practice differences the conditional fractions for eventual rank agreement averaged 0.0803%, 0.0618%, 0.0940%, 0.0934% for EN and 0.7736%, 0.0619%, 0.0925%, 0.0940% for FI, ordered by edit length.

### Follow-ups 10 and 11 on paired practice edits

[Joint counts](../../results/work/W833/shapes.json) are in cell, keyword, J/S order. Each row has four prefix counts followed by four joint counts, indexed by twice the indicator of equal preceding rank pairs plus the indicator of equal physical states. The prefix ends just before c33 or c27. A direct continuation was checked against grouping by preceding pair. Two ordered moving decks always differ by some relabelling of their cards. If the preceding ranks agree and we supply the same continuation, that relabelling commutes with every subsequent slot operation. This allows inverse relabelling of the target instead of repeating all paths. SD uses just the last glyph. Both methods agreed by setting and state class, including [72 small direct controls](../../results/work/W833/shape_check.json). Both replayed an example through the physical encoder for every positive setting.

| Shape and book | Nominal ordered substitutions | Joint hits | Settings with hits, SD / U0 / U1 out of 192 each |
|---|---:|---:|---:|
| E1/W1, EN | 120,284,389,195,776 | 221,802 | 45 / 12 / 0 |
| E1/W1, FI | 288,141,933,865,536 | 470,930 | 45 / 16 / 0 |
| E4/E5, EN | 6,843,672,576 | 102 | 0 / 4 / 17 |
| E4/E5, FI | 11,814,421,824 | 642 | 7 / 9 / 27 |

On separate practice windows **five settings** admitted both shapes. EN had two KIRJOKANSI U0 settings with the spaced chart, FI three NOITA SD settings with the spaced chart. The raw c32 letter is kept common in the short template because it participates in the pair containing c31. No constraint was applied to the printed c32. The coincidence of lengths cannot substitute for solving the actual rank equations.

[SD implication for the short template](../../results/work/W833/short.json). Use unmasked rank **differences** at raw positions. The two pairs c25–26 and c27–28 must have differences (p,0) and (0,d), d≠0. The differences at c30 and c31 must vanish, so the second component of T(0,d) and first of T²(0,d) vanish. The unchanged letter at c27 requires M₁₂d + N₁₁p = 0. The letter change at c28 is d + N₂₁p. Exhausting p,d and independently encrypting every p and nonzero letter change gave only NOITA with p=0, d=41 and a 41-step edit. SAMPO meets the rank constraints but would require a zero edit. The spaced Finnish chart has 30 ordered letter pairs at that distance, the other three charts none. This is a consequence of the assumed edit locations and SD. It does not identify a keyword or language of the Eyes.

## Limits

The negative covers the specified deal, matched streams, reset positions, readers, clock shuffles and pair arithmetic. It allows arbitrary letter names on the common set. Other print mechanisms, other clock schedules, nonlinear arithmetic and simultaneous unrestricted feedback from two entire earlier pairs remain open. The phase, delay, extra-rank and E3 relaxations are separate results and cannot be combined without a new proof. A failed comparison packet is expected when an arbitrary input needs many rank values. The practice counts are conditional on the books, starts and edits. The actual texts and causes of the forks are unknown. No fitted recovery, gate, readable text or cipher signal.

## Next

I stopped below the hour after completing the requested menu and independent checks, testing every adjacent delay and either older rank, counting all edit alternatives in the practice contexts and exhausting the small input rings. The more expensive comparison route used at most 573.94 of its 600 CPU seconds. The remaining substantive extension is full two-pair memory, with both older coefficients free together. Modulo 41 this would use 42×41⁴ directions per trace instead of 42×41²×81, about 21 times the extra-rank work. A separate job would need roughly 100–120 CPU minutes for two comparison routes at the measured rate, or a faster proof. That exceeds this job's remaining comparison allowance. More draws from the same edit conditions would not strengthen the exact exclusion.

WORK_SUMMARY id=W833 verdict=NOTHING readable=no gate=none eye_data=yes minutes=53
