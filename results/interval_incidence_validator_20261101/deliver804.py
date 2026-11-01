"""Post-science preservation, compact receipts and report. No new experiments."""
from common804 import *

checkpoint('stage5_preservation_before')
inputs=read(D/'INPUT_ALLOWLIST.json')
for pin in inputs['files']:assert digest(pin['path'])==pin,'historical input changed'
freeze=read(D/'DOMAIN_FREEZE.json')
for pin in freeze['code_pins']+freeze['native_pins']:assert digest(pin['path'])==pin
for item in freeze['scaling']:assert digest(item['input_pin']['path'])==item['input_pin']
save(D/'PRESERVATION.json',dict(historical_files=len(inputs['files']),all_hashes_unchanged=True,
    native_manifest_pins=16,frozen_scaling_pins=12,frozen_code_pins=len(freeze['code_pins']),
    no_natural_or_population_inputs=True,historical_statuses={
      '781':'FAILED_CONTROL','793':'CONTROL_ORDER_MISSED','796':'FAILED_CONTROL','798':'PILOT_TOO_SLOW',
      '801':'THEOREM_COMPLETE; finite/native scopes unchanged'},
    production_proposals='UNKNOWN 0/9652',accepted_source_attribution='UNKNOWN 0/4096'))
pilot=read(D/'PILOT.json');main=read(D/'MAIN.json');rebuild=read(D/'REBUILD.json');controls=read(D/'CONTROLS.json')
watch=[]
for path in sorted(G.glob('*.watch.json')):
    receipt=read(path);assert receipt['collected']
    if path.name=='delivery_0.watch.json':
        assert receipt['status']==256
    else:assert receipt['status']==0
    assert not receipt['startup_stall'] and not receipt['cpu_error'] and not receipt['capped']
    watch.append(dict(tag=path.name,**receipt))
science_tags=['pilot_0.watch.json','main_0.watch.json','empty_0.watch.json']
science_cpu=sum(read(G/tag)['cpu_seconds'] for tag in science_tags)
science_wall=sum(read(G/tag)['wall_seconds'] for tag in science_tags)
assert science_cpu<600 and main['certificates']==rebuild['certificates']==28
assert controls['rejected']==19 and pilot['pilot_mutants_rejected']==2
assert rebuild['core_hashes_all_equal'] and rebuild['table_bytes_equal']
assert sum(r['row']['label']=='INPUT_LIMITED/INCOMPLETE' for r in main['records'])==2
reference_char=sum(r['reference_operations']['window_character_comparisons'] for r in main['records'])
reference_emissions=sum(r['reference_operations']['window_edge_emissions'] for r in main['records'])
summary=dict(checker_label='VALIDATOR_BOUND_COMPLETE',known_byte_graphs_complete=28,
    metadata_complete=26,metadata_incomplete=2,native_certificates=16,scaling_certificates=12,
    rehearsal_fixtures=14,rehearsal_mutants_rejected=19,finalizer_states=256,finalizer_branches=7,
    pilot_mutants_rejected=2,pilot_forecast_cpu=pilot['forecast_main_plus_empty_cpu'],
    pilot_margin=2,pilot_warm_scaling_cpu_per_QT=pilot['warm_scaling_cpu_per_QT'],
    pilot_cold_setup_and_control_cpu=pilot['cold_setup_and_pilot_control_cpu'],
    science_inclusive_cpu_seconds=science_cpu,science_wall_seconds=science_wall,
    main_character_comparisons=main['primary_character_comparisons'],
    main_reference_window_character_comparisons=reference_char,
    main_reference_window_edge_emissions=reference_emissions,
    main_expanded_edges=sum(r['operations']['E'] for r in main['records']),
    main_forced_blocks=sum(r['operations']['V'] for r in main['records']),
    main_incidence_links=sum(r['operations']['H'] for r in main['records']),
    rebuilt_graphs=28,sound_subset_full_completeness=False,interval_only_omission_obstruction=True,
    startup_relaunches=0,all_completed_own_children_collected=True,
    no_eye_text=True,recovery_credit=0,family_points=0,recovered_key_bits=0)
