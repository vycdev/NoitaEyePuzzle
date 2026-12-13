# W598 — Decide circular pair spellings at every coprime jump (Codex worker, GPT-6, 2026-12-13 03:40:25–04:30:01 UTC)

## Result

Every panel contradicts a one-to-one spelling of ordered letter pairs for every nonzero circular jump. All 602 coprime cases and 407 other nonzero cases have short, checkable collisions.
With one common coprime jump and separate dictionaries, the closest such spelling requires exactly 43 sign changes across 1,018 positions.
Even if many signs may represent a pair, a shared dictionary forces all 83 signs to denote the same repeated letter for any independent nonzero jumps.
The obstruction depends on the route. An unrestricted cycle can accommodate each panel’s sign counts. No plaintext was sought or recovered.

## Test as fixed before running

Use batch 29 E, reusing W575 screen.eyes for physical triangle, JSON and CSV reconciliation, natural order, sorted body ranks, excluding raw 0 and the head. All indices below start at zero on the payload. Targeted searches of notes/IDEAS.md and data/research-map.json for I2147-2, circular pair, coprime jump, pair spelling and distant partner found the partial-dictionary idea but no identical test. GATHER_2147 and CHECK_2147 discuss supplied pair boundaries and held-out transfer. W575 Follow-up 1 already contradicts ordinary adjacent ordered pairs, hence also their circular unit-step version. Here test every unit, without any corpus or named letters.

For each panel of length n and every d with gcd(n,d)=1, merge right endpoint of sign i with left endpoint of sign i+d modulo n (indices refer to occurrences). A duplicate ordered pair for distinct signs rejects. Otherwise the components themselves suffice as letters. Intersect survivors by gcd compatibility with partial generalized CRT, pruning impossible branches. Count common jumps modulo the lcm, then test each surviving tuple by joint endpoint closure with one shared sign table. Retain checkable collisions or a jump with equivalence classes. Independently rebuild equality on position variables by graph traversal and verify CRT by direct tiny enumeration. No heuristic cap or statistical ranking. This is a whole-tape logical decision with the explicit W598 controls, no free-span statistic or M significance claim.

Require both implementations to agree on every decision, including 24 legal nine-tape shared plants at common unit jumps (SHA256 W598|legal|1 through 24 big-endian, Python Random, draw jump first then letters in panel order from 0..8), 24 forced collisions (embed A X B A Y B in jump order, X distinct from Y), exhaustive tiny sign partitions through n=7 against direct generation from every letter partition, and a shared-only contradiction. No common tuple excludes the independent and hence shared model. Shared-only failure excludes only the common dictionary. Compatibility earns no reading. Any unresolved check leaves affected decision UNKNOWN.

### Follow-up 1 — Multiple cycles and variable distance

Fixed before testing. First permit every residue including zero (identity is a degeneracy control), classifying both local and common jumps. Then enlarge every panel independently to every affine permutation i ↦ ai+b mod n, gcd(a,n)=1. Identity on a panel has no distant partner and cannot count there. Decide all local maps, record survivors and count fixed-point-free survivors. Empty nonidentity sets on any panel exclude a nontrivial partner on every panel, including common coefficients. Use both routes and exhaustive letter partitions through length six for all affine permutations. Check inversion symmetry (inverse permutation reverses the pair fields). For every failed pure translation supply a direct collision proof using paths of identical-sign pairs of positions and their translates. Replay the paths against CSV independently. This is a deterministic extension only.

### Follow-up 2 — How many signs must share a pair?

Fixed before measuring multiplicities. Allow homophones, keeping one ordered pair per sign. On every nonzero translation compute the fewest surplus signs (number of sign types minus number of distinct pairs) and the smallest possible maximum number of signs for any pair. The finest closure attains both simultaneously. Check the histogram by grouping site pairs independently and exhaustive letter partitions through length six (only assignments consistent on repeats). Compute exact panel minima and joint minima for one common unit jump with independent dictionaries, adding surplus but taking maximum multiplicity across panels. Optimize each objective separately. Collapse residues equivalent for all cross-panel gcd tests, verify optima with an independent DP over the common factors, and retain representative jumps. A positive bound rules out every smaller allowance. A feasible value conveys no linguistic evidence.

### Follow-up 3 — Can a shared homophone table convey any distinctions?

Fixed before joint analysis. Test whether a shared table forces all 83 pairs identical for every tuple of independent nonzero jumps, then for units and CRT-compatible units if needed. Start from singleton endpoint classes. For each panel take all equalities common to its possible closures given current classes and iterate. Strengthen by branching on residues where needed, checking a synchronized common jump only in the CRT variant. A full single class proves collapse. If unsuccessful, retain a counterexample with distinctions or report UNKNOWN after 300 s per variant. Check the deduction independently by graphs or a different proof, with tiny exhaustive universal-intersection comparisons. No named decoding.

### Follow-up 4 — Exact resilience to isolated sign errors

