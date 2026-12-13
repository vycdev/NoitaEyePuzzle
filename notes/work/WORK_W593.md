# W593 — Test every common polynomial check on the nine bodies (Codex worker, GPT-6, 2026-12-13 02:41:28–03:34:14 UTC)

## Result
No polynomial check of any degree with nonzero constant term gave the same remainder on all nine bodies or payloads in either direction, even with a free common starting value.
In forward order, any affine linear register ending in the same full state would have to ignore the input. In reverse it could remember at most the shared opening.
Even after trimming both ends, at most six panels matched. Almost half of shuffled packets could do that with a linear check alone.
Neither the 134,217,726 native-column selections nor the 753,200 field placement and order choices yielded a nine-panel check.
The result concerns the stated rank arithmetic and coverage rules. It does not identify a cipher or recover text.

## Test as fixed before running

This Tier 1 compatibility test uses the public nine panels, with no holdout, key fit, text selection or gate. GATHER_2280 F2280-43 and I2280-7 motivate declaring coverage separately from the check. Targeted searches of IDEAS and the research map turned up I2283-1, the selected A40 CRC header association and related work. W474 tests frame counts and subset sums and FRAMESUM2 step 1833 tests endpoint formulas. I found no identical arbitrary-degree affine remainder test.

Use scripts/corpus.py's load and triangles only, reconcile derived messages.json physical rows independently to trigrams.csv, natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Drop raw index 0, rank remaining values globally in ascending order 0…82, retain common body head 66. Cross whole body vs payload (remove body head), forward vs reverse, zero vs free common start, eight arms including aliases. Over F83 read each resulting string as descending coefficients of P, n including leading zeros. Seek any monic g of positive degree with g(0) nonzero and shared s,r modulo g such that P_i + s x^n_i = r modulo g on all nine. Arbitrary composite checks must pass for each irreducible divisor.

Against E1 set A_i=P_i−P_0 and B_i=x^n_i−x^n_0. Take gcd of A for zero start and of all 28 determinants A_i B_j−A_j B_i for free start. Ignore x, factor the rest into distinct irreducibles, solve all original equations over each quotient field including the all-zero B case. All determinants zero with some B nonzero implies infinitely many solutions outside divisors of that B. With B identically zero use the zero-start test, including all A zero as universal. Count distinct compatible factors per arm, infinity highest. Replay by shift register, certify gcd by Bézout and divisibility, independently eliminate modulo a necessary polynomial by linear algebra. A verified empty list closes just this family. Nonempty means compatibility only.

Use one primary statistic, sum of counts over all eight arms, inclusive plus-one upper tails ≤.05 required against both 999 N and 999 M for a statistical lead. N uniformly shuffles each payload separately conditional on no doubles including head join. M also fixes body [0,24) and both legs of all 18 ATLAS.json pairs (results/eye_passage_context_atlas_20261029), shuffling free cells only. Polynomial evaluation always includes intact records. Use SHA256 of W593|arm|replicate as big-endian Random seed, replicate from 0. Repeat full menu per draw. For the structural calibration use 24 independent M packets with a shared linear check at x=2 on forward payloads by disjoint free exchanges preserving no doubles (random common start and remainder, 10,000 attempts per packet), and 24 independent M negatives. Require ≥18 positive and ≤2 negative calls at .05 against 199 fresh M draws per packet, same sum. Calibration failure leaves statistical interpretation UNCLEAR. No second primary contrast.

Separately test 24 variable-length systematic plants in tiny prime fields with nonzero starts and repeated factors, compare factor survival to exhaustive small-field division and start enumeration on originals and changed checks. Require planted modulus replay, detection of corruption under the original parameters and agreement on accidental survivors. Check positive and broken predictions for each orientation and trim. Any unresolved arithmetic leaves affected scope UNKNOWN.

### Follow-up 1 — independent control replay

Fixed while the primary control run was in progress. For all N, M and calibration packets independently eliminate the free start using length gaps 3 and 4, cancel the exceptional x and x−1 only with a separate sum check at 1. Replay all eight counts, using a second polynomial implementation. If any count needs a nonlinear factor, verify its multiplicity-free count separately. Also check the independent elimination on all linear roots directly for the nine records and synthetic positive controls. No extra statistical claim.

