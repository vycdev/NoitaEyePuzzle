"""Compact factual delivery; unmeasured family rates are never zero-filled."""
from bridge612 import *
from finalizer612 import FAMILIES,CELLS,real_finalizer

def fmt(x):
    if x is None:return 'unmeasured'
    if isinstance(x,float):return f'{x:.8g}'
    return str(x)

def run():
    clock('delivery_start');c=json.loads((P/'CENSUS_RESULT.json').read_text());gate=json.loads((P/'CONTROL_GATE.json').read_text());verdict='FAILED_CONTROL' if not gate['pass_control'] else 'UNPOWERED' if c['classification']=='UNPOWERED_CENSUS' else 'PENDING_POWER'
    if (P/'PILOT_GATE.json').exists():
        pg=json.loads((P/'PILOT_GATE.json').read_text())
        if pg['verdict']=='UNPOWERED':verdict='UNPOWERED'
    if (P/'VERDICT.json').exists():verdict=json.loads((P/'VERDICT.json').read_text())['verdict']
    if verdict=='PENDING_POWER':raise RuntimeError('Scientific work still required, cannot deliver')
    controls={}
    for name in ('FINITE','ANALYTIC','PHYSICAL','MID','REACHABLE','ENCODERS','FINALIZER','INDEPENDENT_BINDING'):
        p=P/('CONTROL_'+name+'.json')
        if p.exists():controls[name]=json.loads(p.read_text())
    save(P/'CONTROL_TABLE.json',dict(controls=controls,gate=gate))
    save(P/'VERDICT.json',dict(verdict=verdict,weights={},census=c['classification'],control_pass=gate['pass_control'],qualification='No family likelihood or ratio is inferred from census support counts.'))
    rows=[]
    for fam in FAMILIES:
        for lang in ('en','fi'):
            for cell in CELLS:rows.append(dict(family=fam,language=lang,cell=cell,status='NOT_RUN_BINDING_STOP',log10_mean=None,log10_interval=None,median_unit_log10=None,extinct_inner=None,inner_total=None,top_three_share=None,diagnostics=None,reason=verdict))
    save(P/'FAMILY_AVAILABILITY.json',rows);save(P/'PILOT_AVAILABILITY.json',dict(gates={x:'NOT_ASSESSED_BINDING_STOP' for x in ('a_replicate_difference','b_extinction','c_interval_and_planted_direction','d_runtime')},main_units_needed=None,particles_needed=None,qualification='The unresolved census and any failed control prohibit pilot draws. No numerical pilot forecast can be inferred from independent-key censuses.'))
    (G/'empty_family_rows.jsonl').write_text('');reduction=real_finalizer(G/'empty_family_rows.jsonl',control_pass=gate['pass_control'],power_pass=False)
    assert reduction['decision']['verdict']==verdict
    save(P/'FINAL_TABLE.json',reduction)
    source=json.loads((P/'SOURCE_PATH_BOUNDS.json').read_text()) if (P/'SOURCE_PATH_BOUNDS.json').exists() else None
    clocks=[json.loads(s) for s in (P/'CLOCK.jsonl').read_text().splitlines()]
    census_start=next(r for r in clocks if r['stage']=='census_start')['elapsed_s'];census_end=max(r['elapsed_s'] for r in clocks if r['stage'] in ('census_final_checkpoint','source_integer_bounds_complete','legal_reachability_complete'))
    ctrlstart=next(r for r in clocks if r['stage']=='controls_start')['elapsed_s'];ctrlend=max(r['elapsed_s'] for r in clocks if r['stage'] in ('controls_complete','controls_stopped'))
    stages=dict(census_seconds=census_end-census_start,controls_seconds=ctrlend-ctrlstart)
    save(P/'STAGE_COSTS.json',stages)
    t1=c['T1'];t2=c['T2'];tables=[]
    for name,x in controls.items():
        detail=''
        if name=='FINITE':detail='; '.join(n+' exact '+fmt(x[n]['smc']['expected'])+', mean '+fmt(x[n]['smc']['mean']) for n in ('LF4','CG8'))
        elif name=='PHYSICAL':detail=f"{len(x['rows'])} persistent units; failed {x['failed']}; mutation rejected {x['mutation_rejected']}"
        elif name=='MID':detail='64 units, mean '+fmt(x['mean'])+', iid '+fmt(x['iid_benchmark'])+', difference '+fmt(x['difference_decades'])+' decades'
        elif name=='REACHABLE':detail='; '.join(n+': '+str(v['direct_hits'])+'/'+str(v['direct_n'])+', SMC '+fmt(v['smc_mean']) for n,v in x.items() if isinstance(v,dict))
        elif name=='ENCODERS':detail='3 families ×10000 full-size steps; copied references, inverse decode, zero doubles'
        elif name=='FINALIZER':detail='seven serialized verdict branches and missing/duplicate/invalid row mutations'
        elif name=='ANALYTIC':detail='state-independent fully adapted exact masses; deepest probability '+fmt(x['80']['expected'])
        tables.append('|'+name+'|'+('PASS' if x.get('pass_control') else 'FAIL')+'|'+detail+'|')
    src='Not completed within the census cap.'
    if source:
        lo=sum(float(r['iid_expected_paths_bounds'][0]) for r in source['rows'])/len(source['rows']);hi=sum(float(r['iid_expected_paths_bounds'][1]) for r in source['rows'])/len(source['rows'])
        src=f"Exact integer source-only bounds were computed for {len(source['rows'])} openings. Multiplying those bounds by the iid-output benchmark gives a mean expected-path reference interval [{lo:.8g}, {hi:.8g}]. This is explicitly conditional on independent output coincidences; persistent physical keys do not satisfy that theorem, so it earns no retirement credit."
    existence=''
    if (P/'LEGAL_REACHABILITY.json').exists():
        witness=json.loads((P/'LEGAL_REACHABILITY.json').read_text())
        if witness['found']:existence=f"A separate nonbinding existence construction produces a legal fullN83 K0 key pair realizing all25 T1 ticks, with17 distinct matched initial positions, source mass {witness['source_mass']:.8g}, independent inverse-encoder replay, and zero doubles. Thus T1 is reachable in the legal model. The right deck was assigned to satisfy the synthetic mask; this is not a fresh independent-key prior draw and does not estimate its rate or resolve the support threshold. See LEGAL_REACHABILITY.json and its ignored, hashed witness."
    t1table='\n'.join('|'+str(r['unit'])+'|'+str(r['book'])+'|'+('capped' if r['capped'] else 'exact')+'|'+str(r['certified_count_lower'])+'|'+str(r['certified_count_upper'])+'|'+fmt(r['certified_mass_interval'][1])+'|' for r in t1['rows'])
    physical_detail=''
    if 'PHYSICAL' in controls:
        ph=controls['PHYSICAL'];failed=[r for r in ph['rows'] if not r['score']['pass_control']]
        positive=sum(r['exact']>0 for r in ph['rows'])
        physical_detail=f"Persistent probability comparisons pass in {len(ph['rows'])-len(failed)}/{len(ph['rows'])} cases. The wrong-mass mutation is rejected in all {positive} positive cases. Of24 full-mask toy cases,20 are exact zeros; the four positive cases are K0, so the LF4/QT toy results validate impossibility rather than positive deep-tail power."
        for r in failed:
            s=r['score'];z=(s['mean']-r['exact'])/s['inner_standard_error']
            physical_detail+=f" The failing case is {r['family']} {r['group']} unit{r['unit']}: exactP={r['exact']:.17g}, mean={s['mean']:.17g}, SE={s['inner_standard_error']:.17g}, ratio={s['ratio']:.8g}, discrepancy={z:.8g}SE. Factor1.2 passes;3SE fails."
        if (P/'FAILED_CONTROL_DIAGNOSIS.json').exists():physical_detail+=' Independent face-to-location enumeration confirms3431759 paths and the identical exact probability. No numerical bug was found; no fix-and-rerun, changed particle allocation or lucky replacement seed was used.'
    note=f'''# Mask rare-event adapted likelihood — step612, October30,2026

**{verdict}. No readable unknown text appeared or was sought.** The independent-key T1 control is **not formally retired**: only {t1['exact_units']}/16 census units have exhaustive proofs, each with zero paths; the remaining searches are capped with no complete path found. The fixed-cohort mean supported-path count is certified only within [{fmt(t1['empirical_expected_paths_interval'][0])}, {fmt(t1['empirical_expected_paths_interval'][1])}], straddling0.01. A finite required outer-unit count is not identifiable. The frozen census rule therefore bars the power pilot and all24 family/language/cell likelihood estimates. Controls of the newly implemented estimator were completed where the control gate permitted; they cannot release this census stop.

Start **2026-10-30T08:57:42Z**, four-hour awake cap. The Mac is owner-described as never sleeping, so CLOCK charges conservative UTC elapsed time. The protocol was sealed before sampling. Census used {stages['census_seconds']:.3f}seconds and controls used {stages['controls_seconds']:.3f}seconds; the most expensive of these stages was {'census' if stages['census_seconds']>=stages['controls_seconds'] else 'controls'}. One worker and one numerical thread, below-normal own-process priority, absolute /Users/vycdev/eyeloop/venv/bin/python. All nine books from the main checkout authenticated against the copied pins.

## Support census and the old control

The original control's iid benchmark is log10P−32.661177. That number is not a physical-key support bound. Exact DFS retains live-prefix counts and source mass at every tick. An unfinished traversal provides lower bounds, with the summed disjoint unvisited-prefix masses as a missing-mass upper bound. Source-only exact integer bounds tighten full-path upper limits. An exact zero means impossible for that fixed key/opening, not for the fresh-key prior.

{src}

{existence}

For T2/S2 with independent K0 keys, all16 units have certified supported paths: at least {int(t2['empirical_expected_paths_lower']):,} full33-tick paths per unit on average, with every unit individually positive. These counts include free continuations after absorbing acceptance. Their tiny enumerated source masses are partial lower bounds, not estimates of the total probability. This census proves T2 support exists in those keys; it supplies no useful rate or estimator-power guarantee.

For one expected T1 supported path, the reciprocal-of-mean interval is [{fmt(t1['outer_units_for_one_expected_path_interval'][0])}, unbounded], with at least one physical outer unit required. This is expected-count arithmetic, not a probability-of-seeing-one guarantee. Censoring and potential key tails prevent a finite population requirement or a distribution-free prior bound below1.

|Unit|Book|Traversal|Paths lower|Paths upper|Source mass upper|
|---|---|---|---|---|---|
{t1table}

Full stage-by-stage counts/masses and T2 rows are in CENSUS_RESULT.json. The exact pruning audit preserves identical integer counts and source masses within1.2e−16 on a completed unit. Before controls, the copied T2 independent-key automaton's zero-length first-burst edge was corrected and all16 T2 rows regenerated. Superset rows are preserved in ignored storage and excluded. The20second initial probes and60second resolution calls exceed the literal per-unit60second protocol cap for repeated units, while remaining within the owner's overall30minute census cap; this execution deviation is documented in BOUND_AUDIT.md and earns no passing gate credit. The looser effort still leaves T1 unresolved.

## Fully adapted estimator and controls

For every particle and tick, enumerate the entire allowed source law over edit transitions and next letters, compute current-deck emissions, apply the exact mask automaton, sum surviving source mass, multiply the normalizer by its population mean, resample parents proportional to that mass, and sample the chosen continuation conditionally. Update only selected decks. The Feynman–Kac normalizer remains unbiased. Every extinct system remains a zero estimate; no floors or discarded zeros. There is no two-step particle look-ahead. ADAPTED_THEORY.md proves the weighting and separates support evidence from iid arithmetic.

The census selected an exhaustive5tick physical prefix and a6tick independent-key prefix4≠2= with a certified mean support lower bound above100 paths. Selection and implementation were sealed before control draws. Sixteen4096particle systems per persistent exact case use the original factor1.2 and3inner-SE conditions. The deliberate mutation drops forced-unequal normalization and must fail positive exact physical controls.

|Control|Result|Receipt detail|
|---|---|---|
{chr(10).join(tables)}

{physical_detail}

Mid-depth, reachable-rate,10000-step encoder and seven-branch finalizer controls were not run after the binding physical-control failure. Their predecessor passes are historical and receive no fresh validation credit here.

The control gate is {gate['verdict']}; completed stages: {', '.join(gate['completed'])}. No failed scientific control is repaired by changing its threshold, source, key, mask or seed. Any documented numerical harness fix is separately receipted. The report-only S2 start rates1/6 and1/24 were not run and do not rescue a gate. The sources, targets, paired outer design, families, cells, verdict order and weights remain those of step600.

## Unavailable pilot and family probabilities

Pilot gates(a) median replicate log difference,(b) T2 extinction,(c) ratio precision and planted direction,(d) runtime are **NOT ASSESSED—BINDING STOP**. Needed pilot/main outer counts and particles cannot be inferred from censored independent-key support searches. No planted arm, pilot family cell or main unit ran.

|Family|T1/S1 EN,FI|T1/S2 EN,FI|T2/S2 EN,FI|T3/S2 EN,FI|
|---|---|---|---|---|
|K0|unmeasured|unmeasured|unmeasured|unmeasured|
|LF4-TC6|unmeasured|unmeasured|unmeasured|unmeasured|
|QT_TC6_3|unmeasured|unmeasured|unmeasured|unmeasured|

For every entry, log10 mean,95%10000-key-bootstrap interval, median-unit log10, extinction count, top-three share, and T2 survivor diagnostics are unavailable. They are not zero. No T2 family survivor was measured, so reader avoidance versus state merger is unclassified. Census independent-key witnesses are not same-key family survivors. Verdict **{verdict}**, weights **none**, no cipher exclusion, SIGNAL, Tier2 promotion or98%-plus-proven-equivalence recovery-gate credit.

## Validation and preservation

REPLAY.json records an initially empty-directory deterministic replay of completed persistent controls and finite systems where available, with measured times excluded. Serialized compact rows rebuild the control summaries and the actual empty-family finalizer result canonically. The eight-outer replay across main families/cells is barred by the same scientific gate and is explicitly unavailable. The real finalizer rehearsal is required before any pilot release; CONTROL_FINALIZER.json, when present, records all seven branches. A prior failed control prohibits later stages.

Compact receipts, final code, copied references, protocol and input pins live only in this result directory. GENERATED_MANIFEST.json records bulk sizes and hashes; REPRODUCE.md gives serial regeneration. Only this report, the step612 result path and notes/pending/step612_IDEAS_ROWS.md are written. No shared ledger/map/README/AGENTS or other pending file is edited. No Eye body is read, hashed or fitted; no private fixture, historical answer, forbidden running-step output, game/save/login, external post/contact, download/install, other-process intervention, settings, power/event log or other-clone write occurs.

NEXT: Build a factorized exact independent-K0 T1 support census that bounds the fresh-key expected path count before another likelihood gate.
'''
    fixes={'step612, October30,2026':'step 612, October 30, 2026', 'straddling0.01':'straddling 0.01', 'all24':'all 24', 'seconds;':' seconds;', 'seconds and':' seconds and', 'log10P':'log10 P', 'fullN83':'full-size N83', 'all25':'all 25', 'with17':'with 17', 'all16':'all 16', 'full33-tick':'full 33-tick', 'below1.':'below 1.', 'within1.2':'within 1.2', 'The20second':'The 20-second', 'and60second':'and 60-second', 'per-unit60second':'per-unit 60-second', 'overall30minute':'overall 30-minute', 'exhaustive5tick':'exhaustive 5-tick', 'a6tick':'a 6-tick', 'prefix4≠2=':'prefix 4≠2=', 'above100':'above 100', 'Sixteen4096particle':'Sixteen 4,096-particle', 'factor1.2':'factor 1.2', 'and3inner-SE':'and 3-inner-SE', 'Of24':'Of 24', 'cases,20':'cases, 20', 'unit3:':'unit 3:', 'exactP=':'exact P = ', 'Factor1.2':'Factor 1.2', ';3SE':' ; 3 SE', 'confirms3431759':'confirms 3,431,759', 'reachable-rate,10000-step':'reachable-rate, 10,000-step', 'rates1/6 and1/24':'rates 1/6 and 1/24', 'step600.':'step 600.', 'Pilot gates(a)':'Pilot gates (a)', 'difference,(b)':'difference, (b)', 'extinction,(c)':'extinction, (c)', 'direction,(d)':'direction, (d)', 'mean,95%10000-key-bootstrap':'mean, 95% interval from 10,000 key-bootstrap resamples', 'or98%':'or 98%'}
    for old,new in fixes.items():note=note.replace(old,new)
    root=P.parents[1];(root/'notes/MASK_RARE_EVENT_ADAPTED_20261030.md').write_text(note)
    pending=f'''# Step 612 — Tier 1 handoff

The new estimator passed 47 of 48 comparisons with exact probabilities from persistent keys. One required precision check failed and the independent-key support bound remained unresolved, so no family probabilities or readable unknown text were produced.

|ID|Tier|Idea and scope|Result|Weights|Evidence|
|---|---|---|---|---|---|
|612|1|Synthetic one-step mask likelihood; K0, LF4-TC6, QT_TC6_3; no Eye fit|{verdict}; T1 exact zeros {t1['exact_units']}/16, other bounds incomplete; T2 supported in 16/16 independent-key units; pilot/main barred|none|[Report](../MASK_RARE_EVENT_ADAPTED_20261030.md); [census](../../results/mask_rare_event_adapted_20261030/CENSUS_RESULT.json); [controls](../../results/mask_rare_event_adapted_20261030/CONTROL_TABLE.json)|
|612a|1|Exact one-step conditional-mass estimator and independent-key support qualification|Control gate {gate['verdict']}; no iid-to-physical support inference; computational retry deviation documented|none|[Theory](../../results/mask_rare_event_adapted_20261030/ADAPTED_THEORY.md); [audit](../../results/mask_rare_event_adapted_20261030/BOUND_AUDIT.md); [replay](../../results/mask_rare_event_adapted_20261030/REPLAY.json)|

NEXT: Build a factorized exact independent-K0 T1 support census that bounds the fresh-key expected path count before another likelihood gate.
'''
    (root/'notes/pending/step612_IDEAS_ROWS.md').write_text(pending)
    code=sorted([*P.glob('*.py'),*P.glob('*.cpp'),*P.glob('*.cjs'),*P.glob('reference/*')]);save(P/'CODE_SEAL.json',[dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in code if f.is_file()])
    files=[];cache=[]
    for f in sorted(G.rglob('*')):
        if not f.is_file():continue
        item=dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest());(cache if 'pycache' in f.parts else files).append(item)
    save(P/'GENERATED_MANIFEST.json',dict(files=files,scientific_bulk_logs_and_binaries_bytes=sum(x['bytes'] for x in files),bytecode_cache=dict(files=len(cache),bytes=sum(x['bytes'] for x in cache),digest=hashlib.sha256(canonical(cache).encode()).hexdigest()),regeneration='REPRODUCE.md'))
    clock('delivery_complete',verdict=verdict)
if __name__=='__main__':run()
