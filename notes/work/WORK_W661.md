# W661 — Check binary registers on the serialized glyphs (Codex worker, GPT-6, 2026-12-14 04:18:25–05:12:00 UTC)

## Result
No binary feedback polynomial of degree 8–32 with constant term one took all nine panels from a common start to the same full final state.
For the 24 original readings, a polynomial identity excludes all positive degrees with constant term one. At least five panels would have to change to admit a check of eight bits or more.
The eight-bit-and-up exclusion survives arbitrary permutations within a symbol and every injective affine recoding of the seven value bits into seven, eight or nine bits.
Arbitrary four-bit projections gave coincidences in every shuffled packet too. Dropping up to four literal state bits still gave no match.
This rules out a shared whole-state check under the stated conventions. It supplies no plaintext or general exclusion of checksums.

## Test as fixed before running

Use the public nine (E1,W1,E2,W2,E3,W3,E4,W4,E5), no holdout. Reconcile messages.json with trigrams.csv using scripts/corpus.py and a second physical read, following W593's loader. Omit external raw cell 0. Take body including 66 or payload after 66, forward or reverse symbols. Encode by ascending global body rank in seven bits, raw triangle value in seven bits, or digits a,b,c of 25a+5b+c as three consecutive three-bit fields. Within each field take high or low bit first. Keep leading zeros. These are 24 declared arms including possible aliases. No joining panels. W593 used rank polynomials over F83, W622 cubic updates there. Targeted IDEAS and research-map searches found A40 CRC headers and CRC seed work, no identical binary common-endpoint test.

Treat first bit as highest coefficient of B. Seek every monic binary g of degree 8 through 32 with g(0)=1 allowing the same S,T on all nine in B+X^n S=T mod g. Form eight differences from E1, gcd all 28 cross determinants, strip X, factor with multiplicity and enumerate divisors. For zero eliminants directly enumerate by increasing degree then coefficient integer, stopping after one million candidates per such arm. Solve by binary linear elimination on state bits including singular cases. Replay every witness by clocking input bits. Independent negative replay by reducing the length column with Euclidean row operations and checking the residual equations. Compare all solutions to brute starts at small degrees, plant repeated and reducible checks with variable lengths and perturb one bit. Require correct planted acceptance and rejection at the original states, check accidental alternatives separately. Any disagreement or unfinished cap means UNKNOWN for affected scope.

Zero verified survivors closes exactly this menu. For a witness, compare maximum surviving degree (empty=0) across the entire menu with 199 N packets, shuffling each payload independently by uniform rejection of internal doubles and the 66 seam, Python Random seeded by big-endian SHA256(W661|N|i), i=0…198. Inclusive plus-one upper p≤.05 required for attention, one contrast. Run N even if empty for comparison. No key recovery, text selection or gate.

### Follow-up 1 — all degrees and arbitrary panel omissions

The initial residual was 1 throughout. Test the stronger claim for every positive degree and every subset of at least three panels in each original arm. An anchor choice leaves rows A_i S = C_i mod g. Reduce the column of A's to (D,0,…) by invertible polynomial row operations, producing right sides (U,V_1,…). Then g divides R=gcd(V), and gcd(g,D) divides U. Ignore X factors only. Independently compute the determinant gcd H. When D≠0, H=D R up to X. For equal lengths use differences directly. Require agreement and exhibit the least compatible irreducible or certify none for every subset. A larger compatible set implies a compatible subset. Report the maximum for any positive degree and separately degrees ≥8 (no upper bound), and how many arbitrary panels would need to be removed. For finite R the largest admissible divisor is obtained by capping multiplicities of factors of D where U has smaller multiplicity. For R=0 handle unbounded solutions explicitly. Independently check maximum witnesses by shift register. These are deterministic robustness statements only, with no statistical interpretation. Test on the synthetic cases as well.

### Follow-up 2 — unknown bit positions and polarities

