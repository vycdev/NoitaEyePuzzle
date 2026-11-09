"""Frozen, sealed synthetic A/B pilot. Never fits an Eye key."""
from rj1224_solver import *
def freeze():
    clock('stage3_freeze');assert read(R/'CONTROLS1224.json')['status']=='PASS'
    spec=dict(utc=utc(),model='TC2 pinned fixed cycle/readers/T0, unknown actions and free83glyph naming; no crib or language objective',source='Frozen public pilot books, corpus slices projected onto all18 literal copy clauses; common reset deck across bodies',plant_seeds=list(range(1224200000,1224200004)),languages=['EN','EN','FI','FI'],null_seed=1224250000,cap_seconds=1800,engines=[pin(ROOT/'scripts/rj1224_baseline.cpp'),pin(ROOT/'scripts/rj1224_joint.cpp'),pin(ROOT/'scripts/rj1224_solver.py'),pin(ROOT/'scripts/rj1224_pilot.py')],binaries=[pin(G/'baseline'),pin(G/'joint')],source_pin=pin(R/'SOURCES1224.json'),selection='First complete exact key only; all outputs and unrun statuses sealed before any answer file is read',success='B >=98% characters on >=3/4, every residual certified by legal-key exact re-encryption, null UNSAT. Models with unique plaintext require exact. No candidate means missing correct count, not zero characters.',schedule=['joint_null','joint_0','baseline_0','joint_1','baseline_1','joint_2','joint_3','baseline_2','baseline_3'],time_rule='Serial one-worker calls; nominal1800s each, parent reserve0.8s; stop own children and new research at hard deadline minus20min. Unstarted calls explicitly NOT_RUN_TIME_LIMIT. Full worst-case16200s exceeds task12600s; deadline takes precedence. Required tail law controls are checked before these potentially long calls.',gate='Only if POWERED: fresh4plants+4nulls frozen before generation,98%+certified equivalence and exact replay, nulls UNSAT, cap max(60,8*slower successful pilot). No gate can authorize the already contradicted all18 literal-copy Eye contract.',Eye_R_calls=0)
    spec['engines'] += [pin(ROOT/p) for p in ('scripts/rj1224_common.py','scripts/rj1224_models.py','scripts/rj1224_law.py','scripts/tc2_1165_models.py','scripts/kc1152_models.py')]
    dump('PILOT_FREEZE1224',spec);checkpoint('stage3 synthetic A B pilot freeze')
def make_null(ct,cs,seed):
    rng=random.Random(seed);bad=[r[:] for r in ct];protected={(c['i'],c['start']+t) for c in cs for t in range(c['length'])}|{(c['j'],c['other_start']+t) for c in cs for t in range(c['length'])}
    protected|={(b,t) for b,row in enumerate(ct) for t in range(min(24,len(row)))}
    changes=0
    for _ in range(10000):
        b=rng.randrange(len(ct));opts=[t for t in range(len(ct[b])) if (b,t) not in protected]
        if len(opts)<2:continue
        s,t=rng.sample(opts,2)
        if bad[b][s]==bad[b][t]:continue
        bad[b][s],bad[b][t]=bad[b][t],bad[b][s]
        if any(x==y for x,y in zip(bad[b],bad[b][1:])):bad[b][s],bad[b][t]=bad[b][t],bad[b][s];continue
        changes+=1
        if changes==24:break
    assert changes==24 and bad!=ct
    assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(ct,bad))
    assert all(bad[b][t]==ct[b][t] for b,t in protected)
    assert extract(bad,cs)==extract(ct,cs)
    return bad,dict(method='24 within-body swaps outside whole copy windows and first24cells; no doubles; exact copy maps/histograms/label support/lengths/openings preserved',swaps=24,changed_cells=sum(x!=y for a,b in zip(ct,bad) for x,y in zip(a,b)),not_preproved_TC_UNSAT=True)