Fixed before testing. For each panel minimize the number of untrusted positions required at the most favorable coprime jump. An erased position leaves both letter sites intact but loses its sign binding. Ignore replacement alphabet limits. Search both directions by symmetry. A collision using only trusted sites gives a necessary hitting clause on those sites. Use incremental SAT and cardinality bounds, accept a feasible cost only after independent position replay. Independently validate lower bounds by replaying the contradiction clauses and checking the hitting problem with another solver or by direct enumeration. Check small cases against exhaustive erasures and letter partitions. Extend to exact minimum total erasures under one common unit jump by grouping domains by gcd constraints if practical. Cap at 900 seconds for optimization and 900 for replay. If capped, report proved bounds and mark any remaining gap UNKNOWN.

### Follow-up 5 — Reversing the pair

Fixed before testing. For every unit jump, independently on each panel, identify (x,y) with (y,x). Also allow the more general reversal (J(y),J(x)) for a common involution J, fixed points allowed, as in W575 Follow-up 4. Require the same sign iff pairs are in the same orbit. Use endpoint equality logic with a direction per occurrence, and independently solve via flips of repeated occurrences with position equality paths. Agreeing UNSAT excludes, SAT is compatibility only. Use d ↔ −d symmetry and CRT on local survivors. Verify tiny tapes by enumerating partitions and involutions through length five, and 24 positive controls per mode. Give each route 30 s per decision and the extension 1,200 seconds overall, treating any unfinished decisions as UNKNOWN. No parity flags in this test.

Follow-up 5 implementation correction before any Eye reversal tests. The lazy path solver exceeded 30 s on a positive unordered plant after its tiny checks. Retire that attempt as UNKNOWN. For the independent route, encode path propagation eagerly as Boolean row equality over letter sites with their mates. Keep the same data, plants, limits and decision rule, rerunning all controls.

Follow-up 4 implementation change. I interrupted the optional MiniCard unsat-core extraction on E2 after E1 and W1 had replayed. Instead check every clause on its own retained positions, and verify the full lower bound by Glucose with a totalizer. Rerun from the start with the same test and charge the first attempt against the time limits.

### Follow-up 6 — Does the shared collapse depend on any one input?

Fixed before testing. Repeat Follow-up 3 for all nine leave-one-panel-out sets and all 83 leave-one-sign-out sets. Omitted signs become completely unbound everywhere, so only edges with both ends retained enforce equality. Test all remaining observed sign endpoints for collapse with independent nonzero jumps. This probes the partial dictionary idea of I2147-2. Use two-color SAT and an independent closure check or direct replay of nonconstant cut witnesses. If full collapse fails, test whether the retained pairs can still be injective by proving a forced collision in every branch. Check tiny erasures against direct enumeration. Budget 900 s, unresolved cells UNKNOWN. No language interpretation or choice of named sign values.

### Follow-up 4b — Independent finite certificates for erasures

Fixed before implementation. To avoid relying on SAT runtime for a robustness claim, construct a branching proof on a database of conflicts. At each node either the budget cannot hit a disjoint packing of conflicts, or branch on which position in a conflict is erased. For each jump and candidate lower bound, verify that each cited conflict actually forces a duplicate by independent position closure, then check the transversal bound by a second branching order. For an upper bound give the erased set and check all surviving pairs independently. Use the same costs, symmetry, groupings and tiny controls as Follow-up 4. Stop at exact minima or after 1,200 seconds, with a separate 900 s verification budget. If not exact, report certified intervals, no exclusion for an unclosed gap. Keep the SAT run separate.

### Follow-up 7 — Is the single cycle itself impossible?

Fixed before inspecting multiplicity classes. Drop only the requirement that the single cycle be a constant translation. Test an existence theorem on each panel's count histogram alone, with an independent dictionary and no selected Eye route. For m sign types let q = ceil(sqrt(m)). Reserve r loops to leave an even number of signs at each frequency. Place remaining equal-frequency pairs as reciprocal arcs on distinct edges of a connected simple q-vertex graph. Require r ≤ q and q−1 ≤ (m−r)/2 ≤ q(q−1)/2. This would give a balanced Euler circuit, hence an anonymous spelling at the information-theoretic minimum q. Check the criterion independently by DP for possible loop counts and construct and replay abstract weighted circuits on synthetic integer partitions through 16 types and on the observed frequency histograms stripped of sign identities. Failure of this construction is UNKNOWN. A positive construction is only a counterexample to extending the negative to arbitrary single cycles.

### Follow-up 8 — Partial dictionary at the actual common unit condition

Fixed after seeing that single-sign omissions sometimes prevent total collapse for independent nonzero jumps. For each of the 83 omitted types ask whether any retained distinction is possible with one common coprime jump. Use the same two-color test with selectors restricted by pairwise gcd and unit constraints. Verify positive witnesses by a single CRT jump and direct component replay. For negative cases independently branch on the E3 unit and common residue mod 4 (this also fixes the common residue mod 180 with E3). Test whether the largest forced component grows to include all endpoints for each such branch, falling back to explicit domain branching if necessary. Check small unit/CRT cases by enumeration. Limit 600 s. Any unresolved cuts are UNKNOWN. No new key recovery or statistical inference.