Try every permutation of the seven-bit representation, the same with a spare bit for byte packing, and every permutation of the nine digit bits. Also allow a fixed arbitrary XOR word in each case, e.g. complementing any set of tracks. Use the full nine, same parsing and both directions, every positive degree. A common symbol prefix or suffix can be absorbed in the free states. Whole-stream reversal maps g to its reciprocal, reversing word order and bit order together, so forward payloads with all permutations suffice. The determinant gcd divided by the length-column gcd (ignoring X factors) is invariant under the fixed XOR mask, since the added differences are a common rational multiple of the length column. Test whether this residual ever has degree ≥8. For any such case find every possible g of degree 8–32 by divisors and solve for S and the common mask jointly over binary bits, verify witnesses literally. If no such residual occurs that also closes higher degrees. Report smaller-degree residuals as bounds only. No statistical claim, no new p-value. Replay by independently permuting determinant and row-reduced input columns, check against direct Python on stratified samples, including synthetic ports with forced nonzero residual. Disagreement or incomplete enumeration leaves the affected scope open.

### Follow-up 3 — every injective binary linear recoding of the seven input bits, with offset

Bit positions alone leave Gray and other linear codes open. Use the same full nine with the seven value bits. Allow any fixed rank-seven w×7 binary matrix, w=7,8,9, and arbitrary fixed XOR offset per symbol. Reverse by reversing whole streams and reciprocating the check, which stays inside this recoding family. Decide exact compatibility for degrees 8–32, listing possible moduli and replaying constructed witnesses if found. Existence alone has no statistical credit. No key or language model is involved.

Over Y=X^w, reduce the eight length differences against one anchor by a gap-one pivot. This leaves seven rows of constraints on the seven unknown codeword columns, each a polynomial of degree <w. The offset cancels. Form the determinant Δ(Y) and independently verify it by interpolation or a second exact algorithm. For any compatible g, divide off h=gcd(g, all seven column polynomials). Then g/h divides Δ(X^w) by the adjugate identity. Also deg h≤w−7 by injectivity. Extract all irreducibles through degree 32 with multiplicities, enumerate admissible effective factors by products and prune branches on failure of full rank. Evaluate the original length and offset conditions for surviving moduli. Verify the determinant and pruning on small exhaustive codes and known plants. A zero determinant, unresolved rank decision or cap (one million moduli per width) leaves scope UNKNOWN. This follow-up concerns only linear recodings of seven value bits. The digit encoding is separate.

For the rank test solve the homogeneous binary system for the w×7 matrix under the necessary residuals. Look for an injective element by individual basis elements, 256 seeded combinations, then exhaustive combinations up to dimension 20. A common kernel vector certifies failure immediately. Larger unresolved instances remain UNKNOWN. Any positive requires a verified S, offset and T. Prune only when no injective matrix is possible. Enumerate h among all odd monics of degree ≤w−7, allowing redundant products.

Follow-up 3 control correction before the Eye run. On a synthetic packet the dimension-25 case at modulus 29 was undecided. Replace the rank test by the same test on images reduced modulo g, stripping the free multiples of g. The lift exists iff projected rank plus max(w−deg g,0) reaches k. Extend a basis greedily using independent multiples of g on dependent input columns. Keep the 20-dimensional exhaustive limit on the reduced search, directly certify failure if the union of possible images spans too few dimensions. Compare again to exhaustive tiny codes.

### Follow-up 4 — unrestricted degree and independent rank certificates

Factor the complete non-X part of Δ(Y), substitute Y=X^w factor by factor and include the same allowance for invisible common factors as in follow-up 3. No upper degree cut. Use the same recursive pruning and caps. Verify every irreducible by Frobenius powers (X^(2^d)=X and gcd tests at d/q for prime q dividing d), and reconstruct the product. Replay the negative decisions independently from the original nine streams by eliminating S and offset as nuisance columns in a binary matrix, checking its projected kernel dimension and exhausting projected code solutions where needed. Check smaller positive witnesses by direct bit clocks. Any unresolved larger case leaves unrestricted scope open, preserving the degree-bounded result. The preliminary degree profile of Δ(Y) was inspected to estimate cost.

### Follow-up 5 — arbitrary common bit trims, including the external cell

The all-degree proof holds for the stated boundaries. To test misalignment or a different covered region, take the physical sequence including external c0, encode in the original value or digit fields and both bit orders and both symbol directions. Include every common number of left and right bits removed, retaining at least one bit from each record, no joins or padding. This includes body and payload trims, plus partial fields and coverage extending into c0. Bound every degree-8-or-larger check by the residual gcd, solving the original state equations on every residual of degree ≥8 or zero. Record lesser residual degrees only as upper bounds. Repeat using different adjacent-length anchors, different gcd algorithms and cross-check 64 seeded random cells and the extremes per reading in Python. Require recovery of trimmed planted checks and detection of a one-bit flip under the original parameters. Any unresolved zero residual uses the original direct cap and stays UNKNOWN if unfinished. This is a separate deterministic robustness menu, without statistical credit. It is not crossed with arbitrary recodings.