Implementation log. Python 3.9.6 is available as python3. The first Python-only null pass was stopped during N because trial timing projected beyond budget. I added a compiled control kernel retaining all 28 determinants after dividing out the common unit x^n0 at admissible factors. A second implementation uses descending coefficients and cross-multiplied division. Its first run disagreed during positive controls, before Eye scoring. Increasing the polynomial workspace by two had left the descending write index two slots short, including out-of-bounds writes. Corrected the index, discarded the run and restarted from the same seeds. An earlier toy singular-case example allowed a quadratic, corrected before running the suite. No rule change.

### Follow-up 2 — unknown frame widths and missing records

Fixed after the eight primary counts were zero. To allow for an unprotected header and trailer and for whole bad panels, trim any common a≥0 leading and b≥0 trailing body cells with a+b≤96, leaving at least two cells on E1. Test every subset of 4…9 panels on every trim. Keep arbitrary degree, shared free start and final remainder. Also allow every invertible affine relabelling of the ranks. Report exact numbers of compatible (trim, subset) cells by support for original ranks and this extension, maximum support and examples. A hit is compatibility only. No inferred parameter, statistical lead or plaintext credit. Validate the compiled eliminator against the original Python field solver on fixed samples plus maximal hits, and independently reproduce the upper bound. Count any unresolved cases separately.

This menu needs one reading direction. For a root z≠0, reversal replaces P(z) by z^(1−n)P(z) at the inverse root, interchanging the roles of the constant and exponential terms up to fixed multipliers. This preserves affine compatibility. For u≠0 replacing symbols by u c+v rescales both unknowns and adds v(z^n−1)/(z−1) at z≠1, already in their span. At 1 test the raw sums and additionally their collinearity with n over F83. These claims concern existence via irreducible factors, without presuming composite lifting. The zero-start case is nested. Enumerate even identical cells to keep the menu auditable.

### Follow-up 3 — systematic checks on arbitrary columns

Fixed after the trim maximum was six. Return to G2280's declared-subset proposal and W474's native width. Select each nonempty subset of the 26 native triangle slots in every physical row pair, in transmission order. Always exclude raw index 0. Keep all extant slots of the ragged last pair or discard that entire pair. Body head 66 if selected is common, hence redundant under free start. Count 2(2^26−1) syntactic masks including aliases. Test all nine intact projected records with the same arbitrary-degree common start and remainder, also allowing invertible affine symbol charts as in follow-up 2. Require all nine and an admissible factor. No significance credit for any hit. No survivors closes just these selectors. Report any cap as UNKNOWN for the unrun portion.

Use fast necessary gcd filters, separately ruling on 1, then decide unresolved masks by the full congruence test. Verify by a second direction or independent modular route, test random masks with Python and planted intact and broken predictions. Use 24 positive masks per convention, nonzero start, and a one-cell change invalidating the planted check. This extension tests the relation on the projected string, without feeding omitted cells to the register.

### Follow-up 4 — price the best partial match

The best trim matched six records at a linear factor. Fixed before testing this follow-up on shuffles. On each of the same 999 N and 999 M packets, ask whether **any** of the 4,753 trims and **any** of the 82 nonzero roots in F83 works with a free start and remainder on at least six of nine records, original ranks. Stop each packet at the first witness. Check each positive witness directly by a shift register. Independently validate the decision on known hit and miss cells and on the observed maximum. This gives a conservative lower bound on the inclusive plus-one Monte Carlo tail for the full arbitrary-degree maximum, also for the affine-chart extension with the same observed maximum. A bound above .05 suffices to dismiss the six-panel coincidence for that comparison. A smaller bound would be inconclusive. This is diagnostic only and cannot generate a SIGNAL.

### Follow-up 5 — any linear register with a constant bias

Fixed before computing the unstripped residual gcds. Test a broader counter-hypothesis on the four primary readings. Let a state vector of **any** finite dimension over F83 update by v ↦ T v + w c + b on each rank c, with common arbitrary initial state, constant matrix T, nonzero input vector w and constant bias b. Require equal final **vectors**. Do not select or fit a matrix. For all nine panels the end-state differences require D_j(T) w + (I+…+T^(j−1)) q = 0 for q=T^n0 ((T−I) v_start + b). Eliminate q at gaps 3 and 4 as above, this time retaining x. The monic gcd H of all residuals must annihilate w by Bézout. H=1 excludes even singular T. H=x^k bounds memory of the input vector to k cells, excluding invertible T, and requires a construction showing whether that bound is sharp. A different H gives a necessary condition only. Verify by direct polynomial identities, independent order-of-vanishing checks, and explicit synthetic vector trajectories including a non-cyclic register, a nonzero bias and a nilpotent shift. This is a deterministic implication, with no additional statistical claim.

