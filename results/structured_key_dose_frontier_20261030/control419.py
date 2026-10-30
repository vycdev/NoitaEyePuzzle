from study419 import *
from report419 import render
OLD=ROOT/'results/marathon24_structured_key_late_returns_20261030'

def seal():
    try:os.nice(10)
    except OSError:pass
    clock('Stage0 freeze')
    # Preserve every historical dependency. Exact source files only, no discovery.
    pp=[]
    for name in ['CORE_SEAL.json','SAMPLER_SEAL.json']:
        for p in json.loads((OLD/name).read_text())['pins']:
            assert pin(p['path'])==p,p['path'];pp.append(p)
    local=['common419.py','study419.py','physical419.py','triangle419.py','canonical419.cjs','block_null419.cjs','detector419.cjs','worker419.cjs','report419.py','control419.py','INPUT_CLOSURE.json','keys406.cjs']
    save('CORE_SEAL.json',dict(before_new_draw=True,pins=pp+[pin(OUT/p) for p in local]))
    save('PROTOCOL.json',dict(step=419,synthetic_only=True,stage_caps_seconds=[2100,2400,3000,4200,900],total_cap=14400,pilot=dict(n=8,EN=4,FI=4,K0_E8=[.23,.57],joint_min=2,injected397_E8_max=.30,endpoint_paired_bootstrap95_excludes_zero_both_metrics=True,advance=dict(E8_max=.30,S2_max=150,triangle_hits_min=3,paired_arm_minus_null_E8_upper95_below_zero=True),max_advance=3),main=dict(n=32,EN=16,FI=16,bootstrap=2000,E8_max=.227,E8_reference_inside_central95=True,S2=[55,80],triangle_min=25,triangle_conflicts=0,joint_min=10,b_and_four_marginals_inside_central95=True),verdicts=['FRONTIER_HITS_CORNER','FRONTIER_PARTIAL','FRONTIER_MISSES','PILOT_STOP','FAILED_CONTROL'],selection_order='Eligible levels sorted by abs(S2-66)/66 + abs(E8-.227)/.227; arm id tie break. No tuning after pilot.',null_inference='Paired bootstrap of difference of arm and own-null medians; upper95<0 is required. Endpoints use difference of medians with matched whole-group indices.'))

def replay():
    clock('Stage0 before 406 seed replay')
    wanted=['K0','OR10','AP10','SA10'];trials=json.loads((OLD/'PILOT_PROTOCOL.json').read_text())['trials']
    jobs=[dict(id=a,trial=t,stage='pilot',control=False,make_null=True) for t in trials for a in wanted]
    src=GEN/'replay406_jobs.json';dst=GEN/'replay406_packets.jsonl';src.write_text(json.dumps(jobs)+'\n')
    node('worker419.cjs',[src,dst,time.time()+900],GEN/'replay406.log',900)
    qq=rows(dst);ss=[score(q) for q in qq];sp=GEN/'replay406_scores.jsonl';stream(sp,ss)
    expected_q=[q for q in rows(OLD/'generated/pilot_packets.jsonl') if q['id'].removesuffix('_NULL') in wanted]
    expected_s=[q for q in rows(OLD/'generated/pilot_scores.jsonl') if q['id'].removesuffix('_NULL') in wanted]
    # Different requested arm order is permitted; the serialized record bytes must match exactly.
    def indexed_bytes(path):
        return {(q['id'],q['trial']):line for line in Path(path).read_bytes().splitlines() for q in [json.loads(line)] if q['id'].removesuffix('_NULL') in wanted}
    assert indexed_bytes(dst)==indexed_bytes(OLD/'generated/pilot_packets.jsonl'),'packet byte mismatch'
    assert indexed_bytes(sp)==indexed_bytes(OLD/'generated/pilot_scores.jsonl'),'score byte mismatch'
    for q in qq:
        if not q['control']:verify(q)
    z=finalizer(ss,wanted[1:]);old=json.loads((OLD/'PILOT.json').read_text())
    assert all(z['cells'][a]==old['cells'][a] for a in z['cells'])
    save('REPLAY406.json',dict(status='PASS',records=len(qq),groups=len(trials),arms=wanted,serialized_packet_and_score_records_byte_identical=True,pins=[pin(dst),pin(sp)],aggregate_cells_exact=True))

