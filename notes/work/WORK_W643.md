# W643 — Exhaust continued fraction checks with a common endpoint (Codex worker, GPT-6, 2026-12-14 00:23:38–01:19:52 UTC)

## Result
No digit convention or starting state in the requested modulo-83 menu gave all nine panels the same endpoint.
The best agreement with E1 covered four panels, a level reached in every shuffled control. All 24 planted checks were found.
Even allowing separate readings per panel did not rescue the nontrivial affine matrix rules.
For ordinary continued fractions with nonconstant rational affine digits, E1,W1,E2 and any three of the other six already rule out matching endpoints under a shared reading, even over the complex numbers.
This gives no plaintext and leaves other update rules open.

## Test as fixed before running

Use the full published E, no holdout. The body lengths are 98,102,117,101,136,123,118,119,113. No transition crosses a panel boundary. Reuse W622 common.data to independently route physical digits from messages.json and reconcile corpus.py and trigrams.csv. Remove raw cell zero, rank ascending over the whole body inventory. Reset per E1,W1,E2,W2,E3,W3,E4,W4,E5. Use bodies and payloads (remove body head 66), each forward and backward. W622's cubic accumulators and W474's grouped frame checks differ. Targeted searches of IDEAS and research-map for continued fractions, continuants and projective endpoints found no repeat. I2243-5 and I2247-2 concern Möbius agreement of label maps.

For each a=1…82 and b=0…82 left multiply [[ax+b,1],[1,0]] modulo 83 per processed x. Apply the result to all 84 starting lines [h,1] and [1,0]. Count agreements with E1 including itself and complete matches at any shared end. Replay independently by finite permutation tables swapping 0 and infinity on inversion, including reversed words. Require exact agreement. Plant 24 full-size packets cycling all four readings, random parameters and starts including poles, solve final one or two adjustable processed signs for a common end, respecting head and no doubles. Require every planted tuple recovered. Use Python Random seeded by big-endian SHA256(W643|arm|i), i from 0, arms plant,N,M. N independently shuffles each payload by uniform rejection of internal and seam doubles. Also run M preserving [0,24) and both legs of the 18 atlas pairs. Use 99 N and 99 M complete menus. The sole inferential statistic is total full tuples across four arms, inclusive plus-one upper tail ≤.05 against N with M confirmation required too. Record menu maximum support descriptively. Zero closes the specified menu. Any hit requires direct trace validation, an uncalibrated hit remains unclear. No decryption, key fit or gate. Caps or disagreement leave affected counts unknown.