### Follow-up 6 — check field position and digit order

Fixed after the forward vector-register obstruction. A maker could store the check beside a header, or serialize the check digits in the opposite order from the data. Remove 0…24 leading body cells (through the known opening), choose a common nonempty contiguous field of width w at offset t from either end of each remaining record, and require t+w≤shortest remaining length and w<shortest remaining length. Move this field to the end, retaining all other cells. Independently read the data and the field in either direction. On every resulting nine-record set require any admissible common affine remainder over F83 as in follow-up 2, including affine symbol charts. A degree-w check must have such a factor. A pass would only be necessary for a specified width and would need a further lifting check, with no SIGNAL credit. Verify by the opposite direction and control field insertion at both ends and interior, broken checks and direct Python spot checks. Count aliases. This is the last planned family extension.

### Follow-up 3 validation — extension-field and singular roots

Fixed after the placement run. The large compiled filters had been planted at a base-field root. Stress them at a root invisible to linear testing. Every partial-row length pattern is determined by the selected counts in intervals cut at 0,1,7,10,14,15,16,20,21,24,25,26. Every complete-row pattern needs just 0,1,26. Enumerate all such nonempty count profiles, including any aliases. For each plant x²+1 over F83 directly in the projected strings (83≡3 mod 4, so irreducible), with nonzero start. Require no false rejection at the fast filter in either direction. On all singular profiles where lengths agree modulo 4, and at least one in 128 other profiles, require full solver acceptance in both directions. Change the final coefficient of one of two equal-length-modulo-4 records and check the factor is broken. Any other compatible factor is to be independently checked. This validates the accelerators without expanding the Eye menu.

## What was run

For a quick verification run `python3 -B scripts/work/W593/verify_saved.py`. This standalone script passed using just the CSV and the two saved Bézout files. It reads the digits as base 5 and uses ordinary integer multiplication with 32-bit spacing between coefficients. No solver or compiled library is needed for this proof check.

All code is in `scripts/work/W593/`, all compact receipts in `results/work/W593/`. Run from the repository root with Python 3.9.6 standard library, assertions enabled, and Apple Clang C++17. The installed interpreter here is named python3. No installation or external data. To reproduce sequentially on this Mac, run the following. I ran the two tail conventions concurrently, at most two single-thread jobs in total.

```sh
mkdir -p generated/work_W593/cache results/work/W593
export TMPDIR="$PWD/generated/work_W593"
for src in kernel subsets columns price probes
do
  /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -O3 -std=c++17 -fmodules-cache-path="$TMPDIR/cache" -dynamiclib scripts/work/W593/$src.cpp -o "$TMPDIR/$src.dylib"
done
python3 -B scripts/work/W593/run.py
python3 -B scripts/work/W593/replay.py
python3 -B scripts/work/W593/subsets.py
for tail in 0 1
do
  for reverse in 0 1
  do
    python3 -B scripts/work/W593/columns.py "$tail" "$reverse"
  done
done
python3 -B scripts/work/W593/price.py
python3 -B scripts/work/W593/registers.py
python3 -B scripts/work/W593/placement.py
python3 -B scripts/work/W593/probes.py
python3 -B scripts/work/W593/verify_saved.py
```

The SHA256 seed arms for the primary test are N, M, positive, negative, positive-i and negative-i (i from 0 to 23), tiny and wire. Each replicate uses a fresh Python Random. The 199-draw ensembles start from each control, including its initial ordering. Every permutation proposal shuffles the whole vector of free cells in one record and rejects if that record contains a double. Each distinct arrangement has the same number of labelled permutations. I used the exact published ATLAS body coordinates, including both ends as half-open spans. M free-cell counts in natural order are 49, 23, 33, 77, 84, 99, 43, 19, 21. Calibration uses disjoint one- or two-swap combinations found by their change in the evaluation at 2, checking legality afterwards. Further seed arms are subset, columns, six, matrix, placement and extension.

