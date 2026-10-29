from common import *
from physical import verify
from collections import Counter
import re

C=load('counters328',ROOT/'results/canonical_saved_card_census_20261029/counters.py')

def runs(S):
    hist=Counter()
    for i in range(9):
        for j in range(i):
            a,b=S[i],S[j];d=C.lcp(a,b);cur=0
            for t in range(d+1,min(len(a),len(b))):
                if a[t]==b[t]:cur+=1
                elif cur:hist[cur]+=1;cur=0
            if cur:hist[cur]+=1
    return dict(run_histogram=dict(sorted(hist.items())),run13=any(k>=13 for k in hist),Lmax=max(hist,default=0))

def score(q):
    s=C.packet_score(q,q['H']);s.update({k:q[k] for k in ['id','trial','stage','control','language','book']})
    for k,v in zip(C.MARGINAL_NAMES,s.pop('marginals')):s[k]=v
    s.update(runs(q['S']))
    s['mask']=[q['S'][0][t]==q['S'][1][t] for t in range(49)]==[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
    return s

def cell(a):
    n=len(a);items={k:dist([s[k] for s in a],v) for k,v in C.SCALARS.items()}
    items.update({k:dist([s[k] for s in a],v) for k,v in zip(C.MARGINAL_NAMES,C.PUBLISHED)})
    hist=Counter()
    for s in a:hist.update({int(k):v for k,v in s['run_histogram'].items()})
    return dict(n=n,six_floors={k:sum(s['hits'][k] for s in a) for k in C.FLOORS},floor_required=math.ceil(.1*n),doubles=sum(s['doubles'] for s in a),coverage_items=items,coverage_count=sum(x['inside'] for x in items.values()),E8=dist([s['E8'] for s in a]),S2=dist([s['S2'] for s in a]),F_late=items['F_late'],C6=dist([s['C6'] for s in a]),run13=sum(s['run13'] for s in a),mask=sum(s['mask'] for s in a),Lmax=max(s['Lmax'] for s in a),run_histogram=dict(sorted(hist.items())),languages={l:sum(s['language']==l for s in a) for l in ['en','fi']})

def verify_null(q,p):
    S,T,P=q['S'],p['S'],q['null_receipt']['P'];assert sorted(P)==list(range(83))
    for i in range(9):
        assert Counter(S[i])==Counter(T[i]) and S[i][:C.OPEN[i]+1]==T[i][:C.OPEN[i]+1]
        assert all(a!=b for a,b in zip(S[i],S[i][1:]))
    for h in p['H']:
        for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:
            assert S[i][start:start+h['length']]==[P[a] for a in T[i][start:start+h['length']]]

def independent(q,s):
    z=C.independent_returns(q['S']);assert z['lag_counts']==s['lag_counts'] and z['opportunities']==s['opportunities']
    for k,v in zip(C.MARGINAL_NAMES,z['marginals']):
        assert v is None and s[k] is None or v==s[k] or abs(v-s[k])<1e-10
    hist=Counter()
    for i in range(9):
        for j in range(i):
            a,b=q['S'][i],q['S'][j];d=C.lcp(a,b)
            word=''.join(str(int(x==y)) for x,y in zip(a[d+1:],b[d+1:]))
            hist.update(len(m.group()) for m in re.finditer('1+',word))
    assert dict(hist)=={int(k):v for k,v in s['run_histogram'].items()}

def node(jobs,name,seconds):
    src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl')
    src.write_text(json.dumps(jobs)+'\n');assert not dst.exists()
    with (GEN/(name+'.log')).open('x') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=seconds)
    return rows(dst)