### Follow-up 6 — partial observation of the final register

A comparison of whole states could miss a truncated checksum. Use the original arms, any generator of degree 8–32 and any common S. Ask whether the nine final states can have binary affine dimension ≤3, allowing **any** linear output projection with a kernel of dimension three or less. This covers omission of up to three specified or unspecified state bits. A necessary and sufficient condition is five independent homogeneous binary relations on the eight differences from E1. Search every 5-dimensional subspace of GF(2)^8 by unique reduced row echelon bases. Also check the boundary at dimension ≤4 by all 4-dimensional relation spaces, separately. For any positive replay the literal final states and their dimension. Such positives are compatibility only. We do not select a particular projection as evidence or claim a statistical lead. Use all eight distinct payload readings. Adding the shared head before a forward stream just changes S. Appending it in reverse multiplies differences by an invertible linear map, preserving dimension. No reversal alias for a projected output is assumed.

For each subspace combine the eight difference pairs by XOR. Gcd the resulting minors, divide by the gcd of their combined length coefficients (up to powers of X), retaining degrees ≥8 or zero. Independently reduce combined length polynomials over Y=X^w by Euclidean operations on the rows, checking the same bound. Solve retained divisors with the original singular-state logic, replay by bit clocks. Use the original zero cap. Cross-check all subspaces for smaller panel counts against direct enumeration of generators and starts, then force low-dimensional output by planting final bits and verify recovery on full-size cases. Any unresolved discrepancy leaves that scope open.

Follow-up 6 control correction. The nine-bit synthetic projection hit a checked size limit on an intermediate row in the independent Euclidean replay. Increase only that routine's compilation unit from 32 to 48 64-bit limbs, retaining the assertions and the same tests. This was before the projected Eye scan.

### Follow-up 7 — how often partial outputs coincide

Fixed before seeing projected Eye outcomes. For degrees exactly eight, enumerate all 128 checks and 256 starts in the same eight readings directly and compare all accepted (reading, generator) pairs for output rank ≤3 and ≤4 to follow-up 6. Independently validate minimum rank by binary rank on the literal final states. Repeat the direct minimum-rank selection on 199 primary N packets and 199 packets with the first 24 body symbols fixed, otherwise identical (arm M, i=0…198). For each cutoff the fraction of these packets reaching it, plus one in numerator and denominator, lower-bounds the corresponding inclusive simulated tail when allowing all degrees 8–32. Use only to dismiss a selected coincidence when both bounds exceed .05. A small bound cannot support a positive claim. No new primary contrast.

### Follow-up 8 — check stored inside the record or in a different bit order

Binary storage allows a check in a header or interior field, perhaps with the opposite endianness. Use each original distinct encoding and order, and three separate frames (including c0, body, payload). For every common d=8…32 and every bit offset from the left or right where the d-bit field fits all nine, extract the field, keep remaining bits in order and append the field. Read the field straight or bit-reversed. At d=16,24,32 also reverse the order of bytes or reverse the bits within each byte. Require an admissible common degree-d remainder on this transformed packet. This includes systematic checks computed on data with d zero clocks and an arbitrary fixed final XOR. No additional trimming or projection. Check by two independent gap pivots with high/low polynomial gcd and separate routes for rearranging fields. Reconstruct in Python on all residuals of degree ≥d and on sampled settings. Solve candidates exactly at degree d with the same cap on zero residuals. Plant and recover each field orientation, crossing both anchors and perturbing one stored bit. This is a separate exact menu with no p-value.

### Follow-up 9 — compact certificate and arbitrary affine binary state

Test the strongest direct binary-register consequence on the original arms. Permit any fixed finite-dimensional binary vector state, update v ↦ T v + b + c u for one input bit c, common v₀, common **whole** final state, and nonzero input vector u. T can be singular. Use the actual shortest record and the length gaps 3 and 4 symbols. Write Y=X^w, J_i=1+Y+…+Y^(gap_i−1), C_i=B_i+B_shortest. The length contribution to each difference is J_i(T) times one common vector. Since J₄+Y J₃=1, every residual C_i + J_i(C₄ + Y C₃) must annihilate u when evaluated at T. Here subscripts 3,4 denote gaps. Keep powers of X. A gcd X^k bounds input memory by k bits, k=0 excludes nonzero input entirely. Produce polynomial Bézout weights and a short independent verifier on the raw CSV, replay sharp nilpotent constructions where possible. Any additional factor or missing construction limits that claim. Check positive synthetic affine-state systems including a bias. No statistical claim.

