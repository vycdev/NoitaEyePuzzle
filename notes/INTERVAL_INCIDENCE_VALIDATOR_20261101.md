# Complete interval-incidence validator — step804, lane3

**VALIDATOR_BOUND_COMPLETE for the specified complete known-byte checker and its proved worst-case bound.** All **16 supplied native certificates and 12 frozen scaling fixtures** agree with a separate exhaustive literal-window observer and an independent empty rebuild. This is synthetic certificate theory and instrument validation. No readable Eye text was sought or produced; family points, recovered key bits and recovery credit are zero.

The result includes an honest full residual scan. It does **not** establish an O(K) checker or a general output-sensitive speedup. A separately exposed sound-subset checker accepts true listed runs with an incomplete label and lower R/largest claims only. An independently checked omitted-residual witness proves why true interval lists alone cannot establish completeness. The two UNKNOWN_RESIDUAL rows retain INPUT_LIMITED/INCOMPLETE metadata labels, although their supplied literal bytes have exact graphs.

## Frozen scope and timing

Start **2026-11-01T06:29:43Z**, hard deadline09:29:43Z, delivery reserve from08:59:43Z. UTC elapsed is charged awake on the supplied never-sleeping Mac. [CHECKPOINTS.jsonl](../results/interval_incidence_validator_20261101/CHECKPOINTS.jsonl) records checks before and after each stage. Specifications and all required controls preceded [DOMAIN_FREEZE.json](../results/interval_incidence_validator_20261101/DOMAIN_FREEZE.json), which preceded the pilot. No control, family, threshold, input subset or scientific implementation changed after freeze.

The inputs are exactly 801's16 manifest-pinned native synthetic certificates and its already stated degree-two construction at k=1,2,4,8,16,32, L24,s0/3. These are deterministic supplied geometries, not source draws, factory probabilities or population discrimination. [INPUT_ALLOWLIST.json](../results/interval_incidence_validator_20261101/INPUT_ALLOWLIST.json) resolves only exact authorized paths. No natural book, source census/regeneration, cipher/key cohort, historical answer or Eye bytes were read. Shared IDEAS/README/AGENTS/maps and other pending rows were untouched.

Pilot k1/2 plus the8 actual matched native settings passed omitted-run and false-component controls, context-on/off, and the shared-coordinate largest4/2 comparison. Its **factor2 forecast for main plus empty rebuild was 339.396203 CPU seconds**, against 590.429616 remaining in the600-second inclusive science cap, with 8298.256 awake seconds before reserve. Cold interpreter/import CPU is separately recorded; cold setup/control CPU was 0.344622s. No cold setup was charged once per body or historical source. [PILOT.json](../results/interval_incidence_validator_20261101/PILOT.json) preserves raw rates, per-case times and the exact allocation, not an estimate of the forbidden historical census.

Actual inclusive wait4 CPU: pilot 9.587760s, main 33.447300s, independent empty rebuild 10.500500s; **sum 53.535560s**, wall 54.071030s. The main has **9,506,847 literal character comparisons per complete scan**, 77,125 expanded edges, 20,093 forced blocks and 73,820 incidence links summed over28 separate graphs. The actual chain performs two complete scans plus its reference observer; these are separate costs. Reference windows make 10,971,247 character comparisons and 1,673,256 overlapping retained-edge emissions. Timing differences alone are not used as asymptotic evidence.

## Certificate semantics and independent derivation

The full contract and proof target are frozen in [SPECIFICATION.md](../results/interval_incidence_validator_20261101/SPECIFICATION.md). Bodies, bases and synthetic books are finite ASCII strings. Each ordered write names a body/start, donor ID, book interval and length. Donor IDs consistently name one book interval; writes clip to physical bodies and final provenance is last-write-wins. Every known token is checked against reconstructed bytes and provenance. UNKNOWN masks stay missing, even when a plan gives a possible tag. Equal bytes do not prove provenance. SHA256+size binds exact input files to the immutable801 manifest, conditional on collision resistance and immutable inputs; canonical case hashes bind output certificates to the located inputs. Literal and provenance checks are distinct evidence.

