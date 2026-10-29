"""Step198 saved-only preservation census. Standard library, one serial worker.

Read only explicitly listed synthetic packet files; no producers or source draws.
Forward predictions use label->site coordinates and supplied saved keys/plaintext.
Stored ciphertext is used only by the independent equality-kernel measurement.
"""
import os
for _k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k]='1'
import sys
sys.dont_write_bytecode=True
import collections
import datetime as dt
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import statistics
import time

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
START=json.loads((OUT/'START.json').read_text())

def dump(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')

def clock(stage):
    utc=dt.datetime.now(dt.timezone.utc)
    elapsed=max((utc-dt.datetime.fromisoformat(START['start_utc'].replace('Z','+00:00'))).total_seconds(),time.monotonic()-START['start_monotonic'])
    x=dict(stage=stage,utc=utc.isoformat(),charged_seconds=elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
    print(json.dumps(x),flush=True)
    assert elapsed<START['hard_cap_seconds'],'hard time limit'

def lane(n,rel):
    return Path('/Users/vycdev/code/NoitaEyePuzzle'+('' if n==1 else '-lane'+str(n)))/rel

SPECS=[
    ('TC_BE3',2,'tc_late_onset','confirm','TB3',True,0),
    ('Q4',2,'marathon13','screen','Q4',True,0),
    ('TS4',2,'marathon13','confirm','TS4',True,4),
    ('QM8',2,'quarantine_amplitude_dial','confirm','QM8',True,0),
    ('SD',13,'marathon11_sd_mw_er_screen','pilot','SD',False,None),
    ('MW',13,'marathon11_sd_mw_er_screen','pilot','MW',False,None),
    ('ER',13,'marathon11_sd_mw_er_screen','pilot','ER',False,None),
    ('CR',6,'cr_pq_finite_memory_screen','pilot','CR',False,None),
    ('PQ',6,'cr_pq_finite_memory_screen','pilot','PQ',False,None),
]

def pin(p):
    b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def prepare():
    clock('stage2_prepare_before')
    paths=sorted({lane(n,f'results/{name}_20261029/generated/{phase}_packets.jsonl')for _,n,name,phase,_,_,_ in SPECS})
    pins=[pin(p)for p in paths]
    selector=[]
    for title,n,name,phase,id_,pred,burn in SPECS:
        p=lane(n,f'results/{name}_20261029/generated/{phase}_packets.jsonl')
        candidates=[json.loads(s)for s in p.open()]
        candidates=[q for q in candidates if q['id']==id_ and not q.get('control',False)]
        selected=[]
        for lang in ('en','fi'):
            selected.extend(sorted((q for q in candidates if q['language']==lang),key=lambda q:q['trial'])[:16])
        assert len(selected)==32
        selector.append(dict(mechanism=title,path=str(p),id=id_,phase=phase,n=32,trials=[q['trial']for q in selected],languages=dict(collections.Counter(q['language']for q in selected)),prediction=pred,burn_in=burn))
    dump('INPUTS.json',pins)
    dump('SELECTOR.json',selector)
    dump('PROTOCOL.json',dict(scope='Saved synthetic data only; retrospective mechanism selection, no held-out population accuracy claim',selector='First16 EN and first16 FI by trial in each named original cohort; no replacements',mechanisms=9,packets=288,predictions='Four fixed/right-action or synchronized-frame laws retain structure; five moving-bank/restoration laws lose at least one structure floor. This is a prior-conditional prediction, not necessity for floors.',structure='Unchanged step172 counter on saved canonical detector hits; cohort floor ceil(.1n)=4 per item; closure UNKNOWN earns no hit.',lengths='All maximal exactly equal supplied-plaintext runs of length>=24, after each body longest-prefix cut. All body pairs and offsets. Compare from start and after declared burn-in. End-of-run right censoring retained.',prediction_method='Independent label-to-site forward machine using saved keys and plaintext; partial-injection live-state automaton. Store prediction before measuring stored ciphertext.',tolerance='Zero characters for exact conditional predictions; no fitted parameter tolerance. Independent no-double approximation is diagnostic; report errors without accepting it as a universal rate.',capability='Deterministic small invariant/failing machines, exhaustive equality-kernel checks; no stochastic draws',theory_sha256=pin(OUT/'theory.md')['sha256'],code_sha256=pin(Path(__file__))['sha256']))
    clock('stage2_prepare_after')

def inv(v):
    u=[0]*len(v)
    for i,x in enumerate(v):u[x]=i
    return u

def randomwords(seed):
    s=seed&0xffffffff
    while True:
        s=(s+0x6d2b79f5)&0xffffffff
        z=((s^(s>>15))*(s|1))&0xffffffff
        z^=(z+((z^(z>>7))*(z|61)&0xffffffff))&0xffffffff
        yield (z^(z>>14))&0xffffffff

def forward(k,word):
    id_=k.get('id','TC_BE3');base=k.get('base',k);n=len(base['deck'])
    pos=inv(base['deck']);clockpos=pos[:];read=base['read'];A=len(read)
    ui=[inv(u)for u in base['actions']];si=inv(base['S'])
    ti=[inv(u)for u in k.get('T',[])];hist=[];slots=[None]*16;leases={};states=[0,0]if id_=='SD'else [0,0,0];prev=None
    outputs=[];banks=[];decks=[];guards=0
    def exchange(P,x,y):
        a=P.index(x);b=P.index(y);P[a],P[b]=y,x
    for t,a in enumerate(word):
        sites=read[:]
        if id_=='TS4':
            for v in hist:sites=[k['fast'][v][p]for p in sites]
        if id_ in ('SD','MW'):
            h=states[t%2]if id_=='SD'else ((states[0]&states[1])|(states[0]&states[2])|(states[1]&states[2]))
            order=base['deck'][:];r=randomwords(h^k['salt']^(((t+1)*2654435761)&0xffffffff))
            for j in range(n-1,0,-1):
                z=next(r)*(j+1)//4294967296;order[j],order[z]=order[z],order[j]
            bank=[v for v in order if v!=prev][:A]
            current=inv(order)
        else:
            if id_ in ('CR','PQ'):
                current=clockpos[:]
                if id_=='PQ':leases={v:x for v,x in leases.items()if x[1]>t}
                acts=[v for v in slots if v is not None]if id_=='CR'else sorted(leases,key=lambda v:(leases[v][0],v))
                for v in acts:current=[ti[v][p]for p in current]
            else:current=pos
            if prev is not None and current[prev]in sites:
                exchange(current,current[prev],next(p for p in range(n)if p not in sites));guards+=1
            at=inv(current);bank=[at[p]for p in sites]
        c=bank[a];outputs.append(c);banks.append(bank);decks.append(inv(current))
        if id_ in ('SD','MW'):
            states=[((v*2)^k['extra'][j][a])%(2**([11,23][j]if id_=='SD'else 20))for j,v in enumerate(states)]
        elif id_ not in ('CR','PQ'):
            pos=[ui[a][p]for p in pos]
        clockpos=[si[p]for p in clockpos]
        if id_=='ER':
            target=inv(clockpos)
            for p in range(t%4,n,4):exchange(pos,p,pos[target[p]])
        hist=(hist+[a])[-4:]
        if id_=='CR':slots[t%16]=a
        if id_=='PQ':leases[a]=(t,t+16)
        prev=c
    return outputs,banks,decks,guards

def copied_runs(P):
    cuts=[max((lcp(s,v)for v in P[:i]),default=0)for i,s in enumerate(P)]
    for i,a in enumerate(P):
        for j in range(i+1,len(P)):
            b=P[j]
            for delta in range(1-len(a),len(b)):
                lo=max(cuts[i],cuts[j]-delta,0,-delta);hi=min(len(a),len(b)-delta);s=lo
                while s<hi:
                    if a[s]!=b[s+delta]:s+=1;continue
                    e=s+1
                    while e<hi and a[e]==b[e+delta]:e+=1
                    if e-s>=24:yield i,j,s,s+delta,e-s
                    s=e

def lcp(a,b):
    return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))

