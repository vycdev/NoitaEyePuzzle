import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[v]='1'
import bisect,collections,datetime,hashlib,itertools,json,math,random,statistics,subprocess,sys,time
from pathlib import Path
from scipy.stats import binomtest
from common import C, balanced, clean
from physical import verify
D=Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'; G.mkdir(exist_ok=True)
ARMS=['K0','TB3','LF4','LF3']; NAMES=list(C.SCALARS)+list(C.MARGINAL_NAMES); TARGETS=dict(C.SCALARS);TARGETS.update(zip(C.MARGINAL_NAMES,C.PUBLISHED)); OPEN=C.OPEN
START=datetime.datetime.fromisoformat('2026-10-29T21:47:13+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); z={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':(now-START).total_seconds()};print(z,flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 if z['elapsed_seconds']>9900:raise RuntimeError('delivery reserve reached')
def save(p,x):p.write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def pin(p):
 b=p.read_bytes();return {'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def scalar(S,H):
 # Independently construct all masks, histograms, and ordered-pair frequencies.
 masks=[set(range(x)) for x in OPEN];both=[set(x) for x in masks]
 for h in H:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):both[i].update(range(start,start+h['length']))
 def chi(v,k):
  q=collections.Counter(v);n=sum(q.values());return (k*sum(x*x for x in q.values())-n*n)/n if n else None
 def vals(m):return [v for i,s in enumerate(S) for t,v in enumerate(s) if t not in m[i]]
 def pairs(m):return [(s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in m[i] and t+1 not in m[i]]
 e=collections.Counter(v for i,s in enumerate(S) if i%2==0 for v in s[OPEN[i]:]);w=collections.Counter(v for i,s in enumerate(S) if i%2 for v in s[OPEN[i]:])
 def ranks(c):
  v=[c[i] for i in range(83)];return [sum(y<x for y in v)+(sum(y==x for y in v)-1)/2 for x in v]
 a,b=ranks(e),ranks(w);ma=sum(a)/83;mb=sum(b)/83;den=math.sqrt(sum((x-ma)**2 for x in a)*sum((x-mb)**2 for x in b));rho=sum((x-ma)*(y-mb) for x,y in zip(a,b))/den if den else None
 out={'flatness':chi(itertools.chain.from_iterable(S),83),'b':chi(vals(masks),83),'bc':chi(vals(both),83),'T_b':chi(pairs(masks),6806),'T_bc':chi(pairs(both),6806),'EW_b':rho}
 c=[0]*4;o=[0]*4; edges=[(0,4),(4,8),(8,16),(16,32)]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j];d=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if not 0<d<min(len(a),len(b)):continue
  for z,(lo,hi) in enumerate(edges):
   for k in range(lo+1,hi+1):
    if d+k<min(len(a),len(b)):o[z]+=1;c[z]+=a[d+k]==b[d+k]
 n=sum(c)
 if not n or not all(o):m=[None]*4
 else:
  x=[2.5,6.5,12.5,24.5];y=[math.log((c[i]+.5)/o[i]) for i in range(4)];W=sum(o); mx=sum(o[i]*x[i] for i in range(4))/W;my=sum(o[i]*y[i] for i in range(4))/W
  slope=sum(o[i]*(x[i]-mx)*(y[i]-my) for i in range(4))/sum(o[i]*(x[i]-mx)**2 for i in range(4));plateau=sum(c[1:])/sum(o[1:]);near=sum(c[1:3])/sum(o[1:3]);early=(c[0]/o[0])/plateau if plateau else None;flat=(c[3]/o[3])/near if near else None
  ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None);m=[c[0]/n,c[3]/n,slope,ratio]
 out.update(zip(C.MARGINAL_NAMES,m));return out

def close(a,b):return a==b or (a is not None and b is not None and math.isfinite(a) and math.isfinite(b) and abs(a-b)<1e-9)
def audit(q):
 z=scalar(q['S'],q['H']); t=C.scalar_count(q['S'],q['H']);t.update(zip(C.MARGINAL_NAMES,C.marginals(C.lag_count(q['S'])['counts'],C.lag_count(q['S'])['bin_opportunities'])))
 assert all(close(z[k],t[k]) for k in NAMES),[(k,z[k],t[k]) for k in NAMES if not close(z[k],t[k])];return z