`poly.py` implements polynomial arithmetic and distinct factorization via Frobenius gcds and Berlekamp splitting. `run.py` and `checks.py` build and verify the proof. `kernel.cpp` also checks every null packet in two directions of elimination. Final successful primary run 77.61 s, separate archived proof and Python plant replay 16.81 s, subset extension 53.70 s. These are elapsed times from the scripts, excluding builds and discarded attempts. One additional restart during certificate verification corrected an undersized Python accumulator for the Bézout identity. It now allocates from actual product lengths. I also stripped powers of x from the independent linear algebra input so the rank directly measures admissible obstructions. All final receipts use the corrected implementations.

## Results

### Primary and follow-up 1

I checked 1,045 CSV triangles against both corpus.triangles and a separate coordinate calculation from physical rows. The nine body lengths are 98, 102, 117, 101, 136, 123, 118, 119, 113. After removal of the raw prefix cell the values are exactly the ranks 0…82. The payloads contain 1,027 symbols.

| Record | Order | Start | Monic gcd including x powers | Independent rank / dimension | Compatible factors |
|---|---|---|---|---:|---:|
| Body | forward | 0 | 1 | 100/100 | 0 |
| Body | forward | free | x^98 (x−1) | 101/101 | 0 |
| Body | reversed | 0 | x² | 77/77 | 0 |
| Body | reversed | free | x^100 (x−1) | 101/101 | 0 |
| Payload | forward | 0 | 1 | 99/99 | 0 |
| Payload | forward | free | x^97 (x−1) | 101/101 | 0 |
| Payload | reversed | 0 | x | 77/77 | 0 |
| Payload | reversed | free | x^98 (x−1) | 101/101 | 0 |

At x=1 every length term is the same. The start therefore cancels. Body sums modulo 83 are **6, 60, 70, 69, 32, 66, 46, 45, 30**. Payload sums are **23, 77, 4, 3, 49, 0, 63, 62, 47**. The first two panels already disagree in both cases. This explains why the factor x−1 in every free-start gcd gives zero solutions. Checking just the minors would have produced four false positives. A valid g of any degree, including a power or product, has an irreducible divisor and maps both unknown residues to that field. There is no such admissible divisor here.

In `certificates.json`, B/P means body/payload, F/R forward/reversed, 0/S zero/free. Coefficients are low degree first with [] for zero. Weight keys index the eight differences in natural order after E1, or their 28 lexicographic pairs starting at 0. The independent verifier reconstructs minors by shifted strings, sums the weighted rows exactly to the saved monic gcd, and divides every row by that gcd using a shift register. Together these prove both divisibility directions. Every candidate at 1 was also replayed over every scalar start.

For the other elimination let D_j denote A for length gap j from E1. The gaps 3 and 4 force q = x D_3 − D_4 = s x^n0 (x−1). Thus all D_j + (1 + … + x^(j−1)) q must vanish. With zero start just use the D_j. Remove powers of x and take the shortest nonzero residual as modulus. In this quotient, reduce the other equations and their successive x-multiples. Full row rank means their span contains 1. No common factor can then divide that modulus and the equations. `replay.json` records this independent finite-dimensional exclusion. The compiled replay uses the same identities with descending pseudo-division on control packets. No nonlinear fallback was needed. Direct evaluation at all 82 nonzero field elements agrees for E and the 24 positive controls.

The primary statistic was **0**. All 999 N and 999 M packets scored 0, giving inclusive upper tails 1 and 1. There was one statistic for eight arms, so Holm makes no change. The 24 positive M packets all passed (p=.005 each), the 24 negative M packets all failed (p=1 each). All 9,552 calibration surrogates scored zero. The controls demonstrate detection at a planted linear factor, without suggesting that absence of a check is unusual. Counts and packet settings are in `primary.json`.

Each of eight full-size arm-specific plants gave one compatible factor, then none after a changed check. The separate 24 tiny plants used F3, F5 and F7, nine lengths 3,3,4,5,6,7,8,9,10 and (x−u)² with u nonzero. The initial register's linear coefficient was nonzero. Two unequal length-three words force any compatible modulus to divide their degree-two difference even with free start, so degrees one and two exhaust all possibilities. Brute force checked 44,160 modulus/start trials across 96 arm/condition tests. All 24 intact free-start cases and 14 zero-start cases had a factor. No changed case did. All compatible irreducible sets agreed. Trial division also verified factorization on 1,863 monic polynomials with nonzero constant over F2, F3 and F5.