For i<j and nonzero delta, D=[max(0,-delta),min(n_i,n_j-delta)). The complete certificate lists every **maximal** equality run [e,f) of length at least T=L+s; only then is its first s removed. A list of true intervals, including true maximal intervals, is insufficient to prove there are no other runs. The checker rescans every diagonal, including every residual comparison, and compares canonical interval lists exactly. Maximality has mismatch/body-boundary evidence on both sides. Empty bodies and zero offsets are explicit cases; zero offsets never enter the shifted graph.

For a nonempty surviving donor/equal-coordinate interval I=[a,b), let alpha and beta be maximal final literal extensions. There is no internal mismatch, so its unique containing literal equality segment is [a-alpha,b+beta). It is detected iff delta!=0 and b-a+alpha+beta>=T. Its retained intersection is [max(a,a-alpha+s),b), possibly empty. This derives the context criterion directly from maximal connected true segments on one diagonal. A short donor may promote detection while being entirely trimmed. Matching overwrites can split provenance without changing letters; unequal overwrites split equality too. Clipped final islands replace historical intervals. Repeated normalized coordinates are allowed; they do not imply independent samples.

Same-donor/equal-column maximal affine segments of length>=T, trimmed independently, generate F. Remaining observed edges are C (same donor/column admitted by context), B (different donors, same book coordinate), O (other literal), U (an endpoint's provenance missing, checked first). Every final provenance island and every position is covered. Category labels are descriptive; this run does not allocate causal effects or reinterpret801's order-dependent increments.

Contract **all** F-components, including isolates, with weights equal to distinct covered positions. Retain each non-F edge as a labelled incidence link carrying its original position endpoints and its two block IDs; loops and parallel links are retained. A literal path projects to a walk between these blocks. Conversely lift each incidence edge and connect endpoints along F-paths within its blocks. This proves a bijection of final components, and disjoint whole-position coverage proves each component's size is exactly its block-weight sum. Dropped isolates, missing links, duplicate weights and false components therefore fail exact checking. All block members, weights, links and expanded partitions are independently compared.

R sums positions in components>=2, J counts those components, largest is their maximum or0 when none exist. Historical max(1,largest) is recorded separately. **M uses the diagonal interval representation**, not the component partition or R-J. Only positive overlap merges; touching endpoints do not. Complete maximal literal runs on one diagonal are separated by a mismatch, so full M=K. Forced or arbitrary supplied interval representations still require the strict-overlap reducer. Touching donor islands can have forced M2 and literal M1.

## Complexity proof and limits

Let P be total body characters, B bodies, K certified complete maximal literal intervals, E expanded literal position edges, V forced blocks **including isolates**, and H non-F incidence links counted with their position witnesses. Also let A be encoded input size, W clipped written characters, Z certificate bytes, C plan entries, D0 nonempty nonzero-offset diagonals, and

    Q = sum over i<j of (n_i*n_j - min(n_i,n_j)),
    N = P+K+E+V+H.

The complete checker [verifier804.py](../results/interval_incidence_validator_20261101/verifier804.py), without the deliberately slower independent audit, has the proved comparison/word-RAM bound

    time O(A log(A+2) + W + B^2 + D0 + Q + N log(N+2) + Z),
    storage O(A+P+K+E+V+H+Z),
    exactly Q literal character comparisons per full scan.

Input/byte hashing and encoding are O(A+Z). Fixed-schema validation, symbolic donor-ID sorting/interning and binary-search translation fit A log(A+2); numeric donor IDs prevent long string comparisons on every diagonal. Reconstruction loops only over clipped writes, O(P+W), never enormous off-body spans. D0<=(B-1)P handles diagonal setup and B^2 handles empty body pairs. Diagonal domains partition all nonzero-offset aligned pairs: scanning each once gives Q comparisons and emits precisely the maximal true segments. This proves residual completeness, including omissions. Equality segment boundary arrays make every donor island's alpha/beta lookup constant-time after the scan; there is no repeated long-context scan in the primary checker. Total donor scanning is O(Q+D0). Each emitted forced/context interval can be charged to an admitted edge of a disjoint donor segment on its diagonal, so their count and forced expansion are O(E). Literal expansion is E, with E<=Q. Deterministic sorting and merging costs O(E log(E+2)); dense position/block arrays avoid a hash-table complexity premise. Union-by-size DSU has height at most log2(P), so all graph work fits N log(N+2). Member/weight/edge/link/interval output is O(P+V+E+H+K) words, and serialization/parser work is O(Z). M's interval sort is separately charged to K log(K+2). Python arbitrary-length integer/identifier operations have their ordinary bit/digit factors; the recorded fixtures use short IDs and machine-sized integers.

This is an honest potentially quadratic scan bound, **not a proved quadratic lower bound for all possible algorithms**. A suffix/LCP index might do better; no such completeness proof or implementation is asserted here. Pure O(K) is impossible: two arbitrarily long all-A/all-B bodies have K0 yet require reading inputs and emitting P singleton blocks. For T1, changing one unread byte can introduce a nonzero-offset match (body length>=2), giving an Omega(P) worst-case character-query lower bound even without explicit block output.

The **entire audited delivery chain** additionally runs the independent observer: reverse reconstruction costs O(P*C), exhaustive windows O(Q*T+Ew), Ew<=Q*L, and its intentionally independent donor-context rescans have the safe bound O(Q*P). BFS/canonical sorting and JSON add the corresponding graph/output terms. These costs are not hidden in the fast-checker claim. The reference is a validator, not a proposed asymptotic speedup. Primary masked-letter lower/upper graphs use two Boolean diagonal scans plus their own expanded edges; their independent validator pays the window bound. They are separate products with separate output sizes.

The sound-subset interface checks every supplied maximal interval, original T eligibility, bounds, bytes, offset and trim, and builds only its selected graph and selected forced subgraph. Its work includes input reconstruction and all listed untrimmed characters (E_subset+K_subset*s), plus graph/sort/output costs; it does not pay for absent-run discovery or assert absence. It provides lower R and largest only. J and M are exact for that subset but are not monotone endpoint bounds on the full graph. Completeness/exact or upper promotion is rejected by the actual serialized rule.

The independent omitted-run witness has complete R/J/M/largest **14/7/2/2**. Its retained true maximal donor run alone has **6/3/1/2**, while a separate residual DEFG run is omitted. Local interval truth/maximality cannot see that omission. [OMITTED_RUN_WITNESS.json](../results/interval_incidence_validator_20261101/OMITTED_RUN_WITNESS.json) records the input, both full runs, selected run and missing residual run. This certifies the limit of interval-list-only checking; the full diagonal checker rejects the forged complete claim.

## Rehearsal, controls and frozen outputs

All required fixture counts were computed, serialized and independently validated **before pilot**, then asserted exactly. There were14 fixtures,19 rejected certificate/input mutants,256 serialized finalizer states covering all7 branches, and8 actual supplied matched-native settings. No setup/control failure occurred; successful pre-freeze refinements and rerun logs are preserved in ignored generated storage. No required control was introduced after the pilot. Mutants cover an entire coherently omitted residual run, dropped incidence, duplicate weight, missing isolated block, false component, stale provenance (including matching-overwrite input), wrong trim/offset/maximality, duplicate run, M=R-J, UNKNOWN promotion, forged input hash, below-T run, zero offset, subset-as-upper and upper-as-exact. The pilot separately rejects its own omitted-run and false-component mutants. [CONTROLS.json](../results/interval_incidence_validator_20261101/CONTROLS.json) preserves decisions and actual counts.

|fixture|R|J|M|largest|K|F/C/B/O/U|V|H|
|---|---:|---:|---:|---:|---:|---|---:|---:|
|omitted_residual|14|7|2|2|2|3/0/0/4/0|16|4|
|trimmed_short|4|2|1|2|1|0/0/0/2/0|15|2|
|clipped_context|12|6|1|2|1|0/5/0/1/0|16|6|
|negative_clip|8|4|1|2|1|4/0/0/0/0|5|0|
|repeated_coordinates|104|26|3|4|3|48/0/48/8/0|59|56|
|matching_overwrite|14|7|1|2|1|6/0/1/0/0|13|1|
|unequal_overwrite|12|6|2|2|2|6/0/0/0/0|13|0|
|unknown_provenance|6|3|1|2|1|0/0/0/2/1|11|3|
|zero_offset|0|0|0|0|0|0/0/0/0/0|6|0|
|touching_forced|12|6|1|2|1|6/0/0/0/0|11|0|
|weighted_isolates|6|3|1|2|1|3/0/0/0/0|10|0|
|threshold_short|0|0|0|0|0|0/0/0/0/0|11|0|
|threshold_exact|6|3|1|2|1|0/0/0/3/0|13|3|
|empty_bodies|0|0|0|0|0|0/0/0/0/0|3|0|

The native table exactly reproduces801's literal metrics, maximal run lists, trimmed/category edge sets, final provenance islands, forced partitions/metrics, promotions, opening trees and no24 results. Byte and provenance evidence are independently rebuilt from base strings and ordered plans.

|id|R|J|M|largest|label|
|---|---:|---:|---:|---:|---|
|CONTEXT_SHORT_s0|54|27|1|2|VALIDATOR_BOUND_COMPLETE|
|CONTEXT_SHORT_s3|48|24|1|2|VALIDATOR_BOUND_COMPLETE|
|CONTEXT_BREAK_s0|0|0|0|0|VALIDATOR_BOUND_COMPLETE|
|CONTEXT_BREAK_s3|0|0|0|0|VALIDATOR_BOUND_COMPLETE|
|SHARED_TWO_s0|108|27|6|4|VALIDATOR_BOUND_COMPLETE|
|SHARED_TWO_s3|96|24|6|4|VALIDATOR_BOUND_COMPLETE|
|COORDINATE_BREAK_s0|108|54|2|2|VALIDATOR_BOUND_COMPLETE|
|COORDINATE_BREAK_s3|96|48|2|2|VALIDATOR_BOUND_COMPLETE|
|CLIPPED_CONTEXT_s0|54|27|1|2|VALIDATOR_BOUND_COMPLETE|
|CLIPPED_CONTEXT_s3|48|24|1|2|VALIDATOR_BOUND_COMPLETE|
|OVERWRITE_CONTEXT_s0|54|27|1|2|VALIDATOR_BOUND_COMPLETE|
|OVERWRITE_CONTEXT_s3|48|24|1|2|VALIDATOR_BOUND_COMPLETE|
|PERIODIC_BOUNDARY_s0|80|1|32|80|VALIDATOR_BOUND_COMPLETE|
|PERIODIC_BOUNDARY_s3|74|1|26|74|VALIDATOR_BOUND_COMPLETE|
|UNKNOWN_RESIDUAL_s0|54|27|1|2|INPUT_LIMITED/INCOMPLETE|
|UNKNOWN_RESIDUAL_s3|48|24|1|2|INPUT_LIMITED/INCOMPLETE|


CONTEXT_SHORT uses23 donor characters plus4 context characters; matched CONTEXT_BREAK loses the run while donor degree/placement is unchanged. SHARED_TWO gives largest4; COORDINATE_BREAK gives2 with the same forced degree-two geometry. Five lawful geometries retain their finite native scope. PERIODIC_BOUNDARY still fails no24 (one violating pair per setting); OVERWRITE_CONTEXT still requires overwrites outside the selected append-only primitives. Neither successful checking nor empty rebuild legalizes those boundaries or estimates native factory probability.

UNKNOWN_RESIDUAL has known literal bytes but4 missing provenance tokens; its two rows remain incomplete metadata. Independently withholding those4 letters gives lower R/largest0/0, upper54/2 at s0 and48/2 at s3. These are lower/upper graphs, not zero observations or simultaneously realizable complete texts. No24 is omitted from the conservative possible-edge union. Only R and largest receive monotone endpoint bounds; J/M remain unbounded by those endpoints.

The scaling list was frozen prospectively. Largest equals2k here, while forced largest stays2; counts below are computed values, not assumptions or population estimates. Build CPU is one primary construction/check; chain CPU includes serialization, another full verification, exhaustive reference, finalizer, renderer and parser.

|k|s|P|K|E|V|H|Q comparisons|R/J/M/largest|build CPU|chain CPU|
|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
|1|0|55|1|26|31|2|729|52/26/1/2|0.002080|0.007410|
|1|3|61|1|26|37|2|900|52/26/1/2|0.002203|0.011438|
|2|0|107|3|104|59|56|2809|104/26/3/4|0.005521|0.015500|
|2|3|119|3|107|71|59|3481|110/29/3/4|0.005688|0.018532|
|4|0|211|7|416|115|320|11025|208/26/7/8|0.017835|0.049204|
|4|3|235|7|443|139|347|13689|226/29/7/8|0.020317|0.052674|
|8|0|419|15|1664|227|1472|43681|416/26/15/16|0.065297|0.187934|
|8|3|467|15|1811|275|1619|54289|458/29/15/16|0.071418|0.199543|
|16|0|835|31|6656|451|6272|173889|832/26/31/32|0.237320|0.768418|
|16|3|931|31|7331|547|6947|216225|922/29/31/32|0.308901|0.907579|
|32|0|1667|63|26624|899|25856|693889|1664/26/63/64|1.042852|3.203097|
|32|3|1859|63|29507|1091|28739|863041|1850/29/63/64|1.283016|3.693096|


The independent empty rebuild executes no primary constructor/scan/graph/verify. It reconstructs each native's last writes by reverse per-position lookup and each scaling input by a separate reverse constructor, enumerates literal T-windows, rebuilds donor runs and all categories, uses BFS and weighted incidence expansion, and independently emits/parses the final table. All28 semantic certificate hashes (excluding implementation-specific operation counters) and table bytes agree. Both missing-letter bounds are independently rebuilt. [REBUILD.json](../results/interval_incidence_validator_20261101/REBUILD.json) records all hashes and reference counts. This is a literal-input recount, not fast witness replay presented as a completeness proof.

## Preservation, runtime and delivery

[PRESERVATION.json](../results/interval_incidence_validator_20261101/PRESERVATION.json) checks all32 exact historical input pins unchanged, all16 native manifest pins,12 scaling pins and frozen implementation hashes. Historical781 FAILED_CONTROL,793 CONTROL_ORDER_MISSED,796 FAILED_CONTROL,798 PILOT_TOO_SLOW and801's finite/native scopes are unchanged. Production **0/9652** and accepted-source attribution **0/4096** remain unrun/UNKNOWN. No actual census runtime was estimated, historical source effect reinterpreted, or later census authorized.

Absolute owner Python uses unchanged754 -I -S -B bootstrap, first-statement marker/faulthandler, non-login pipes, one serial worker, task-local temp/cache and one-thread libraries. The native own-handle supervisor passes interruption forwarding and wait4 collection; scientific Python workers have no descendants. CPU timers cap inclusive pilot/main/empty computation, and final wait4 totals include cold interpreter/import CPU. No startup stall/relaunch occurred. [RUNTIME.json](../results/interval_incidence_validator_20261101/RUNTIME.json) lists collected own workers; the final delivery/budget worker receipts are emitted on exit and checked before commit. No process inventory, inherited-helper intervention or Node execution was used. All own helpers are collected before completion.

All bulk stays in ignored generated storage with [GENERATED_MANIFEST.json](../results/interval_incidence_validator_20261101/GENERATED_MANIFEST.json); exact regeneration is in [REPRODUCE.md](../results/interval_incidence_validator_20261101/REPRODUCE.md). Only this report, owned result directory and pending804 handoff change. The staged artifact-budget check precedes commit/push. No raw Eye/private fixture/historical answer, game, save, login, acquisition/install, contact/external research post, system/power setting or other-process action occurred. There is no automatic permission for a later census.

The first post-science delivery child failed with FileNotFoundError because this clone lacked notes/pending. Its source/log/wait4 receipt are preserved in [DELIVERY_REPAIR.json](../results/interval_incidence_validator_20261101/DELIVERY_REPAIR.json). Creating that authorized directory and rerunning delivery fixed the output path. No scientific code, frozen input, result, threshold, required control or decision rule changed; this is a delivery setup repair, not a retrospective control repair.

## Ranked unbuilt follow-ups

None is started. Ranking is a planning judgment, not evidence weight.

1. Prove and prototype a suffix/LCP-index complete residual-run verifier, retaining all nonzero offsets and reporting its actual output-size term; compare only the same frozen geometry.45min, plausibility0.75.
2. Prove when weighted interval-incidence components can be checked without expanding all E position edges, with an explicit counterexample to any insufficient representation.45min,0.65.
3. Give exact lower/upper completion conditions with shared symbolic unknown coordinates, retaining the distinction between individually feasible edges and joint realizability.40min,0.65.
4. Characterize which interval information beyond a component partition suffices to recover strict-overlap M under category addition.30min,0.70.
5. Prove a byte-authenticated streaming certificate format with explicit input/output memory lower bounds and independently test omission detection.40min,0.55.

NEXT: Prove a suffix/LCP-index complete residual-run verifier bound on the same frozen synthetic geometry, without a source census.