def invariant(n,p):
 assert n['parent_id']==p['id'] and n['trial']==p['trial'] and n['source_hash']==p['source_hash'];S=n['S'];T=p['S'];P=n['null_receipt']['P'];assert sorted(P)==list(range(83))
 for i in range(9):assert collections.Counter(S[i])==collections.Counter(T[i]) and S[i][:OPEN[i]+1]==T[i][:OPEN[i]+1] and all(a!=b for a,b in zip(S[i],S[i][1:]))
 for h in p['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert S[i][start:start+h['length']]==[P[x] for x in T[i][start:start+h['length']]]
 assert n['null_receipt']['changed']==sum(a!=b for x,y in zip(S,T) for a,b in zip(x,y))
def generate(stage,base,n):
 clock(stage+' before draw');trials=balanced(base,n);jobs=[dict(id=a,trial=t,stage=stage,control=False,make_null=True) for t in trials for a in ARMS];j=G/(stage+'_jobs.json');j.write_text(json.dumps(jobs)+'\n');out=G/(stage+'_packets.jsonl');env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G),EDIT_NAMESPACE='271000000'); start=time.monotonic()
 with (G/(stage+'.log')).open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker.cjs'),str(j),str(out),str(time.time()+9300)],cwd=ROOT,env=env,stdout=log,stderr=log,check=True,timeout=9300)
 clock(stage+' generated');return time.monotonic()-start

def records(path):return [json.loads(s) for s in path.read_text().splitlines() if s]
def finalized(qs,trials):
 expected={(a,t) for a in ARMS for t in trials}|{(a+'_NULL',t) for a in ARMS for t in trials};by={(q['id'],q['trial']):q for q in qs};assert len(qs)==len(expected) and set(by)==expected
 scores=[];chars=0;changed=[];duplicates=0
 for q in qs:
  if q['control']:
   p=by[(q['parent_id'],q['trial'])];invariant(q,p);changed.append(q['null_receipt']['changed']);duplicates+=q['S']==p['S']
  else:chars+=verify(q)
  scores.append({'id':q['id'],'trial':q['trial'],'language':q['language'],'book':q['book'],'values':audit(q)})
 for t in trials:
  g=[by[a,t] for a in ARMS];assert len({x['source_hash'] for x in g})==len({x['base_key_hash'] for x in g})==1
 return scores,dict(original_characters=chars,nulls=len(changed),movement_min=min(changed),movement_max=max(changed),duplicates=duplicates)
def holm(ps):
 order=sorted(range(len(ps)),key=lambda i:ps[i]);out=[0]*len(ps);last=0
 for j,i in enumerate(order):last=max(last,min(1,(len(ps)-j)*ps[i]));out[i]=last
 return out
def signs(vals):
 plus=sum(a>b for a,b in vals);minus=sum(a<b for a,b in vals);tie=sum(a==b for a,b in vals);n=plus+minus;p=binomtest(plus,n,.5).pvalue if n else 1
 return plus,minus,tie,p

