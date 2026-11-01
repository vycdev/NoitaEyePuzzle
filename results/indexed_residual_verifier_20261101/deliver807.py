"""Preservation/counter audit and owned delivery. No new scientific units."""
from common807 import *
from domain807 import supplied,semantic

def deliver():
    freeze=read(D/'DOMAIN_FREEZE.json');allow=read(D/'INPUT_ALLOWLIST.json')
    pins=allow['inherited_manifest_pins']+allow['historical_pins']+allow['native_pins']+allow['scaling_pins']
    for pin in pins+freeze['code_pins']+[freeze['controls_pin']]:assert digest(pin['path'])==pin
    main=read(D/'MAIN.json');rebuild=read(D/'REBUILD.json');binary=read(D/'BINARY.json');pilot=read(D/'PILOT.json')
    controls=read(D/'CONTROLS.json');audit=read(D/'CONTROL_ORDER_AUDIT.json')
    workers=[dict(tag=p.name,**read(p)) for p in sorted(G.glob('*.watch.json'))]
    assert all(w['collected'] and w['status']==0 and not w['startup_stall'] and not w['cpu_error'] and not w['capped'] for w in workers)
    cpu=sum(w['cpu_seconds'] for w in workers);assert cpu<600
    assert len(main['rows'])==44 and rebuild['supplied_agreements']==28 and rebuild['binary_agreements']==23814
    totals={k:sum(r['operations'][k] for r in main['rows']) for k in ('P','B','index_n','C','K','E','V','H','sa_sort_comparisons','sa_rank_equality_tests','bucket_sort_comparisons','lcp_byte_comparisons','left_byte_comparisons','lcp_queries','provenance_pairs','untrimmed_run_positions','same_body_pairs_skipped','zero_offset_candidates','left_extendible_candidates','rmq_cells')}
    for r in main['rows']:
        op=r['operations'];assert op['C']-op['zero_offset_candidates']==op['E']-(r['L']-1)*op['K']
        assert op['same_body_candidates']==0 and op['lcp_queries']==op['K']
        assert op['provenance_pairs']<=2*op['untrimmed_run_positions']
    totals['Q']=sum(r['Q'] for r in main['rows']);totals['Z']=sum(r['Z'] for r in main['rows'])
    runtime=dict(workers=workers,completed_scientific_worker_cpu=cpu,all_collected=True,
        one_serial_science_worker=True,science_workers_childless=True,compiler_and_git_not_science=True,
        startup_stalls=0,relaunches=0,watchdog_selftest=read(D/'WATCH_CONTROL.json'),
        inclusive_cpu_units='wait4 user seconds+microseconds/1e6 + system seconds+microseconds/1e6; no nanosecond conversion of timeval',
        delivery_worker_receipt='generated/delivery_0.watch.json, emitted and collected after this output',
        no_process_inventory=True,bootstrap_pin=digest(ROOT/'results/key_selected_return_20261031/boot754.py'))
    save(D/'RUNTIME.json',runtime)
    save(D/'COUNTERS.json',dict(main_44_totals=totals,binary_23814_totals=binary['totals'],
        invariant='C-C0=E-(L-1)K; U=E+sK; provenance_pairs<=2U; candidate partitions exact',
        index_sort_unit='actual rank-pair/occurrence-key __lt__ calls, plus explicit rank equality tests',
        byte_unit='actual Kasai symbol comparisons plus candidate preceding-byte comparisons',
        output_unit='UTF-8 canonical JSON bytes including newline, E expanded labelled position edges, V all blocks, H labelled links',
        scientific_oracle_bound='separate slower window/reverse-write/context-rescan/BFS path; never included in indexed complexity bound'))
    save(D/'PRESERVATION.json',dict(pins_checked=len(pins)+len(freeze['code_pins'])+1,all_unchanged=True,
        historical=['781 FAILED_CONTROL','793 CONTROL_ORDER_MISSED','796 FAILED_CONTROL','798 PILOT_TOO_SLOW',
                    '0/9652 proposal observations UNKNOWN','0/4096 accepted-source attributions UNKNOWN'],
        owner_gate_unchanged=True,shared_files_untouched=True,no_eye_read_hash_fit=True,
        no_natural_source_or_census=True,no_family_bits_or_recovery_credit=True))
    decision=dict(label='CONTROL_ORDER_MISSED',full_validator_theorem='INDEXED_VALIDATOR_COMPLETE',
        proof_obligations_met=True,full_not_runs_only=True,explicit_Q_removed=True,
        caveat='Coherent omission and eligible left-maximality controls were isolated only after pilot/main; supplemental rejection does not repair required order',
        supplied_agreements=28,adversarial_agreements=16,binary_agreements=23814,metadata_incomplete=2,
        independent_rebuild=True,readable_eye_text=False,recovery_credit=0)
    save(D/'DECISION.json',decision)
    save(D/'SUMMARY.json',dict(decision=decision,counters=totals,pilot_total_forecast=pilot['total_forecast'],
                              scientific_cpu=cpu,main_cpu=next(w['cpu_seconds'] for w in workers if w['tag']=='main_0.watch.json'),
                              rebuild_cpu=next(w['cpu_seconds'] for w in workers if w['tag']=='rebuild_0.watch.json')))
    supplied_rows=main['rows'][:28]
    table='|case|K|E|C|R|J|M|largest|metadata|\n|---|---:|---:|---:|---:|---:|---:|---:|---|\n'
    for r in supplied_rows:
        op=r['operations'];m=r['metrics'];meta='incomplete' if r['id'].startswith('UNKNOWN_RESIDUAL') else 'complete'
        table+='|'+ '|'.join(map(str,[r['id'],op['K'],op['E'],op['C'],m['R'],m['J'],m['M'],m['largest'],meta]))+'|\n'
    adv='|shape|s|Q|C|K|E|skipped same-body pairs|JSON bytes|\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for r in main['rows'][28:]:
        op=r['operations'];adv+='|'+ '|'.join(map(str,[r['id'],r['s'],r['Q'],op['C'],op['K'],op['E'],op['same_body_pairs_skipped'],r['Z']]))+'|\n'
    (D/'SCALING_AND_NATIVE_TABLE.md').write_text(table);(D/'ADVERSARIAL_TABLE.md').write_text(adv)
    main_cpu=next(w['cpu_seconds'] for w in workers if w['tag']=='main_0.watch.json')
    rebuild_cpu=next(w['cpu_seconds'] for w in workers if w['tag']=='rebuild_0.watch.json')
    report=f'''# Indexed residual-run verifier — step807, lane3

**CONTROL_ORDER_MISSED.** A complete known-byte indexed validator and its bound
are proved; all frozen outputs independently agree. The control audit found that
the pre-pilot omission mutant also removed a retained forced classification, and
the left-extension mutant fell below threshold. Those confounded tests did not
isolate the required faults. Corrected supplementary tests reject, and the overall
qualification remains CONTROL_ORDER_MISSED. No readable Eye text appeared; no Eye
bytes were read or hashed, and no recovery credit is claimed.

The theorem covers the full known-byte validator. It removes804's explicit Q
scan from literal discovery AND provenance/context/forced-edge discovery. It does
not assert a universal subquadratic algorithm or O(K). [Specification](../results/indexed_residual_verifier_20261101/SPECIFICATION.md)
contains the enumeration, context and contraction proofs and prospective domain.

## Exact theorem and costs

Let P be total positions, B bodies, n=P+B indexed symbols including distinct
nonmatching separators, K qualifying maximal runs, E retained position edges,
V all forced blocks including isolates, and H labelled non-F links with original
position endpoints. A is encoded input size, W clipped written characters, Z
encoded output size, N=P+K+E+V+H, and U=E+sK untrimmed qualifying-run positions.
C counts actual cross-body occurrence pairs sharing T=L+s prefix bytes, including
zero-offset and left-extendible pairs. Body grouping skips same-body products;
short matches never become candidates. C0 counts enumerated zero-offset pairs.

The deterministic comparison/word-RAM bound is

    O(A log(A+2)+W+n log²(n+2)+C+U+N log(N+2)+Z).

Conservative storage is O(A+n log(n+2)+U+N+Z); candidate pairs are streamed.
Prefix-doubling comparison sorting costs n log² n, Kasai LCP is linear, and
sparse RMQ construction costs n log n. Each threshold bucket is grouped by body;
every visited body-group pair emits at least one of the C candidates. The left
byte test removes nonmaximal starts and LCP establishes right maximality without
crossing a separator. Unique original endpoint pairs prove soundness, completeness
and no duplicates for every positive/negative nonzero offset, including repetitive,
overlapping and empty-body inputs. Thresholding precedes trim from the ORIGINAL
left endpoint. No zero-offset edges enter the graph.

Every same-donor/equal-column segment is literal equality after authenticated
last-write reconstruction. Every forced or eligible context segment therefore
lies in a qualifying literal run. Scanning only U positions finds all such segments
in at most2U provenance tests. Alpha/beta come directly from the containing run;
the retained intersection is [max(segment start,run start+s),segment end).
Unknown tokens remain U; matching bytes never supply missing provenance. Forced
segments retain their own trim origin. All expanded endpoints, categories,
partitions, weights, loops/parallel incidences and singleton blocks are output.
Contraction paths lift/project exactly, proving the full weighted incidence
identity. M uses separate strict-overlap interval support, preserving804 semantics.

The candidate cost is discharged further by the exact identity

    C-C0 = sum(ell-T+1) = E-(L-1)K,
    C0 <= sum(i<j) min(n_i,n_j) <= (B-1)P/2.

Thus fixed B,s give O(A log A+W+n log² n+N log N+Z); variable B,s retain C0 and
U explicitly. No C term is silently renamed K. On two length-m bodies A^m/B^m
at fixed L,s, C=K=E=0, Q=m²-m, and singleton output has O(P log P) bytes: the
full proved bound is strictly o(Q). All-equal bodies expose quadratic C and E;
the expanded graph/output already requires quadratic work. This is a theorem
about a parameterized algorithm, separately from observed runtime. The slow
independent oracle still pays window/reverse-write/context-rescan costs and is
not included in the indexed validator bound. The optional withheld-byte completion
bounds from804 are not recomputed or claimed indexed here; UNKNOWN provenance
in this task leaves all literal bytes supplied. No source census is forecast.

## Controls, freeze and qualification

The final pre-pilot rehearsal exercised {controls['fixtures']} fixtures,
{len(controls['rejected_mutants'])} rejected serialized mutants, a duplicate-key
parser test, {controls['finalizer_states']} finalizer states and seven branches.
It included separator, zero-offset,23/24 and26/27 trim3 boundaries, matching and
unequal overwrite, unknown provenance, dropped isolate/link/weight/endpoint and
count loss. Supplied matched CONTEXT_SHORT/BREAK and SHARED_TWO/COORDINATE_BREAK
controls retain identical geometry: context M1 versus0 and largest4 versus2.
They demonstrate sensitivity, not population power.

Before the pilot, the draft bucket loop was strengthened to group by body; an
earlier proof and freeze are preserved in generated/development_v1. The entire
same-domain rehearsal was rerun and resealed, with actual comparison counters
added before the pilot. No failed scientific output or domain size was regraded.
The final frozen code is preserved byte-for-byte.

The later audit identified the two confounded controls described above. A fully
coherent residual omission now preserves all retained F runs, classifications,
partitions and weights: subset R/J/M/largest6/3/1/2 versus full14/7/2/2. It rejects
through JSON, consumer, finalizer, renderer and parser. An equal EFG interval of
length3 with matching preceding D also rejects, isolating left maximality without
falling below threshold. Original mutants and all original results remain stored.
The corrected checks were late; [CONTROL_ORDER_AUDIT.json](../results/indexed_residual_verifier_20261101/CONTROL_ORDER_AUDIT.json)
records this and propagates CONTROL_ORDER_MISSED through the actual report chain.
Valid listed intervals still certify only lower R/largest; no upper or exact
complete-graph claim follows from a subset, and J/M are only subset metrics.

## Frozen validation and independent empty rebuild

No sources were drawn. The inputs were exactly16 supplied801 natives and12 frozen
scaling cases k1/2/4/8/16/32 at L24,s0/3, authenticated through804's manifests.
All28 match the separate oracle in every run, context, category edge, forced
partition, isolate, incidence endpoint, expanded component, weight and count.
Native outputs also match the supplied801 certificates. The two UNKNOWN_RESIDUAL
metadata rows remain incomplete; their known-byte literal graphs are exact.
Overwrite append-only and periodic no24 limitations remain historical boundaries.

The complete binary instrument domain has63 strings of lengths0..5,3969 ordered
body pairs and six settings: **23814 evaluations**. The independent rebuild agrees
on the complete semantic stream. This is a complete tiny domain, not a population
sample. Main totals are K={binary['totals']['K']},E={binary['totals']['E']},
C={binary['totals']['C']}. Four deterministic adversarial shapes at m48/192 and
s0/3 add16 cases, including long equal strings and many subthreshold matches.

The empty rebuild invokes a distinct T-window enumeration, reverse-write
reconstruction, set expansion and BFS traversal, with zero index invocations.
It agrees on all28 supplied,16 adversarial and23814 binary outputs and reproduces
the rendered table byte-for-byte. Aggregate hashes retain full semantic equality;
bulk certificates and independently reconstructed semantic cores stay ignored.

{table}

## Instrumented costs and runtime

Across44 supplied/adversarial cases: Q={totals['Q']:,}, n={totals['index_n']:,},
C={totals['C']:,}, K={totals['K']:,}, E={totals['E']:,}, V={totals['V']:,},
H={totals['H']:,}, U={totals['untrimmed_run_positions']:,}, Z={totals['Z']:,} JSON bytes.
The index makes {totals['sa_sort_comparisons']:,} actual rank-key ordering calls,
{totals['sa_rank_equality_tests']:,} rank equality tests,
{totals['bucket_sort_comparisons']:,} occurrence-key ordering calls,
{totals['lcp_byte_comparisons']:,} LCP symbol comparisons and
{totals['left_byte_comparisons']:,} preceding-byte comparisons. It makes
{totals['lcp_queries']:,} RMQ queries and {totals['provenance_pairs']:,} local
provenance tests. It skips {totals['same_body_pairs_skipped']:,} same-body pairs
arithmetically; C0={totals['zero_offset_candidates']:,}. Every counter identity
and per-case loop bound is checked. See COUNTERS.json and ADVERSARIAL_TABLE.md.

Pilot k1/2, m48 adversarial representatives and384 fixed binary units agreed
with the oracle and rejected omission/separator/boundary/graph faults. A real
cold process used {pilot['cold_cpu']:.6f} CPU seconds. The factor2 forecast was
{pilot['total_forecast']:.6f} total CPU seconds, including60 before doubling for
delivery; the frozen600-second gate passed without resizing. The forecast was
conservative. These measured chain times include the independent oracle and do
not measure a speed ratio against804. Main used {main_cpu:.6f} inclusive CPU
seconds; independent rebuild {rebuild_cpu:.6f}; all completed scientific workers,
including repeated development rehearsals and supplemental audit, used
{cpu:.6f} CPU seconds. The timer and wait4 receipt count user+system seconds in
correct units. Delivery/final bookkeeping receipts are separately emitted.

Start07:27:00UTC, hard end10:27:00UTC, reserve09:57:00UTC. Stage clocks/checkpoints
are in CHECKPOINTS.jsonl. Each childless worker ran serially via unchanged754
absolute Python -I -S -B bootstrap, entry marker/faulthandler, non-login pipes,
task-local temp/cache and one-thread libraries. Own-handle interruption forwarding
and wait4 collection passed before pilot. All completed children were collected;
there were no stalls, caps, replacements or process inventories. No global
settings/software changes, game/Steam/login, private fixture/historical answer,
natural books, contact, external research post or other-process intervention.

## Preservation and five ranked unbuilt ideas

All inherited input/code pins and final frozen807 pins remain unchanged. Shared
IDEAS/README/AGENTS/map and other pending handoffs are untouched. Historical781
FAILED_CONTROL,793 CONTROL_ORDER_MISSED,796 FAILED_CONTROL and798 PILOT_TOO_SLOW
remain unchanged; production0/9652 and0/4096 remain UNKNOWN. No798 census,
family points, recovered bits, key fit, actual-message run or recovery gate is
authorized. Artifacts and reproduction instructions are task-local; hashes/sizes
and regeneration commands cover ignored bulk outputs.

These ideas are proposals only, ranked by practical value; none was started.

1. Independently reimplement this fixed-domain validator with a prospectively
   isolated coherent omission/left-maximality rehearsal, then repeat the same
   supplied cases.25min, plausibility.95, priority60*.95/25=2.28.
2. Replace prefix doubling/sparse RMQ with a linear-space suffix-tree or enhanced
   array implementation and prove the exact emitted/candidate costs.45min,.80,1.07.
3. Prove an island-intersection sweep that replaces U=E+sK provenance visits with
   emitted interval incidences when s is an unbounded input.45min,.75,1.00.
4. Characterize compressed interval/incidence output that preserves endpoint
   multiplicities and exact M without expanding quadratic E.60min,.65,.65.
5. Characterize jointly realizable unknown-byte completion graphs while retaining
   the existing no24 and protected-opening conditions.75min,.60,.48.

NEXT: Independently repeat the indexed validator on the same frozen synthetic domain with coherent omission and eligible left-maximality controls isolated before the pilot.
'''
    (ROOT/'notes/INDEXED_RESIDUAL_VERIFIER_20261101.md').write_text(report)
    pending='''# Step807 lane3 Tier1 handoff

A complete suffix/LCP indexed known-byte validator is proved with explicit candidate, untrimmed-run, graph and encoded-output costs, and its downstream provenance work no longer scans Q. All28 supplied,16 adversarial and23814 complete binary cases agree with an independent window/BFS empty rebuild, but two confounded pre-pilot controls were isolated only after pilot/main, so the overall label is CONTROL_ORDER_MISSED; no readable Eye text or recovery credit is claimed.

|Tier|id|question/method|result and limits|evidence|
|---|---|---|---|---|
|1|807-bound|Suffix-array threshold buckets grouped by body; LCP/maximality and output-local provenance|Full theorem O(A log A+W+n log²n+C+E+sK+N log N+Z); C-C0=E-(L-1)K, C0<=sum min lengths. Explicit Q removed; fixed B,s disjoint-alphabet family gives strict improvement. Expanded E may be quadratic; no O(K).|notes/INDEXED_RESIDUAL_VERIFIER_20261101.md; results/indexed_residual_verifier_20261101/SPECIFICATION.md|
|1|807-controls|Serialized preflight, pilot faults and supplementary coherent audit|CONTROL_ORDER_MISSED: initial omission also dropped retained F and initial left-extension mutant was subthreshold; corrected coherent6/3/1/2 versus14/7/2/2 omission and eligible left extension reject after pilot/main. Original artifacts preserved; no retroactive repair.|results/indexed_residual_verifier_20261101/CONTROL_ORDER_AUDIT.json|
|1|807-validation|Same16 native+12 scaling;16 adversarial; all binary lengths0..5/settings|28+16+23814 exact semantic agreements; independent window/reverse-write/BFS empty rebuild and table bytes agree. Two UNKNOWN_RESIDUAL metadata rows stay incomplete; synthetic only.|results/indexed_residual_verifier_20261101/MAIN.json; BINARY.json; REBUILD.json|
|1|807-costs-preservation|Actual index comparisons/candidates/emissions and full output; own-handle runtime|Forecast below600CPU with factor2; all scientific workers collected; inherited hashes unchanged. No census/source population, Eye bytes, gate/family/key-bit/recovery credit.|results/indexed_residual_verifier_20261101/COUNTERS.json; RUNTIME.json; PRESERVATION.json|

NEXT: Independently repeat the indexed validator on the same frozen synthetic domain with coherent omission and eligible left-maximality controls isolated before the pilot.
'''
    (ROOT/'notes/pending/step807_IDEAS_ROWS.md').write_text(pending)
    print(canonical(dict(label=decision['label'],cpu=cpu,totals=totals,pilot_forecast=pilot['total_forecast'],main_cpu=main_cpu,rebuild_cpu=rebuild_cpu)),flush=True)

if __name__=='__main__':
    setup();arm_budget();checkpoint('delivery_before');deliver();checkpoint('delivery_after')