def predicted_survival(x,y):
    # Online automaton: the first nonextendible arrow is the killing transition.
    f={};g={}
    for t,(a,b)in enumerate(zip(x,y)):
        if (a in f and f[a]!=b)or(b in g and g[b]!=a):return t
        f[a]=b;g[b]=a
    return min(len(x),len(y))

def measured_survival(x,y):
    # Independent equality-kernel computation; no mapping code shared.
    for j in range(min(len(x),len(y))):
        for i in range(j):
            if (x[i]==x[j])!=(y[i]==y[j]):return j
    return min(len(x),len(y))

def iid_survival(n=83,maxr=512):
    mass={1:1.};S=[1.,1.]
    for r in range(2,maxr+1):
        nxt=collections.defaultdict(float)
        for k,v in mass.items():
            nxt[k]+=v*(k-1)/(n-1)**2
            if k<n:nxt[k+1]+=v*(n-k)**2/(n-1)**2
        mass=nxt;S.append(sum(mass.values()))
    return S

def capability():
    clock('stage2_capability_before')
    checked=0
    for n in range(1,5):
        words=list(itertools.product(range(3),repeat=n))
        for a in words:
            for b in words:
                assert predicted_survival(a,b)==measured_survival(a,b);checked+=1
    # Clock-selected bank. Same plaintext 0,0,0 at phases 0 and 1:
    # emitted words (0,0,1) and (0,1,0), first kernel conflict at second symbol.
    clock_bank=(0,0,1)
    a=[clock_bank[t%3]for t in range(12)];b=[clock_bank[(t+1)%3]for t in range(12)]
    assert predicted_survival(a,b)==1==measured_survival(a,b)
    # Common right actions on different decks, exhaustively over binary words.
    D=[0,1,2,3,4];E=[2,4,1,0,3];U=([1,2,3,4,0],[2,1,4,0,3]);r=(0,2);good=0
    for length in range(9):
        for word in itertools.product(range(2),repeat=length):
            d=D[:];e=E[:];x=[];y=[]
            for a in word:x.append(d[r[a]]);y.append(e[r[a]]);d=[d[p]for p in U[a]];e=[e[p]for p in U[a]]
            assert predicted_survival(x,y)==length;good+=1
    S=iid_survival()
    dump('CAPABILITY.json',dict(status='PASS',kernel_pairs=checked,common_action_words=good,planted_fail=dict(type='three-phase non-equivariant output bank',predicted=1,measured=1),iid_no_double_n83=dict(mean=sum(S[1:]),median_first_survival_below_half=next(i for i,x in enumerate(S)if x<.5),survival24=S[24],survival32=S[32],survival64=S[64]),no_random_draws=True))
    clock('stage2_capability_after')

