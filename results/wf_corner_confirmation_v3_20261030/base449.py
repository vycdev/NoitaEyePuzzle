"""Step449 synthetic confirmation. One serial worker; all writes task-local."""
from experiment437 import *
import csv
try: os.nice(10)
except OSError: pass
HIST=ROOT/'results/marathon26_return_timing_20261030'
ARMS=['WF11','WF00','WF10','WFD11','OR0']
CARD=dict(C.SCALARS,**dict(zip(C.MARGINAL_NAMES,C.PUBLISHED)))

def stageclock(name):return clock(name)
def checked(qs,ss,arms,trials):
    z=validate(qs,ss,arms,trials)
    for q,s in zip(qs,ss):
        assert s['S2']==sum(s['lag_counts'][:32])
        if not q['control']:
            assert hashlib.sha256(json.dumps(q['key'],separators=(',',':')).encode()).hexdigest()==q['key_hash']
        assert all(x!=y for seq in q['S'] for x,y in zip(seq,seq[1:]))
    return z

def scored(q,legacy=False):
    s=score(q);s['hazard']=anatomy(q['S']);w=s['hazard']
    e=sum(w['first'][:4])/sum(w['risk'][:4]) if sum(w['risk'][:4]) else None
    l=sum(w['first'][4:8])/sum(w['risk'][4:8]) if sum(w['risk'][4:8]) else None
    s['h14']=e;s['h58']=l;s['hazard_ratio']=e/l if e is not None and l else None
    if not q['control']:
        k=q['key'];s['distinct_actions']=len(set(map(tuple,k['actions'])));s['alphabet']=len(k['read'])
        s['equal_token_returns']=0;s['equal_token_opportunities']=0
        for i,j in itertools.combinations(range(9),2):
            d=C.lcp(q['S'][i],q['S'][j])
            for lag in range(1,33):
                t=d+lag
                if q['pt'][i][t]==q['pt'][j][t]:s['equal_token_opportunities']+=1;s['equal_token_returns']+=q['S'][i][t]==q['S'][j][t]
    if not legacy:
        s.update(C.scalar_count(q['S'],q['H']))
        if not q['control']:
            f=0
            for i,j in itertools.combinations(range(9),2):
                d=C.lcp(q['pt'][i],q['pt'][j]);a=q['pt'][i][d];b=q['pt'][j][d]
                f+=q['key']['actions'][a]==q['key']['actions'][b]
            s['fork_identical_actions']=f;s['fork_pairs']=36
    return clean(s)

def export(name,trials,arms,seconds=600,legacy=False):
    begin=clock(name+' before exporter');jobs=[dict(id=a,trial=t,stage='pilot' if legacy else name,control=False,make_null=True) for t in trials for a in ['K0']+arms]
    src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');assert not dst.exists()
    e=env();e['EDIT_NAMESPACE']='437000000' if legacy else '449000000'
    worker='worker437.cjs' if legacy else 'worker449.cjs'
    with (GEN/(name+'.log')).open('w') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/worker),str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=e,stdout=f,stderr=f,timeout=seconds,check=True)
    qs=rows(dst);ss=[scored(q,legacy) for q in qs];sp=GEN/(name+'_scores.jsonl');stream(sp,ss)
    val=checked(qs,ss,arms,trials);save(name.upper()+'_VALIDATION.json',val)
    save(name.upper()+'_SEAL.json',dict(pins=[pin(dst),pin(sp)],seconds=clock(name+' complete')-begin))
    return qs,ss

def summarize_rows(ss,arms):
    trials=sorted({s['trial'] for s in ss});finalizer(ss,arms,False)
    cs={a:cell([s for s in ss if s['id']==a]) for a in [a+s for a in ['K0']+arms for s in ('','_NULL')]}
    for a,c in cs.items():
        rr=[s for s in ss if s['id']==a]
        for k in CARD:
            vv=[s[k] for s in rr];c[k]=dict(median=statistics.median(vv) if all(v is not None for v in vv) else None,central95=nearest95(vv),missing=sum(v is None for v in vv))
        c['joint_rate']=c['joint']/c['n']
    return dict(cells=cs,n=len(trials))

def criteria(c,k):
    return dict(E8_median=c['E8']['median'] is not None and c['E8']['median']<=.227,E8_contains=contains(c['E8']['central95'],.227),S2=55<=c['S2']['median']<=80,triangle=c['triangle_agreements']['median']>=25 and c['triangle_conflicts']==0,joint=c['joint_rate']>=k['joint_rate']-.15)

def placement(c):return {k:c[k]['missing']==0 and contains(c[k]['central95'],v) for k,v in CARD.items()}

def decide449(z,controls,null_rate,original_rate,paired=None):
    c=z['cells']['WF11'];k=z['cells']['K0'];g=criteria(c,k);p=placement(c)
    # A rate of zero in both arms is not evidence that nulls reach a corner.
    if not all(controls.values()):v='FAILED_CONTROL'
    elif null_rate>0 and null_rate>=original_rate:v='NULL_REACHES'
    elif all(g.values()):v='CORNER'
    elif [x for x,b in g.items() if not b]==['E8_median'] and contains(c['S2']['central95'],66) and all(p.values()):v='EYE_CONSISTENT'
    elif c['E8']['median'] is not None and (c['E8']['median']>=.30 or c['S2']['median']>80):v='SHRINK'
    else:v='PARTIAL'
    qual='NONE'
    if paired is not None and v in ['CORNER','EYE_CONSISTENT','PARTIAL']:
        if paired['E8']['estimate']>=.08 or paired['S2']['estimate']>=40:qual='IDENTICAL_ACTION_ARTEFACT'
    return dict(verdict=v,qualifier=qual,criteria=g,failed_criteria=[x for x,b in g.items() if not b],card_v5=p,card_v5_pass=all(p.values()),controls=controls,original_main_resample_pass_rate=original_rate,null_main_resample_pass_rate=null_rate,paired_distinct_action=paired,readability_search=False)

