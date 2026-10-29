"""Sealed SG4 single-arm controller. No fresh stage can bypass its prior gate."""
from common import *
import stats,analysis,physical,independent

def verify_seal():
    p=read('protocol.json')
    assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
    for x in p['pins']:assert pin(x['path'])==x,x['path']
    return p

def generate(stage,n):
    p=verify_seal();assert read('CAPABILITY.json')['pass_capability'],'binding capability stop'
    if stage=='main':assert read('PILOT.json')['pass_binding'],'binding pilot stop'
    base=p['streams'][stage];tt=balanced(base,n)
    jobs=[dict(id=arm,trial=t,control=False,stage=stage) for t in tt for arm in ['SG4','TB3']]
    clock(stage+' before fresh generation')
    qs=node('draw',jobs,stage,min(3600,CAP-clock(stage+' before worker budget')-900))
    save(stage.upper()+'_CLOSED_OUTPUT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),packet_pin=pin(GEN/(stage+'_packets.jsonl')),count=len(qs),sealed_before_aggregation=True))
    clock(stage+' generation checkpoint')
    return qs

def validate(qs,ss,stage):
    clock(stage+' before independent validation')
    chars=0;legal=0;scalar=0;structures=0
    trials=list(dict.fromkeys(q['trial'] for q in qs));selected=set(trials[:16]);struct=set(trials[:8])
    for q,s in zip(qs,ss):
        m=physical.Machine(q['key'])
        for pt,ct in zip(q['pt'],q['S']):
            assert m.codec(ct)[0]==pt;assert m.codec(pt,False)[0]==ct;chars+=len(pt)
        k=q['key'];assert len(set(k['deck']))==83 and len(set(k['read']))==len(k['read'])
        if q['id']=='SG4':
            assert len(k['blockF'])==len(k['blockN'])==3
            assert not (set(k['blockF']+k['blockN'])&set(k['read']))
            # Realize every reachable syndrome by enumerating alphabet contexts.
            actions=set()
            for z in range(6):
                for a in range(len(k['read'])):
                    V=list(range(83));perms=m.perms[3]
                    for block,offset in [(k['blockF'],k['offsetF']),(k['blockN'],k['offsetN'])]:
                        perm=perms[(z+offset)%6]
                        for i,site in enumerate(block):V[site]=block[perm[i]]
                    U=[k['actions'][a][p] for p in V]
                    assert all(U[p]!=k['read'][a] for p in k['read']);legal+=1
        if q['trial'] in selected:
            for name,v in independent.measure(q,OPEN).items():
                assert (v is None and s[name] is None) or abs(v-s[name])<1e-8,(name,v,s[name]);scalar+=1
            # Direct pair/position enumeration independent of stats.recount.
            counts=[0]*64;opps=[0]*64
            for i in range(9):
                for j in range(i+1,9):
                    a,b=q['S'][i],q['S'][j];d=independent.lcp(a,b)
                    if d==0 or d==min(len(a),len(b)):continue
                    for pos in range(d+1,min(len(a),len(b),d+65)):
                        lag=pos-d-1;counts[lag]+=a[pos]==b[pos];opps[lag]+=1
            assert counts==s['lag_counts'] and opps==s['opportunities']
            for drop in [False,True]:
                r=s['dropped'] if drop else s
                for name,v in stats.independent_runs(q['S'],drop).items():assert v==r[name]
        if q['trial'] in struct:
            H=independent.detect(q['S'])
            assert json.dumps(H,sort_keys=True)==json.dumps(q['H'],sort_keys=True),'detector discrepancy'
            z=independent.structure(q['S'],H)
            for name,v in z.items():
                if name=='closures':assert min(69,v)==min(69,s[name])
                else:assert v==s[name],(name,v,s[name])
            structures+=1
    by={(q['id'],q['trial']):q for q in qs}
    for t in trials:
        a,b=by['SG4',t],by['TB3',t]
        assert a['pt']==b['pt'] and a['source_hash']==b['source_hash'] and a['base_key_hash']==b['base_key_hash']
        assert a['key']['deck']==b['key']['deck'] and a['key']['read']==b['key']['read']
        assert a['key']['F']==b['key']['regionF'] and a['key']['N']==b['key']['regionN']
    # Exact8 paired seed replays, disjoint from mechanical and no resampling.
    jobs=[dict(id=arm,trial=t,control=False,stage=stage) for t in trials[:8] for arm in ['SG4','TB3']]
    replay=node('draw',jobs,stage+'_seed_replay',600)
    for q in replay:assert q==by[q['id'],q['trial']]
    z=dict(status='PASS',pairs=len(trials),packets=len(qs),physical_roundtrip_characters_per_direction=chars,full_legal_context_reader_checks=legal,independent_scalar_pairs=len(selected),independent_scalar_cells=scalar,independent64lag_opportunity_pairs=len(selected),independent_detector_and_structure_pairs=len(struct),independent_detector_and_structure_packets=structures,seed_replayed_pairs=8,source_base_key_shared=True,no_adjacent_doubles=all(s['doubles']==0 for s in ss))
    save(stage.upper()+'_VALIDATION.json',z);clock(stage+' validation checkpoint PASS');return z

def execute_stage(stage,n):
    qs=generate(stage,n);clock(stage+' before scoring')
    ss=[stats.score(q) for q in qs]
    (GEN/(stage+'_scores.jsonl')).write_text(''.join(json.dumps(clean(s))+'\n' for s in ss))
    v=validate(qs,ss,stage);result=analysis.stage(ss);save(stage.upper()+'.json',result)
    clock(stage+' scored decision checkpoint '+str(result['pass_binding']))
    return ss,result,v

def main():
    p=verify_seal();cap=read('CAPABILITY.json');pil=None;main_result=None;scores=[];validation=[]
    clock('Stage3 before binding capability routing')
    if cap['pass_capability']:
        scores,pil,v=execute_stage('pilot',cap['pilot_n']);validation.append(v)
    clock('Stage3 pilot checkpoint '+('COMPLETE' if pil else 'NOT_RUN capability stop'))
    clock('Stage4 before conditional main')
    if pil and pil['pass_binding']:
        ss,main_result,v=execute_stage('main',p['main_n']);scores+=ss;validation.append(v)
    clock('Stage4 main checkpoint '+('COMPLETE' if main_result else 'NOT_RUN binding stop'))
    v=dict(status='PASS',fresh_pairs=len({s['trial'] for s in scores}),fresh_packets=len(scores),stages=validation,mechanical=read('RUNTIME.json'),preparation=read('PREPARATION.json')['status'],scientific_protocol_pins_unchanged=True,Eye_input_access=False,readable_Eye_output=False)
    d=analysis.finalize(OUT,ROOT/'notes/SG4_CONTEXT_GATE_TEST_20261029.md',cap,pil,main_result,v,scores)
    clock('Stage5 report and decision checkpoint '+d['label'])
    return d

if __name__=='__main__':main()
