"""Step312 serial controller. Stages are explicit; Eye access lives in a separate finalizer."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import datetime as dt,hashlib,json,math,statistics,subprocess,sys,time
from itertools import combinations
from pathlib import Path
sys.dont_write_bytecode=True
from counters import ALL,measure,card
O=Path(__file__).resolve().parent;ROOT=O.parents[1];G=O/'generated';ARMS=['K0','LF4','TB3','FA16','SR12','TB3-S90']
START=dt.datetime.fromisoformat(json.loads((O/'START.json').read_text())['start_utc']);CAP=14400

def save(n,x):
 with (O/n).open('x') as f:json.dump(x,f,indent=2,allow_nan=False);f.write('\n')
def load(n):return json.loads((O/n).read_text())
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();r=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True);assert used<CAP;return r

def balanced(base,n):
 out=[[],[]]
 while min(map(len,out))<n//2:
  k=0 if base%9<3 else 1
  if len(out[k])<n//2:out[k].append(base)
  base+=1
 return [x for p in zip(*out) for x in p]
def rows(p):
 with Path(p).open() as f:
  for line in f:
   if line.strip():yield json.loads(line)
def verify_inputs():
 for q in load('INPUTS.json')['files']:assert pin(q['path'])==q,q['path']
 for q in load('THEORY_SEAL.json')['files']:assert pin(O/q['path'])['sha256']==q['sha256']

def draw(stage,base,n,which):
 clock(stage+' before generation');verify_inputs()
 jobs=[dict(stage=stage,id=a,trial=t,which=which) for t in balanced(base,n) for a in ARMS]
 src=G/(stage+'_jobs.json');dst=G/(stage+'_packets.jsonl')
 with src.open('x') as f:json.dump(jobs,f)
 e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='271000000')
 remaining=clock(stage+' launching worker')['remaining_seconds']-600
 with (G/(stage+'.log')).open('x') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),str(src),str(dst),str(time.time()+remaining)],env=e,cwd=ROOT,stdout=log,stderr=log,check=True,timeout=remaining)
 # Close the full generated file before analyzing any row.
 save(stage.upper()+'_CLOSED.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),packets=pin(dst),io=pin(str(dst)+'.IO.json'),jobs=pin(src)))
 clock(stage+' generated and sealed');return dst

def ranks(xs):
 order=sorted(range(len(xs)),key=xs.__getitem__);v=[0.]*len(xs);start=0
 while start<len(xs):
  end=start+1
  while end<len(xs) and xs[order[end]]==xs[order[start]]:end+=1
  for k in order[start:end]:v[k]=(start+end-1)/2
  start=end
 return v

def rho(xs,ys):
 x,y=ranks(xs),ranks(ys);mx,my=statistics.mean(x),statistics.mean(y)
 den=math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))
 return sum((a-mx)*(b-my) for a,b in zip(x,y))/den if den else None

def auc(x,y):
 numerator=sum(2*(a>b)+(a==b) for a in x for b in y);direct=numerator/(2*len(x)*len(y))
 return dict(directional=direct,AUC=max(direct,1-direct),numerator_twice=numerator,denominator_twice=2*len(x)*len(y),higher_arm='first' if direct>=.5 else 'second')

def validate(p,which,physical=False):
 packets=characters=0;maximum=0;lang={};groups={}
 if physical:from physical import verify
 compact=[]
 for q in rows(p):
  z=measure(q['S'],which);assert z['counts']==q['statistics']['counts'],(q['id'],q['trial'])
  maximum=max(maximum,max((abs(z['values'][k]-q['statistics']['values'][k]) for k in which),default=0));assert maximum<=1e-14
  if physical:characters+=verify(q)
  packets+=1;lang[q['id'],q['language']]=lang.get((q['id'],q['language']),0)+1
  groups.setdefault(q['trial'],[]).append(q)
  compact.append(dict(id=q['id'],trial=q['trial'],language=q['language'],book=q['book'],source_hash=q['source_hash'],key_hash=q['key_hash'],values=z['values'],**(dict(card=card(q['S'])) if Path(p).name.startswith('pilot_') else {})))
 for trial,qs in groups.items():
  assert [q['id'] for q in qs]==ARMS
  assert len(set(q['source_hash'] for q in qs[:5]))==1
  k0,lf=qs[0]['key'],qs[1]['key'];assert all(k0[k]==lf[k] for k in ['actions','deck','read','S','regionF','regionN'])
  assert qs[2]['key']==qs[5]['key']
  assert all(len(q['S'])==9 and sum(map(len,q['S']))==1027 for q in qs)
 return compact,dict(packets=packets,independent_count_disagreements=0,max_float_difference=maximum,physical_roundtrip_characters=characters,language_counts={a:{l:lang.get((a,l),0) for l in ['en','fi']} for a in ARMS},matched_groups=len(groups),common_source_and_TC8_core_checks='PASS; TB3 and S90 identical key; source-heavy realization may differ')

def pilot():
 clock('Stage2 pilot precheck')
 try:os.nice(10);priority='nice+10 inherited by serial child'
 except OSError as e:priority='nice request denied: '+str(e)
 save('PILOT_CODE_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),priority=priority,files=[pin(O/f) for f in ['worker.cjs','study.py','counters.cjs','counters.py','physical.py']],inputs=pin(O/'INPUTS.json')))
 p=draw('pilot',312000000,16,ALL);data,checks=validate(p,ALL,True)
 save('PILOT_VALIDATION.json',checks)
 analyze_pilot(data)

def analyze_pilot(data):
 corr={};table={};qualified=[]
 for s in ALL:
  xs=[q['values'][s] for q in data]
  pooled={k:rho(xs,[q['card'][k] for q in data]) for k in ['E8','S2','b']}
  within={a:{k:rho([q['values'][s] for q in data if q['id']==a],[q['card'][k] for q in data if q['id']==a]) for k in ['E8','S2','b']} for a in ARMS}
  rejected=any(v is not None and abs(v)>.7 for v in pooled.values())
  corr[s]=dict(pooled=pooled,within_arm_descriptive=within,rejected=rejected,undefined='constant rank variable; treated as0 for gate')
  table[s]={}
  for a,b in combinations(ARMS,2):table[s][a+' / '+b]=auc([q['values'][s] for q in data if q['id']==a],[q['values'][s] for q in data if q['id']==b])
  power=[k for k,v in table[s].items() if v['AUC']>=.8 and any(a in ['K0','LF4'] for a in k.split(' / '))]
  if power and not rejected:qualified.append(s)
 save('PILOT_SCORES.json',data)
 save('PILOT.json',dict(correlations=corr,AUC=table,qualifying=qualified,verdict='PROCEED' if qualified else 'NO DISCRIMINATOR',n_per_arm=16,groups=16,unit='single nine-message packet; matched group dependence retained; AUC exploratory',posthoc_candidates=[]))
 clock('Stage2 pilot checkpoint')
 print(json.dumps(dict(qualifying=qualified,correlations={k:v['pooled'] for k,v in corr.items()},best_AUC={s:max(v['AUC'] for k,v in tab.items() if any(a in ['K0','LF4'] for a in k.split(' / '))) for s,tab in table.items()})),flush=True)

def reference():
 clock('Stage3 reference precheck');which=load('PILOT.json')['qualifying'];assert which
 for q in load('EFFECTIVE_PILOT_CODE_SEAL.json')['files']:assert pin(q['path'])==q
 p=draw('reference',312100000,64,which);data,checks=validate(p,which,True)
 save('REFERENCE_VALIDATION.json',checks);save('REFERENCE_SCORES.json',data)
 clock('Stage3 reference checkpoint');print(json.dumps(checks),flush=True)
def resume_pilot():
 clock('Stage2 reporting correction before analysis');data,checks=validate(G/'pilot_packets.jsonl',ALL,True);assert checks==load('PILOT_VALIDATION.json');analyze_pilot(data)

if __name__=='__main__':globals()[sys.argv[1]]()