def infer(scores,trials,bootstrap=0):
 by={(s['id'],s['trial']):s for s in scores};rows=[]
 for arm in ARMS:
  for item in NAMES:
   pairs=[(by[arm,t]['values'][item],by[arm+'_NULL',t]['values'][item]) for t in trials];valid=[(a,b) for a,b in pairs if a is not None and b is not None];plus,minus,tie,p=signs(valid);diff=[a-b for a,b in valid if math.isfinite(a) and math.isfinite(b)]; orig=[a for a,b in valid];null=[b for a,b in valid];auc=sum((a>b)+.5*(a==b) for a in orig for b in null)/(len(orig)*len(null)) if orig else None
   def coverage(id,ts):
    v=[by[id,t]['values'][item] for t in ts if by[id,t]['values'][item] is not None];v.sort();target=TARGETS[item];n=len(v)
    return {'valid':n,'missing':len(ts)-n,'infinite':sum(not math.isfinite(x) for x in v),'below':sum(x<target for x in v),'equal':sum(x==target for x in v),'above':sum(x>target for x in v),'lower_tail':sum(x<=target for x in v)/n if n else None,'upper_tail':sum(x>=target for x in v)/n if n else None,'central95':[v[math.ceil(.025*n)-1],v[math.ceil(.975*n)-1]] if n else None,'inside':v[math.ceil(.025*n)-1]<=target<=v[math.ceil(.975*n)-1] if n else None}
   cov={}
   for id in [arm,arm+'_NULL']:
    parts=[coverage(id,trials[i:i+32]) for i in range(0,len(trials),32)] if len(trials)==128 else []
    cov[id]={'full':coverage(id,trials),'partitions':parts,'coverage_fraction':sum(x['inside'] is True for x in parts)/4 if parts else None}
   strata={}
   for field in ['language','book']:
    vals=sorted({str(by[arm,t][field]) for t in trials})
    strata[field]={v:dict(zip(['positive','negative','ties','p'],signs([(by[arm,t]['values'][item],by[arm+'_NULL',t]['values'][item]) for t in trials if str(by[arm,t][field])==v and by[arm,t]['values'][item] is not None and by[arm+'_NULL',t]['values'][item] is not None]))) for v in vals}
   ci=None
   if bootstrap and valid:
    rng=random.Random(324902+ARMS.index(arm)*100+NAMES.index(item)); draws=[]
    bylang={l:[t for t in trials if by[arm,t]['language']==l] for l in ['en','fi']}
    for _ in range(bootstrap):
     sample=[rng.choice(ts) for ts in bylang.values() for j in range(len(ts))]; pairs2=[(by[arm,t]['values'][item],by[arm+'_NULL',t]['values'][item]) for t in sample];pairs2=[(a,b) for a,b in pairs2 if a is not None and b is not None]
     a=sorted(x for x,y in pairs2);b=sorted(y for x,y in pairs2)
     if a:draws.append(sum(bisect.bisect_left(b,x)+.5*(bisect.bisect_right(b,x)-bisect.bisect_left(b,x)) for x in a)/len(a)**2)
    draws.sort();ci=[draws[math.ceil(.025*len(draws))-1],draws[math.ceil(.975*len(draws))-1]] if draws else None
   rows.append(dict(arm=arm,item=item,positive=plus,negative=minus,ties=tie,undefined=len(pairs)-len(valid),raw_p=p,median_finite_difference=statistics.median(diff) if diff else None,auc=auc,auc_group_bootstrap95=ci,coverage=cov,strata=strata))
 for row,p in zip(rows,holm([r['raw_p'] for r in rows])):row['holm_p']=p
 return rows

def pilot_power(scores,trials):
 rng=random.Random(324991001);by={(s['id'],s['trial']):s for s in scores};langs={l:[t for t in trials if by['K0',t]['language']==l] for l in ['en','fi']};hits=[0]*40;B=250
 for _ in range(B):
  sample=[rng.choice(langs[l]) for l in langs for i in range(64)];ps=[]
  for a in ARMS:
   for k in NAMES:
    pairs=[(by[a,t]['values'][k],by[a+'_NULL',t]['values'][k]) for t in sample];ps.append(signs([(x,y) for x,y in pairs if x is not None and y is not None])[3])
  for i,p in enumerate(holm(ps)):hits[i]+=int(p<.01)
 return [{'arm':a,'item':k,'hits':h,'resamples':B,'power':h/B} for (a,k),h in zip(itertools.product(ARMS,NAMES),hits)]

def stage(stage,base,n):
 runtime=generate(stage,base,n);trials=balanced(base,n);qs=records(G/(stage+'_packets.jsonl')); scores,checks=finalized(qs,trials)
 sp=G/(stage+'_scores.json');save(sp,scores);save(D/(stage.upper()+'_SEAL.json'),{'packets':pin(G/(stage+'_packets.jsonl')),'scores':pin(sp),'before_interpretation':True})
 rows=infer(scores,trials,200 if stage=='main' else 0);save(D/(stage.upper()+'_ROWS.json'),rows);save(D/(stage.upper()+'_REPORT_SEAL.json'),{'rows':pin(D/(stage.upper()+'_ROWS.json')),'before_interpretation':True});save(D/(stage.upper()+'_VALIDATION.json'),checks|{'generation_seconds':runtime});clock(stage+' checkpoint');return scores,rows,runtime
if __name__=='__main__':print('Import pipeline for controlled stages')
