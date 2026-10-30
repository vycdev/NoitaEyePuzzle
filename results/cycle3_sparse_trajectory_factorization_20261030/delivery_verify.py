#!/usr/bin/env python3
"""Post-freeze deterministic verification; never starts a solver or changes timing."""
import sys
import itertools
import math
import datetime
from pathlib import Path
sys.dont_write_bytecode = True
import experiment as E


def independent_counts(p):
    n=p['n']; readers=p['reads']; a=len(readers); counts=[]
    for r in readers:
        count=0
        for triple in itertools.chain([()],itertools.combinations(range(n),3)):
            for direction in range(2 if triple else 1):
                change={}
                if triple:
                    i,j,k=triple
                    if direction: j,k=k,j
                    change={i:j,j:k,k:i}
                if all((change.get(x,x)+1)%n != r for x in readers):count+=1
        counts.append(count)
    assert min(counts)>=3 and n>=3
    k=sum(counts)
    l=sum(max(i for i,x in enumerate(cs) if x==c) for cs in p['cipher'] for c in set(cs))
    m=sum(map(len,p['cipher']))
    variables=2*k-a+a*n*(2*n-1)+3*n*n-2*n+l*(2*n-1)
    clauses=3*k-3*a+a*n*(3*n-3)+n*k+2*n*(3*n-3)+m+l*(n*n+3*n-3)
    extra_vars=3*a*(2*n+1)+3*l
    saved_clauses=(n*n-10*n-3)*l-9*a*n-3*k
    return {'n':n,'a':a,'action_counts':counts,'complete_actions':k,'trajectory_rows':l,
            'observations':m,'baseline_variables':variables,'baseline_clauses':clauses,
            'variant_variables':variables+extra_vars,'variant_clauses':clauses-saved_clauses,
            'variables_added':extra_vars,'clauses_saved':saved_clauses}


def raw_dimacs(path, model=None):
    yes=set(model) if model is not None else None
    with path.open() as f:
        header=f.readline().split();assert header[:2]==['p','cnf']
        variables,clauses=map(int,header[2:]);count=0;largest=0
        for line in f:
            row=list(map(int,line.split()));assert row and row[-1]==0 and 0 not in row[:-1]
            largest=max(largest,max((abs(v) for v in row[:-1]),default=0));count+=1
            if yes is not None:assert any(v in yes for v in row[:-1]),'raw DIMACS witness fault'
    assert count==clauses and largest<=variables
    if model is not None:
        assert len(model)==variables and {abs(v) for v in model}==set(range(1,variables+1))
    return variables,clauses