### Follow-up 2

There were 1,815,646 trim/subset cells. The table counts compatible cells, including subsets of larger hits. The all-nine row is empty even with arbitrary invertible affine symbol relabelling.

| Panels retained | Original ranks | Any affine chart |
|---:|---:|---:|
| 4 | 7,147 | 7,259 |
| 5 | 87 | 88 |
| 6 | 1 | 1 |
| 7–9 | 0 | 0 |

On the untrimmed body and on the payload the maximum was four, with the same subset E2, E3, W3, E5. Thus at least five records would have to be discarded or changed to salvage the original free-start model. The single six-panel hit drops 27 leading and 53 trailing cells and uses x−7 with s=r=71. E1, W1, W3, E4, W4 and E5 pass. This was selected over all trims and subsets. It does not explain the nine panels.

`subsets.cpp` cancels x^min from the minors. A common nonzero root outside the singular set automatically gives a start because at least one length difference is invertible there. The singular set consists of roots of x^d−1 for d the gcd of length gaps. There the original differences must all vanish. Strip **all** copies of the singular part before deciding whether another root remains. If all lengths agree, test the differences alone. The reverse route cancels x^d−1 before forming determinants via geometric sums, checks singular roots separately, and uses descending pseudo-division. `subsets.py` checked 598,878 quadruples, 88 quintuples and one sextuple directly per route. A superset needs every immediate subset to survive, so this prunes exactly. Both routes gave identical hit sets. Python verified 64 seeded samples and the maximal witness. See `subsets.json` for zero-based panel indices.

### Follow-up 3

For the column scan, bit j selects positions with raw trigram index congruent to j modulo 26. Every nonterminal physical pair has 26 slots. Terminal widths are 21, 25, 14, 24, 7, 20, 15, 16, 10. The full-pair counts are 3, 3, 4, 3, 5, 4, 4, 4, 4. Every nonempty mask thus leaves records and a nonzero length gap. Raw cell 0 is excluded even if bit 0 is set. Later occurrences of that column remain eligible.

`columns.cpp` uses length ties first. Equal lengths force a plain difference to vanish. When fewer than two such equations are available, triples of distinct lengths supply determinants divided by x^min (x−1), evaluated by sliding sums. A nonzero root other than 1 needs a common factor of both necessary polynomials after x powers are removed. A separate collinearity test on sums keeps any possible root at 1. Every mask that gets through is checked by the full subset solver. The reverse route uses the other end of the sorted length list to generate its first two equations and uses the reverse subset solver. Their initial filter totals need not coincide. The final compatible sets must agree.

`columns.py` projects by raw indices independently for 24 masks per convention, plants a common factor by changing the last selected cell in each projected record and reconstructs the native input for a second check. Both directions detected 24/24 plants per convention and no factor survived the changed checks. These are arithmetic controls. Only the primary structural calibration imposed preserved counts, fixed masks and no doubles on all its plants.

All **134,217,726** (tail convention, mask) choices failed in both directions. Each row below covers 67,108,863 masks. The files are named columns followed by the tail and reverse flags.

| Short final pair | Direction | Sent to full solver | Compatible | Elapsed s |
|---|---|---:|---:|---:|
| Discard | Forward | 798,641 | 0 | 614.22 |
| Discard | Reverse | 797,973 | 0 | 958.09 |
| Retain | Forward | 848,475 | 0 | 1,045.09 |
| Retain | Reverse | 896,502 | 0 | 1,336.60 |

The quadratic controls in `probes.cpp` and `probes.py` reached the full test when required. For each string a two-symbol tail forces residue 11+4x from start 3+x modulo x²+1. Both filters accepted all 51 complete and 179,199 partial count profiles. At a root of order four, equal lengths modulo four make the initial contributions equal. Changing one of two such records destroys their equality for every possible start at that factor. The full solver accepted all 13 complete and 2,838 partial sampled profiles in both directions, including all 12 and 51 singular ones respectively. None survived the change. The first systematic sample had some overlap with singular profiles, so I retained it and added every 128th nonsingular profile separately starting at the first. Final elapsed 63.99 s, `probes.json`.