save(D/'SUMMARY.json',summary)
save(D/'RUNTIME.json',dict(completed_workers=watch,science_inclusive_cpu_seconds=science_cpu,
    science_wall_seconds=science_wall,process_model='one serial Python worker plus own-handle native supervisor; no science descendants',
    interruption_control=read(D/'WATCH_CONTROL.json'),startup_relaunches=0,
    current_metadata_worker_receipt='generated/delivery_fixed_0.watch.json, emitted and checked after exit',
    no_process_inventory=True,node_used=False))
save(D/'DECISION.json',dict(label='VALIDATOR_BOUND_COMPLETE',scope='specified complete known-byte checker theorem and worst-case bound',
    state=passing(),missing_provenance_rows=['UNKNOWN_RESIDUAL_s0','UNKNOWN_RESIDUAL_s3'],
    missing_metadata_label='INPUT_LIMITED/INCOMPLETE',
    subset_label='INPUT_LIMITED/INCOMPLETE',interval_list_only_product='CERTIFICATE_LIMIT',
    complete_output_sensitive_speedup_proved=False,no_later_census_authorization=True,
    historical_population_unknown=True,recovery_credit=0))

scaling_lines=['|k|s|P|K|E|V|H|Q comparisons|R/J/M/largest|build CPU|chain CPU|',
               '|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|']
for r in main['records'][16:]:
    o=r['operations'];m=r['row'];k=int(m['id'].split('_')[1]);s=int(m['id'][-1])
    scaling_lines.append('|'+ '|'.join(map(str,[k,s,o['P'],o['K'],o['E'],o['V'],o['H'],o['character_comparisons'],
         '/'.join(str(m[x]) for x in ('R','J','M','largest')),f"{r['build_cpu']:.6f}",f"{r['chain_cpu']:.6f}"]))+'|')
scaling_table='\n'.join(scaling_lines)+'\n'
(D/'SCALING_TABLE.md').write_text(scaling_table)
native_table=render([r['row'] for r in main['records'][:16]])
fixture_table=['|fixture|R|J|M|largest|K|F/C/B/O/U|V|H|',
               '|---|---:|---:|---:|---:|---:|---|---:|---:|']
for r in controls['fixtures']:
    fixture_table.append('|'+ '|'.join(str(x) for x in [r['id'],r['R'],r['J'],r['M'],r['largest'],r['K'],
                         '/'.join(str(r[k]) for k in ('F','C','B','O','U')),r['V'],r['H']])+'|')