### Follow-up 10 — end-to-end power at the observed glyph counts and seams

The bit plants do not guarantee legal nine-stream glyph packets. Preserve the observed first 24 symbols, each full multiset and length, and the no-double rule. For each of the eight distinct payload readings at degrees 8, 16, 24 and 32 make one matched positive with nonzero common start and end. Use g=(X³+X+1)^2 times an odd cofactor of the required degree, excluding factors of X^w+1 since a multiset can force panel-specific residues there. Starting from a fresh M shuffle, solve for disjoint swaps that can be chosen independently without introducing doubles. Try at most 200 matching passes per panel and count construction failures separately. Verify all metadata, actual glyph serialization and planted states. Repeat the complete menu before and after a legal one-bit perturbation outside the prefix, requiring detection of every original g and rejection at the original states after the change. Record any other compatible checks. Run the entire primary menu on the same 199 prefix-preserving M draws used in follow-up 7 for a second null. No statistical promotion or key-recovery credit.

Pre-run correction for follow-up 10. For d=8,w=9 every odd degree-two cofactor shares a factor with X^9+1. Use (X⁴+X+1)^2 instead for all 32 cases, with cofactor 1 at d=8. Same construction budget and pass rule.

### Follow-up 11 — alternative codes for individual base-five digits

Follow-ups 3–4 concerned the seven value bits. The three-digit reading can instead use separate affine encoders of its three-bit fields. Test every invertible three-by-three binary map independently on a,b,c and all six field orders, with arbitrary per-field XOR offsets. Only a=0…3 occur, so 42 ordered independent column pairs suffice there. For b,c use all 168 invertible maps each. Separately test a shared arbitrary injective map of the five digits into three bits (zero normalized by translation), with independent permutations of bit positions in each field and all field orders. Absorb the permutation for a into that shared table. Preserve a whole symbol as the unit, use the full nine in the original frames, and use the reversal and mask identities of follow-up 2. A residual of degree <8 rules out all requested checks. For any residual ≥8 test all divisors through 32 with arbitrary fixed offset and replay witnesses. Zero uses the original cap. Require agreement of the entire degree distribution and candidate identities across two independent routes (different pivots, gcd direction, and column construction), direct sampled encodings and a synthetic positive for each code law. Report overlap separately. No significance credit.

Follow-up 11 control correction. The first synthetic packet stopped at a table-format assertion. The Python reduction retained the initial zero row used when taking the first pivot. Check and discard that zero explicitly before transferring the remaining seven rows. The complete search was still unrun.

### Follow-up 12 — packed binary blocks and row alignment

A byte-oriented implementation can round lengths differently per panel, which common trims cannot express. Use the same three frames, two field encodings, two within-field bit orders and two symbol directions as the placement test. Split at physical row-pair boundaries or take the entire record. In each segment pack into blocks of 8,16,32,64 bits. Pad on either end to that boundary with all zeros, all ones, or a single 1 next to the data followed outward by zeros (always add the marker even if aligned). Try high or low bit first per byte and either byte order per block. Keep blocks in sequence, no reset within a panel. Count all settings and unique streams. Require a common degree 8–32 check, using reduced length equations and independent minors. Replay each packing by integer blocks vs bit strings, check segment recovery by unpacking and include constructed padded positives for both segmentation types. Zero-residual cap as before, no significance credit. This is the last planned serialization extension.

### Follow-up 13 — are the three projected matches literal bit omissions?

The three projected rank-four hits could depend on an arbitrary basis change. Exhaust 256 starts for each surviving degree-eight modulus and payload reading, and count unchanging bit coordinates directly. Also check bodies, since adding a common suffix can rotate which coordinates agree. A literal deletion of at most four bits requires at least four of eight unchanged. Verify with two implementations. The higher-degree projection result already excludes literal omissions of at most four bits there. Do not rank or promote any hit.

### Follow-up 14 — is the selected seven-bit recoding rare?

