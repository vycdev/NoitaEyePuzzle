"""Serial experiment controller and canonical independent replay."""
from common554 import *
import collections, importlib.util, statistics, subprocess, sys, itertools
import counter554 as C
OLD=ROOT/'results/prime_degree_group_registers_20261030'
def load_old():
    spec=importlib.util.spec_from_file_location('golden172',OLD/'counters.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def node(mode):
    left=clock(mode+'_generation_before')
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker554.cjs'),mode],check=True,cwd=ROOT,env=env(),timeout=min(left-180,1800))
    clock(mode+'_generation_checkpoint')
def seal(name):
    files=[p for p in D.iterdir() if p.suffix in ('.py','.cjs','.md','.json') and p.name not in ('PILOT_FREEZE.json','MAIN_FREEZE.json','PILOT_GATE.json','PILOT_SUMMARY.json','MAIN_SUMMARY.json','VERDICT.json','CONTROLS.json','DELIVERY.json','MANIFEST.json','INPUTS.json')]
    inputs=json.loads((D/'INPUTS.json').read_text())
    save(name,dict(files=[pin(p) for p in sorted(files)],inputs=inputs['files']))
def checkseal(name):
    z=json.loads((D/name).read_text())
    for item in z['files']+z['inputs']:assert canonical(pin(ROOT/item['path']))==canonical(item),item['path']
def init():
    clock('stage1_controls_before')
    golden=load_old();fixtures=C.fixtures();checks=[]
    for q in fixtures:
        want=q['got'];got=golden.structure_count(q['S'],q['H'])
        assert canonical(got)==canonical(want),(q['name'],got,want)
        checks.append(dict(name=q['name'],expected=q['expected'],observed={k:want[k] for k in q['expected']}))
    proto=json.loads((D/'PROTOCOL.json').read_text());assert canonical(proto['floor_thresholds'])==canonical(C.FLOORS)
    closure=json.loads((OLD/'PIPELINE_INPUT_CLOSURE.json').read_text())['files'];paths={ROOT/x['path'] for x in closure}
    paths.update(OLD/x for x in ('source.cjs','tc109.cjs','core.cjs','k0.cjs','encoders.cjs','detector.cjs','CELLS.json','counters.py','physical.py','PIPELINE_INPUT_CLOSURE.json','BOOKS.json'))
    books=json.loads((OLD/'BOOKS.json').read_text());raw=[]
    for b in books:
        got=pin(ROOT/b['source_pin']['path']);assert canonical(got)==canonical(b['source_pin']);raw.append(dict(book=b['book'],language=b['language'],pin=got));paths.add(ROOT/got['path'])
    save('INPUTS.json',dict(files=[pin(p) for p in sorted(paths)],books=raw,scope='exact named public corpora and historical code; no Eye data'))
    save('COUNTER_CONTROLS.json',dict(status='PASS',cases=checks,fixture_payloads_in='counter554.py:fixtures',reference='independent comparison against frozen172 counter; manually specified values were written before execution'))
    clock('stage1_controls_checkpoint')
    node('prepare');node('rank')
    # Replay the optimized formula on a second arithmetic implementation.
    from theory554 import relative,nc,mul
    cells=json.loads((D/'CELLS.json').read_text());cal=[json.loads(line) for line in (G/'calibration.jsonl').read_text().splitlines()]
    rr=json.loads((G/'ranking_rows.json').read_text());chosen=json.loads((D/'RANKING.json').read_text())['selected'];replayed=0
    for arm in chosen+['D83_majority']:
        rows=next(r['rows'] for r in rr if r['id']==arm)
        for q,want in zip(cal,rows):
            k=next(k for k in cells if k['id']==arm and k['A']==(27 if q['book']<3 else 30));H=list(zip(k['alpha'],k['beta']));hits=[0]*64;B=0
            assert nc(H)==k['N_update']
            for a,b in itertools.combinations(q['pt'],2):
                f=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)
                u,lb=relative(k['read'],H,a[f:f+65],b[f:f+65],83)
                for t,v in enumerate(u[1:]):hits[t]+=v
                B+=sum(lb[1:33])
            got=dict(S2=sum(hits[:32]),lag_counts=hits,collision_lower_bound=B)
            assert canonical(got)==canonical({a:want[a] for a in got})
            replayed+=1
    # Audit legality, true update generated group and abstract counts independently.
    cellchecks=[]
    for k in cells:
        H=list(zip(k['alpha'],k['beta']));seen={(1,0)};todo=[(1,0)]
        for h in todo:
            for j in H:
                t=mul(h,j,83)
                if t not in seen:seen.add(t);todo.append(t)
        assert len(seen)==k['generated_order'] and nc(H)==k['N_update']
        assert len(set(k['read']))==k['A']
        assert all((k['alpha'][a]*b+k['beta'][a])%83!=k['read'][a] for a in range(k['A']) for b in k['read'])
        cellchecks.append(dict(id=k['id'],A=k['A'],generated_order=len(seen),N_update=nc(H),collision_unequal_pairs=sum(h==j for h,j in itertools.combinations(H,2))))
    save('CONTROLS.json',dict(status='PASS',calibration_formula_replays=replayed,cells=cellchecks,counter_cases=len(fixtures),theory='THEORY_CHECKS.json',canonical_comparisons=True))
    save('STAGE1_CHECKPOINT.json',dict(status='PASS',selected=chosen,predictions=json.loads((D/'RANKING.json').read_text())['predictions'],note='finite menu only; zero-collision collision-bound frontier; no universal natural-source bound'))
    seal('PILOT_FREEZE.json');clock('stage1_checkpoint')
