#!/usr/bin/env python3
"""Answer-free independent reconstruction of archived step 474 streams."""
import collections, hashlib, itertools, json, math, pathlib, statistics, sys, time
from scipy.stats import beta
import numpy as np
BASE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/key_source_two_lever_corner_20261030')
HERE=pathlib.Path(__file__).resolve().parent
C=json.loads((HERE/'INPUT_CLOSURE.json').read_text())

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def med(v): return statistics.median(v) if v else None

def count(ss):
    recur=[0]*64; ev=[0]*64; risk=[0]*64
    for a,b in itertools.combinations(ss,2):
        n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),n)
        if not 0<d<n: continue
        live=True
        for k in range(1,min(64,n-d-1)+1):
            equal=a[d+k]==b[d+k]; recur[k-1]+=equal
            if live:
                risk[k-1]+=1
                if equal: ev[k-1]+=1; live=False
    return recur,ev,risk

def independent(ss):
    r=[0]*64; e=[0]*64; q=[0]*64
    for i in range(len(ss)):
      for j in range(i+1,len(ss)):
        a,b=ss[i],ss[j]; n=min(len(a),len(b)); differences=[t for t in range(n) if a[t]!=b[t]]
        if not differences or differences[0]==0: continue
        d=differences[0]; end=min(64,n-d-1); hits=[k for k in range(1,end+1) if a[d+k]==b[d+k]]
        for k in hits: r[k-1]+=1
        first=hits[0] if hits else end+1
        if hits: e[first-1]+=1
        for k in range(1,min(end,first)+1): q[k-1]+=1
    return r,e,q

def selftest():
    for event in (1,4,5,8,64):
        a=[0]*67; b=[0]*67; b[1]=1
        for k in range(1,65): b[1+k]=1
        b[1+event]=0
        r,e,q=count([a,b]); assert e[event-1]==1 and sum(e)==1 and sum(q)==event and r[event-1]==1
        assert (r,e,q)==independent([a,b])
    for x in ([[0],[0]],[[0,1],[1,0]],[[0,0,0],[0,1,1]],[[0,0,0],[0,0,0]]): assert count(x)==independent(x)
    assert sum(count([[0,0,0],[0,1,1]])[1])==0

def verify_closure():
    for x in C['files']:
        p=BASE/x['path']; assert p.stat().st_size==x['bytes'] and digest(p)==x['sha256'],x['path']