def freeze():
    clock('1 before production freeze')
    assert read('TOY_GATE.json')['status']=='PASS'
    names=['PROTOCOL.json','GATES.json','SOURCE_PRIOR.json','THEORY.md','encoders.cjs','worker.cjs','source.cjs','tc109.cjs','block_null.cjs','physical.py','study.py','common.py','TOY_GATE.json','theory_check.cjs','THEORY_FREEZE_AMENDED.json','audit.py','replication.cjs']
    old=read('COPIED_HELPERS.json')
    closure=json.loads((ROOT/'results/marathon20_mergeable_decks_20261029/INPUT_CLOSURE.json').read_text())
    helpers=[pin(z['path']) for z in closure['files'] if '/generated/' not in z['path'] and not z['path'].startswith(str(ROOT/'results/marathon20_mergeable_decks_20261029'))]
    save('STUDY_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_first_packet=True,pins=[pin(OUT/f) for f in names]+read('BOOK_PINS.json')['books']+helpers+[pin(ROOT/'results/canonical_saved_card_census_20261029/counters.py')]))

def pins():
    for z in read('STUDY_SEAL.json')['pins']:assert pin(z['path'])==z,z['path']

def stage(name,base,n,arms):
    pins();start=clock(name+' before draw');trials=balanced(base,n)
    save(name.upper()+'_PROTOCOL.json',dict(trials=trials,arms=arms,n=n,matched_nulls=True,study_seal=pin(OUT/'STUDY_SEAL.json')))
    qs=node([dict(id=a,trial=t,stage=name,control=False,make_null=True) for t in trials for a in arms],name,min(5000,12600-start-600))
    ss=[score(q) for q in qs];p=GEN/(name+'_scores.jsonl')
    with p.open('x') as f:
        for s in ss:f.write(json.dumps(clean(s),separators=(',',':'))+'\n')
    save(name.upper()+'_CLOSED_SEAL.json',dict(closed_before_aggregation=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),pins=[pin(GEN/(name+'_packets.jsonl')),pin(p)]))
    expected={(a+suffix,t) for a in arms for suffix in ['', '_NULL'] for t in trials}
    assert len(ss)==len(expected) and {(s['id'],s['trial']) for s in ss}==expected
    by={(q['id'],q['trial']):q for q in qs};chars=nc=0
    gates=read('GATES.json')['books']
    for q,s in zip(qs,ss):
        independent(q,s)
        if q['control']:verify_null(q,by[q['parent_id'],q['trial']]);nc+=1
        else:
            chars+=verify(q)
            if q['id'] not in ['K0','LF4']:
                other=by['K0',q['trial']];g=gates[q['trial']%9]['gates'][q['id']]
                assert q['key']['actions']==[u if a in g else q['key']['S'] for a,u in enumerate(other['key']['actions'])]
    for t in trials:
        assert len({by[a,t]['source_hash'] for a in arms})==len({by[a,t]['base_key_hash'] for a in arms})==1
        assert by['LF4',t]['key']['actions']==by['K0',t]['key']['actions']
    cells={a:cell([s for s in ss if s['id']==a]) for a in dict.fromkeys(s['id'] for s in ss)}
    save(name.upper()+'.json',dict(status='PASS',cells=cells))
    save(name.upper()+'_VALIDATION.json',dict(status='PASS',original_packets=len(qs)-nc,null_packets=nc,physical_characters=chars,return_and_run_audits=len(qs),runtime_reads=json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text()),seconds=clock(name+' checkpoint')-start))
    return cells,ss

def selection(cs):
    candidates=[a for a in ARMS if a not in ['K0','LF4']];tests={}
    for a in candidates:
        z=cs[a];tests[a]=dict(floors=min(z['six_floors'].values())>=2,coverage=z['coverage_count']>=8,S2=z['S2']['median']<=132,runs=z['run13']>=2,null=cs[a+'_NULL']['run13']<=1,doubles=z['doubles']==0)
    eligible=[a for a,t in tests.items() if all(t.values())]
    selected=sorted(eligible,key=lambda a:(-cs[a]['run13'],-cs[a]['coverage_count'],cs[a]['S2']['median'],ARMS.index(a)))[:1]
    frontier=[]
    for a in ARMS:
        x=cs[a];v=(x['run13'],x['coverage_count'],-x['S2']['median'])
        dominated=[]
        for b in ARMS:
            y=cs[b];w=(y['run13'],y['coverage_count'],-y['S2']['median'])
            if all(j>=i for i,j in zip(v,w)) and any(j>i for i,j in zip(v,w)):dominated.append(b)
        frontier.append(dict(id=a,run13=x['run13'],coverage=x['coverage_count'],S2=x['S2']['median'],pareto=not dominated,dominated_by=dominated))
    save('SELECTION.json',dict(eligible=eligible,selected=selected,tests=tests,screen_closed=pin(OUT/'SCREEN_CLOSED_SEAL.json')))
    save('FRONTIER.json',dict(dimensions=['maximize packet13 count','maximize card coverage','minimize medianS2'],rows=frontier,scope='Descriptive finite16-group frontier; empirical coverage can change nonmonotonically with sample extrema. No continuum/universal impossibility claim.'))
    return selected