def selected_packets():
    for spec in json.loads((OUT/'SELECTOR.json').read_text()):
        wanted=set(spec['trials'])
        for line in Path(spec['path']).open():
            q=json.loads(line)
            if q['id']==spec['id']and not q.get('control',False)and q['trial']in wanted:yield spec,q

def predict():
    clock('stage2_predict_before')
    # No historical encoder import: only our own forward state transitions.
    fd=(OUT/'generated/predictions.jsonl').open('w');packets=characters=runs=0
    for spec,q in selected_packets():
        allstates=[forward(q['key'],p)for p in q['pt']]
        rows=[]
        for i,j,s,t,n in copied_runs(q['pt']):
            row=dict(i=i,j=j,start=s,other_start=t,length=n,survival=predicted_survival(allstates[i][0][s:s+n],allstates[j][0][t:t+n]))
            burn=spec['burn_in']or 0
            row['burn_in']=burn;row['suffix_survival']=predicted_survival(allstates[i][0][s+burn:s+n],allstates[j][0][t+burn:t+n])
            # Full-deck relabelling at the declared synchronized start.
            d=allstates[i][2][s+burn];e=allstates[j][2][t+burn];sigma={x:y for x,y in zip(d,e)}
            row['full_map_constant']=all(all(sigma[x]==y for x,y in zip(allstates[i][1][s+v],allstates[j][1][t+v]))for v in range(burn,n))
            rows.append(row)
        rec=dict(mechanism=spec['mechanism'],trial=q['trial'],predicted_ciphertext=[x[0]for x in allstates],runs=rows,guards=sum(x[3]for x in allstates))
        fd.write(json.dumps(rec)+'\n');packets+=1;characters+=sum(map(len,q['pt']));runs+=len(rows)
    fd.close()
    dump('PREDICTION_SEAL.json',dict(status='SEALED_BEFORE_KERNEL_MEASUREMENT',packets=packets,characters=characters,runs=runs,file=pin(OUT/'generated/predictions.jsonl'),code=pin(Path(__file__))))
    clock('stage2_predict_after')