def readstage(stage):
    p=BASE/'generated'; jobs=json.loads((p/(stage+'_jobs.json')).read_text())
    packets=[json.loads(x) for x in (p/stage/'packets.jsonl').open()]; scores=[json.loads(x) for x in (p/stage/'scores.jsonl').open()]
    assert len(packets)==len(scores)==2*len(jobs)
    jmap={(j['id'],j['trial']):j for j in jobs}; assert len(jmap)==len(jobs)
    rows=[]; seen=set()
    for a,b in zip(packets,scores):
        ident=(a['id'],a['trial']); assert ident not in seen; seen.add(ident)
        assert all(a[k]==b[k] for k in ('id','trial','stage','language','dose'))
        null=a['id'].endswith('_NULL'); base=a['id'][:-5] if null else a['id']; j=jmap[(base,a['trial'])]
        assert a['key_level']==j['key_level'] and a['source_path']==j['source_path'] and a['dose']==j['dose']
        r,e,q=count(a['S']); assert (r,e,q)==independent(a['S'])
        assert r==b['lag_counts'] and e==b['first_returns']['events'] and q==b['first_returns']['risk']
        s=sum(r[:32]); v=sum(r[:8])/s if s else None
        assert s==b['S2'] and (v==b['E8'] or (v is not None and abs(v-b['E8'])<1e-14))
        for h in a['H']:
            x=a['S'][h['i']][h['start']:h['end']]; y=a['S'][h['j']][h['other_start']:h['other_end']]
            assert len(x)==len(y)==h['length'] and h['other_start']-h['start']==h['offset']
            assert [list(t) for t in sorted({(u,v) for u,v in zip(x,y)})]==h['arrows']
            assert len({u for u,v in zip(x,y)})==len({v for u,v in zip(x,y)})==len(h['arrows'])
        thresholds={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
        hits={k:b[k]>=v for k,v in thresholds.items()}; hits['closures'] &= b['closure_status']!='UNKNOWN'; hits['triangle_agreements'] &= b['triangle_failures']==0
        assert hits==b['hits'] and all(hits.values())==b['joint']
        rows.append(dict(S=a['S'],H=a['H'],stage=stage,id=a['id'],trial=a['trial'],language=a['language'],key=j['key_level'],path=j['source_path'],dose=j['dose'],null=null,S2=s,E8=v,events=e,risk=q,shared_floor={k:b[k] for k in thresholds},closure_status=b['closure_status'],triangle_failures=b['triangle_failures'],hits=hits,joint=all(hits.values()),corner=(v is not None and v<=.227 and 55<=s<=80 and all(hits.values()))))
    assert len(seen)==2*len(jobs)
    return rows

def select(rows, candidates=10):
    choices=[]; obs=[]
    for i in range(candidates):
        lo,hi=0.,1.; tests=[]
        for j in range(5):
            v=[r for r in rows if r['stage']==f'cal_{i}_{j}' and not r['null']]
            assert len(v)==16 and len({r['trial'] for r in v})==16
            dose=v[0]['dose']; assert all(r['dose']==dose for r in v)
            expected=1 if j==0 else (lo+hi)/2
            assert dose==expected,(i,j,dose,expected)
            if j:
                if med([r['S2'] for r in v])>67: lo=dose
                else: hi=dose
            m=med([r['S2'] for r in v]); h1=med([r['S2'] for r in v[:8]]); h2=med([r['S2'] for r in v[8:]])
            assert j==0 or [r['trial'] for r in v]==[r['trial'] for r in tests[0]['rows']]
            z=dict(candidate=i,step=j,key=v[0]['key'],path=v[0]['path'],dose=dose,median=m,first=h1,last=h2,eligible=(dose>0 and 55<=m<=80 and 45<=h1<=95 and 45<=h2<=95))
            obs.append(z); tests.append(dict(**z,rows=v))
        valid=[t for t in tests if t['eligible']]
        if valid:
            t=min(valid,key=lambda z:(abs(z['median']-67),z['dose'])); choices.append({k:t[k] for k in ('candidate','key','path','dose','median','first','last')})
    return obs,choices

def select_independent(rows, candidates=10):
    # Separately structured decision reducer consumes only identity, dose and S2.
    selected=[]
    for i in range(candidates):
        eligible=[]; lower=0.; upper=1.; identity=None
        for j in range(5):
            group=[(r['trial'],r['key'],r['path'],r['dose'],r['S2']) for r in rows if r['stage']==f'cal_{i}_{j}' and not r['null']]
            assert len(group)==16
            trials=[x[0] for x in group]
            if identity is None: identity=trials
            assert trials==identity and len(set(trials))==16
            dose=group[0][3]; assert all(x[3]==dose for x in group)
            assert dose==(1 if j==0 else (lower+upper)/2)
            vals=[x[4] for x in group]; mid=med(vals); first=med(vals[:8]); last=med(vals[8:])
            if j:
                if mid>67: lower=dose
                else: upper=dose
            if 0<dose and 55<=mid<=80 and 45<=first<=95 and 45<=last<=95:
                eligible.append((abs(mid-67),dose,group[0][1],group[0][2],mid,first,last))
        if eligible:
            _,dose,key,path,mid,first,last=min(eligible)
            selected.append(dict(candidate=i,key=key,path=path,dose=dose,median=mid,first=first,last=last))
    return selected

def pilot_stop(nat, cells):
    return 'FAILED_CONTROL' if nat is None or not .33<=nat<=.60 or any(x is None or not 45<=x<=95 for x in cells) else 'PILOT_PASS'

def aggregate(rows):
    out={}; rng=np.random.default_rng(481000001)
    for (stage,ident),v in itertools.groupby(sorted(rows,key=lambda r:(r['stage'],r['id'])),key=lambda r:(r['stage'],r['id'])):
        v=list(v); n=len(v); ev=np.sum([r['events'] for r in v],axis=0); q=np.sum([r['risk'] for r in v],axis=0)
        hazards=[float(sum(ev[a:b])/sum(q[a:b])) if sum(q[a:b]) else None for a,b in ((0,4),(4,8))]
        bylang=[[r for r in v if r['language']==lang] for lang in ('en','fi')]; assert all(bylang)
        ci={}
        for field in ('S2','E8'):
            if any(r[field] is None for r in v): ci[field]=None; continue
            vals=[]
            for _ in range(4000):
                sample=[group[int(k)][field] for group in bylang for k in rng.integers(0,len(group),len(group))]
                vals.append(float(np.median(sample)))
            ci[field]=[float(x) for x in np.quantile(vals,[.025,.975])]
        k=sum(r['joint'] for r in v); exact=[float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
        out[stage+'/'+ident]=dict(n=n,S2=med([r['S2'] for r in v]),E8=med([r['E8'] for r in v if r['E8'] is not None]),intervals=ci,joint=k,joint_interval=exact,corner=sum(r['corner'] for r in v),floor_hits={key:sum(r['hits'][key] for r in v) for key in v[0]['hits']},events_1_4=int(sum(ev[:4])),risk_1_4=int(sum(q[:4])),events_5_8=int(sum(ev[4:8])),risk_5_8=int(sum(q[4:8])),hazards=hazards,H=(hazards[1]/hazards[0] if hazards[0] and hazards[1] is not None else None))
    return out

def main():
    mode=sys.argv[1]
    if mode not in ('prep','pilot','full'): raise SystemExit('invalid mode')
    if mode in ('pilot','full'):
        freeze=json.loads((HERE/'FREEZE_481.json').read_text())
        for name,sha in freeze['code_sha256'].items(): assert digest(HERE/name)==sha
    selftest(); verify_closure(); stages=C['stages'] if mode=='full' else (['coarse']+[f'cal_0_{j}' for j in range(5)]+(['pilot'] if mode=='pilot' else []))
    rows=[]; t=time.monotonic()
    for stage in stages:
        rows.extend(readstage(stage)); print(stage,len(rows),round(time.monotonic()-t,2),flush=True)
    if mode=='full':
        obs,choices=select(rows); assert choices==select_independent(rows); agg=aggregate(rows)
        nat=agg['pilot/NAT']; stop=pilot_stop(nat['E8'],[agg['pilot/'+f"{x['key']}_{x['path']}_{x['dose']}"]['S2'] for x in choices[:3]])
        assert len(rows)==2000 and sum(not r['null'] for r in rows)==1000
        groups={r['trial'] for r in rows}; assert len(groups)==176
        assert len({r['trial'] for r in rows if r['stage']=='coarse'})==8
        assert len({r['trial'] for r in rows if r['stage'].startswith('cal_')})==160
        assert len({r['trial'] for r in rows if r['stage']=='pilot'})==8
        assert len(choices)>=3
        result=dict(rows=rows,calibration=obs,eligible=choices,retained=choices[:3],aggregate=agg,authoritative_stop=stop,stage4='NOT_RUN',bootstrap='independent seed 481000001; 4000 language-stratified whole-group resamples per measure')
        (HERE/'generated'/'measurements.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    if mode=='prep':
        (HERE/'generated'/'preparation_rows.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
    if mode=='pilot':
        observations,choices=select(rows,1); assert choices==select_independent(rows,1)
        included=[r for r in rows if r['stage']=='pilot' or r['stage'].startswith('cal_0_') or (r['stage']=='coarse' and r['id'] in ('K0_SUF_0','K0_SUF_0_NULL'))]
        projection=aggregate(included)
        elapsed=time.monotonic()-t
        estimate=2*(elapsed*2000/len(included)+30)
        assert estimate<10800-900
        out=dict(calibration=observations,selection=choices,aggregate=projection,elapsed=elapsed,twice_projected_seconds=estimate,included_carriers=len(included))
        (HERE/'generated'/'pilot_projection.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    print('elapsed',time.monotonic()-t)
if __name__=='__main__': main()