The strongest affine recoding below the threshold was the seven-bit modulus 0xa9 in a byte. To avoid presenting that example without context, bound its upper tail under both N and M (same 199 each). Use a constructive subtest of the complete affine-code menu on every packet. For all irreducible degree-seven moduli, solve the pivot-eliminated seven-column system over GF(128) for byte codes. Try kernel basis vectors, requiring binary rank ≥6 to allow an injective lift with one extra bit. Verify each counted hit by exact bit clocks on all nine using a legal offset and shared states. One verified hit suffices per packet. Such hits lower-bound the count attaining degree ≥7 over the full affine recoding menu. Require both inclusive plus-one bounds >.05 to dismiss rarity by this route. Smaller bounds are inconclusive. This cannot generate a SIGNAL. Check the irreducible inventory by trial division and require recovery of the Eye example in this independent implementation.

Follow-up 14 correction before either null run. The independent irreducible-seven routine did not recover 0xa9. Trial division shows 0xa9=(X+1)·0x67, and all seven of the recorded byte columns are divisible by X+1. Retain the degree-seven field subtest. Also test every irreducible of degree six by the same direct field equations. Where the kernel columns have rank six, multiply the columns and S by X+1, add the product modulus to lift one dependent input column, and require a replay at the full product. This supplies a valid lower bound for the same seven-bit statistic. Record the two counts separately and use their union, with the original dismissal rule. Verify both the effective six-bit and the lifted seven-bit Eye case.

## What was run

For a quick independent check of the core exclusion, run `python3 -B scripts/work/W661/verify.py`. It needs only the public CSV and the compact certificate in `results/work/W661/affine.json`. The bound on input memory rules out any positive-degree odd generator because shifting by X is then invertible and the input vector is nonzero.

Run from the repository root with Python 3.9.6, standard library only, and Apple clang++ 21.0.0. Keep assertions on. Commands below are serial for reproduction. Individual elapsed times include checks but exclude compilation, development and write-up. Some independent steps ran concurrently, at most two heavy processes.

```sh
mkdir -p generated/work_W661 results/work/W661
export TMPDIR="$PWD/generated/work_W661"
src=scripts/work/W661
for x in perm trims project price field digits
do
  clang++ -std=c++17 -O3 -fno-modules "$src/$x.cpp" -o "$TMPDIR/$x"
done
for x in run subsets orders linear allwidth certify trims project price field affine verify legal digits pack omissions rare
do
  python3 -B "$src/$x.py"
done
```

All Python drivers and native sources are under `scripts/work/W661/`. The inputs are `data/derived/messages.json`, `data/derived/trigrams.csv` and the load/triangles routines from `scripts/corpus.py`. Input hashes are in `results/work/W661/primary.json`. All receipts below are in that result directory. Integer bit j denotes the coefficient of X^j. In arm names C/B/P means including c0/body/payload, F/R forward/reversed symbols and hi/lo most/least significant bit first within each field. Subsets use one-based **panel numbers** in the stated natural order. All actual stream indices are zero-based, half-open.

## Results

### Primary test

The body lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113. Body values were exactly 0…82, so seven-bit rank and value coincide. This leaves 16 distinct inputs among the 24 arms. The menu covers 4,294,967,168 monic odd generators per arm, counted algebraically as the sum of 2^(d−1) for d from 8 to 32. No zero-eliminant fallback or cap was needed.

| Input | Declared arms | Gcd after stripping X | Degree 8–32 candidates per arm | Feasible |
|---|---:|---|---:|---:|
| Seven-bit rank or value | 16 | X^7 + 1 | 0 | 0 |
| Three three-bit digits | 8 | X^9 + 1 | 2 | 0 |

All 16 declared candidate tests failed. For the digit fields, the candidates are 0x201 and 0x1ff. Both divide every length difference, so changing S cannot repair disagreement between the remainders. There is also a short general explanation for the apparent factors. Write A_i = X^n_i + X^n_0 and C_i = B_i + B_0. Any g must divide each C_i A_j + C_j A_i. The gcd of the A_i contains X^w + 1 when lengths are whole multiples of w. Thus the raw determinants necessarily carry this factor, regardless of the data. Here length gaps include one symbol. After stripping X the length gcd is exactly X^w + 1.