def verdict(cs,arms):
    gg={a:gates(cs[a]) for a in arms}
    hits=[a for a,g in gg.items() if all(g.values())]
    partial=[a for a,g in gg.items() if all(g[k] for k in ['late','S2','triangle','joint','zero_doubles']) and not(g['b'] and g['marginals'])]
    return dict(verdict='FRONTIER_HITS_CORNER' if hits else 'FRONTIER_PARTIAL' if partial else 'FRONTIER_MISSES',escape=hits,partial=partial,gates=gg)

def rehearsal():
    clock('Stage0 before artificial exporter rehearsal')
    z,ss,qs=stage('rehearsal',419090000,2,[],900)
    faults=[]
    for label in ['missing','duplicate','S2','support','key','null_histogram','null_permutation']:
        a,b=copy.deepcopy(qs),copy.deepcopy(ss)
        if label=='missing':a.pop();b.pop()
        elif label=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
        elif label=='S2':b[0]['S2']+=1
        elif label=='support':b[0]['triangle_agreements']+=1
        elif label=='key':a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
        elif label=='null_histogram':a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
        else:a[1]['null_receipt']['P'][0]=a[1]['null_receipt']['P'][1]
        try:validate(a,b,[],balanced(419090000,2))
        except (AssertionError,ValueError,IndexError,KeyError):faults.append(label)
        else:raise AssertionError('accepted '+label)
    fixtures=[]
    for i in range(32):
        for arm in ['K0','OR0']:
            for n in [False,True]:
                s=copy.deepcopy(ss[0]);s.update(id=arm+('_NULL' if n else ''),trial=419080000+i,language='en' if i<16 else 'fi',control=n,doubles=0,triangle_failures=0,closure_status='AT_LEAST')
                s.update(FLOORS);s['hits']={k:True for k in FLOORS};s['joint']=True;s['b']=TARGETS['b']
                s.update({k:TARGETS[k] for k in MARGINALS})
                s['lag_counts']=[0]*64;s['lag_counts'][0]=12 if i<16 else 16;s['lag_counts'][16]=66-s['lag_counts'][0]
                s['S2']=66;s['E8']=s['lag_counts'][0]/66;s['counts']=[sum(s['lag_counts'][a:b]) for a,b in C.EDGES];fixtures.append(s)
    branches={}
    for branch in ['FRONTIER_HITS_CORNER','FRONTIER_PARTIAL','FRONTIER_MISSES','PILOT_STOP','FAILED_CONTROL']:
        f=copy.deepcopy(fixtures)
        for s in f:
            if s['id']=='OR0' and branch=='FRONTIER_PARTIAL':s['F_early']=.3
            if s['id']=='OR0' and branch=='FRONTIER_MISSES':
                s['lag_counts']=[0]*64;s['lag_counts'][0]=30;s['lag_counts'][16]=36;s['E8']=30/66;s['counts']=[sum(s['lag_counts'][a:b]) for a,b in C.EDGES]
        p=GEN/(branch+'_fixture.jsonl');stream(p,f);zz=finalizer(rows(p),['OR0'],True);zz.update(verdict(zz['cells'],['OR0']))
        if branch not in ['PILOT_STOP','FAILED_CONTROL']:assert zz['verdict']==branch
        bb=dict(pilot=z,main=zz,verdict=dict(verdict=branch,reason='Artificial fixture, no scientific credit.',next='No scientific credit.'))
        text=render(bb);assert branch in text and render(json.loads(json.dumps(bb)))==text
        (GEN/(branch+'_report.md')).write_text(text);branches[branch]='PASS'
    doc=render(dict(pilot=z,verdict=dict(verdict='PILOT_STOP',reason='Two artificial groups through full path.',next='No scientific credit.')))
    (GEN/'rehearsal_report.md').write_text(doc)
    save('REHEARSAL.json',dict(status='PASS',artificial_groups=2,full_serialized_export_validator_finalizer_report=True,branches=branches,rejected_faults=faults))
    clock('Stage0 complete')
if __name__=='__main__':seal();replay();rehearsal()