### Follow-up 4

The six-panel hit is common under both nulls. Of 999 N packets **469** have at least six matches somewhere in the linear subfamily. Of 999 M packets **484** do. Thus the respective inclusive tails for the full selected maximum are at least **.470 and .485** on these draws. This partial hit gives no support for the proposal.

`price.cpp` uses weighted prefix sums. With original length n and trimmed polynomial P at root z, test whether at least six of the points (z^n, z^b P(z)) lie on a nonvertical line. The line's intercept is z^b r and its slope is −s z^(−a). A six-set must include at least one of the first four indices, so checking each such anchor with all later indices suffices. Identical points count separately and different heights at one abscissa cannot lie on this line. This includes z=1. The maximum menu was 389,746 (trim, root) pairs per packet. `price.py` verified the 953 witnesses and the Eye witness by register division and compared 328 individual cells to brute force over all starts. `price.json` lists [left trim, right trim, root, start, remainder, panels] with panels numbered from 0. Elapsed 78.50 s.

### Follow-up 5

The stronger obstruction needs just four Bézout identities. `registers.py` and `registers.json` give H in the same difference order as the primary certificates.

| Reading | H | Consequence for any constant linear update with bias |
|---|---|---|
| Forward body or payload | 1 | w=0, so no input-dependent check |
| Reversed body | x² | T²w=0, so at most the last two inputs matter |
| Reversed payload | x | Tw=0, so at most the last input matters |

To see this directly, expand the affine recurrence for n steps. The input contributes P(T)w. The difference of the input-free trajectories at n0+j and n0 is the sum of the j successive powers of T starting at I, applied to the single vector q defined in the protocol. Multiplying the gap-3 difference by T and subtracting the gap-4 difference gives q = (T D_3(T) − D_4(T))w. Substituting it back gives all residuals evaluated at T applied to w. Polynomial multiples and sums still annihilate w, hence H(T)w=0. This needs neither a cyclic state space nor diagonalizability. It also works over extension fields of characteristic 83 with the same embedded ranks.

An input k places from the end, counting the last as 0, contributes T^k w times its symbol. In reverse order a length-two shift register on the body or length-one shift on the payload attains the stated bound because those suffixes are common. The next longer shifts fail. This merely reads a shared opening backwards. Every invertible T is excluded for nonzero w. A synthetic four-dimensional example with a Jordan block, two repeated scalar blocks and nonzero bias produced H=x−1 and equal end states. A three-cell shift gave H=x³. Changing a final symbol broke equality in each and yielded H=1.

The vector proof took 0.87 s. The separate portable verifier reconstructed all four H identities and all eight original gcds directly from the CSV.

### Follow-up 6

`placement.py` found **0 of 753,200** settings with any compatible factor. At shortest retained length n there are n(n+1)/2−1 field intervals, times two anchors and four orderings, summed for n=74…98. The two directions of verification agreed throughout. These settings use the same physical records as the primary test after the declared prefix cut, without a second trailing trim. For 24 controls the script generated a check of the actual chosen width with g=x^w−2^w, start 5 and final residue 16. It inserted the digits back through independent wire indices, replayed the full modulus and the linear divisor x−2, and checked a final-digit corruption. All 24 passed before alteration, zero afterwards. There were 24 Python spot checks. Elapsed 110.40 s, saved in `placement.json`.

## Limits

These exclusions require scalar ranks embedded in F83, identical rules on all retained records, and equality of the **entire** final remainder. An arbitrary nonlinear relabelling, other characteristic, panel-specific resets, lost symbols, a projected or truncated check, or hidden data outside the tested projections can evade them. The trim, native-column and check-placement extensions are separate menus. They were never crossed into a joint search. The statistical comparisons use all nine known panels and earn no fresh holdout credit. No fitted recovery, plaintext candidate or gate was involved.

## Next

The arbitrary-degree question is decided, all planned extensions finished, and the strongest partial match was common in both controls. No further degree sweep is useful under these assumptions. A sharper test would need independent evidence specifying which extra cells, field or chart to use. The primary proof replay for a new specified record set with the same gaps costs seconds.

WORK_SUMMARY id=W593 verdict=NOTHING readable=no gate=none eye_data=yes minutes=53