Row reduction over binary polynomials preserves the simultaneous congruences, since each step is a swap or XOR of a multiple of another row. It reduces (A,C) to (D,U) and (0,V_i). The gcd of the two-row minors is D times gcd(V_i), because invertible row operations preserve the ideal of minors in both directions. The residual gcd after stripping X was **1 in every arm**. No nonconstant odd g can divide that. This independently excludes any positive degree on the originals, including repeated, composite and singular checks.

`run.py` took 51.92 s for controls, 0.54 s for the Eye scan and 67.09 s for N. All 199 N maxima were zero, inclusive upper p=1 for the empty-score convention. Each of the 4,776 declared null arms also had residual degree zero. The negative follows from exact incompatibility. The nulls give no statistical evidence of an anomaly.

Controls passed trial division on 2,048 odd polynomials through degree 11 and 196,560 explicit (modulus,start) trials over 72 small packets through degree six, including 93 compatible singular systems. The 50 longer nine-stream plants included two per degree 8–32. Each check included the repeated factor (X+1)^2, with a nonconstant cofactor. All 50 planted moduli survived, 520 compatible moduli in total, zero after one bit flip per packet even allowing a refit. The synthetic input strings test register arithmetic without a natural-language or legal-glyph premise. No decryption was attempted and no text was selected.

### Follow-up 1 results

`subsets.py` and `subsets.json` took 38.00 s. For each of eight distinct payload readings the scan tested 466 subsets of sizes 3…9. A common leading word simply replaces S by a bijective function of S. A common trailing word acts bijectively on the final state. This proves transfer to bodies. The row reduction and the determinant gcd agreed, with 10,160 further small synthetic modulus tests.

| Payload | Maximum panels at any positive degree | Four-panel sets at degree ≥8 | Maximum panels at degree ≥8 |
|---|---:|---:|---:|
| Forward value hi | 6 | 0 | 3 |
| Forward value lo | 6 | 1 | 4 |
| Forward digits hi | 5 | 0 | 3 |
| Forward digits lo | 5 | 2 | 4 |
| Reverse value hi | 6 | 1 | 4 |
| Reverse value lo | 6 | 0 | 3 |
| Reverse digits hi | 5 | 0 | 3 |
| Reverse digits lo | 5 | 0 | 3 |

The six-panel maximum includes ordinary parity on E1,W1,E2,W2,W3,W4. At degree eight, forward low-first values on E1,W1,W2,E5 give g=0x1f9, S=0xa2 and T=0xc9. Thus **at least five panels must change or be omitted** for the full-register test at degree ≥8. The unrestricted three-panel witnesses can be very wide. No inference about their frequency or significance follows.

### Follow-up 2 results

`orders.py`, `perm.cpp`, `poly.hpp` and `orders.json` took 75.63 s. For each bit lane the two implementations precomputed either the minors with a one-symbol length pivot divided by the common length factor, or the Euclidean zero rows. Permutation then amounts to shifting and XORing those polynomials. The first gcd routine cancels high terms and the second cancels low terms. Every one of 5,040 + 40,320 + 362,880 = **408,240** permutations had residual degree zero in both. The two per-permutation degree sequences agreed byte for byte. Python directly checked 66 orders per width, including independent XOR masks. Synthetic widths four, five and six with a masked repeated-factor check 0x105 each returned the planted generator.

Adding a constant word m contributes m (X^n + 1)/(X^w + 1) to a stream, so the extra contributions cancel in every minor. The exclusion holds simultaneously for all masks. Reversal of all bits corresponds to the reciprocal generator because substituting X⁻¹ in B + X^n S = T and multiplying by X^(n−1) swaps the two state roles up to a common unit. Reversal within every word is already a permutation. This explains the two symbol directions.

### Follow-ups 3 and 4 results

`linear.py` and `linear.json` took 24.65 s. The small test exhaustively checked 2,160 affine codes on 12 packets and agreed on 36 packet/modulus matches. Four seven-bit scrambled systematic plants also passed. `allwidth.py` and `allwidth.json` took 7.87 s. The independent `certify.py` and `certify.json` took 24.06 s.

Removing a common power of Y leaves a degree-736 determinant. In detail, use panels a,b a symbol apart, n_a=n_b+1 in **symbols**. For a lane j let L_ij be its polynomial over Y. Row i of the reduced matrix has entries

```
Y^n_b (L_ij + L_bj) + ((Y^n_i + Y^n_b)/(Y+1)) (L_aj + L_bj).
```