def stage0():
    begin=clock('Stage0 start')
    trials=json.loads((HIST/'PILOT_PROTOCOL.json').read_text())['trials'];arms=['WF00','WF11']
    qs,ss=export('replay437',trials,arms,900,True)
    selected=lambda p:{(q['id'],q['trial']):line for line in p.read_bytes().splitlines() for q in [json.loads(line)] if q['id'] in ['K0','K0_NULL','WF00','WF00_NULL','WF11','WF11_NULL']}
    assert selected(GEN/'replay437_packets.jsonl')==selected(HIST/'generated/pilot_packets.jsonl'),'packet bytes'
    assert selected(GEN/'replay437_scores.jsonl')==selected(HIST/'generated/pilot_scores.jsonl'),'score bytes'
    base=cell([s for s in ss if s['id']=='WF11']);base['joint_rate']=1
    for k,v in CARD.items():base[k]=dict(median=v,central95=[v-abs(v)*.2-.01,v+abs(v)*.2+.01],missing=0)
    base.update(E8=dict(median=.21,central95=[.18,.28]),S2=dict(median=66,central95=[55,80]),triangle_agreements=dict(median=28,central95=[25,30]),triangle_conflicts=0)
    branches={}
    for v in ['FAILED_CONTROL','NULL_REACHES','CORNER','EYE_CONSISTENT','SHRINK','PARTIAL']:
        c=copy.deepcopy(base);k=copy.deepcopy(base);k['joint_rate']=.5
        controls=dict(injected397=v!='FAILED_CONTROL',K0_E8=True,OR0_minus_K0_S2=True)
        if v=='EYE_CONSISTENT':c['E8']['median']=.25
        if v=='SHRINK':c['E8']['median']=.35
        if v=='PARTIAL':c['S2']=dict(median=54,central95=[40,80])
        inp=dict(z=dict(cells=dict(WF11=c,K0=k)),controls=controls,null_rate=.6 if v=='NULL_REACHES' else 0,original_rate=.5)
        p=GEN/(v+'_fixture.json');p.write_text(json.dumps(inp));out=decide449(**json.loads(p.read_text()));assert out['verdict']==v
        (GEN/(v+'_verdict.json')).write_text(json.dumps(out));branches[v]='PASS'
    inp['z']['cells']['WF11']=copy.deepcopy(base);inp['paired']={'E8':dict(estimate=.08,bootstrap95=[.01,.15]),'S2':dict(estimate=0,bootstrap95=[-1,1])}
    assert decide449(**inp)['qualifier']=='IDENTICAL_ACTION_ARTEFACT';branches['IDENTICAL_ACTION_ARTEFACT']='PASS'
    inp['paired']['E8']['estimate']=.079;inp['paired']['S2']['estimate']=40
    assert decide449(**inp)['qualifier']=='IDENTICAL_ACTION_ARTEFACT';branches['S2_qualifier']='PASS'
    inp['paired']['S2']['estimate']=39.9;assert decide449(**inp)['qualifier']=='NONE';branches['no_qualifier']='PASS'
    # UNKNOWN must fail the closure floor even if its numerical certificate is 69.
    unknown=copy.deepcopy(ss);unknown[0]['closure_status']='UNKNOWN';unknown[0]['hits']['closures']=False;unknown[0]['joint']=False
    finalizer(unknown,arms);branches['UNKNOWN_closure']='PASS'
    faults=[]
    for field in ['S2','support','key','null']:
        for mode in ['missing','duplicate','altered']:
            a,b=copy.deepcopy(qs),copy.deepcopy(ss);label=field+'_'+mode
            if field=='S2':
                if mode=='missing':del b[0]['S2']
                elif mode=='duplicate':a.append(copy.deepcopy(a[0]));b.append(copy.deepcopy(b[0]))
                else:b[0]['S2']+=1
            elif field=='support':
                if mode=='missing':del b[0]['triangle_agreements']
                elif mode=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
                else:b[0]['triangle_agreements']+=1
            elif field=='key':
                if mode=='missing':del a[0]['key']
                elif mode=='duplicate':a[0]['key']['deck'][0]=a[0]['key']['deck'][1]
                else:a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
            else:
                if mode=='missing':a.pop(1);b.pop(1)
                elif mode=='duplicate':a[1]['null_receipt']['P'][0]=a[1]['null_receipt']['P'][1]
                else:a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
            try:checked(a,b,arms,trials)
            except (AssertionError,KeyError,ValueError,IndexError):faults.append(label)
            else:raise AssertionError('accepted '+label)
    save('REHEARSAL.json',dict(status='PASS',groups=8,originals=24,nulls=24,packets_and_scores_byte_identical=True,physical_characters=24*1027,no_doubles=True,branches=branches,rejected_faults=faults,seconds=clock('Stage0 finish')-begin))
    assert clock('Stage0 cap')-begin<=1500

if __name__=='__main__':globals()[sys.argv[1]]()
