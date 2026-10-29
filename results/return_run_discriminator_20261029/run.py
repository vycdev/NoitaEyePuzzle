"""Serial step164 saved-packet census and conditional support analysis."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
import csv
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import sys
import time
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import rankdata
import counter155 as C

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
GEN = OUT/'generated'
LANE = '/Users/vycdev/code/NoitaEyePuzzle-lane'
M148 = Path(LANE+'2/results/marathon13_20261029')
STATS = ('Lmax','N4','N8','RF')
COHORTS = ('TB3','TB6','141','O3','O1','UR','Hb','TC','Q4','TS4')
SOURCES = {
 'TB': LANE+'2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl',
 'O': str(ROOT/'results/marathon12_20261029/generated/confirm_packets.jsonl'),
 'Hb': LANE+'9/results/static_bias_redteam_completion_20261029/generated/confirm_packets.jsonl',
 'TC': LANE+'13/results/two_class_sequenced_redteam_20261029/generated/confirm_packets.jsonl',
 'UR': LANE+'2/results/marathon10_20261029/generated/confirm_packets.jsonl',
 '141': str(ROOT/'results/tc_be3_redteam_20261029/generated/confirm_packets.jsonl')}

def read(path): return json.loads(Path(path).read_text())
def save(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def rows(path):
    with Path(path).open() as f:
        for line in f: yield json.loads(line)
def pin(path):
    p=Path(path)
    return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    s=read(OUT/'START.json');now=dt.datetime.now(dt.timezone.utc)
    used=max((now-dt.datetime.fromisoformat(s['start_utc'])).total_seconds(),
        time.monotonic()-s['monotonic_anchor']+s['anchor_elapsed'])
    z=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,remaining_seconds=12600-used)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    assert used<12600,'Hard awake cap'
    return z
def verify():
    assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for p in read(OUT/'IMPLEMENTATION.json')['files']: assert pin(p['path'])==p,p['path']
def csvwrite(name,data):
    if not data:return
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)

def runs(row):
    result=[];start=None
    for k in range(65):
        hit=k<64 and row['lag_opportunities'][k] and row['lag_counts'][k]
        if hit and start is None:start=k
        if not hit and start is not None:
            result.append((start+1,k,k-start));start=None
    return result

def measure(pairrows,drop=False):
    a=[r for r in pairrows if not(drop and (r['i'],r['j'])==(0,1))]
    lengths=[length for r in a for _,_,length in runs(r)]
    total=sum(lengths)
    return dict(Lmax=max(lengths,default=0),N4=sum(x>=4 for x in lengths),N8=sum(x>=8 for x in lengths),
        RF=sum(x for x in lengths if x>=2)/total if total else None,
        returns=total,S2=sum(sum(r['lag_counts'][:32]) for r in a),pairs=len(a))

def stage0():
    verify();clock('stage0 before Eye table verification')
    eye_path=ROOT/'results/lag_shape_redteam_20261029/EYE_PAIR_TABLE.json'
    e=read(eye_path);a=e['pairs'];assert len(a)==36
    assert [(r['i'],r['j']) for r in a]==list(C.PAIRS)
    assert C.pool(a)==([4,11,17,34,17],[144,144,288,576,1152])
    r=a[0];assert r['pair']=='E1/W1' and r['first_mismatch']==24
    assert r['lag_counts'][:25]==[0]*3+[1]*4+[0]*4+[1]*13+[0]
    assert (12,24,13) in runs(r)
    hand='00011110000'+'1'*13+'0'
    assert ''.join(map(str,r['lag_counts'][:25]))==hand
    # Counter fixtures cover missing opportunities; this fixture checks clipping/maximality.
    C.fixtures()
    fixture=dict(i=0,j=1,lag_counts=[1]*4+[0]+[1]*8+[0]*49+[1]*2,lag_opportunities=[1]*64)
    assert runs(fixture)==[(1,4,4),(6,13,8),(63,64,2)]
    assert measure([fixture])['RF']==1
    empty=dict(fixture,lag_counts=[0]*64)
    assert measure([empty])['RF'] is None
    result=dict(status='PASS',eye_table_pin=pin(eye_path),full=measure(a),without_E1W1=measure(a,True),
        E1W1_lags1_25=hand,E1W1_runs=runs(r),manual_check='d24: lags1..3 unequal,4..7 equal,8..11 unequal,12..24 equal,25 unequal; run length24-12+1=13. Prefix24= and mismatch lag0 complete the published mask.',fixtures='PASS')
    save('STAGE0.json',result);clock('stage0 checkpoint PASS');print(json.dumps(result))

def cohort(q,src):
    if src=='TB':return q['id'] if q['id'] in ('TB3','TB6') else None
    if src=='O':return q['id'] if q['id'] in ('O3','O1') else None
    if src=='Hb':return 'Hb' if q['w']==1.6 else None
    if src=='TC':return 'TC' if q['level']==3 else None
    if src=='UR':return 'UR' if q['id']=='UR' else None
    return '141'

def prepare():
    verify();assert read(OUT/'STAGE0.json')['status']=='PASS';clock('stage1 before saved input authentication')
    old=read(ROOT/'results/lag_shape_redteam_20261029/PROTOCOL.json')
    known={p['path']:p for p in old['inputs']}
    selected={};pins=[]
    for src,path in SOURCES.items():
        actual=pin(path);assert actual==known[path],path;pins.append(actual)
        for q in rows(path):
            name=cohort(q,src)
            if name:selected.setdefault(name,dict(path=path,source=src,n=0))['n']+=1
    manifest=read(M148/'GENERATED_MANIFEST.json')
    for stage in ('confirm','screen','pilot'):
        path=M148/f'generated/{stage}_packets.jsonl'
        if not path.exists():continue
        actual=pin(path);expected=next(p for p in manifest['files'] if p['path']==str(path))
        assert actual==expected;counts=Counter(q['id'] for q in rows(path) if not q['control'])
        for name in ('Q4','TS4'):
            if name not in selected and counts[name]>=128:
                selected[name]=dict(path=str(path),source='148',n=counts[name],stage=stage)
                if actual not in pins:pins.append(actual)
    missing=[c for c in COHORTS if c not in selected]
    save('INPUTS.json',dict(status='PASS' if not missing else 'MISSING',cohorts=selected,files=pins,
        missing=missing,selection='Metadata counts only; no synthetic run statistics computed during preparation.',regenerated=False))
    assert not missing,missing
    clock('stage1 saved input authentication checkpoint')

def packets(name):
    z=read(OUT/'INPUTS.json')['cohorts'][name]
    for q in rows(z['path']):
        if z['source']=='148':keep=q['id']==name and not q['control']
        else:keep=cohort(q,z['source'])==name
        if keep:yield q

def permtest(a,b,seed):
    av=np.array([[z[s] for s in STATS] for z in a],dtype=float)
    bv=np.array([[z[s] for s in STATS] for z in b],dtype=float)
    rng=np.random.default_rng(seed);out=[]
    for j,s in enumerate(STATS):
        x=av[:,j];y=bv[:,j];x=x[np.isfinite(x)];y=y[np.isfinite(y)]
        ranks=rankdata(np.r_[x,y]);n=len(x);N=len(ranks);center=n*(N+1)/2
        obs=abs(sum(ranks[:n])-center);count=0
        for _ in range(99999):
            val=abs(sum(ranks[rng.permutation(N)[:n]])-center)
            count+=val>=obs-1e-12
        out.append(dict(statistic=s,n_TB3=n,n_other=len(y),absolute_centered_rank_sum=float(obs),
            permutation_ge=int(count),permutations=99999,p=(1+count)/100000,
            median_TB3=float(np.median(x)),median_other=float(np.median(y))))
    return out

def pilot():
    verify();clock('stage1 before binding pilot')
    a=[measure(C.count_packet(q['S'])) for _,q in zip(range(32),packets('TB3'))]
    tests={};chosen=None
    for name,seed in [('Q4',164000001),('O3',164000002)]:
        b=[measure(C.count_packet(q['S'])) for _,q in zip(range(32),packets(name))]
        assert len(a)==len(b)==32
        tests[name]=permtest(a,b,seed)
        if any(z['p']<.01 for z in tests[name]):chosen=name;break
    save('PILOT.json',dict(status='PASS' if chosen else 'TOO WEAK',chosen=chosen,tests=tests,
        saved_census_reuse=True,permutation_seeds={'Q4':164000001,'O3':164000002}))
    clock('stage1 binding pilot checkpoint '+('PASS' if chosen else 'TOO WEAK'))
    print(json.dumps(tests))

def rank(value,values):
    a=[v for v in values if v is not None and math.isfinite(v)];n=len(a)
    if value is None or not n:return dict(n=n,undefined=len(values)-n,lower_num=None,upper_num=None,den=n+1,p_two=1.)
    lo=1+sum(v<=value for v in a);hi=1+sum(v>=value for v in a)
    return dict(n=n,undefined=len(values)-n,lower_num=lo,upper_num=hi,den=n+1,p_two=min(1.,2*min(lo,hi)/(n+1)))
def holm(table,field):
    acc=0.
    for k,i in enumerate(sorted(range(len(table)),key=lambda i:table[i]['p_two'])):
        acc=max(acc,(len(table)-k)*table[i]['p_two']);table[i][field]=min(1.,acc)

def census():
    verify();assert read(OUT/'PILOT.json')['status']=='PASS';clock('stage2 before saved census')
    eye=read(OUT/'STAGE0.json');tables=[];rates=[];ns={}
    with (GEN/'packet_statistics.jsonl').open('x') as f:
        for name in COHORTS:
            ss=[]
            for q in packets(name):
                pr=C.count_packet(q['S'])
                z=dict(cohort=name,trial=q['trial'],full=measure(pr),without_E1W1=measure(pr,True))
                f.write(json.dumps(z)+'\n');ss.append(z)
            ns[name]=len(ss);assert len(ss)==read(OUT/'INPUTS.json')['cohorts'][name]['n']
            for cut in ('full','without_E1W1'):
                for mode in ('all','S2_40_100'):
                    sub=[z[cut] for z in ss if mode=='all' or 40<=z[cut]['S2']<=100]
                    part=[]
                    for s in STATS:part.append(dict(cohort=name,mode=mode,reading=cut,statistic=s,eye=eye[cut][s],**rank(eye[cut][s],[z[s] for z in sub])))
                    holm(part,'p_holm4');tables+=part
                    ge=sum(z['Lmax']>=13 for z in sub)
                    rates.append(dict(cohort=name,mode=mode,reading=cut,n=len(sub),some_pair_run13=ge,rate=ge/len(sub) if sub else None))
            clock('stage2 cohort checkpoint '+name)
    holm(tables,'p_holm_global160');excluded=[];permode={}
    for name in COHORTS:
        permode[name]={}
        for mode in ('all','S2_40_100'):
            flags={cut:any(z['p_holm4']<=.02 for z in tables if z['cohort']==name and z['mode']==mode and z['reading']==cut) for cut in ('full','without_E1W1')}
            permode[name][mode]=dict(flags=flags,excluded=all(flags.values()))
        if any(z['excluded'] for z in permode[name].values()):excluded.append(name)
    survivors=[c for c in COHORTS if c not in excluded]
    verdict='DISCRIMINATOR' if excluded and survivors else 'ALL-EXCLUDED' if excluded else 'NON-DISCRIMINATING'
    csvwrite('rank_tables.csv',tables);csvwrite('run13_rates.csv',rates)
    save('CENSUS.json',dict(status='COMPLETE',verdict=verdict,excluded=excluded,survivors=survivors,per_mode=permode,n=ns,
        holm_family=4,global_sensitivity_tests=len(tables),minimum_possible_holm4={c:8/(n+1) for c,n in ns.items()},
        statistics_pin=pin(GEN/'packet_statistics.jsonl')))
    clock('stage2 saved census checkpoint '+verdict);print(json.dumps(read(OUT/'CENSUS.json')))

if __name__=='__main__':globals()[sys.argv[1]]()