Divide common powers of Y freely. After substitution the matrix times the column of seven codeword polynomials must vanish modulo g. This yields the determinant bound above, with the possible extra common divisors represented by a multiple of every odd polynomial of degree ≤w−7. A failed injectivity test prunes all multiples of that modulus since reducing any solution preserves the original injective word map. For a successful prefix, explicit states and offset are checked by bit clocks.

| Word width | Distinct prime factors of bound | Prefix moduli tested, degrees ≤32 | Tested without degree limit | All feasible positive degrees |
|---|---:|---:|---:|---|
| 7 | 19 | 8 | 19 | none |
| 8 | 8 | 13 | 29 | 1, 6, 7 |
| 9 | 21 | 13 | 81 | 1, 2 |

The byte case includes a **seven-bit** example, g=0xa9, S=54, T=3, offset zero and columns [75,36,66,51,33,238,3] from least significant input bit upward. This is a selected compatibility witness outside the target, with no evidentiary credit. For w=9 the examples ignore all input modulo g. The independent check used a different panel pivot, verified all 48 prime entries and full products, and checked all 129 branch decisions by direct state differences. Its largest reduced kernel dimension was six. No degree ≥8 survived, even with no upper bound.

### Follow-up 5 results

`trims.py`, `trims.cpp` and `trims.json` took 243.22 s. Both anchors gave the same residual degree at every cut. Eight systematic plants survived and none retained the planted g after one changed bit. There were 4,872 synthetic trim cells and 536 Python spot checks on the Eye menu. Among **2,551,428** Eye settings, residual degrees 0,1,2,3 occurred 2,531,311 / 19,801 / 303 / 13 times respectively. No degree ≥8 was possible. The small degrees are upper bounds, not asserted solutions.

### Follow-ups 6, 7 and 13 results

`project.py`, `project.cpp` and `project.json` took 399.25 s. For each of eight readings, every five-row space (97,155) and four-row space (200,787) was tested, 2,383,536 combinations in total. The direct minor gcd agreed as a polynomial with the reduced residual times the length gcd, powers of X removed. Twelve tiny tests covering 1,116 spaces and 32,760 brute starts agreed on the 72 packet/modulus matches. The two full-length plants recovered the targeted output dimensions three and four at the planted modulus.

There were no matches with ≤3 hidden dimensions. With four hidden dimensions, only three matches occurred. Each had degree eight. One example per hit is below, with decimal state and generator encodings.

| Reading | g | S | Final states in panel order |
|---|---:|---:|---|
| Forward value hi | 283 | 201 | 66 66 29 148 29 81 171 81 148 |
| Forward value lo | 301 | 18 | 254 178 187 71 2 66 178 78 2 |
| Reverse digits hi | 375 | 184 | 90 90 227 149 149 252 251 51 141 |

`price.py`, `price.cpp` and `price.json` took 79.40 s. Directly testing all 262,144 reading/generator/start tuples at degree eight returned the same three (reading,g) pairs. The minimum dimension in each of N and M was four on 197/199 packets and three on 2/199. The inclusive simulated lower bound for reaching four or less was therefore 1. The three coincidences give no evidence for a projected checksum.

`omissions.py` and `omissions.json` took 8.37 s. Rechecking all 1,536 combinations of surviving modulus, framing and start yielded exactly one rank-four start per combination of modulus and framing. The low-first value example kept bit 1 unchanged (least significant is 0). The other two kept no individual coordinates unchanged at their rank-four starts. At most one coordinate was fixed at any start of those six cases. Thus even dropping any four actual register bits fails across degrees 8–32. The projected examples require taking linear combinations of output bits.

### Follow-up 8 results

`field.py`, `field.cpp` and `field.json` took 545.77 s. The two ways of moving each check and the independent anchors agreed on all 2,055,168 settings including aliases. Residual degree was 0 on 2,055,087 settings, 2 on 78 and 3 on three. Thus none could reach its own field width. Python also checked 2,688 settings directly. Eight synthetic cases covering all four field orientations at both anchors recovered the planted checks across 1,952 settings. Each failed at the original states after a stored bit changed.

### Follow-up 9 results

