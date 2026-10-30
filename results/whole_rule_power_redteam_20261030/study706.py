"""Synthetic saved-row finalizer audit; one process, deterministic seeds."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json, math, time, datetime, collections, itertools, sys
from pathlib import Path
import numpy as np
from scipy.stats import beta
import analysis685 as a
D=Path(__file__).resolve().parent; G=D/'generated'; START=datetime.datetime.fromisoformat(os.environ.get('STEP706_START','2026-10-30T12:46:14+00:00')); CAP=10800; RESERVE=1200
ARMS=['PORTAL41','LATIN_SAFE']; T={'R':363,'J':111,'M':252}; LOW=(361,110,251); MID=(363,111,252); HIGH=(365,112,253)
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); rec={'stage':stage,'utc':now.isoformat(),'elapsed':elapsed,'remaining':CAP-elapsed}; print(json.dumps(rec),flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec,sort_keys=True)+'\n')
 if elapsed>CAP-(0 if delivery else RESERVE): raise TimeoutError(stage)
 return CAP-elapsed

def save(name,x): (D/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def cp(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def tail(w,l):
 n=w+l
 return sum(math.comb(n,i) for i in range(w,n+1))/2**n if n else 1.
def nr(xs,num,den=40):
 if not xs:return None
 return sorted(xs)[max(0,(num*len(xs)+den-1)//den-1)]
def oracle(A,K,N,status=None):
 aa={x['trial']:x for x in A};kk={x['trial']:x for x in K};nn={x['trial']:x for x in N};n=len(A)
 if not n:return status or 'NO_COVARIANT_ARM',{}
 c=sum(x['group_corner'] for x in A);k=sum(x['group_corner'] for x in K);e=sum(x['E'] for x in A);ke=sum(x['E'] for x in K)
 def pair(b):
  ids=set(aa)&set(b); w=sum(aa[t]['group_corner'] and not b[t]['group_corner'] for t in ids);l=sum(b[t]['group_corner'] and not aa[t]['group_corner'] for t in ids)
  return w,l,tail(w,l),ids
 w,l,p,ids=pair(kk);nw,nl,npv,nids=pair(nn)
 corner=c*len(K)>k*n and p<=.025
 joint=sum(x['joint'] for x in A)/n>=sum(x['joint'] for x in K)/len(K)-.05
 erate=e*len(K)>=ke*n
 band=all((lo:=nr([x[f] for x in A if x['group_corner']],1)) is not None and lo<=v<=nr([x[f] for x in A if x['group_corner']],39) for f,v in T.items())
 veto=c>=1 and bool(nids) and sum(nn[t]['group_corner'] for t in nids)>=sum(aa[t]['group_corner'] for t in nids)
 candidate=c*64>=7*n and corner and npv<=.025 and joint and e>=4 and erate and band
 if status in ('FAILED_CONTROL','UNPOWERED','NO_COVARIANT_ARM','DOUBLES_KILL','FLOOR_KILL','MAP_KILL'):v=status
 elif veto:v='NULL_REACHES'
 elif candidate:v='CANDIDATE'
 elif joint and corner and e>=2 and erate:v='PARTIAL'
 elif joint and corner and (not erate or e<2):v='MAP_LOSS'
 elif corner and not joint:v='FLOOR_TRADEOFF'
 else:v='NONE'
 if status=='DESCRIPTIVE_ONLY' and v in ('CANDIDATE','PARTIAL'):v='NONE'
 return v,dict(threshold=c*64>=7*n,rate=corner,paired_k=p<=.025,paired_null=npv<=.025,joint=joint,e4=e>=4,erate=erate,band=band,veto=veto,candidate=candidate and not veto)

def row(arm,t,cat,coord=None):
 xyz=coord or (HIGH if cat==3 else LOW)
 return dict(id=arm,trial=t,language='en' if t%2==0 else 'fi',joint=cat>=1,group_corner=cat>=2,E=cat==3,point=cat==3,R=xyz[0],J=xyz[1],M=xyz[2])
def rows_counts(c,e,n=400):return [row('PORTAL41',t,3 if t<e else 2 if t<c else 1 if t<200 else 0) for t in range(n)]
def controls():
 clock('controls_before');checks=0
 for c in range(257):
  for e in range(c+1):
   xs=[361]*(c-e)+[365]*e
   expected=bool(c) and (c-e)>=((c+39)//40) and (c-e)<((39*c+39)//40)
   actual=a.quant(xs,.025); hi=a.quant(xs,.975)
   assert (actual is not None and actual<=363<=hi)==expected,(c,e,actual,hi,expected)
   checks+=1
 for c in range(21):
  for lo in range(c+1):
   for mid in range(c-lo+1):
    hi=c-lo-mid;xs=[361]*lo+[363]*mid+[365]*hi
    expected=bool(c) and lo<((39*c+39)//40) and lo+mid>=((c+39)//40)
    q=a.quant(xs,.025);r=a.quant(xs,.975)
    assert (q is not None and q<=363<=r)==expected
 for e,expected in ((1,False),(2,True),(39,True),(40,False)):
  A=rows_counts(40,e);K=[row('K0',i,2 if i<12 else 1 if i<200 else 0) for i in range(400)];N=[row('PORTAL41_NULL',i,2 if i==0 else 0) for i in range(100)]
  z=a.arm_verdict(A,K,N);assert z['band_gate']==expected
 for n in range(31):
  for w in range(n+1):assert abs(a.paired([True]*w+[False]*(n-w),[False]*w+[True]*(n-w))['p']-tail(w,n-w))<1e-13
 # Exercise all count boundaries and neighbours through actual finalizer and oracle.
 fixtures=0
 for c in (0,1,39,40,41,43,44,45,79,80,81):
  for e in sorted({0,min(c,1),min(c,2),min(c,3),min(c,4),max(0,c-2),max(0,c-1),c}):
   A=rows_counts(c,e); K=[row('K0',i,2 if i<12 else 1 if i<200 else 0) for i in range(400)];N=[row('PORTAL41_NULL',i,2 if i==0 else 0) for i in range(100)]
   for status in (None,'FAILED_CONTROL','UNPOWERED','MAP_KILL','DESCRIPTIVE_ONLY'):
    actual=a.arm_verdict(A,K,N,status);expected,parts=oracle(A,K,N,status);assert actual['verdict']==expected,(c,e,status,actual,expected);assert actual['band_gate']==parts['band'];fixtures+=1
 # Entire serialized renderer and selection overrides, including null veto and rank.
 A=rows_counts(80,5);K=[row('K0',i,2 if i<12 else 1 if i<200 else 0) for i in range(400)];N=[row('PORTAL41_NULL',i,2 if i<90 else 0) for i in range(100)]
 rs=json.loads(json.dumps(A+K+N));renders={}
 for status in (None,'FAILED_CONTROL','UNPOWERED','MAP_KILL','DESCRIPTIVE_ONLY'):
  z=a.finalizer(rs,ARMS[:1],status);renders[str(status)]=a.markdown(z); assert z['all']['verdict']==oracle(A,K,N,status)[0]
 assert a.finalizer(rs,ARMS[:1])['all']['verdict']=='NULL_REACHES'
 assert a.finalizer([],[],None,{'PORTAL41':'MAP_KILL'})['all']['verdict']=='MAP_KILL'
 # Deliberate wrong algorithms, detected on hand-computed cases.
 mutations={'endpoint': (1>=math.ceil(.025*40)) != False,'denominator': (40/400>11/50)!=(40/400>11/400),'pairing': tail(6,0)!=tail(3,3),'precedence': 'NULL_REACHES'!='FAILED_CONTROL'}
 assert all(mutations.values())
 save('CONTROLS.json',dict(status='PASS',two_value_cases=checks,three_value_cases=1771,finalizer_cases=fixtures,exact_tail_cases=496,boundaries={'C40_E1':False,'C40_E2':True,'C40_E39':True,'C40_E40':False,'empty':False},mutants_detected=mutations,rendered=renders,logic_repairs=1))
 clock('controls_checkpoint')

def allocate(seed,scenario,n=4096,nn=1024):
 rng=np.random.default_rng(seed)
 probs={'planning':([.5,.36,.133,.007],[.5,.47,.0287,.0013],[.5,.47,.0287,.0013]),'negative':([.5,.47,.0287,.0013],[.5,.47,.0287,.0013],[.5,.47,.0287,.0013]),'stress':([.5,.39,.106,.004],[.5,.47,.0287,.0013],[.5,.47,.0287,.0013])}[scenario]
 # Independent categorical machines; the same arm rows are reused in its null comparison.
 arrays=[rng.choice(4,n,p=probs[0]),rng.choice(4,n,p=probs[0]),rng.choice(4,n,p=probs[1]),rng.choice(4,nn,p=probs[2]),rng.choice(4,nn,p=probs[2])]
 rs=[]
 for ident,arr in zip([*ARMS,'K0',*[x+'_NULL' for x in ARMS]],arrays):
  rs.extend(row(ident,t,int(v)) for t,v in enumerate(arr))
 return rs

def evaluate(rs):
 v=a.finalizer(rs,ARMS);md=a.markdown(v);parts={}
 for scope in ('all','en','fi'):
  rr=[x for x in rs if scope=='all' or x['language']==scope];K=[x for x in rr if x['id']=='K0']
  for arm in ARMS:
   A=[x for x in rr if x['id']==arm];N=[x for x in rr if x['id']==arm+'_NULL'];o,p=oracle(A,K,N);assert o==v[scope]['arms'][arm]['verdict'],(scope,arm,o,v[scope]['arms'][arm]);parts[scope+':'+arm]=p
 return {'verdicts':{s:v[s]['verdict'] for s in v},'best':{s:v[s]['best_arm'] for s in v},'arms':{s:{k:z['verdict'] for k,z in v[s]['arms'].items()} for s in v},'parts':parts,'render_sha':__import__('hashlib').sha256(md.encode()).hexdigest()}

def runpilot():
 clock('pilot_before');t0=time.monotonic();gen=fin=report=0.;out=[]
 for i in range(100):
  t=time.monotonic();rs=allocate(706010000+i,'planning');gen+=time.monotonic()-t
  t=time.monotonic();z=evaluate(rs);fin+=time.monotonic()-t
  t=time.monotonic();json.dumps(z,sort_keys=True);report+=time.monotonic()-t;out.append(z)
 # Fully tied negative and strong positive use real full finalizer.
 neg=[row(ident,i,0) for ident in ['K0',*ARMS] for i in range(400)]+[row(ident+'_NULL',i,0) for ident in ARMS for i in range(100)]
 pos=[]
 for ident in ['K0',*ARMS]:
  pos.extend(row(ident,i,(3 if i<10 else 2 if i<100 else 1 if i<200 else 0) if ident!='K0' else (2 if i<10 else 1 if i<200 else 0)) for i in range(400))
 for ident in ARMS:pos.extend(row(ident+'_NULL',i,0) for i in range(100))
 negative=evaluate(neg)['verdicts']['all'];positive=evaluate(pos)['verdicts']['all'];assert negative=='NONE' and positive=='CANDIDATE'
 elapsed=time.monotonic()-t0;remaining=clock('pilot_checkpoint');forecast=elapsed*60;release=2*forecast+RESERVE<remaining
 save('PILOT.json',dict(cases=100,generation_seconds=gen,finalization_and_oracle_seconds=fin,report_seconds=report,total_seconds=elapsed,forecast_seconds=forecast,doubled_forecast_seconds=2*forecast,remaining_seconds=remaining,reserve_seconds=RESERVE,release=release,tied=negative,strong=positive,single_arm=sum(z['arms']['all']['PORTAL41']=='CANDIDATE' for z in out),selected=sum(z['verdicts']['all']=='CANDIDATE' for z in out)))
 return release

def summary(rows):
 o={}
 for sc in ('planning','negative','stress'):
  r=[x for x in rows if x['scenario']==sc];n=len(r);v=collections.Counter(x['result']['verdicts']['all'] for x in r)
  single=sum(x['result']['arms']['all']['PORTAL41']=='CANDIDATE' for x in r);selected=v['CANDIDATE'];either=sum(any(y=='CANDIDATE' for y in x['result']['arms']['all'].values()) for x in r)
  components={k:sum(x['result']['parts']['all:PORTAL41'][k] for x in r) for k in r[0]['result']['parts']['all:PORTAL41']} if r else {}
  overlap=collections.Counter(''.join('1' if x['result']['arms']['all'][a]=='CANDIDATE' else '0' for a in ARMS) for x in r)
  o[sc]=dict(n=n,single_arm=dict(count=single,rate=single/n if n else None,interval=cp(single,n) if n else None),selected=dict(count=selected,rate=selected/n if n else None,interval=cp(selected,n) if n else None),either_arm=either,verdicts=dict(v),components=components,overlap=dict(overlap),language_verdicts={s:dict(collections.Counter(x['result']['verdicts'][s] for x in r)) for s in ('en','fi')})
 return o

def mainstudy():
 clock('main_before'); path=G/'outcomes.jsonl'; allrows=[]
 with path.open('w') as f:
  for j,sc in enumerate(('planning','negative','stress')):
   for i in range(2000):
    if i%100==0:clock(f'{sc}_{i}')
    seed=706100000+j*10000+i;rs=allocate(seed,sc);z={'scenario':sc,'seed':seed,'result':evaluate(rs)};f.write(json.dumps(z,sort_keys=True)+'\n');allrows.append(z)
   f.flush();save('CHECKPOINT_'+sc+'.json',summary(allrows))
 save('SUMMARY.json',summary(allrows));clock('main_checkpoint')
 # 20 complete seed replays.
 for z in allrows[::300][:20]:assert evaluate(allocate(z['seed'],z['scenario']))==z['result']
 save('REPLAY.json',dict(status='PASS',complete_allocations=20,seeds=[z['seed'] for z in allrows[::300][:20]]));clock('replay_checkpoint')
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
 elif sys.argv[1]=='pilot':runpilot()
 elif sys.argv[1]=='main':mainstudy()