def physical(q):
    k=q['key'];out=[]
    if q['id']=='K0':
        # Inverse-location deck replay, distinct from forward pull-array codec.
        def inverse(p):return [p.index(i) for i in range(83)]
        initial=inverse(k['deck']);steps=[inverse(p) for p in k['actions']];spare=min(set(range(83))-set(k['read']))
        for pt,seq in zip(q['pt'],q['S']):
            pos=initial[:];last=None;decoded=[];encoded=[]
            for a,c in zip(pt,seq):
                effective=pos[:]
                if last is not None and pos[last] in k['read']:
                    other=pos.index(spare);effective[last],effective[other]=effective[other],effective[last]
                decoded.append(k['read'].index(effective[c]));encoded.append(effective.index(k['read'][a]));pos=[steps[a][i] for i in pos];last=c
            assert canonical(decoded)==canonical(pt) and canonical(encoded)==canonical(seq)
    else:
        steps=[[(k['alpha'][a]*i+k['beta'][a])%83 for i in range(83)] for a in range(k['A'])]
        for pt,seq in zip(q['pt'],q['S']):
            deck=[k['D'][(k['initial'][0]*i+k['initial'][1])%83] for i in range(83)];decoded=[];encoded=[]
            for a,c in zip(pt,seq):
                bank=[deck[r] for r in k['read']];decoded.append(bank.index(c));encoded.append(bank[a]);deck=[deck[i] for i in steps[a]]
            assert canonical(decoded)==canonical(pt) and canonical(encoded)==canonical(seq)
    return sum(map(len,q['S']))
def summarize(rows):
    out={}
    for arm in dict.fromkeys(r['id'] for r in rows):
        rs=[r for r in rows if r['id']==arm];z=dict(n=len(rs),joint_count=sum(r['joint'] for r in rs),corner_count=sum(r['corner'] for r in rs),floor_hits={k:sum(r['hits'][k] for r in rs) for k in C.FLOORS},doubles=sum(r['doubles'] for r in rs))
        for k in ('S2','E8','occupancy_1_4','occupancy_5_8','noncommuting','triangle_agreements'):
            vs=[r[k] for r in rs if r[k] is not None];z[k]=dict(mean=statistics.mean(vs),median=statistics.median(vs),min=min(vs),max=max(vs)) if vs else None
        z['by_book']={str(b):dict(n=sum(r['book']==b for r in rs),joint=sum(r['joint'] for r in rs if r['book']==b),corners=sum(r['corner'] for r in rs if r['book']==b),S2_mean=statistics.mean(r['S2'] for r in rs if r['book']==b)) for b in sorted({r['book'] for r in rs})}
        out[arm]=z
    return out