def summary(v):
    return dict(n=len(v),mean=statistics.mean(v)if v else None,median=statistics.median(v)if v else None,min=min(v,default=None),max=max(v,default=None))

def measure():
    clock('stage2_measure_before')
    sys.path.insert(0,str(ROOT/'results/canonical_saved_card_census_20261029'))
    import counters as C
    preds={(x['mechanism'],x['trial']):x for x in map(json.loads,(OUT/'generated/predictions.jsonl').open())}
    stats={};per=[];errors=fullerrors=0;reencoded=0
    for spec,q in selected_packets():
        title=spec['mechanism'];p=preds[title,q['trial']]
        assert p['predicted_ciphertext']==q['S'],(title,q['trial'],'independent forward mismatch')
        reencoded+=sum(map(len,q['S']))
        a=stats.setdefault(title,dict(packets=0,prediction=spec['prediction'],burn_in=spec['burn_in'],runs=0,lengths=[],survival=[],suffix_survival=[],retained=0,suffix_retained=0,full_map_constant=0,structure_hits=collections.Counter(),guards=0,offsets=collections.Counter()))
        a['packets']+=1;a['guards']+=p['guards']
        stru=C.structure_count(q['S'],q['H'])
        a['structure_hits'].update({k:int(v)for k,v in stru['hits'].items()})
        for r in p['runs']:
            i,j,s,t,n=(r[k]for k in ('i','j','start','other_start','length'));burn=r['burn_in']
            L=measured_survival(q['S'][i][s:s+n],q['S'][j][t:t+n]);L2=measured_survival(q['S'][i][s+burn:s+n],q['S'][j][t+burn:t+n])
            errors+=int(L!=r['survival']);fullerrors+=int(L2!=r['suffix_survival'])
            a['runs']+=1;a['lengths'].append(n);a['survival'].append(L);a['suffix_survival'].append(L2);a['retained']+=L==n;a['suffix_retained']+=L2==n-burn;a['full_map_constant']+=r['full_map_constant'];a['offsets'][t-s]+=1
            per.append(dict(mechanism=title,trial=q['trial'],**r,measured=L,measured_suffix=L2))
    results=[]
    S=iid_survival()
    for title,a in stats.items():
        a['mechanism']=title;a['structure_pass']=all(a['structure_hits'][k]>=4 for k in C.FLOORS);a['prediction_correct']=a['structure_pass']==a['prediction']
        a['iid_expected_censored_survival']=statistics.mean(sum(S[1:n+1])for n in a['lengths'])if a['runs']else None
        a['iid_predicted_complete']=sum(S[n]for n in a['lengths'])
        for name in ('lengths','survival','suffix_survival'):a[name]=summary(a[name])
        results.append(a)
    dump('VALIDATION.json',dict(status='PASS'if not errors and not fullerrors else 'DISCREPANCY',mechanisms=results,predictions_correct=sum(r['prediction_correct']for r in results),mechanisms_tested=len(results),characters_independently_reencoded=reencoded,exact_length_errors=errors,suffix_length_errors=fullerrors,tolerance_characters=0,length_runs=len(per),limitation='Saved informed conditional replay, not a blind or independent population test. IID hazard is a separate diagnostic approximation. Six floors are source-conditional empirical predictions.'))
    with (OUT/'generated/lengths.jsonl').open('w')as f:
        for x in per:f.write(json.dumps(x)+'\n')
    dump('GENERATED_MANIFEST.json',dict(files=[pin(OUT/'generated/predictions.jsonl'),pin(OUT/'generated/lengths.jsonl')]))
    clock('stage2_measure_after')

if __name__=='__main__':
    dict(prepare=prepare,capability=capability,predict=predict,measure=measure,clock=lambda:clock(sys.argv[2]))[sys.argv[1]]()