`affine.py` took 0.54 s. The standalone `verify.py` read only the CSV and `affine.json`, verifying 16 Bézout identities and the attaining shifts in 0.20 s. Sixteen biased synthetic shift systems passed. For a state update v ↦ T v + b + c u, a difference in lengths by j symbols contributes J_j(T) times T^n [(I + T^w)v₀ + (I + … + T^(w−1))b], where n is the shortest bit length. Eliminating this vector by J₄+Y J₃=1 gives the residuals above. Their saved polynomial combinations equal X^k. Consequently T^k u=0, so a bit followed by k or more later bits has zero effect.

| Direction and frame | Value hi | Value lo | Digits hi | Digits lo |
|---|---:|---:|---:|---:|
| Forward, either | 0 | 0 | 0 | 0 |
| Reverse body | 14 | 20 | 18 | 18 |
| Reverse payload | 7 | 13 | 9 | 9 |

At k=0 this forces u=0. Each positive k is attained simply by keeping the last k bits in a shift register. Those bits are identical because they belong to the shared opening read in reverse. No longer input memory is possible for a whole-state match, even with arbitrary dimension and constant bias.

### Follow-up 10 results

`legal.py` and `legal.json` took 105.62 s for the paired tests and 67.70 s for M. Each of the 288 full-length panels succeeded on the first matching pass. The 12,881 candidate exchanges yielded 2,923 applied swaps. All 32 intended generators were found, with 1,442 compatible arm/modulus pairs including aliases and divisors. No match remained in any arm after a single changed bit encoded by a legal replacement glyph. The perturbed copy need not retain the original counts. All 199 prefix-preserving M maxima were zero and all 4,776 declared M residuals were units.

### Follow-up 11 results

`digits.py`, `digits.cpp` and `digits.json` took 1,568.96 s. The separate affine digit maps give 6 × 42 × 168² = 7,112,448 settings. For the shared normalized code, the images of 1,2,3,4 are distinct nonzero three-bit words, so there are 840 tables. A table agrees with a linear map on the five digits exactly when the images of 1 and 2 XOR to that of 3. This accounts for 168 tables, hence 36,288 overlaps among the 181,440 shared settings after the bit permutations and field orders. The remaining 145,152 settings were added separately.

The two calculations agreed on the residual degree for all **7,257,600** settings. The affine counts were 7,091,712 units, 20,352 degree-one and 384 degree-two bounds. The extra nonlinear readings all had unit residuals. Python checked 192 literal samples. Both synthetic packets recovered 0x105. No degree ≥8 was possible.

### Follow-up 12 results

`pack.py` and `pack.json` took 82.69 s. Of 4,608 declared packing settings, 4,032 produced distinct nine-stream inputs. The residual gcd was a unit for 4,016 and had degree one for 16. No setting could support an eight-bit or larger check. All eight padded synthetic checks were found and rejected a changed bit at the planted parameters.


### Follow-up 14 results

`rare.py` and `rare.json` took 12.00 s. Direct field elimination recovered the same S, T and seven columns at 0xa9. Dividing them and the generator by X+1 verified the effective degree-six computation with eight clocks per glyph. The extra factor adds no check on the input. The six-bit remainder alone cannot distinguish all 128 possible codewords. No degree-seven irreducible worked in the byte test.

| Matched null | Degree-seven field | Lift from degree six | Either per 199 | Lower bound on simulated upper tail |
|---|---:|---:|---:|---:|
| N | 22 | 17 | 35 | .180 |
| M | 28 | 18 | 44 | .225 |

Even this restricted constructive subset finds seven-bit recodings often enough to dismiss the selected example. These lower bounds concern the simulated menu ranks, not population confidence bounds.

## Limits

These are deterministic compatibility tests on public data. A full-state check must have a common generator, common starting state, common bit interpretation and common final state across all nine. Arbitrary nonlinear state updates, panel-dependent rules, hidden additional input, unequal coverage or other forms of output truncation can evade the exclusions. The follow-up menus were tested separately. For example, the bit trims were not crossed with arbitrary affine recodings. The controls measure these implementations on their stated packet families. All nine panels were already public, with no holdout claim. No fitted cipher key, planted plaintext gate or readable output was involved.

## Next

Stop here. The primary condition is decided for every admissible degree, with independent certificates. The natural packing, boundary, digit-code and partial-output alternatives above also have complete decisions. More parameter combinations without a separate reason for their framing would not sharpen the requested exclusion.

WORK_SUMMARY id=W661 verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