### Follow-up 9 — Sharp bounds on surviving distinctions and on transcription errors

Fixed before measuring. For common-unit single-sign omissions with a nonconstant witness, bound how many retained pairs could actually remain different. Over the same 72 E3/mod-4 branches, every sign with both endpoints in the forced component has the same pair. Compare the resulting upper bound on distinct pairs and lower bound on largest multiplicity with the original SAT witness and, if loose, branch on choices that can keep endpoints outside. Claim exactness only for matching bounds, check the witness again by the position graph. Limit 300 s.

Separately, test whether the minimum 43 erased bindings is also attainable as 43 sign substitutions on a wire of at most 83 types per panel. At the recorded common jump replay every optimal witness in its actual direction. Close the site equalities, count distinct pairs including all erased occurrences, ensure every retained sign has one distinct pair, and check if adjacent occurrences are forced equal. Use a second implementation making erased occurrences unique and then examining their pairs without requiring distinctness there. A fit at the same distance proves optimality under that extra restriction. No replacements, named keys or plaintext outputs will be selected.

### Follow-up 10 — How much wraparound must be broken?

Fixed before testing. Keep all signs, but allow a contiguous arc of links R(c_i)=L(c_{i+d}) to be absent on each panel. Minimize the number absent over all starting phases, first in physical order (+1), then traversal order (+d). Test every unit with independent dictionaries. Find local and common-jump total minima by the same CRT optimization. Check all maximal trusted arcs against a second implementation at the last accepted length and first rejected length, exploiting monotonicity. Separately test a linear tape of n+d letters with no wrap for every common positive d up to 135, with separate and shared dictionaries, identifying where shorter panels stop overlapping. Negative d is a global exchange of fields and a shift of the letter origin. Include exhaustive tiny decisions and legal/gapped controls. A minimum above one excludes every choice of a single break. Feasibility at larger losses has no reading value. Limit 600 seconds.

### Follow-up 11 — Arbitrary breaks in a jump cycle

Fixed before testing. Keep all signs, permit any set of missing overlaps. Minimize their number per panel and in total for one common coprime jump. A missing overlap is a free boundary between successive pairs in traversal order. Removing the binding at its source can only relax the same constraint, so the erasure lower bounds apply. Conversely breaking both incident links at every erased position suffices. Use the same conflict search with individual link supports, certify by position graph replay and independent include/exclude search, and bound every pending group rather than extrapolating. Check by exhaustive tiny cut subsets. Limit 1,200 seconds search and 900 verification. Report bounds for gaps if capped. This also bounds the necessary number of departures from a constant jump for any partner rule that changes individual edges.

### Follow-up 12 — Full inventory controls and archive replay

Fixed before testing. The original legal plants use at most 81 types and do not enforce the observed no-double property. Require 24 additional compatible shared circular packets with all 83 ranks, the nine natural lengths, no adjacent duplicate including the join to 66, and 216 deliberately broken panel variants formed by one exchange preserving counts and those constraints. Use SHA256 W598|full|1 through 24, draw a common unit, a random chart of 83 ordered pairs on ten abstract letters including (0,1),(1,2),(2,0), then walks in panel order with two copies of that triangle at the start in jump order. Reject malformed draws. Exchange the middle sign of the second triangle with a later different sign. Require agreement of both implementations at the planted jump. Check every archived unit residue, joint optima and reported witnesses from the compact files, using the original CSV replay where possible. Any discrepancy suspends the affected claim.

Follow-up 12 sampler correction. I stopped control generation before the archive replay when the doubled triangle necessarily produced adjacent identical signs for 3d ≡ ±1. The initial units of replicates 4, 9, 15 and 22 had this problem on at least one length. Reject these impossible draws at jump selection as part of the no-double check, then redraw from the same stream. The primary units and controls remain unchanged.

### Follow-up 13 — W575 repeated-pair flags

Fixed before testing. For every unit jump, consider the W575 convention that appends a parity bit within a consecutive run of identical ordered pairs. Allow either the physical order or the jump traversal, either sign of the physical jump, and any reset origin. Each sign still identifies one pair and one flag. Compute the finest forced partition and check all origins for parity compatibility. If two signs already share a pair, their class cannot be enlarged under parity. A singleton class can use all zero flags unless it contains adjacent identical signs, which no parity assignment can repair at that origin. Check exactness by exhaustive letter partitions through length five, and independently by exploring all feasible forced classes with allowed start signs. Also test a necessary condition allowing arbitrary positive per-pair periods with distinct signs at distinct phases. All except the initial sign of a pair must have exactly one predecessor sign. Two signs with more than one circular predecessor forced into one pair therefore reject all such periods. Retain witnesses and check them directly. A surviving necessary condition alone gives UNKNOWN for general periods. No statistical interpretation.