report=f'''# Complete interval-incidence validator — step804, lane3

**VALIDATOR_BOUND_COMPLETE for the specified complete known-byte checker and its proved worst-case bound.** All **16 supplied native certificates and 12 frozen scaling fixtures** agree with a separate exhaustive literal-window observer and an independent empty rebuild. This is synthetic certificate theory and instrument validation. No readable Eye text was sought or produced; family points, recovered key bits and recovery credit are zero.

The result includes an honest full residual scan. It does **not** establish an O(K) checker or a general output-sensitive speedup. A separately exposed sound-subset checker accepts true listed runs with an incomplete label and lower R/largest claims only. An independently checked omitted-residual witness proves why true interval lists alone cannot establish completeness. The two UNKNOWN_RESIDUAL rows retain INPUT_LIMITED/INCOMPLETE metadata labels, although their supplied literal bytes have exact graphs.

## Frozen scope and timing

Start **2026-11-01T06:29:43Z**, hard deadline09:29:43Z, delivery reserve from08:59:43Z. UTC elapsed is charged awake on the supplied never-sleeping Mac. [CHECKPOINTS.jsonl](../results/interval_incidence_validator_20261101/CHECKPOINTS.jsonl) records checks before and after each stage. Specifications and all required controls preceded [DOMAIN_FREEZE.json](../results/interval_incidence_validator_20261101/DOMAIN_FREEZE.json), which preceded the pilot. No control, family, threshold, input subset or scientific implementation changed after freeze.

The inputs are exactly 801's16 manifest-pinned native synthetic certificates and its already stated degree-two construction at k=1,2,4,8,16,32, L24,s0/3. These are deterministic supplied geometries, not source draws, factory probabilities or population discrimination. [INPUT_ALLOWLIST.json](../results/interval_incidence_validator_20261101/INPUT_ALLOWLIST.json) resolves only exact authorized paths. No natural book, source census/regeneration, cipher/key cohort, historical answer or Eye bytes were read. Shared IDEAS/README/AGENTS/maps and other pending rows were untouched.

Pilot k1/2 plus the8 actual matched native settings passed omitted-run and false-component controls, context-on/off, and the shared-coordinate largest4/2 comparison. Its **factor2 forecast for main plus empty rebuild was {pilot['forecast_main_plus_empty_cpu']:.6f} CPU seconds**, against {pilot['remaining_inclusive_cpu']:.6f} remaining in the600-second inclusive science cap, with {pilot['remaining_before_reserve']:.3f} awake seconds before reserve. Cold interpreter/import CPU is separately recorded; cold setup/control CPU was {pilot['cold_setup_and_pilot_control_cpu']:.6f}s. No cold setup was charged once per body or historical source. [PILOT.json](../results/interval_incidence_validator_20261101/PILOT.json) preserves raw rates, per-case times and the exact allocation, not an estimate of the forbidden historical census.

Actual inclusive wait4 CPU: pilot {read(G/'pilot_0.watch.json')['cpu_seconds']:.6f}s, main {read(G/'main_0.watch.json')['cpu_seconds']:.6f}s, independent empty rebuild {read(G/'empty_0.watch.json')['cpu_seconds']:.6f}s; **sum {science_cpu:.6f}s**, wall {science_wall:.6f}s. The main has **{main['primary_character_comparisons']:,} literal character comparisons per complete scan**, {summary['main_expanded_edges']:,} expanded edges, {summary['main_forced_blocks']:,} forced blocks and {summary['main_incidence_links']:,} incidence links summed over28 separate graphs. The actual chain performs two complete scans plus its reference observer; these are separate costs. Reference windows make {reference_char:,} character comparisons and {reference_emissions:,} overlapping retained-edge emissions. Timing differences alone are not used as asymptotic evidence.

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

{chr(10).join(fixture_table)}

The native table exactly reproduces801's literal metrics, maximal run lists, trimmed/category edge sets, final provenance islands, forced partitions/metrics, promotions, opening trees and no24 results. Byte and provenance evidence are independently rebuilt from base strings and ordered plans.

{native_table}

CONTEXT_SHORT uses23 donor characters plus4 context characters; matched CONTEXT_BREAK loses the run while donor degree/placement is unchanged. SHARED_TWO gives largest4; COORDINATE_BREAK gives2 with the same forced degree-two geometry. Five lawful geometries retain their finite native scope. PERIODIC_BOUNDARY still fails no24 (one violating pair per setting); OVERWRITE_CONTEXT still requires overwrites outside the selected append-only primitives. Neither successful checking nor empty rebuild legalizes those boundaries or estimates native factory probability.

UNKNOWN_RESIDUAL has known literal bytes but4 missing provenance tokens; its two rows remain incomplete metadata. Independently withholding those4 letters gives lower R/largest0/0, upper54/2 at s0 and48/2 at s3. These are lower/upper graphs, not zero observations or simultaneously realizable complete texts. No24 is omitted from the conservative possible-edge union. Only R and largest receive monotone endpoint bounds; J/M remain unbounded by those endpoints.

The scaling list was frozen prospectively. Largest equals2k here, while forced largest stays2; counts below are computed values, not assumptions or population estimates. Build CPU is one primary construction/check; chain CPU includes serialization, another full verification, exhaustive reference, finalizer, renderer and parser.

{scaling_table}

The independent empty rebuild executes no primary constructor/scan/graph/verify. It reconstructs each native's last writes by reverse per-position lookup and each scaling input by a separate reverse constructor, enumerates literal T-windows, rebuilds donor runs and all categories, uses BFS and weighted incidence expansion, and independently emits/parses the final table. All28 semantic certificate hashes (excluding implementation-specific operation counters) and table bytes agree. Both missing-letter bounds are independently rebuilt. [REBUILD.json](../results/interval_incidence_validator_20261101/REBUILD.json) records all hashes and reference counts. This is a literal-input recount, not fast witness replay presented as a completeness proof.

## Preservation, runtime and delivery

[PRESERVATION.json](../results/interval_incidence_validator_20261101/PRESERVATION.json) checks all{len(inputs['files'])} exact historical input pins unchanged, all16 native manifest pins,12 scaling pins and frozen implementation hashes. Historical781 FAILED_CONTROL,793 CONTROL_ORDER_MISSED,796 FAILED_CONTROL,798 PILOT_TOO_SLOW and801's finite/native scopes are unchanged. Production **0/9652** and accepted-source attribution **0/4096** remain unrun/UNKNOWN. No actual census runtime was estimated, historical source effect reinterpreted, or later census authorized.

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
'''
(ROOT/'notes/INTERVAL_INCIDENCE_VALIDATOR_20261101.md').write_text(report)
save(D/'OMITTED_RUN_WITNESS.json',read(G/'prepilot_controls_numbered/OMITTED_RUN_WITNESS.json'))
pending='''# Step804 Tier1 pending rows — lane3

The complete known-byte interval/incidence checker is proved with an explicit full residual diagonal-scan term and validates all16 supplied native plus12 frozen scaling certificates; the independent empty rebuild agrees on all28 graphs and table bytes. This supplies no output-sensitive speedup, source-population evidence or recovery credit, and the2 UNKNOWN_RESIDUAL metadata rows remain incomplete.

|Tier|id|proposal/check|result|receipts|
|---|---|---|---|---|
|1|804-complete-bound|Complete maximal literal runs, all forced blocks including isolates, labelled position incidences and exact weights|VALIDATOR_BOUND_COMPLETE: O(A log(A+2)+W+B^2+D0+Q+N log(N+2)+Z), N=P+K+E+V+H, Q=sum(n_i*n_j-min(n_i,n_j)); no O(K) or quadratic universal lower bound claimed|notes/INTERVAL_INCIDENCE_VALIDATOR_20261101.md; results/interval_incidence_validator_20261101/SPECIFICATION.md|
|1|804-controls|Actual locator/provenance/interval/graph/JSON/finalizer/renderer/parser/independent validator before pilot|14fixtures,19 rejected mutants,256 finalizer states/7branches; actual context-on/off and shared-coordinate4/2 controls; pilot2mutants rejected; no late required control|results/interval_incidence_validator_20261101/CONTROLS.json; PILOT.json|
|1|804-full-v-subset|True listed maximal intervals do not certify omitted residual absence|Independent residual omission changes R/J/M/largest14/7/2/2 to6/3/1/2; subset remains lower R/largest only; upper/exact promotions rejected|results/interval_incidence_validator_20261101/OMITTED_RUN_WITNESS.json|
|1|804-native-scaling|16pinned native and k1,2,4,8,16,32 at L24,s0/3|28/28 exact known-byte graphs and independent rebuild;26metadata-complete/2incomplete; largest2k with forced2; native no24/append-only limits unchanged|results/interval_incidence_validator_20261101/MAIN.json; REBUILD.json|
|1|804-preservation|Exact input/code pins and own-handle runtime|All historical hashes unchanged;781 FAILED_CONTROL,793 CONTROL_ORDER_MISSED,796 FAILED_CONTROL,798 PILOT_TOO_SLOW unchanged;0/9652 and0/4096 UNKNOWN; zero family/key-bit/gate credit|results/interval_incidence_validator_20261101/PRESERVATION.json; RUNTIME.json|

NEXT: Prove a suffix/LCP-index complete residual-run verifier bound on the same frozen synthetic geometry, without a source census.
'''
(ROOT/'notes/pending/step804_IDEAS_ROWS.md').write_text(pending)
checkpoint('stage5_preservation_and_report_after')
print(canonical(summary),flush=True)