def metrics_table(raw):
    lines=['| Seed | Arm | Whole s | Build s | Write s | Load s | Search s | Extract s | Audit s | Persist s | Vars | Clauses | Conflicts | Decisions | Propagations | Restarts |',
           '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    fmt=lambda v:'unavailable' if v is None else f'{v:.6f}'
    for row in raw:
        st=row['stats'] or {}
        values=[row['seed'],row['arm']]+[fmt(row.get(name)) for name in
                ('end_to_end_s','build_s','serialization_s','load_s','solver_s','extract_s','audit_s','persistence_s')]
        values += [row['variables'],row['clauses']]+[st.get(name,'unavailable') for name in
                ('conflicts','decisions','propagations','restarts')]
        lines.append('| '+' | '.join(map(str,values))+' |')
    return '\n'.join(lines)+'\n'


def run(destination, check_note=False, from_receipts=False):
    E.verify();E.clock('before independent delivery reconstruction')
    destination=destination.resolve();assert destination.is_relative_to(E.G) and not destination.exists()
    specs=[(s,20,6,'free') for s in E.MAIN]
    sealed=E.read(E.R/'OUTPUT_SEAL.json');comparison=E.read(E.R/'PAIRED.json')
    source=E.G/'main'
    if from_receipts:
        from receipt_archive import rehydrate
        source=rehydrate(destination.with_name(destination.name+'_receipt_source'))
    rebuilt=E.reconstruct(source,destination,specs,sealed,comparison)
    counts=[];raw=[];totals={a:{'whole':0.0,'capped':0.0,'valid':0,'exact':0,
                               'variables':0,'clauses':0} for a in E.ARMS};ratios=[]
    for seed in E.MAIN:
        packet=E.read(destination/'solver'/f'packet_{seed}.json')
        expected=independent_counts(packet);counts.append({'seed':seed,**expected});outs={}
        for arm in E.ARMS:
            output=E.read(destination/'solver'/f'output_{seed}_{arm}.json');outs[arm]=output
            cnf=destination/'encodings'/f'encoding_{seed}_{arm}.cnf'
            sizes=raw_dimacs(cnf,output.get('full_model') if output['status']=='SAT' else None)
            assert sizes==(expected[arm+'_variables'],expected[arm+'_clauses'])
            assert sizes==(output['variables'],output['clauses'])
            success=output['status']=='SAT'
            totals[arm]['whole']+=output['end_to_end_s']
            totals[arm]['capped']+=output['end_to_end_s'] if success else 300
            totals[arm]['valid']+=success
            totals[arm]['exact']+=success and output['key']==E.read(destination/'evaluator'/f'answer_{seed}.json')
            totals[arm]['variables']+=sizes[0];totals[arm]['clauses']+=sizes[1]
            persistence=E.read(source/'solver'/f'output_{seed}_{arm}.persistence.json')
            assert persistence['output']==E.digest(source/'solver'/f'output_{seed}_{arm}.json')
            raw.append({'seed':seed,'arm':arm,**{k:output.get(k) for k in
                ('status','end_to_end_s','build_s','serialization_s','load_s','solver_s','extract_s','audit_s','variables','clauses','stats')},
                'persistence_s':persistence['outside_whole_arm_s']})
        if all(outs[a]['status']=='SAT' for a in E.ARMS):
            ratios.append(outs['baseline']['end_to_end_s']/outs['variant']['end_to_end_s'])
    s=comparison['summary']
    for a,t in totals.items():
        assert t['valid']==s['arms'][a]['valid'] and t['exact']==s['arms'][a]['exact_keys']
        assert math.isclose(t['whole'],s['arms'][a]['total_e2e_s'],rel_tol=1e-14)
        assert math.isclose(t['capped'],s['arms'][a]['total_capped_s'],rel_tol=1e-14)
    ratio=totals['baseline']['capped']/totals['variant']['capped']
    gm=math.exp(sum(map(math.log,ratios))/len(ratios)) if ratios else None
    assert math.isclose(ratio,s['all_case_capped_ratio'],rel_tol=1e-14)
    assert gm==s['solved_pair_geomean'] and ratios==s['solved_pair_ratios']
    assert s['both_solved']==len(ratios) and s['solved_pair_denominator']==8
    assert (E.R/'PAIRED_TABLE.md').read_text()==E.table(comparison)
    metrics=metrics_table(raw)
    (E.R/'ALL_METRICS.md').write_text(metrics)
    # Rehashed prose is checked against deterministic reduction, not its hash.
    bad=destination/'rehash_prose_fault.md';bad.write_text(E.table(comparison).replace('Physical solves:','Invented solves:'))
    assert E.digest(bad) and bad.read_text()!=E.table(comparison)
    if check_note:
        note=E.R.parent.parent/'notes'/'CYCLE3_SPARSE_TRAJECTORY_FACTORIZATION_20261030.md'
        text=note.read_text()
        block=text.split('<!-- BEGIN VERIFIED NUMERICAL REPORT -->\n')[1].split('<!-- END VERIFIED NUMERICAL REPORT -->')[0]
        assert block==E.table(comparison)
        mutated=text.replace('All-case capped B/V','Invented-case capped B/V')
        mutant=destination/'rehash_note_fault.md';mutant.write_text(mutated)
        assert E.digest(mutant)!=E.digest(note)
        assert mutant.read_text().split('<!-- BEGIN VERIFIED NUMERICAL REPORT -->\n')[1].split('<!-- END VERIFIED NUMERICAL REPORT -->')[0]!=E.table(comparison)
    report={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'empty_destination':str(destination.relative_to(E.R)),
            'reconstruction':rebuilt,'from_compact_receipts':from_receipts,'independent_closed_counts':counts,'raw_DIMACS_full_certificates_checked':True,
            'independent_totals':totals,'all_case_capped_ratio':ratio,'solved_pair_geomean':gm,
            'metrics_file':E.digest(E.R/'ALL_METRICS.md'),'note_verified':check_note,
            'rehashed_prose_rejected':True,'no_SAT_timing_rerun':True,
            'aggregate_clause_reduction':1-totals['variant']['clauses']/totals['baseline']['clauses'],
            'aggregate_variable_change':totals['variant']['variables']/totals['baseline']['variables']-1}
    E.dump(E.R/('COMPLETION_AUDIT.json' if check_note else 'DELIVERY_REBUILD.json'),report)
    E.clock('independent delivery reconstruction checkpoint')
    return report


if __name__=='__main__':
    if '--offline' in sys.argv:
        # This only removes the historical research clock from deterministic
        # reconstruction. There are no solve calls on this program's path.
        def offline_clock(stage):
            with (E.R/'generated'/'RECONSTRUCTION_CLOCK.jsonl').open('a') as f:
                f.write(E.json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'timing_rerun':False})+'\n')
        E.clock=offline_clock
    run(Path(sys.argv[1]),'--check-note' in sys.argv,'--from-receipts' in sys.argv)