### Follow-up 14 — Can both W575 freedoms together rescue E3?

Fixed before testing the interaction. E3 was the only panel to fail all involution reversals. Focus on that obstruction. Test all E3 units with a free run origin and exact alternating flags on unordered pairs or on pairs modulo the J reversal of Follow-up 5. Run flags along physical or traversal order. Require that a sign still identifies both its pair orbit and its flag. Each sign with odd flag can only have its single even partner as circular predecessor. Allow a duplicate orbit only along such a directed edge, and require each orbit to have at most two signs. Test by endpoint and independent position logic. Validate equivalence to the running flag rule by exhaustive length ≤5 partitions including partial involutions. If every jump fails on E3 the corresponding full model fails. Local compatibility means this panel alone is insufficient and carries no all-panel claim. Budget 1,200 seconds total, 45 seconds per solver per cell. Any incomplete cell is UNKNOWN.

### Follow-up 15 — A cross-panel recurring subset

Fixed before testing the recurrence threshold. I2147-2 proposes a partial dictionary restricted to signs seen in at least two training bodies. For each of nine possible omitted panels, impose only this subset on the eight training payloads, with all other signs completely free. This is a feasibility check, with no transfer or fresh held-out claim. On all nine panels also screen each support threshold k = 2 through 9. Count support by panels with at least one payload occurrence. Require a common unit jump. Test panelwise and shared injectivity among retained types. A shared solution must use one pair per retained sign across all included tapes. Report coverage, exact residue counts, and any common witnesses as anonymous compatibility only. Use local closure, CRT and pruned joint closure. Verify failures by a second constraint method or independent exhaustive position replay, and positive jumps directly by positions. Test tiny masked cases against direct enumeration. Budget 750 s, with any unclosed cells UNKNOWN.

### Follow-up 16 — Where does the 28-sign partial table fail?

Fixed after the k=8 result. Keep the 28 signs selected by their original all-nine support fixed. Classify every nonempty panel subset for shared injective pair feasibility with one common unit, and identify the smallest obstruction and largest compatible subset. Reuse Follow-up 15's exact search and position checks. Skip supersets only on proof of a failing subset. Keep positive jumps and the minimal failing panel sets. Independently search the compatible local residues by pairwise gcd and precomputed pair conflicts to check the minimal failures, extending to joint closure when pair checks do not suffice. Verify that every subset is accounted for. A failure at small subset size shows a local conflict between tables. Success only bounds scope. Limit 720 s, no new selection of signs or reading.

### Follow-up 17 — Does CRT synchronization cause the subset conflict?

Fixed after the two-panel results. With the same 28 signs, remove the common-jump requirement while keeping local units and a shared dictionary. Build a compatibility graph on (panel, residue) and count all compatible tuples by subset with and without pairwise gcd tests. A graph clique is only a candidate, so test the full joint partition at each feasible extension. Compare common-jump positives with Follow-up 16. Verify each two-panel decision independently with site components. For larger sets, check every extendible clique by positions and verify the graph enumeration against tiny direct products. Stop counting if the run reaches 600 seconds. Report unresolved totals as UNKNOWN. This separates failure of shared spelling from failure of synchronizing the clocks.

## What was run

Run from the repository root with the installed eyeloop Python 3.12.15. W575 imports NumPy. The optimization and reversal checks also use python-sat and Z3. All results are under `results/work/W598/`. The dependency-free command `python3 -B scripts/work/W598/verify.py` checks the main collision certificates and flags directly against CSV. No outside text, language scorer, real key fit or gate.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p generated/work_W598 results/work/W598
export TMPDIR="$PWD/generated/work_W598" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W598/cache"
clang++ -std=c++17 -O3 scripts/work/W598/branch.cpp -o generated/work_W598/branch
~/eyeloop/venv/bin/python -B scripts/work/W598/erase.py --completed-only
for f in circle affine homophones shared reverse partial branch counts unit_partial sharp wrap flags combined recurring subsets cliques
do
    ~/eyeloop/venv/bin/python -B "scripts/work/W598/$f.py"
