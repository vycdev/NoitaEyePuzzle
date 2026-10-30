#!/usr/bin/env python3
"""Post-search reconstruction and independent count/numerical checks. No solve call."""
import sys,json,math,datetime
from pathlib import Path
sys.dont_write_bytecode=True
import experiment as E

def run(destination):
    E.verify();E.clock('before additional delivery reconstruction')
    destination=destination.resolve();assert destination.is_relative_to(E.G) and not destination.exists()
    specs=[(s,20,6,'free') for s in E.MAIN]
    sealed=E.read(E.R/'OUTPUT_SEAL.json');comparison=E.read(E.R/'PAIRED.json')
    rebuilt=E.reconstruct(E.G/'main',destination,specs,sealed,comparison)
    counters=[];sums={a:0.0 for a in E.ARMS};capped={a:0.0 for a in E.ARMS};valid={a:0 for a in E.ARMS};exact={a:0 for a in E.ARMS};ratios=[]
    for seed in E.MAIN:
        p=E.read(destination/'solver'/f'packet_{seed}.json');n=p['n'];a=len(p['reads']);tokens=sum(map(len,p['words']))
        trajectory_rows=sum(max(i for i,x in enumerate(cs) if x==face) for cs in p['cipher'] for face in set(cs))
        row_count=a*n+trajectory_rows
        baseline=E.read(destination/'solver'/f'output_{seed}_baseline.json');variant=E.read(destination/'solver'/f'output_{seed}_variant.json')
        # Independent closed count formula; no dependence on the reduction builder.
        variable_saving=(n-1)*row_count
        clause_saving=(3*n-3)*row_count-(n-1)*tokens
        assert baseline['variables']-variant['variables']==variable_saving
        assert baseline['clauses']-variant['clauses']==clause_saving
        h=[]
        for arm in E.ARMS:
            cnf=destination/'encodings'/f'encoding_{seed}_{arm}.cnf'
            with cnf.open() as f:
                header=f.readline().split();assert header[:2]==['p','cnf']
                lines=0;top=0
                for line in f:
                    literals=list(map(int,line.split()));assert literals[-1]==0
                    assert 0 not in literals[:-1];top=max(top,max(map(abs,literals[:-1]),default=0));lines+=1
            out=E.read(destination/'solver'/f'output_{seed}_{arm}.json')
            assert int(header[2])==out['variables'] and top<=int(header[2]) and lines==int(header[3])==out['clauses']
            h.append(E.digest(cnf))
            sums[arm]+=out['end_to_end_s'];success=out['status']=='SAT';valid[arm]+=success
            capped[arm]+=out['end_to_end_s'] if success else out['cap_s']
            if success:exact[arm]+=out['key']==E.read(destination/'evaluator'/f'answer_{seed}.json')
        assert h[0]!=h[1]
        if baseline['status']==variant['status']=='SAT':ratios.append(baseline['end_to_end_s']/variant['end_to_end_s'])
        counters.append({'seed':seed,'map_rows':a*n,'trajectory_rows':trajectory_rows,'variables_saved':variable_saving,'clauses_saved':clause_saving,'different_serialized_CNFs':True})
    s=comparison['summary']
    for arm in E.ARMS:
        assert s['arms'][arm]['valid']==valid[arm] and s['arms'][arm]['exact_keys']==exact[arm]
        assert math.isclose(s['arms'][arm]['total_e2e_s'],sums[arm],rel_tol=1e-14)
        assert math.isclose(s['arms'][arm]['total_capped_s'],capped[arm],rel_tol=1e-14)
    assert s['solved_pair_ratios']==ratios and s['solved_pair_denominator']==8
    assert math.isclose(s['all_case_capped_ratio'],capped['baseline']/capped['variant'],rel_tol=1e-14)
    note=E.R.parent.parent/'notes'/'CYCLE3_AUXILIARY_ELIMINATION_20261030.md'
    text=note.read_text();block=text.split('<!-- BEGIN VERIFIED NUMERICAL REPORT -->\n')[1].split('<!-- END VERIFIED NUMERICAL REPORT -->')[0]
    assert block==E.table(comparison)
    # Actual report file is tampered in isolated owned storage, then rehashed.
    bad=destination/'tampered_report.md';bad.write_text(text.replace('All-case capped B/V','Wrong-case capped B/V'))
    bad_hash=E.digest(bad);assert bad_hash!=E.digest(note)
    bad_block=bad.read_text().split('<!-- BEGIN VERIFIED NUMERICAL REPORT -->\n')[1].split('<!-- END VERIFIED NUMERICAL REPORT -->')[0]
    assert bad_block!=E.table(comparison)
    result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'destination':str(destination.relative_to(E.R)),'rebuild':rebuilt,'independent_count_formula_and_DIMACS_parse':counters,'independent_timing_status_exact_key_reducer':True,'note_numerical_block_exact':True,'rehashed_note_tamper_rejected':True,'no_scientific_searches_or_output_repairs':True}
    E.dump(E.R/'COMPLETION_AUDIT.json',result);E.clock('additional delivery reconstruction checkpoint');return result
if __name__=='__main__':run(Path(sys.argv[1]))