def stage(name):
    clock('stage2_before' if name=='pilot' else 'stage3_before');checkseal('PILOT_FREEZE.json' if name=='pilot' else 'MAIN_FREEZE.json');node(name)
    golden=load_old();rows=[];characters=0;fcomparisons=0
    with (G/(name+'_scores.jsonl')).open('x') as dst:
        for line in (G/(name+'_packets.jsonl')).read_text().splitlines():
            q=json.loads(line);characters+=physical(q);got=C.score(q);ref=golden.structure_count(q['S'],q['H'])
            assert canonical({k:got[k] for k in ref})==canonical(ref),(q['id'],q['trial'],'floor mismatch')
            lag=golden.lag_count(q['S']);assert canonical(got['lag_counts'])==canonical(lag['lag_counts'])
            assert canonical(got['opportunities'])==canonical(lag['opportunities'])
            assert got['doubles']==0 and sum(got['opportunities'][:32])==1152
            assert all(r['closure_status']!='UNKNOWN' for r in [got])
            if q['formula']:
                assert canonical(got['lag_counts'])==canonical(q['formula']['lag_counts'])
                assert got['S2']>=q['formula']['collision_lower_bound'];fcomparisons+=1
            row={**{k:q[k] for k in ('id','trial','rep','book','stage','book_name')},**got};rows.append(row);dst.write(canonical(row)+'\n')
    summary=summarize(rows);save(name.upper()+'_SUMMARY.json',summary)
    save(name.upper()+'_REPLAY.json',dict(status='PASS',packets=len(rows),physical_characters=characters,full_formula_curve_comparisons=fcomparisons,canonical_floor_and_lag_comparisons=len(rows),files=[pin(G/(name+x)) for x in ('_packets.jsonl','_scores.jsonl','_IO.json')]))
    if name=='pilot':
        rank=json.loads((D/'RANKING.json').read_text());tests=[]
        for arm in rank['selected']+['D83_majority']:
            blocks=[statistics.mean(r['S2'] for r in rows if r['id']==arm and r['rep']==rep) for rep in range(8)]
            predicted=next(r['mean'] for r in rank['predictions'] if r['id']==arm)
            tests.append(dict(id=arm,predicted=predicted,block_means=blocks,interval=[min(blocks),max(blocks)],inside=min(blocks)<=predicted<=max(blocks)))
        ok=sum(t['inside'] for t in tests)>=3
        save('PILOT_GATE.json',dict(status='PASS' if ok else 'FORMULA_MISMATCH',matched=sum(t['inside'] for t in tests),required=3,tests=tests,interval='8 whole source-block means; each block has9 independent book-specific groups'))
        clock('stage2_checkpoint')
        if ok:seal('MAIN_FREEZE.json')
    else:
        rank=json.loads((D/'RANKING.json').read_text());candidate=any(summary[a]['corner_count']>=8 for a in rank['selected'])
        verdict='D83_FRONTIER_CANDIDATE' if candidate else 'NONE'
        proto=json.loads((D/'PROTOCOL.json').read_text());save('VERDICT.json',dict(verdict=verdict,weight_changes=proto['weights'][verdict],bound='E S2>=B>=0; no universal positive bound from update noncommutation alone',global_natural_source_exclusion_proved=False,readable_text=False,synthetic_only=True))
        clock('stage3_checkpoint')
    print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='init':init()
    elif mode=='pilot':stage(mode)
    elif mode=='main':
        assert json.loads((D/'PILOT_GATE.json').read_text())['status']=='PASS';stage(mode)
    else:raise ValueError(mode)