done
~/eyeloop/venv/bin/python -B scripts/work/W598/branch.py links
~/eyeloop/venv/bin/python -B scripts/work/W598/audit.py
python3 -B scripts/work/W598/verify.py
```

The replay commands regenerate completed cells. The original SAT attempt omitted `--completed-only`. The default python3 lacked NumPy. The installed clang++ reported a denied xcrun cache write but built the local executable. I removed the generated executable after verification. Measured script seconds exclude interpreter startup. The primary check took 1.65 s, the affine extension 68.81 s, independent homophony 1.84 s and shared homophony 20.77 s. The shared SAT check alone was also rerun (2.08 s).

## Results

### Every unit is obstructed

For a fixed jump let X_i be the anonymous letter at position i. Every occurrence of a has the pair (L_a,R_a). Its right end must coincide with the left end at i+d. Thus every path in the endpoint graph proves equality. Conversely give each connected component its own letter and set X_i to the class of L at i. This realizes every required overlap. Any assignment coarsens these classes, so two equal ordered pairs cannot become different by adding letters. This proves necessity and sufficiency, including for disconnected cycles. It uses no assumption about letter frequencies.

`circle.py` also connected the occurrences of each sign and separately their translates on a graph of sites. The entire induced endpoint partition agreed in both implementations. `units.json` lists a forced pair of distinct ranks for every failed residue. With period 1,004,935,296,783,600 there are 193,969,520,640,000 integer classes coprime to every length. Only 602 local decisions are needed. Two congruences agree precisely when their difference vanishes modulo their moduli's gcd. The recursive CRT step solves the reduced invertible congruence, retaining only compatible future residues. All nine domains are empty already, so zero complete tuples reach joint closure. This rules out separate jumps too.

All 24 shared legal packets passed both locally and jointly, with their CRT witnesses, and all 24 injected collisions failed. A joint-only conflict uses the two triangles (0,2,1) and (0,3,1) at step one. They pass separately but force signs 2 and 3 together. Exhausting 7,697 partition/residue decisions through n=7 including nonunits gave 2,573 feasible cases and zero mismatches. Direct enumeration agreed with all 9,472 CRT domain tests, including repeated lengths and empty sets.

### Follow-ups 1 and 2

The table gives payload length n, number of observed signs, unit count, number of affine permutations including identity, and sharp homophony minima. Each final cell gives surplus / largest multiplicity, optimized separately.

| Panel | n | Signs | Units | Affine | Units only | Any nonzero |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 97 | 56 | 96 | 9312 | 6 / 3 | 6 / 3 |
| W1 | 101 | 56 | 100 | 10100 | 16 / 4 | 16 / 4 |
| E2 | 116 | 61 | 56 | 6496 | 32 / 10 | 29 / 8 |
| W2 | 100 | 61 | 40 | 4000 | 5 / 2 | 5 / 2 |
| E3 | 135 | 67 | 72 | 9720 | 43 / 26 | 42 / 26 |
| W3 | 122 | 65 | 60 | 7320 | 26 / 10 | 26 / 10 |
| E4 | 117 | 61 | 72 | 8424 | 31 / 19 | 31 / 16 |
| W4 | 118 | 68 | 58 | 6844 | 14 / 7 | 14 / 3 |
| E5 | 112 | 63 | 48 | 5376 | 19 / 6 | 19 / 6 |

`translations.json` and `affine.json` give one survivor on each panel among 67,592 maps in total. Only i ↦ i works. With jump zero modulo the period even a shared dictionary works by giving each sign its own repeated-letter pair. All 1,009 nonzero translations fail. Inversion symmetry and 3,630 tiny cases agree.

`paths.json` permits replay without a solver. For each panel and nonzero d the two lists connect positions i to j and i+d to j+d. Each step u to v uses equal observed signs at u,v or at u−d,v−d (all modulo n). Thus it equates two letters. The signs at i,j differ. Even the longest certificate has only eight listed positions across both paths. For example E1, d=2 has canonical trigrams 48 and 19 at 1 and 42. The predecessors 96 and 40 both have 48, and successors 3 and 44 both have 13. The two middle pairs must agree. `affine.replay()` verified every path directly against CSV, bypassing rank conversion.

One further consequence follows without a search. On a prime length even a permutation choosing arbitrarily between two fixed displacements a and b at each site cannot help. If i uses a then i+a−b must also use a to avoid a duplicate image. For distinct residues this visits every position, forcing the same choice everywhere. E1 and W1 are prime lengths, so either one suffices. This argument requires a permutation.

`homophones.json` gives both costs at every nonzero jump. Merging letter classes only merges pair types, so the finest closure is optimal. A separate vector of position colors and 1,280 exhaustive small comparisons agreed. For common units, group residues by their remainders modulo the lcm of all gcds with other lengths. Inside a group the cheapest option has the same compatibility as every other. CRT enumeration over representatives and a separate DP retaining only the part of the prefix modulus visible to future panels agreed. Minimum total surplus is **193** at jump 191118611067443. Minimum worst multiplicity is **27** at 22382742455357. The two witnesses need not optimize both quantities simultaneously.

### Follow-up 3

`shared.json` shows that even allowing unlimited signs per pair and separate nonzero jumps, a common dictionary forces one letter for all 166 endpoints. For each panel, intersect its possible equality relations, applying only equalities present for every jump. Repeating this with the new forced equalities is sound. After branching on E3, each of its 134 possible choices closed at depth one. An independent SAT test colored the endpoints with two colors and required at least one of each. It allowed any nonzero rotation per panel, imposing color equality on every overlap for a selected rotation. A nontrivial partition could always separate one component from the rest by color, so UNSAT proves collapse. Both routes agreed with 855 exhaustive tiny packet checks. The constant spelling is feasible under unrestricted homophony but conveys no distinctions.

### Follow-ups 4, 4b and 9 — Exact sign-change distance

The minimum is **43 of 1,018** positions, 4.22%. The lower bounds are panelwise, and one integer jump, **88068000079343**, achieves their sum. Its residues, in order, are 16, 18, 83, 43, 38, 45, 11, 29 and 95. The panel costs are 2, 4, 6, 2, 8, 6, 7, 4 and 4.

A contradiction path still holds if none of its supporting occurrences is erased. Its support is therefore a necessary hitting clause. `erase.py` used CaDiCaL with sequential counter bounds, adding conflicts at candidate erasures, and checked by independent position graphs and Glucose with a totalizer. The first MiniCard core-extraction attempt was stopped during replay. The revised SAT run replayed through W2 in 38.33 s, including 265 tiny tests against letter partitions. I stopped it inside a blocking solver call on E3 after about 680 s elapsed in the revised run. The SAT route alone is UNKNOWN thereafter. `erase.json` retains only completed panels.

`branch.py` with `branch.cpp` generated finite proofs independently of the SAT outcome. It groups residues by their gcd constraints up to global reversal on a panel, keeping both signs as available residues. Negating the jump exchanges ordered fields, preserving erased positions. At each budget search for a hitting set, branching on the first erased site in a conflict and pruning by disjoint supports. A hit on all known conflicts triggers new endpoint closure, which either certifies feasibility or supplies another conflict. Every support used for rejection is checked alone on positions. A second recursion checks the static supports by including or excluding one pivot, knowing nothing of the graph. Small tests enumerate every cut set on 265 sign-pattern/jump instances through length five.

The erasure proof finished in 217.06 s including 153.33 s verification, 885,325 search and 676,344 verification nodes including controls. At budget eight, the ten remaining E3 residue groups all need at least nine. Their exact costs are immaterial because the lower and upper CRT totals already coincide. `branch.json` gives the jumps, erased sites, conflict counts and remaining groups. The scripts regenerate the supports deterministically. Replaying the four completed SAT panels (30.43 s) and the full branch proof (212.47 s) reproduced both compact files byte for byte.

For a matching substitution upper bound, give distinct site components distinct letters. Trusted pair types keep their observed signs. Every other realized pair type can use a separate unused sign. The number of types including untrusted sites is 58, 59, 66, 63, 72, 68, 68, 71 and 66. Both closure routes agree and there are no adjacent duplicate pairs inside any corrected payload. Thus the same 43 suffices even with 83 available signs per panel. This does not impose the observed histogram, the head join or a shared dictionary. The number is a distance to the family, with no evidence of actual transcription mistakes.

### Follow-up 5 — Reversal

`reverse.json` lists all survivors. With ordinary unordered pairs only E1 (2/96) and W2 (14/40) admit any units. With an arbitrary involution the counts are 92, 74, 22, 40, **0**, 16, 6, 58 and 44. E3 alone rules out both variants. Each variant used 301 direction representatives, since globally swapping fields takes d to −d and commutes with the reversal operation. CRT intersections are empty.

The endpoint solver fixes first occurrences as representatives and permits later copies to flip. A second solver works with site equalities. A chosen flip forces the two matching endpoints equal and their entire equality rows identical. This propagates paths transitively. Simultaneously applying J to both sides leaves the equality variable unchanged. Distinct signs are forbidden to collide in either orientation. The actual component partition witnesses any feasible orientation because extra equalities could only create more conflicts. Both solvers agreed on every cell. Each passed 265 tiny cases and 24 positive controls. Tiny involutions include mates outside the observed letters. Controls use the W598 SHA256 convention with arms reverse0 and reverse1, cycling panel lengths, drawing d then letters. The completed run took 792.19 s including controls.

### Follow-ups 6, 8 and 9 — Omitted panels and signs

All nine leave-one-panel-out sets still contain all 83 ranks and force one letter. Omitting all occurrences of one rank removes both incident link requirements wherever it occurs. With independent nonzero jumps, 30 such omissions force one letter and 53 allow a distinction. Every case still forces a duplicate pair. `partial.json` records the nine plus 83 cases. Each panel offers a set of possible connected components for an endpoint. After fixing one panel's jump, if every option in another panel connects an endpoint to a known component, the endpoint joins it. Iteration proves collapse or at least two signs with both ends in that component. A two-color SAT check independently tests for any remaining distinction. Every positive cut is replayed with explicit jumps. The 196 tiny controls passed. Runtime was 261.50 s.

For a common unit jump, **60 omissions force one pair, 23 permit exactly two at best**. In all 23, at least 81 of 82 signs must be together, and that bound is attained. The selectors in `unit_partial.py` enforce gcd compatibility. Independently, the lcm of pairwise gcds is 180. Fixing E3 mod 135 and the jump mod 4 fixes every shared constraint. This leaves 36 × 2 branches after reversal. Every one closed fully for the 60 negative cases. For the other 23, `sharp.py` checked partitions of the remaining endpoints outside the forced component, including the possibility of joining that component. A proposed partition must be respected by at least one route in each residual domain. The common residue condition makes those choices mutually compatible. Position graphs verify the extremal witnesses. The 196 small unit controls passed. See `unit_partial.json` (98.78 s) and `sharp.json` (8.23 s, including substitution replay).

### Follow-up 7 — What an unrestricted cycle can do

All nine frequency histograms permit a single cycle at the minimum alphabet size, 8, 8, 8, 8, 9, 9, 8, 9 and 8. At least q = ceil(sqrt(m)) letters are needed for m distinct ordered pairs. Let o count the frequency classes with odd type count. Reserve r = max(o, m−q(q−1)) loops, here 2, 2, 5, 5, 5, 5, 5, 4 and 7. Both lower bounds have the parity of m. After one loop per odd class take further loops two at a time from the same class. The remaining (m−r)/2 reciprocal pairs fit distinct undirected edges and suffice to span q vertices. Weight arcs by their frequencies. The resulting connected, balanced directed multigraph has an Euler circuit. Each repeated arc type can be associated with the occurrences of a sign of its frequency, giving a cyclic order on positions. This proves existence without selecting an Eye route.

`counts.py` checked the loop counts independently and replayed the weighted circuits on histograms. Of 914 synthetic multiplicity partitions through 16 types, 618 gave constructions and 296 were outside this sufficient criterion. All decisions agreed (0.11 s, `counts.json`). Thus rejecting every unit step depends on the specified routing.

### Follow-ups 10 and 11 — Breaking overlaps

One cut is insufficient in every case. The entries count missing links, each of which separates a right letter from the next left letter. No signs have been erased. The minimum over independent jumps can be lower than the minimum with a common jump.

| Missing links | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 | Common total | One attaining jump |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single arc in physical order | 10 | 18 | 25 | 7 | 43 | 28 | 33 | 20 | 24 | 209 | 236025840933803 |
| Single arc in jump order | 9 | 18 | 24 | 9 | 32 | 28 | 32 | 19 | 21 | 193 | 109101925697537 |
| Anywhere | 4 | 5 | 9 | 3 | 13 | 9 | 11 | 5 | 6 | 65 | 236778671441743 |

For a contiguous arc, moving the first trusted position forward cannot move the furthest attainable end backward. `wrap.py` scanned by this rule. Each of 67,592 starting phases per mode was checked at the last accepted and first rejected length by explicit position graphs using a private right site for each missing overlap. There were 808 tiny comparisons and 24 positive draws each with linear and scattered gaps. The seed arm is wrap, drawing d then letters then retained sites. See `wrap.json`, 223.55 s. Its two-element entries are minimum missing length and start of the **kept** arc.

On an open linear tape of n+d letters the only trusted links are i → i+d for i+d < n. Of 135 common positive distances, 62 work with separate dictionaries, first at 70. With one dictionary, 23 work, first at 111, by which point E1, W1 and W2 have no overlaps. No shared linear solution has overlaps on all nine. At d ≥ 135 no panel has any. These are compatibility statements for a longer source.

For arbitrary breaks `branch.py links` uses individual link masks and an independent position graph on their incident occurrences. The same 265 tiny cut tests passed. `breaks.json` records 4,370,728 search and 3,604,792 verification nodes, 180.44 s total with 119.82 s in verification. Its `erase` lists are **link sources** at each stored representative d. For −d move those indices by +d. Eleven remaining E3 groups cost at least 14 and cannot improve the exact total. Any scheme changing fewer than 65 partners from a common unit jump would retain an impossible subset. The bound does not say that 65 replacement partners suffice to form a new permutation.

### Follow-up 12 — Controls

The standalone `verify.py` checked all 1,009 translation obstructions and both periodic flag proofs per unit directly against the CSV. `audit.py` accepted all 24 full-inventory shared packets and rejected all 216 count-preserving error panels at the planted jumps (3.03 s, `audit.json`). It reconstructed the ranks independently from CSV, verified the collision paths, recomputed all translation multiplicities, checked arc and break witnesses, and enumerated the 48 unit classes modulo 180 to verify the joint bounds. Both the 43 and 65 lower bounds agree with feasible upper bounds without needing individual optima in the remaining groups.

### Follow-up 13 — Ordered pairs with repeat flags

No compatible origin among 67,592 per mode. More strongly, for each of the 602 units in each reading order two distinct signs forced to share a pair each have at least two different circular predecessor signs. Only the initial phase can do so. Cutting the run order at any origin preserves that argument because a noninitial phase cannot occur at the first site. This excludes every positive repeat period per pair with distinct signs at distinct phases. It assumes phase zero starts each maximal run and the counter advances by one modulo its period.

`flags.py` compared direct parity replay with allowable run starts on 500 tiny cases and checked the stronger necessary condition on 11,556 generated periodic instances. `flags.json` stores four occurrence indices per proof in the specified reading order, starting at payload position zero (3.10 s).


### Follow-up 14 — Combining reversal with alternating signs

E3 alone still rejects all units, in both flag orders and both reversal conventions. In physical order all 72 fail by collision. Along the jump, 30 have at least two circular double signs, leaving at least one internal double whatever the reset. The other 42 fail by collision. `combined.json` has the decision for each jump. Runtime was 397.03 s. Physical flags use the d ↔ −d symmetry. Traversal flags test both directions explicitly.

For the proof, a circular double must be cut, because adjacent tokens of the same pair orbit have opposite flags. With at most one double, an orbit containing two signs must have one sign whose only circular predecessor is the other. The odd sign supplies this property. Conversely choose it as odd. The even sign can only follow the odd sign within that orbit, or start a run. With a double, cut at it, making that sign even. Otherwise cut anywhere at an even sign. One-sign orbits are even. Thus it suffices to permit only the indicated duplicate pairs and to force any two distinct signs sharing an orbit to have opposite Boolean colors, which forbids a third. The endpoint and position solvers used separate predecessor calculations. Enumeration on tiny tapes confirmed 498 compatible and 354 incompatible decisions.

### Follow-up 15 — Partial dictionaries by number of panels

The original two-training-panel rule retains all 83 types in seven training sets, 82 when W4 or E5 is omitted. Each included panel still fails at every unit. On the full packet the following thresholds use the number of panels containing a sign. Unretained positions impose no binding.

| Minimum panel count | Types | Covered sites | Common unit classes with separate dictionaries | Shared possible |
|---|---:|---:|---:|---|
| 2 | 83 | 1,018 | 0 | No |
| 3 or 4 | 82 | 1,016 | 0 | No |
| 5 | 75 | 970 | 0 | No |
| 6 | 65 | 890 | 0 | No |
| 7 | 49 | 734 | 0 | No |
| 8 | 28 | 450 | 8,234,930,995,200 | No |
| 9 | 11 | 200 | 144,411,144,192,000 | Yes |

For each common residue modulo the lcm of pairwise gcds, multiply the local counts compatible with it. Sum these products, then check by incremental CRT counting. For shared feasibility, prune partial closures only on forced collisions, checking each prune by explicit site connectivity. `recurring.py` passed 510 tiny masks and packets by enumeration and finished in 12.28 s. `recurring.json` gives jump 643365645647401 for the 11-sign subset. The other 818 positions are unconstrained. This result concerns the circular overlap assumption only. G2147 does not require that assumption.

### Follow-ups 16 and 17 — A two-panel ceiling for the fixed 28 signs

Only **35 of 511** nonempty subsets can use a shared table for these 28 signs. All nine individual panels work. Of the 36 pairs, 26 work. The ten incompatible pairs are E2 with any other panel, E1 with E5, and E4 with E5. Every triple fails, including all 45 triples whose three pairs work separately. The 28 signs are fixed from the full packet throughout. `subsets.py` verified each minimal failure by searching the compatible residues with pairwise forward checking and joint position graphs. See `subsets.json` for the 55 minimal conflicts and 35 positive jumps (309.54 s).

This ceiling holds even with separate coprime jumps. `cliques.py` formed vertices from the locally legal panel residues. It tested 82,268 pairs of vertices on distinct panels, finding 836 compatible two-panel assignments. Of those, 710 also agree modulo their pairwise gcd. The surviving panel pairs are unchanged. Any larger feasible assignment must extend through compatible pairs. Testing 4,306 three-vertex extensions including every candidate clique left zero, so all larger sets are impossible. Sign closure and position connectivity agreed on every tested extension. Direct products agreed on 525 tiny subset checks. See `cliques.json` (112.90 s). This rules out a shared spelling on three panels for this specific recurring subset, with no inference about arbitrary subsets of 28 signs.

## Limits

This is a deterministic exclusion on the nine canonical payloads. There is no significance test, source-language claim or statistical interpretation of the compatible subsets. It assumes that the same sign always identifies the same ordered pair and that distinct signs identify distinct pairs, except for the stated relaxations. The shared homophone result keeps only the first assumption. Arbitrary transpositions, disjoint two-letter units, context-dependent dictionaries, other readings of the triangles and insertion or deletion errors remain outside the exclusion. No plaintext outputs were selected or read.

The incomplete SAT attempt carries no exclusion credit. The separate finite proof settles the stated minimum. It leaves individual costs above the certified cutoffs unresolved where they cannot change that minimum. Final archive checks covered all 511 subsets, 35 positive witnesses, both cost tables and all 4,320 common-unit branches for the 60 collapsing omissions. The 21 compact result files total 182,119 bytes.

## Next

No further W598 search is warranted. Every residue has a certificate, the error and broken-link minima are attained, and the unrestricted single-cycle construction shows why extending the exclusion would require a separately motivated routing assumption. This exhausts the useful fixed-jump tests before the hour.

WORK_SUMMARY id=W598 verdict=NOTHING readable=no gate=none eye_data=yes minutes=50