The follow-ups below were each fixed before that extension. Their negative results are exact compatibility checks. For the primary counts go to [Results](#results). To check the rational exclusion alone run `python3 -B scripts/work/W643/certificate.py` from the repository root and see [the proof](#follow-up-11-certificate).

### Follow-up 1 — independent collision certificate

Recount every packet including plants by a second algorithm. Right multiply inverse steps in word order (so the product undoes the last digit first) to obtain the maps from end to start. For each panel versus E1 solve the homogeneous quadratic for equality of preimages, treating a zero polynomial as all lines and a missing leading coefficient as a root at infinity. Count multiplicities by end, verify histograms and exact tuples. Also check the common-head and transpose symmetries and retain maximal E witnesses. No additional inference.

### Follow-up 2 — general affine matrix entries

Fixed before the extension. Test all projective updates represented by A+xB over F83 with determinant nonzero for every sign x and nonconstant projective action. This includes arbitrary nonzero numerator in the continued fraction after a state scale. Common start and end unrestricted, both payload directions, with the head redundant by bijectivity. Exclude vacuous stationary agreements separately. Count all nine-way hits up to the representative conventions below, no p-values or SIGNAL from extensions. Validate reduction by exhaustive small fields, synthetic matches in each branch, and independent all-nine replay. No caps count as negatives.

Write A+xB=(I+xD)A. A nonzero D is nilpotent or has irreducible characteristic polynomial, since no nonzero field eigenvalue is allowed. In the first case choose coordinates so I+xD translates by x. Then h maps to x+g(h) with arbitrary fractional linear g. If g has a pole, shift it to 0 giving x+b+c/h, c nonzero. Otherwise get x+b+c h, with infinity a trivial fixed point. A state shift kills b unless c=1. The requested menu scales h by 1/a, giving c=1/a² and offset b/a.

For irreducible D identify vectors with z in F83[i], i²=−1. Use D multiplication by d+ei with e in 1…41 by conjugation. Every A is u z+v conjugate(z), invertible iff norms differ. Scalar multiplication over F83 normalizes nonzero u to one of 84 lines. Conjugation by multiplication by a field element leaves u and rotates v through all elements of equal norm (the ratio t/bar(t) has kernel the base-field units). Thus try one v per norm except norm(u). For u=0 there are two nonzero norm classes modulo squares. These representatives suffice even without proving distinctness. Use projective endpoints, allowing infinity throughout.

For the general pencil scan compare forward products with reverse products by counting survivors at every successive panel. For irreducible D and v nonzero there is a nonsingular symmetric S with SA and SB symmetric. Indeed these are two homogeneous constraints in three unknowns, and a rank-one solution would have kernel invariant under both A and B, hence D, impossible. Thus reversed products are simultaneous conjugates of transposes. Under transposition a map sending h to y gives one sending the perpendicular of y to the perpendicular of h, by the dot product. This exchanges unrestricted endpoints bijectively and preserves support. When v=0 products commute. The continued fraction case has the same symmetry by scaling or direct diagonal symmetrization. For affine g no such symmetry is assumed. Scan both directions explicitly, check the per-representative prefix counts where predicted. Separately replay using inverse equations with an independent parameterization. Only exact nine-way checks matter.

### Follow-up 3 — alternating digits and numerators

Fixed before testing. A triangle's orientation can select the rule. Test h' = a_j x + b_j + c_j/h with arbitrary a_j,c_j nonzero and b_j free, alternating by processed index j mod 2. Include both directions with phase reset on every panel, bodies and payloads. Also test phase tied to physical index for reverse processing by inverting the traversal. Require a common start and end. No statistical credit. Compare a second elimination route and synthetic positives with an exhaustive small-field check. Report survivors by parity class and any validated full rules, including special cases at zero and infinity.

Divide the state after step j by a_j and the incoming state by a_(1−j). This gives x+B_j+C_j/h, B_j=b_j/a_j and C_j=c_j/(a_0 a_1). The normalized start is common, but end states now only have to agree within each length parity. Ends across parities must either both be nonzero finite (choose scales to match), both zero or both infinity. Conversely those conditions suffice. This reduces the scan to (83·82)² pairs times 84 starts per direction. A common first 66 absorbs into the start and swaps phases. For a common last 66 in reverse, the extra normalized step is identical within each length parity. Therefore use the same within-parity test and check the cross-parity condition with and without this step.

For a reverse reading tied to physical index, reverse the trajectory back to forward order and reciprocate every state. The inverse h=c_j/(h'−a_j x−b_j) then reads 1/h=(1/h'−a_j x−b_j)/c_j, a member of the same family. This covers that case without allowing a free choice per panel. The fixed-phase reverse scan additionally tests alternation from the tail. Keep both. Use payload E1 and E2 as first same-parity pair only if lengths agree mod 2, otherwise take the earliest pair in the larger class. Require agreement in both groups before checking the scale constraint. A second implementation will start with the other class. No claim about nonalternating position dependence.

### Follow-up 4 — uncertain framing and panel exceptions

Fixed before testing. For every common left and right cut L,R≥0 from the body with L+R≤97 (keep at least one sign) exhaust h' = x+b+c/h for all 6,806 (b,c) including the original square-c subset. This is 4,851 trim pairs. Report both the maximum with E1 and the largest group of any panels agreeing for one start and end. Count support by distinct (trim,b,c,start,end) with nonempty group, including disjoint groups at the same start. This tests all choices of exceptional panels. Keep separate totals on the intact body and the square-c subfamily. A full endpoint still requires nine. Reversal follows from simultaneous symmetrization by diag(1,c) and transpose duality. Verify by independently undoing the steps with free end in a second sweep. Replay high-support witnesses and compare small exhaustive examples. No p-values or credit for partial hits.

With normalized h the original tuple is recovered by choosing a with a²c=1, multiplying b and h by a. Compare the reconstructed uncut E1 histogram with the original after doubling. The wider c choices also cover subtraction of the reciprocal, because −1 is nonsquare at 83.

### Follow-up 5 — nonlinear sign conventions and generalized numerators

Fixed before the following scan. Keep the same unrestricted shared endpoints, full bodies and payloads, common step, both directions, no statistical credit. Test h' = f(x)+g(x)/h. Require g everywhere nonzero so every step remains reversible. Exhaust the union below, no other simultaneous variations.

* Any nonconstant polynomial f of degree ≤3 and any nonzero constant g. Dividing state by the leading coefficient makes f monic and divides g by its square. Thus enumerate linear, monic quadratic and monic cubic forms. Include non-injective digits deliberately.
* Any affine input and output transforms of permutation powers x^k, gcd(k,82)=1, and constant g. Absorb nonzero slope into the state scale, leaving (x+r)^k+b. Skip powers 1 and 3 covered above. This also covers a projective sign relabelling with its finite pole filled by the otherwise missing finite value (k=81).
* For nonconstant affine f and nonconstant g of degree ≤2, normalize f=x+b. Necessarily g=c((x−r)²−n) with c nonzero and n nonsquare. Reversal need not preserve counts here. Include both directions explicitly. These are all lowest-degree nonconstant polynomial numerators possible under the nonzero condition.

Require exact all-nine equality. Compare prefix survival by forward fixed points and an independent preimage route. Validate against small exhaustive sign charts with synthetic positives in each applicable branch. Keep separate forward and reversed counts. The common head remains redundant throughout.

### Follow-up 6 — sensitivity to count-preserving substitutions

Fixed after the interval counts. On intact bodies ask for the minimum number of within-panel transpositions needed to produce any common endpoint under (i) the requested family, (ii) arbitrary nonzero numerator. A legal transposition swaps different signs at two positions outside [0,24) and both atlas legs, leaving a clean no-double body. Each panel with the wrong endpoint needs at least one operation. Therefore lower bounds are five and four, respectively, from unanchored maxima. Test attainability at these bounds by enumerating every maximal group and solving for a single legal swap on each dissenting panel independently. Use natural order and lexicographic position pairs. Keep the first witness per feasible tuple and verify by direct projective traces and reverse traversal. If none attain the lower bound report the stronger lower bound only. No changes to the corpus, correction claim, null inference or gate.

### Follow-up 6 verification

The first search found 56 of 60 square-c maximum groups repairable at five swaps and no four-swap repair for the sole five-panel nonsquare group. Before using that absence as a lower bound, independently count every allowable single exchange for each dissenting panel of all 61 groups. Use precomputed prefix and inverse suffix states, with direct middle propagation, comparing the local post-swap state to the required suffix preimage. Verify first feasible swaps against the saved witnesses and compare the five-panel failure with full direct propagation.

### Follow-up 7 — independent panel readings

Fixed before testing. As a stress test of the common framing assumption, let each panel separately choose among forward/reversed body/payload (4⁹ possible assignments). Use the entire affine matrix family of follow-up 2, same stationary exclusion. Require one common start and one common end, ignoring how many assignments achieve that pair. Count surviving (representative,start,end) tuples. Report any full witnesses with all successful reading sets and replay the four options directly. No extension SIGNAL or partial-hit credit. Compare a product-based search with an independent inverse search in a different panel order. Test the algorithm on tiny fields against enumeration of all endpoints, with planted matches requiring different readings.

For a fixed matrix rule each panel supplies the union of four permutation graphs. Intersect these relations, beginning with E1 and W1 in the first algorithm, and E5 and W4 in the second. Pairwise graph intersection uses a homogeneous quadratic in the first algorithm. For the second, enumerate ends and compare the four preimages per panel. Deduplicate identical endpoint pairs even when several graph choices work. Common switch choices were already covered, so only a new mixed selection can survive.

### Follow-up 8 — moving poles and two digits per sign

Fixed before testing. Exhaust every nonconstant matrix polynomial of degree ≤2 whose determinant is a nonzero constant polynomial, with the original unrestricted common endpoints. This permits moving poles and products of two ordinary continued-fraction steps with affine digits of the same sign. Do both directions, common frame. Separate trivial fixed points again. Require exact agreement on nine. Independent inverse recount, small-field exhaustive classification and planted checks. No SIGNAL from this extension.

Write M(x)=(I+xD+x²E)A. The case E=0 was covered. Equating coefficients gives tr D=0, det D=−tr E, tr(DE)=0 and det E=0. For nonzero E with trace zero, normalize E to the upper elementary nilpotent U. D must then be upper triangular and nilpotent, hence D=sU. The update is x²+sx+g(h). For a finite pole, shifting it to zero gives the monic quadratic branch of follow-up 5. For affine g test x²+sx+c h+b directly, again omitting the stationary infinity and using b=0 if c≠1.

Otherwise normalize E to diag(t,0), t nonzero. Then D has zero diagonal with off-diagonal entries multiplying to t. Diagonal conjugation makes them 1,t in upper,lower order. This leaves K(x)=[[1+t x²,x],[t x,1]] followed on its right by any projective A, with no restriction on A. Enumerate all t≠0 and all PGL₂ matrices A. Use a first nonzero-entry normalization for A and independently enumerate by finite-pole location or affine slope. Count all prefix agreements. Reversing words while transposing the steps preserves unrestricted endpoint counts. Transpose stays inside this branch since AᵀKᵀ is conjugate to KᵀAᵀ and Kᵀ conjugates diagonally back to K. Recount in the other direction with inverse maps. Use both directions explicitly for the affine remainder.

### Follow-up 9 — ordinary continued fractions via reduction

Fixed before testing. Retain the same integer body ranks 0…82, interpreted as integers even for primes below 83. For each prime p≤257 and every base-field a≠0,b, ask for a common start and end over the algebraic closure of Fp, using ax+b+1/h. This is stronger than testing only field-valued states. A shared head and word reversal preserve the property. Check payload forward by incremental homogeneous common-root tests and body reverse independently by linear dependence of quadratic constraints, explicitly handling characteristic two. Compare to exhaustive quadratic extensions for tiny fields, with synthetic packets sharing only non-base roots. This is an exact algebraic transfer, no significance test. Report the product of primes with zero hits and its consequences for rational coefficients. No change to the primary decision rule or menu.

For the characteristic-zero transfer, clear the denominators of a,b at a prime where both are integral and a remains nonzero. Each determinant comparing the E1 and other output columns is a homogeneous binary quadratic in the starting line. A common complex projective root implies a common algebraic one, unless all constraints vanish, in which case every line works. Equivalently the forms have a common positive-degree homogeneous factor over the rationals (a linear factor or the minimal quadratic, including the line at infinity). Choose a primitive integral factor. By Gauss's lemma it still divides the cleared integer forms over the integers and stays nonzero of the same homogeneous degree modulo every prime. It has a projective zero over the algebraic closure there. Thus a single good prime with no extension-field solution suffices to rule out those rational coefficients for every complex projective start, poles included.

### Follow-up 10 — remove the integer size bound

The zero extension-field counts leave the exceptional case where a reduces to zero at every good prime. Fix before testing. For primes through 257, all b residues and all pairs of panels other than E1, compute the coefficient of a in the additive commutator of two relative matrices R_j=adj(P_E1)P_j, where P_j is the word product. At a=0 every product is a power of one matrix and these commutators vanish. If all panels have a common endpoint for one start then each R_j fixes that line and every commutator must be singular. Divide each commutator by a as a polynomial before reducing. For nonzero slope over the rationals this preserves singularity. An invertible linear coefficient for at least one pair excludes every a reducing to zero at that b. Verify independently by exact integer evaluation at a=p modulo p² and by dual numbers. A prime covering all b plus the previous nonzero-a exclusion would rule out every nonzero integer slope and every integer offset, with arbitrary complex endpoints. If incomplete, report uncovered residues only. No p-values.

### Follow-up 11 — denominators divisible by 257

Fixed before testing. Aim for all rational a≠0,b in characteristic zero with arbitrary complex endpoints. Use the 257-adic absolute value. The integral-at-257 cases were settled above. If |b|>max(1,|a|) use a fixed-point coordinate and the distinct lengths (proof below). For |a|>1, |b|≤|a| put t=1/a² and s=b/a. Divide states by a so the step is x+s+t/H. Remove any common prefix within a tested subset since every step permutes lines. For the first remaining sign use the free variable U=t/H, giving first output U+x+s. Use all nine after dropping their common prefix, and every subset of at least three with its own longest common prefix as needed. For each reduced matrix of rank one, common endpoint equality forces the initial line to be its kernel or the final line to be its image. Test this necessary condition in every residue case, allowing both exceptional lines. Ignore zero and rank-two reductions. Require a contradiction certificate for every case to claim a rational exclusion. Otherwise record the unresolved residues. Independently check the reductions by evaluating representatives modulo a sufficiently high power of 257 and dividing out the guaranteed factors.

If −s mod 257 is outside 0…82, reduce directly. Otherwise call the sign r and put u=s+r. For |u|>|t|, pair every r except the last position with its following sign, dividing that two-step product by u. For |u|≤|t| divide instead by t and enumerate u/t mod 257. There are no adjacent r signs. Leave the first sign as its special translation and a last r unpaired. When an unpaired final r erases the leading row, the full matrix may still be rank one. No division at the first sign. This is a sufficient test, with no inference from a missing certificate.

### Follow-up 11 proof and audit plan for the large-offset case

Write p=257 and work with the p-adic norm. A complex solution implies an algebraic one by the same quadratic argument as before, and the number field generated by its endpoints embeds in an algebraic closure of the p-adics. All reductions of endpoints use projective coordinates with at least one unit, possibly over a residue extension. This does not require the endpoints to be rational.

If |b|>max(1,|a|), scale H=h/b and put d=a/b, t=1/b², so each step is 1+dx+t/H with 0<|d|,|t|<1. Use the roots α≡1 and β≡0 of z²−z−t. They exist by lifting the two simple roots mod p (or iterating α=1+t/α from 1, a contraction on 1+pZ_p, then setting β=1−α). Set z=(H−α)/(H−β), λ=β/α, k=d/(α−β). Each step is represented exactly by

    [ λ(1−kx)    kx   ]
    [ −λ kx      1+kx ] .

It has determinant λ with 0<|λ|<1. For the product [[A,B],[C,D]] of n steps, D is a unit, B/k≡last sign and C/(λk)≡−first sign mod p. Indeed multiplying a new step on the left preserves D≡1 and A≡0, replaces B/k by the new sign modulo p and adds a term proportional to the previous A to C/(λk) modulo p. This gives the stated first sign starting from the identity.

Use payloads with the further common 5 removed. Lengths are distinct. The first signs are 48 on three and 49 on six. The last signs 48,18,34,16,24,70,19,30,41 are distinct. With X the reciprocal of the common starting z and Y the final z, the equation is

    (X+C/D)(Y−B/D) = λ^n / D² .

X infinite would require all B/D equal and Y infinite all C/D equal. Otherwise |X+C/D| has one common value outside at most one first-sign class, since the two normalized residues differ. Specifically if |X|>|λk| all values equal |X|, and otherwise only the class cancelling X/(λk) can fall below |λk|. Likewise |Y−B/D| has one value outside at most one panel. This leaves at least two panels with identical left-hand norm and different right-hand norms, impossible.

Before audit, fix a numerical check of the displayed change of coordinates, determinant and normalized congruences using 24 integer p-adic representatives with varying valuations of d and t and exact finite-precision arithmetic. Independently validate the large-slope certificates using all 21,588 residue charts, all nine rows and all tested prefix groups as needed, by looking for incompatible kernels and images with no division into ratios. This is a proof check with no extra search credit.

### Follow-up 11 standalone verification

Before running the compact verifier, fix an independent sufficient obstruction for the integral part of the proof. At p=257, for every nonzero slope residue and every offset, try the determinant of the additive commutator for pairs of E1-relative products. For zero slope use the same test divided by a before reduction, via a=p modulo p². A nonzero determinant for any pair settles that residue, otherwise retain the earlier quadratic check and report the gap. Rebuild the input directly from trigrams.csv, check the exact first and last signs and lengths for the large-offset proof and verify the nonintegral slope reductions by a third route, chronological two-sign blocks applied directly to basis columns. No significance credit.

### Follow-up 12 — how many panels does the rational proof need?

Fixed after the standalone certificate. Test whether any one of the later six panels is essential to the rational exclusion. Keep E1,W1,E2 and any three or more of the last six. These 42 subsets satisfy the same large-offset argument (at least three of each first sign after the common 5 and distinct last signs). Test the integral obstruction with E1 as base and the large-slope obstruction on every available prefix group within each subset. Certify a subset only if all three cases pass. A failed certificate leaves the subset unresolved. Report the smallest certified subsets in this menu and the single deletions covered. Verify any certified proper subset independently by restricting the earlier residue tests to its rows. No statistical claim.

### Follow-up 13 — intersect constraints after different shared prefixes

The previous test asked one subset to give a contradiction on its own. Different subsets still have to reach the same final line even when their shared prefixes are removed separately. Fix before running. For each of the 42 subsets, each large-slope chart and each pair of retained panels, drop that pair's longest common prefix. If both reduced maps have rank one with different kernels, the common end must belong to their set of at most two images. Intersect these necessary endpoint lists across all pairs. Combine with the earlier single-group contradiction wherever needed. Require each chart to fail at least one test. Independently replay the new decisive constraints via undivided integer products or a separate reduction implementation. Retain all unresolved charts with no claim of existence. This is a refinement only of the six-to-nine panel rational proof.

## What was run

From repository root, scripts under scripts/work/W643, outputs under results/work/W643. Use Python 3 with -B and clang++ -std=c++17 -O3, assertions enabled. screen.cpp and run.py do the complete primary search. replay.cpp and replay.py independently invert the products, count agreement and check all best Eye tuples. The 24 plants use arm 0…3 in cycle (body forward, body reverse, payload forward, payload reverse) and starts 0, infinity and random nonzero finite in blocks of four. After a random clean processed prefix, resample if its state is zero. Solve the last adjustable sign by subtracting the inverse and offset and dividing by a, resampling on doubles. For reversed bodies use a common penultimate target, then apply the mandatory 66. Infinity is coded 83 and inversion exchanges it with zero.

Reproduce with `sh scripts/work/W643/reproduce.sh` from the repository root. This runs the jobs serially. The original run used up to two CPU processes. Each C++ packet contains nine length-prefixed rows, with any control parameters first. Follow-ups use the indicated payload or body, the same ascending chart, and Python seeds under the same W643 convention with arms pencil, alt, trim, chart, mixed, double and lift. Temporary inputs, executables and intermediate counts were confined to generated/work_W643 and removed after recording sizes and SHA256 hashes in generated_manifest.json. Compiler outputs can vary by machine. The two inputs to the primary reconstruction are data/derived/messages.json and data/derived/trigrams.csv. M uses results/eye_passage_context_atlas_20261029/ATLAS.json via W622 matched.masks. The JSON files preserve the numerical results and are reproducible apart from durations. A C++ name collision with std::ratio was fixed before executing the interval sweep.

## Results

### Primary result and follow-up 1

Each reading covers 6,806 digit conventions × 84 starts = 571,704 tuples. The complete menu has 2,286,816 trials per packet before aliases. For every Eye reading the following counts include E1 itself.

| Panels agreeing | 1 | 2 | 3 | 4 | 5–9 |
|---|---:|---:|---:|---:|---:|
| Tuples | 519,672 | 49,918 | 2,070 | 44 | 0 |

All 24 planted tuples were recovered. No full hit in any Eye or control menu. Among 99 N packets 73 peaked at four and 26 at five. Among 99 M packets 69 peaked at four and 30 at five. Both inclusive full-count tails are 1. No partial score qualified. The 820 readings (24 plants and 199 packets × 4) all passed the reverse recount. screen.json and replay.json contain counts and all maximal Eye tuples respectively. Measured primary and replay elapsed times were 125.80 and 81.98 seconds. There was no text output to select or read.

For the original update, a shared head applies the same permutation to every start or every end. Reversal transposes the product of symmetric steps, taking a hit (h,y) to (−1/y,−1/h) with the pole convention. This explains the identical counts and was checked for every maximal Eye tuple. Negating a,b and both states also conjugates the trajectory. Thus the four readings and sign twins supply no independent replications.

### Follow-up 2 results

pencil.cpp uses projective fixed points of the relative product for the first two panels and filters starts on successive panels. backward.cpp uses the other choice of conjugate eigenvalue, inverse complex arithmetic and all 84 end lines. check.py independently inverts the two nilpotent types and checks the full representative reduction over F3 and F7 by conjugation against every admissible pair (A modulo scalars,D). It also compares all solutions on 24 small F7 planted packets to direct tables. All 624 and 312,480 admissible pairs covered, all synthetic lists match including aliases. The two scans took 230.90 and 229.25 seconds, control and nilpotent verification 25.57 seconds. See pencil.json.

| Branch | Representatives | Starts with rule | +W1 | +E2 | +W2 | +E3 | +W3 through E5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Affine g, finite starts | 164 | 13,612 | 163 | 0 | 0 | 0 | 0 |
| Fractional g with pole | 6,806 | 571,704 | 6,834 | 86 | 0 | 0 | 0 |
| Irreducible D | 23,446,670 | 1,969,520,280 | 23,442,458 | 278,544 | 3,317 | 44 | 0 |

Counts are cumulative in natural order, per direction. Both directions gave this table and the independent inverse counts agree. For affine g there are also 164 tautological infinity starts per direction. These stay at infinity for every possible input. They explain no sign constraint. For the other branches no nine-way agreement survives. These representative counts do not count different ways to name the same states.

### Follow-up 3 counts

alternate.cpp and altback.cpp scan 46,321,636 normalized rule pairs × 84 starts per direction. The forward-product implementation first uses even payload lengths E2,W2,W3,W4,E5 and then odd E1,W1,E3,E4. In each direction the cumulative counts were 3,891,017,424 → 46,329,714 → 552,883 → 6,714 → 73 → 73 → 2 → 0 → 0. The repeated 73 occurs because the first odd panel merely defines the other endpoint. No cross-parity test needed. Independent inverse products from E4 and E3 with direct propagation on remaining panels gave 46,324,571 equal-preimage pairs and zero complete within-parity survivors in each direction. Elapsed times 328.16 and 550.30 seconds. These are counts of normalized candidates, with unrestricted independent parity endpoints at this stage.

altcheck.py confirmed the complete solution sets on 24 small plants, 12 each over F3 and F5, in 4.29 seconds. See alternate.json.

### Follow-up 4 counts

trim.cpp advances the right endpoint and buckets equal images. trimback.cpp moves the left boundary back, intersects pairs of inverse maps by quadratic roots and counts each class at its first panel. All counts agree. In the uncut square-c family the largest group is four even without E1 (60 groups). For uncut nonsquare c there is one group of five, excluding E1. Among the 4,850 nonzero cut pairs the maximum is six, attained by 29 square-c groups (19 with E1) and 25 nonsquare-c groups (15 with E1). No seven or larger. Every group here has one (cut pair,b,c,start,end) in the forward normalized chart. The square-c E1 counts double to the primary uncut counts exactly.

The sweeps took 272.48 and 123.56 seconds. trimcheck.py directly replayed the record witnesses including reversal, checked the full histograms on 12 small F5 examples and verified the square-c reconstruction in 1.56 seconds. See trim.json.

### Follow-up 5 counts

charts.cpp propagated forward products in both directions. chartback.cpp used all end states, shifted squares and depressed cubics, explicit power-image tests and a root check on raw numerator coefficient triples. For constant g it used transpose duality for the second direction. Counts matched, including the independent direction scans for variable g. Elapsed times 759.88 and 504.59 seconds. chartcheck.py compared all 3,570 charts on ten F7 synthetic packets, one for each branch and direction, to direct tables in 2.61 seconds. All matches agreed. See charts.json.

| Normalized chart | Starts × rules per direction | Through E3 | Through W3 | Through E4 |
|---|---:|---:|---:|---:|
| Linear | 571,704 | 0 | 0 | 0 |
| Quadratic | 47,451,432 | 0 | 0 | 0 |
| Cubic | 3,938,468,856 | 89 | 1 | 0 |
| Other permutation powers | 1,803,154,416 | 40 | 0 | 0 |
| Quadratic numerator forward | 1,945,508,712 | 33 | 0 | 0 |
| Quadratic numerator reverse | 1,945,508,712 | 47 | 0 | 0 |

All entries count successive natural panels, so later zeroes follow immediately. The first four rows have identical forward and reverse counts. These branches overlap other experiments, especially the linear row.

### Follow-up 6 counts

The intact minimum is five legal swaps in both families. sensitivity.py enumerated groups by pair collisions in 9.58 seconds, with full forward and inverse replay. swapcheck.py independently counted allowed exchanges using prefix and suffix states in 12.96 seconds. For the sole five-panel witness (b,c,h,y)=(7,72,6,71), E1,W1,E2,E3 have 14/1093, 0/234, 5/502, 39/3306 feasible swaps respectively. Thus even the larger family cannot attain four. In contrast, 56/60 square-c maximum groups admit five swaps. One example with a=1,b=25,start=61,end=20 swaps body positions E1(31,37), W1(26,91), E2(62,109), E3(24,61), E5(24,109), zero-based. See sensitivity.json and swapcheck.json. These are counterfactual changes only. They supply no reason to question the transcription.

### Follow-up 7 counts

mixed.cpp used the same 164, 6,806 and 23,446,670 representative rules, allowing all 262,144 reading assignments implicitly. The three branches first lost all candidates after 5, 6 and 9 panels in natural order, and 4, 7 and 9 in opposite order. In the irreducible branch two candidates covered the first eight and six covered the last eight. None covered all nine. The counts before the last panel refer to different subsets. No inference from these partial fits. Elapsed times were 243.00 and 376.76 seconds. mixedcheck.py compared both passes to complete direct tables over F7 on six plants requiring the four readings to alternate at the planted rule. It verified all solutions (26,24,20,20,18,34) in 3.41 seconds. See mixed.json.

### Follow-up 8 counts

In double.cpp the nonzero-trace branch has 82 × 571,704 = 46,879,728 representatives. Successive counts including starts were 3,937,897,152 → 46,885,838 → 558,051 → 6,510 → 70 → 1 → 0 → 0 → 0. Forward products in 316.94 seconds and inverse products of reversed words in 388.87 seconds agreed. doublecheck.py enumerated the remaining affine branch (1,129,796 finite starts with rules, then 13,612 → 164 → 0 in both directions), comparing positional weights with inverse steps. It also checked that conjugates covered all 600 admissible nonzero-E coefficient pairs over F5 and verified all hits on 12 F5 plants (42.58 seconds together). See double.json. Constant-determinant matrices of degree two add no nontrivial endpoint match.

### Follow-up 9 counts

All 1,055,488 slope/offset pairs across the 55 primes from 2 through 257 fail even allowing starts and ends over the algebraic closure. lift.cpp compares the polynomial gcd with a separate infinity test on forward payloads to row reduction on reversed bodies. The row test uses the three monomials (h²,hz,z²). Rank three excludes a root, rank two needs its kernel vector (u,v,w) to satisfy uw=v², and lower ranks always admit a projective zero over the algebraic closure. lift.py explicitly enumerates the quadratic extensions for p=2,3,5,7,11, including the Eye rows and 25 controls, five with common roots only outside the base field at the planted parameters. All passed in 22.52 seconds. See lift.json. The prime product is

    16516447045902521732188973253623425320896207954043566485360902980990824644545340710198976591011245999110

For example, any possible integer slope would have to be a multiple of that product. The next check eliminates even those nonzero multiples.

### Follow-up 10 counts

commutator.py found an invertible first-order commutator for every one of 6,338 offset residues over all 55 primes. Its dual-number calculation agreed entry for entry with the integer calculation mod p² (17.02 seconds, commutator.json). This removes the exceptional case at any prime where both coefficients are integral but the nonzero slope is divisible by p.

### Follow-up 11 certificate

**For ordinary continued fractions, no rational a≠0 and rational b in ax+b+1/h work, even with arbitrary complex projective start and end.** Use a common choice of frame and direction. The result uses integer ranks as digits, with no modular reduction of the ordinary recurrence. A common head is removable and reversal transposes the symmetric steps over characteristic zero as well.

The three cases below exhaust the rational coefficients under the 257-adic absolute value. The proofs above for the commutator and the large offset, together with the following counts, suffice independently of the wider prime sweep.

1. If |a|,|b|≤1, a common starting line is an eigenline of every adj(P_E1)P_j. Two such matrices have a singular additive commutator because it kills that line. For a unit slope, 65,516 residue pairs already contradict this using the first three panels, another 274 by the fourth and two by the fifth. For a nonunit slope divide the additive commutator by a first, as in follow-up 10. Its determinant must still vanish over characteristic zero. The first three panels contradict this at 255 offsets and the fourth settles the other two. Thus the obstruction covers all 257² residue pairs including slopes arbitrarily close to zero.
2. If |b|>max(1,|a|), the large-offset argument above applies. Its normalized matrix and determinant checks passed on 24 finite-precision examples at modulus 257²².
3. Otherwise |a|>1 and |b|≤|a|. In the notation of follow-up 11 the normalized step matrix is [[x+s,t],[1,0]]. The special first translation has matrix [[1,x+s],[0,1]]. For an isolated interior r and following sign y put Z=y+s. The two-step product is [[Zu+t,Zt],[u,t]]. When |u|>|t| divide by u to obtain reduction [[y−r,0],[1,0]]. Otherwise divide by t, put v=u/t mod 257 and obtain [[1+(y−r)v,y−r],[v,1]]. No following sign in such a pair is r. This verifies that no higher digits of the coefficients enter these particular necessary conditions. It also covers u=0. A nonzero rank-one reduction maps every reduced start except its kernel to its image. If no kernel choice makes all remaining images agree then no start works, including starts over residue extensions.

There are 174 residues outside the sign alphabet plus 83 × (1+257) inside it. All 21,588 give contradictions. After dropping the common payload prefix of length one, 21,553 cases fail on all nine considered together. For 31 more drop four from W2,E3,W3,E4,W4,E5. For two drop 23 from E1,W1,E2, and for the final two drop 19 from E4,W4,E5. Within each listed subset the dropped prefix is identical. If the full packet had a solution, its restriction after such a prefix would still have common endpoints.

local.py compared reduced two-step matrices with undivided integer words evaluated from the other end (29.95 seconds). audit.py used different lifts, checked the same counts by image and kernel tests, and ran the large-offset checks (33.97 seconds). The initial audit tried to divide integers by an extra unit 5 in one lift. Only the power of 257 divides the entries as integers. Correcting that normalization left the projective test unchanged. certificate.py rebuilt the chart directly from CSV, verified the large-offset premises, tested the integral commutators and applied the reduced blocks to basis columns (33.65 seconds). See local.json, audit.json and certificate.json. These computations certify impossibility in the specified recurrence, with no linguistic inference.

### Follow-up 12 counts

core.py checked 42 subsets in 88.01 seconds with a second implementation for all certified subsets. All 42 pass the integral test. The large-slope test certifies eight, exactly the sets containing E1,W1,E2,E4,W4,E5. In particular W2,E3,W3 can all be dropped together. The remaining 34 first lack a contradiction at (r,v)=(13,90) or (47,33). See core.json. This proof method does not establish that the six-panel subset is minimal outside the menu.

### Follow-up 13 counts

paircore.py resolved all 341 remaining (subset, residue chart) cases from follow-up 12. Reduced blocks (27.81 seconds) and integer products with the pair order reversed (102.57 seconds) gave identical results. The endpoint must be the same before and after any allowed prefix cancellation, so disjoint lists contradict the original requirement. All 42 subsets are now certified, including all 20 ways to keep E1,W1,E2 and three of the other six. Every single deletion outside the first three is therefore covered. See paircore.json. The rational claim uses one common direction and head convention. The mixed-reading extension in follow-up 7 applies only over F83.

## Limits

These are exact obstructions for the stated charts, resets, fields and recurrences. The ordinary continued-fraction proof requires rational coefficients with nonzero slope. It does not settle arbitrary irrational coefficients, an unknown permutation of the 83 digits, word-dependent resets or a different modulus in general. The wider matrix checks assume invertible steps at every sign. A stationary infinity in an affine rule gives an input-independent equality. No partial fit or altered packet earns credit. No fitted key, plaintext search, recovery gate, cap or holdout was involved.

The fixed finite menu, independent controls and algebraic extensions all finished. I stopped after the common-end proof covered every panel subset in the specified robustness test. Further expansion would require another assumption about digit naming or a different state law.

## Next

No further search needed for the stated prediction. An optional independent proof review can focus on the three 257-adic cases and run `python3 -B scripts/work/W643/certificate.py` (about 20 minutes including review, under one minute of computation here).

WORK_SUMMARY id=W643 verdict=NOTHING readable=no gate=none eye_data=yes minutes=56