def paired(ss,a,b):
    by={(s['id'],s['trial']):s for s in ss};ds=[int(s['run13'])-int(by[b,s['trial']]['run13']) for s in ss if s['id']==a]
    return sign(ds)

def finalizer(ss,selected):
    # This exact function is rehearsed after serialized pilot reload, then sealed.
    ss=json.loads(json.dumps(clean(ss),allow_nan=False))
    cs={a:cell([s for s in ss if s['id']==a]) for a in dict.fromkeys(s['id'] for s in ss)}
    tests={r:paired(ss,selected,r) for r in ['LF4','K0']}
    for r,p in zip(['LF4','K0'],holm([tests[r]['p'] for r in ['LF4','K0']])):tests[r]['Holm_p']=p
    z=cs[selected];secondary=dict(floors=min(z['six_floors'].values())>=math.ceil(.1*z['n']),coverage=z['coverage_count']>=8,S2=z['S2']['median']<=132,doubles=z['doubles']==0,null=z['run13']>cs[selected+'_NULL']['run13'])
    return dict(cells=cs,tests=tests,secondary=secondary,pass_main=all(t['Holm_p']<.01 for t in tests.values()) and all(secondary.values()))

def power(ss,a):
    by={(s['id'],s['trial']):s for s in ss};p=m=t=0
    for s in ss:
        if s['id']!=a:continue
        d=int(s['run13'])-int(by['LF4',s['trial']]['run13']);p+=d>0;m+=d<0;t+=d==0
    n=p+m+t;den=n**64;num=0
    for w in range(65):
        for l in range(65-w):
            d=w+l
            tail=sum(math.comb(d,j) for j in range(w,d+1))
            if Fraction(tail,2**d)>=Fraction(1,200):continue
            num+=math.comb(64,w)*math.comb(64-w,l)*p**w*m**l*t**(64-w-l)
    pow=Fraction(num,den);ok=pow>=Fraction(4,5) and p>m
    save('POWER.json',dict(status='PASS' if ok else 'STOP',n_pilot=n,arm_only=p,LF4_only=m,ties=t,main_n=64,paired_raw_alpha=.005,planned_Holm_alpha=.01,minimum_power=.8,exact_projected_power_numerator=str(pow.numerator),exact_projected_power_denominator=str(pow.denominator),exact_projected_power=float(pow),scope='Exact plug-in multinomial projection of pilot whole-packet paired outcomes. Does not remove pilot-rate estimation uncertainty.'))
    return ok

def run():
    try:os.nice(10)
    except OSError:pass
    if not (OUT/'STUDY_SEAL.json').exists():freeze()
    cs,ss=stage('screen',328000000,16,ARMS)
    clock('2 before selection/frontier');selected=selection(cs);clock('2 selection/frontier checkpoint')
    if not selected:
        save('VERDICT.json',dict(status='FRONTIER',reason='No arm meets all frozen screen criteria.',pilot='NOT RUN: binding selection rule.',main='NOT RUN: binding selection rule.',no_readable_output=True));return
    a=selected[0];arms=[a,'LF4','K0'];cs,ss=stage('pilot',328050000,16,arms)
    clock('3 before pilot power/finalizer rehearsal')
    real=finalizer(ss,a);serialized=rows(GEN/'pilot_scores.jsonl');again=finalizer(serialized,a)
    assert clean(real)==clean(again)
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',real_serialized_pilot=True,json_roundtrip=True,identical_finalizer_output=True,result=real))
    if not power(ss,a):
        save('VERDICT.json',dict(status='FRONTIER',selected=a,reason='Selected screen arm fails frozen fresh-pilot64-group power gate.',main='NOT RUN: binding power rule.',no_readable_output=True));clock('3 pilot stop checkpoint');return
    pins();save('MAIN_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),selected=a,main_n=64,start=328100000,before_main_draw=True,pins=[pin(OUT/f) for f in ['STUDY_SEAL.json','PROTOCOL.json','SELECTION.json','POWER.json','FINALIZER_REHEARSAL.json','study.py']]))
    clock('3 pilot/main-seal checkpoint');cs,ss=stage('main',328100000,64,arms)
    z=finalizer(rows(GEN/'main_scores.jsonl'),a);save('MAIN_FINALIZED.json',z)
    save('VERDICT.json',dict(status='SWEET_SPOT' if z['pass_main'] else 'FRONTIER',selected=a,tests=z['tests'],secondary=z['secondary'],no_readable_output=True))
    clock('3 main checkpoint')

if __name__=='__main__':run()