def generate():
    pushed('PILOT_FREEZE1224');f=read(R/'PILOT_FREEZE1224.json')
    for p in f['engines']+f['binaries']:assert pin(ROOT/p['path'])==p
    cs=read(ROOT/'results/marathon109_1222_20261109/ISOTARGET1222.json')['candidates'];packets=[]
    for j,(lang,seed) in enumerate(zip(f['languages'],f['plant_seeds'])):
        pt,recipe=source(lang,'pilot',seed,cs);key=uniform_key(seed+10000);ct=physical(pt,key['T'],key['q'])
        assert trace(pt,key['T'],key['q'])[0]==ct
        ip=G/f'inputs/pilot{j}.json';ap=G/f'answers/pilot{j}.json';write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=pt,T=key['T'],q=key['q'],recipe=recipe));packets.append(dict(language=lang,seed=seed,input=pin(ip),answer_sealed=pin(ap)))
    null,cert=make_null(read(G/'inputs/pilot0.json')['ciphertext'],cs,f['null_seed']);write(G/'inputs/pilotnull.json',dict(ciphertext=null))
    dump('PILOT_INPUT1224',dict(utc=utc(),plants=packets,null=pin(G/'inputs/pilotnull.json'),null_certificate=cert,blinding='Procedural single-executor separation. Answers remain generated/answers; decoder inputs contain only ciphertext, literal-copy coordinates and frozen parameters. Not OS-enforced blinding.'))
    checkpoint('stage3 fresh four plants and matched null sealed')
def run_pilot():
    clock('stage3_pilot_start');pushed('PILOT_FREEZE1224');f=read(R/'PILOT_FREEZE1224.json');cs=read(ROOT/'results/marathon109_1222_20261109/ISOTARGET1222.json')['candidates'];rows=[]
    for name in f['schedule']:
        engine,j=name.rsplit('_',1);tag='pilot_'+name
        if dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=20):
            rows.append(dict(tag=tag,engine=engine,case=j,status='NOT_RUN_TIME_LIMIT',seconds=0,keys=0));continue
        p=read(G/('inputs/pilotnull.json' if j=='null' else f'inputs/pilot{j}.json'))
        o,r=call(tag,p,cs,engine,1800);assert o['status']!='UNSAT' or j=='null','KNOWN_LEGAL_UNSAT_BUILDER_ERROR'
        rows.append(dict(tag=tag,engine=engine,case=j,status=o['status'],seconds=r['seconds'],keys=len(o['keys']),output=r['output'],progress=r['progress']))
        dump('PILOT_PROGRESS1224',dict(utc=utc(),rows=rows));checkpoint('stage3 pilot '+name+' '+o['status'])
    # Seal every output/status first; only then open the planted answers.
    dump('PILOT_SEAL1224',dict(utc=utc(),rows=rows,answer_files_not_yet_read=True));checkpoint('stage3 all available outputs sealed before grading')
    grades=[]
    for row in rows:
        if row['case']=='null':grades.append(row|dict(null_UNSAT=row['status']=='UNSAT'));continue
        truth=read(G/f'answers/pilot{row["case"]}.json');keys=read(ROOT/row['output']['path'])['keys'] if 'output' in row else []
        correct=sum(x==y for a,b in zip(keys[0]['plaintext'],truth['plaintext']) for x,y in zip(a,b)) if keys else None
        grades.append(row|dict(correct_characters=correct,total=1027,success=bool(correct is not None and correct>=1007),equivalence_certified=bool(keys),exact_plaintext=correct==1027))
    good=sum(x.get('success',False) for x in grades if x['engine']=='joint');nullok=any(x.get('null_UNSAT',False) for x in grades)
    powered=good>=3 and nullok
    dump('PILOT1224',dict(utc=utc(),rows=grades,B_successes=good,B_required=3,null_UNSAT=nullok,POWERED=powered,no_readable_Eye_text=True,scope='Caps fail recovery credit and are UNKNOWN for family exclusion. Initial Eye source-contract contradiction is independent of pilot performance.'))
    dump('GATE1224',dict(utc=utc(),status='NOT_RUN_UNPOWERED' if not powered else 'POWERED_REQUIRES_FRESH_GATE_AND_VALID_SOURCE_CONTRACT',plants_attempted=0,nulls_attempted=0,Eye_R_calls=0,request_draft=False))
    checkpoint('stage3 pilot graded and gate disposition')
if __name__=='__main__':globals()[sys.argv[1]]()
