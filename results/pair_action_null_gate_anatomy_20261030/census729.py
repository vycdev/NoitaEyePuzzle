import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import sys,json,collections,itertools,hashlib,time,datetime,statistics,random,math,pathlib
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon35_20261030'); sys.dont_write_bytecode=True; sys.path.insert(0,str(D.parent/'marathon35_20261030'))
from slow710 import slow_lags,slow_detect,slow_floors
from second710 import verify
from analysis710 import graph
import counters as C
import study548 as S
ROLES=['K0','K0_NULL','PAIR_CAGE','PAIR_CAGE_NULL','PAIR_HINGE','PAIR_HINGE_NULL']
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
ORDER=['doubles',*FLOORS,'S2_low','S2_high','early','next']
START=1793368656 # 2026-10-30 13:57:36 UTC

def save(name,obj): (D/name).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def checkpoint(stage):
 now=time.time(); print(stage,datetime.datetime.now(datetime.timezone.utc).isoformat(),round(now-START,1),flush=True)
 if now-START>9600: raise TimeoutError('delivery reserve')
def derive(r):
 h=r['lag_counts']; o=r['opportunities']; assert len(h)==len(o)==64 and all(0<=a<=b for a,b in zip(h,o))
 s=sum(h[:32]); a=sum(h[:4]); b=sum(h[4:8]); ao=sum(o[:4]); bo=sum(o[4:8]);
 fail={'doubles':r['doubles']!=0}
 for k,v in FLOORS.items(): fail[k]=r[k]<v or (k=='closures' and r['closure_status']=='UNKNOWN') or (k=='triangle_agreements' and r['triangle_failures']!=0)
 fail.update(S2_low=s<45,S2_high=s>95,early=not ao or a*144>6*ao,next=not bo or b*144<8*bo)
 joint=not any(fail[k] for k in FLOORS); corner=not any(fail.values()); E=corner and r['R']>=363 and r['J']>=111 and r['M']>=252
 return dict(fail=fail,joint=joint,corner=corner,E=E,S2=s,early_num=a,early_den=ao,next_num=b,next_den=bo,first=next((x for x in ORDER if fail[x]),'pass'))
def coherent(r):
 d=derive(r);assert d['joint']==all(not d['fail'][k] for k in FLOORS);assert d['corner']==all(not d['fail'][k] for k in ORDER);assert d['E']==(d['corner'] and r['R']>=363 and r['J']>=111 and r['M']>=252);return d

def join(jobs,rs,full=True):
 job={}
 for q in jobs:
  k=(q['trial'],q['id']); assert k not in job; job[k]=q
 by={}
 for r in rs:
  k=(r['trial'],r['id']); assert k not in by; by[k]=r
 trials=sorted({t for t,a in job}); matched=[]
 for t in trials:
  assert all((t,a) in job for a in ROLES[::2]); flags=[bool(job[t,a]['null']) for a in ROLES[::2]]; assert len(set(flags))==1
  roles=ROLES if flags[0] else ROLES[::2]
  assert all((t,a) in by for a in roles)
  block=[by[t,a] for a in roles]; assert all((x['language'],x['book'])==(block[0]['language'],block[0]['book']) for x in block)
  for x in block: assert bool(x['control'])==x['id'].endswith('_NULL')
  if flags[0]:matched.append(t)
 assert set(by)=={(t,a) for t in trials for a in (ROLES if job[t,'K0']['null'] else ROLES[::2])}
 if full: assert len(trials)==8192 and len(matched)==512 and len(by)==26112
 return by,trials,matched

def stats(v):
 ds=[derive(x) for x in v]; n=len(v); f=collections.Counter(); first=collections.Counter(); combos=collections.Counter()
 for d in ds:
  f.update(k for k,x in d['fail'].items() if x);first[d['first']]+=1;combos[''.join('1' if d['fail'][k] else '0' for k in FLOORS)]+=1
 def q(field):
  z=sorted(x[field] for x in v if x[field] is not None); return [z[0],statistics.median(z),z[-1]] if z else None
 eligible=[d for d in ds if d['joint'] and not d['fail']['doubles'] and not d['fail']['S2_low'] and not d['fail']['S2_high']]
 bins={f'{int(e)}{int(n)}':sum(d['fail']['early']==e and d['fail']['next']==n for d in eligible) for e in (False,True) for n in (False,True)}
 return dict(onset_failures_among_joint_band=bins,n=n,fail=dict(f),first=dict(first),floor_combinations=dict(combos),joint=sum(d['joint'] for d in ds),corner=sum(d['corner'] for d in ds),E=sum(d['E'] for d in ds),unknown=sum(x['closure_status']=='UNKNOWN' for x in v),capped=sum(x['closure_status']=='AT_LEAST' for x in v),conflicts=sum(x['triangle_failures']>0 for x in v),s2=[sum(d['S2']<45 for d in ds),sum(45<=d['S2']<=95 for d in ds),sum(d['S2']>95 for d in ds)],early_counts=[sum(d['early_num'] for d in ds),sum(d['early_den'] for d in ds)],next_counts=[sum(d['next_num'] for d in ds),sum(d['next_den'] for d in ds)],b=q('b'),C6=q('C6'),historical_b_corner=sum(x['b']>=110.904 and d['S2']<=66 for x,d in zip(v,ds)),historical_triple=sum(x['b']>=110.904 and d['S2']<=66 and x['C6']>=32.5091324 for x,d in zip(v,ds)))
def report(by,trials,matched,rep=2000):
 scopes={'all':matched,'en':[t for t in matched if by[t,'K0']['language']=='en'],'fi':[t for t in matched if by[t,'K0']['language']=='fi']}
 for t in matched: scopes.setdefault('book_'+str(by[t,'K0']['book']['id']),[]).append(t)
 out={'full':{a:stats([by[t,a] for t in trials]) for a in ROLES[::2]},'matched':{},'transitions':{},'bootstrap':{}}
 for scope,ts in scopes.items():
  out['matched'][scope]={a:stats([by[t,a] for t in ts]) for a in ROLES}; out['transitions'][scope]={}; out['bootstrap'][scope]={}
  strata=collections.defaultdict(list)
  for t in ts: strata[(by[t,'K0']['language'],by[t,'K0']['book']['id'])].append(t)
  rng=random.Random(72920261030)
  draws=[[x for group in strata.values() for x in rng.choices(group,k=len(group))] for _ in range(rep)]
  for a in ROLES[::2]:
   n=a+'_NULL'; trans={}; boot={}
   for event in ['joint','corner','doubles',*FLOORS,'S2_low','S2_high','early','next']:
    def val(t,role):
     d=derive(by[t,role]); return bool(d[event] if event in ('joint','corner') else d['fail'][event])
    pairs=[(val(t,a),val(t,n)) for t in ts]; trans[event]={f'{i}{j}':sum(x==bool(i) and y==bool(j) for x,y in pairs) for i in (0,1) for j in (0,1)}
    dif={t:int(val(t,a))-int(val(t,n)) for t in ts}; vals=sorted(sum(dif[t] for t in draw)/len(ts) for draw in draws)
    boot[event]={'difference':sum(dif.values())/len(ts),'percentile95':[vals[int(.025*rep)],vals[int(.975*rep)-1]]}
   out['transitions'][scope][a]=trans;out['bootstrap'][scope][a]=boot
 return out

def fixtures():
 def base(): return dict(lag_counts=[0]*64,opportunities=[36]*64,doubles=0,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,R=363,J=111,M=252,b=111,C6=33)
 def setbins(r,early=6,nxt=8,total=45):
  r['lag_counts']=[0]*64;r['lag_counts'][0]=early;r['lag_counts'][4]=nxt;rem=total-early-nxt
  for i in range(8,32):
   r['lag_counts'][i]=min(36,rem);rem-=r['lag_counts'][i]
  assert rem==0
 a=base();setbins(a); variants=[a]
 for name in ORDER:
  x=base();setbins(x)
  if name in FLOORS:x[name]=FLOORS[name]-1
  elif name=='doubles':x[name]=1
  elif name=='S2_low':setbins(x,total=44)
  elif name=='S2_high':setbins(x,total=96)
  elif name=='early':setbins(x,early=7)
  else:setbins(x,nxt=7)
  variants.append(x); assert derive(x)['fail'][name]
 for total in (45,95):
  x=base();setbins(x,total=total);variants.append(x);assert derive(x)['corner']
 for field in ('closure_status','triangle_failures'):
  x=base();setbins(x);x[field]='UNKNOWN' if field=='closure_status' else 1;variants.append(x);assert not derive(x)['joint']
 x=base();x['opportunities']=[0]*64;variants.append(x);assert derive(x)['fail']['early'] and derive(x)['fail']['next']
 for x in variants:
  d=coherent(x); assert d['joint']==all(not d['fail'][k] for k in FLOORS);assert d['corner']==all(not d['fail'][k] for k in ORDER);assert d['E']==(d['corner'] and all(x[k]>=v for k,v in [('R',363),('J',111),('M',252)]))
 # Independent expectations expose real alternative implementations.
 x=base();setbins(x);x['lag_counts'][32]=1;assert derive(x)['S2']==45 and sum(x['lag_counts'][:33])!=45
 assert derive(variants[-1])['fail']['early']
 for k in FLOORS: assert derive(a)['fail'][k]==False and derive(variants[1+ORDER.index(k)])['fail'][k]
 q=base();setbins(q);q['R']=362;assert derive(q)['corner'] and not derive(q)['E']
 # Actual report and bootstrap on coherent, fully allocated 512 block fixture.
 by={};tr=[]
 for i in range(512):
  tr.append(i)
  for role in ROLES:
   z=base();setbins(z); z.update(id=role,trial=i,language='en' if i%2==0 else 'fi',book={'id':i%9},control=role.endswith('_NULL'))
   if role=='PAIR_CAGE_NULL' or (role in ('K0','K0_NULL') and i%2):setbins(z,early=7)
   coherent(z);by[i,role]=z
 z=report(by,tr,tr,2000);assert z['transitions']['all']['PAIR_CAGE']['corner']['10']==512 and z['bootstrap']['all']['PAIR_CAGE']['corner']['percentile95']==[1,1]
 assert z['bootstrap']['all']['K0']['corner']['percentile95']==[0,0]
 save('CONTROLS.json',{'status':'PASS','fixtures':len(variants),'coherence':'every fixture','allocation':512,'planted_corner_difference':1,'identical_difference':0,'bootstrap_resamples':2000,'mutants':'horizon, early/next, floors, conjunction, E, ordered first failure and paired bootstrap evaluated through consumers'})
if __name__=='__main__':
 checkpoint('controls_before');fixtures();checkpoint('controls_after')
