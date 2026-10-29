"""Owned serial synthetic export, reload, validation and analysis pipeline."""
import os,json,hashlib,subprocess,importlib.util,math,statistics,collections,itertools,time
from pathlib import Path
from fractions import Fraction
from machine import machine,location
from returns import count
from scoring import scalar,marginals
from clock import checkpoint
O=Path(__file__).resolve().parent;ROOT=O.parents[1];G=O/'generated'
os.environ.update({k:'1' for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE')})
os.environ.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='271000000',NOITA_DATA_ROOT=str(ROOT))
for d in ('tmp','cache'): (G/d).mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('canonical_graph',ROOT/'results/canonical_saved_card_census_20261029/counters.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
ARMS=('LF3','K0','TB3');LENGTHS=[98,102,117,101,136,123,118,119,113];PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def filepin(p):
 b=Path(p).read_bytes();return {'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def run_node(script,x):
 p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/script)],input=canon(x),capture_output=True,check=True,timeout=600,env=os.environ)
 return json.loads(p.stdout)
def factory(t):
 p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'factory.cjs'),str(t)],capture_output=True,check=True,timeout=180,env=os.environ);return json.loads(p.stdout)
def prefix(x,y):
 for i,(a,b) in enumerate(zip(x,y)):
  if a!=b:return i
 return min(len(x),len(y))
def ids(base,n):
 e=[];f=[]
 while min(len(e),len(f))<n//2:
  target=e if base%9<3 else f
  if len(target)<n//2:target.append(base)
  base+=1
 return [v for z in zip(e,f) for v in z]
def generate(t):
 x=factory(t);k8=x['key8'];k16=x['key16']
 for field in ('deck','read','S','regionF','regionN','favorites'):assert k8[field]==k16[field]
 rows=[]
 for arm,key,mode in [('LF3',k8,'LF3'),('K0',k8,'K0'),('TB3',k16,'K0')]:
  S=[];guard=0
  for pt in x['pt']:
   c,g=machine(key['deck'],key['read'],key['actions'],pt,mode=mode);d,h=location(key['deck'],key['read'],key['actions'],pt,mode=mode)
   assert c==d and g==h and machine(key['deck'],key['read'],key['actions'],c,True,mode=mode)[0]==pt and location(key['deck'],key['read'],key['actions'],c,True,mode=mode)[0]==pt
   assert all(a!=b for a,b in zip(c,c[1:]));guard+=g;S.append(c)
  assert list(map(len,S))==LENGTHS and [prefix(a,b) for a,b in itertools.combinations(S,2)]==PREFIX
  rows.append({'trial':t,'language':x['language'],'book':x['book'],'arm':arm,'control':False,'S':S,'pt':x['pt'],'key':key,'guard':guard})
 return rows

def measure(S,H):
 r=count(S);s=scalar(S,H);m=marginals(r['hits'],r['opportunities']);g=C.structure_count(S,H)
 # Independently built measurements must agree with the pinned definitions.
 sr=C.scalar_count(S,H);rr=C.lag_count(S);mm=C.marginals(rr['counts'],rr['bin_opportunities'])
 assert r['hits']==rr['lag_counts'] and r['opportunities']==rr['opportunities'] and r['S2']==rr['S2']
 for k in s:
  assert (s[k]==sr[k]) or (s[k] is not None and sr[k] is not None and abs(s[k]-sr[k])<1e-8),k
 for a,b in zip(m,mm):
  assert a==b or (a=='+inf' and b==math.inf) or (isinstance(a,(int,float)) and b is not None and abs(a-b)<1e-10),(a,b)
 return {'return':r,'scalars':s,'marginals':m,'graph':g}

def annotate(rows):
 H=run_node('detect.cjs',[r['S'] for r in rows]);assert len(H)==len(rows)
 for r,h in zip(rows,H):r['H']=h;r['measurement']=measure(r['S'],h)
 return rows

def export(groups,path):
 originals=annotate([r for g in groups for r in g]);p=[{'trial':r['trial'],'arm':r['arm'],'S':r['S'],'H':r['H']} for r in originals];nulls=run_node('null.cjs',p)
 controls=[]
 for r,n in zip(originals,nulls):controls.append({'trial':r['trial'],'language':r['language'],'book':r['book'],'arm':r['arm'],'control':True,'S':n['S'],'null_info':n['info']})
 annotate(controls);allrows=originals+controls
 with Path(path).open('x') as f:
  for r in allrows:f.write(canon({'row':r,'sha256':sha(r)}).decode()+'\n')
 return len(allrows)

def null_audit(a,b):
 S=a['S'];T=b['S'];H=a['H'];p=b['null_info']['perm'];assert sorted(p)==list(range(83))
 for i,(s,t) in enumerate(zip(S,T)):
  assert collections.Counter(s)==collections.Counter(t)
  assert s[:OPEN[i]+1]==t[:OPEN[i]+1] and all(x!=y for x,y in zip(t,t[1:]))
 for h in H:
  for body,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:
   for t in range(start,start+h['length']):assert T[body][t]==p[S[body][t]]
 info=b['null_info'];assert info['proposals']==2048 and 0<=info['accepted']<=2048
 assert info['changed_positions']==sum(x!=y for s,t in zip(S,T) for x,y in zip(s,t))
OPEN=(24,24,24,5,9,5,20,20,20)
def validate(path,trial_ids,regenerate=True):
 lines=Path(path).read_text().splitlines();rows=[];seen={}
 for line in lines:
  record=json.loads(line);r=record['row'];assert sha(r)==record['sha256'];key=(r['trial'],r['arm'],r['control']);assert key not in seen;seen[key]=r;rows.append(r)
 assert set(seen)=={(t,a,c) for t in trial_ids for a in ARMS for c in (False,True)}
 if regenerate:
  for t in trial_ids:
   for g in generate(t):
    r=seen[(t,g['arm'],False)]
    assert all(r[k]==v for k,v in g.items()),('seed replay',t,g['arm'])
 H=run_node('detect.cjs',[r['S'] for r in rows])
 for r,h in zip(rows,H):
  assert r['H']==h and canon(r['measurement'])==canon(measure(r['S'],h)),('measurement',r['trial'],r['arm'])
  for w in h:
   a=r['S'][w['i']][w['start']:w['end']];b=r['S'][w['j']][w['other_start']:w['other_end']];mapping=dict(w['arrows'])
   assert len(set(mapping.values()))==len(mapping) and len(a)==len(b)==w['length'] and all(mapping[x]==y for x,y in zip(a,b))
  if r['control']:null_audit(seen[(r['trial'],r['arm'],False)],r)
 # Exact deterministic null seed replay detects changed nulls even with valid constraints.
 null_inputs=[{'trial':r['trial'],'arm':r['arm'],'S':r['S'],'H':r['H']} for r in rows if not r['control']]
 new=run_node('null.cjs',null_inputs)
 for z,p in zip(new,null_inputs):
  r=seen[(p['trial'],p['arm'],True)];assert r['S']==z['S'] and r['null_info']==z['info']
 return rows
REF={'flatness':155.4469328140214,'b':110.9041095890411,'bc':92.26900584795321,'T_b':7116.508650519031,'T_bc':6863.093117408906,'EW_b':.08782557042401293,'F_early':.06060606060606061,'F_late':.5151515151515151,'log_rate_slope':.010473108393564188,'R_early_over_R_flat':.4958886780518659}
M_NAMES=['F_early','F_late','log_rate_slope','R_early_over_R_flat']
def quantile(values,p):
 a=sorted(math.inf if x=='+inf' else x for x in values if x is not None)
 return (a[max(0,math.ceil(p*len(a))-1)] if a else None)
def clean(x):
 if isinstance(x,float) and not math.isfinite(x):return '+inf' if x>0 else '-inf'
 if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [clean(v) for v in x]
 return x
def distribution(values,ref=None):
 a=[math.inf if x=='+inf' else x for x in values if x is not None]
 if not a:return {'n':0,'missing':len(values),'median':None,'central95':None,'inside':False if ref is not None else None}
 lo=quantile(a,.025);hi=quantile(a,.975)
 return clean({'n':len(a),'missing':len(values)-len(a),'median':statistics.median(a),'central95':[lo,hi],'inside':lo<=ref<=hi if ref is not None else None})
def signs(rows):
 x={(r['trial'],r['arm']):r for r in rows if not r['control']};nplus=nminus=ties=missing=0
 for t in sorted({t for t,a in x if a=='LF3'}):
  a=x[(t,'LF3')]['measurement']['return']['E8'];b=x[(t,'K0')]['measurement']['return']['E8']
  if a is None or b is None:missing+=1;continue
  f,g=Fraction(*a),Fraction(*b);nplus+=f<g;nminus+=f>g;ties+=f==g
 n=nplus+nminus;numer=sum(math.comb(n,k) for k in range(nplus,n+1));return {'decreases':nplus,'increases':nminus,'ties':ties,'missing':missing,'nonzero':n,'p_numerator':numer,'p_denominator':2**n,'p':numer/2**n,'attainable_floor':2**-n}
def cells(rows):
 out={}
 for arm,control in itertools.product(ARMS,(False,True)):
  population=[r for r in rows if r['arm']==arm and r['control']==control]
  books=sorted({str(r['book']['id']) for r in population})
  selectors=[('pooled',lambda r:True),('en',lambda r:r['language']=='en'),('fi',lambda r:r['language']=='fi')]+[(f'book_{b}',lambda r,b=b:str(r['book']['id'])==b) for b in books]
  for name,select in selectors:
   rr=[r for r in population if select(r)];ms=[r['measurement'] for r in rr];vals={}
   for item,ref in REF.items():
    values=[m['scalars'][item] if item in m['scalars'] else m['marginals'][M_NAMES.index(item)] for m in ms];vals[item]=distribution(values,ref)
   ret=[m['return'] for m in ms];graph=[m['graph'] for m in ms];sc=[m['scalars'] for m in ms]
   rh=sum((collections.Counter({int(k):v for k,v in r['run_histogram'].items()}) for r in ret),collections.Counter());full=sum((collections.Counter({int(k):v for k,v in r['full_suffix_histogram'].items()}) for r in ret),collections.Counter())
   cell={'n':len(rr),'coverage':vals,'coverage_count':sum(v['inside'] for v in vals.values()),'floors':{k:sum(g['hits'][k] for g in graph) for k in C.FLOORS},'joint_six':sum(g['joint'] for g in graph),'unknown_closure':sum(g['closure_status']=='UNKNOWN' for g in graph),'doubles':sum(s['doubles'] for s in sc),'E8':distribution([float(Fraction(*r['E8'])) if r['E8'] else None for r in ret]),'S2':distribution([r['S2'] for r in ret]),'b':distribution([s['b'] for s in sc]),'C6':distribution([s['C6'] for s in sc]),'runs':dict(sorted(rh.items())),'full_suffix_runs':dict(sorted(full.items())),'run13_events':sum(v for k,v in rh.items() if k>=13),'packets_run13':sum(any(int(k)>=13 and v for k,v in r['run_histogram'].items()) for r in ret),'full_suffix_packets_run13':sum(any(int(k)>=13 and v for k,v in r['full_suffix_histogram'].items()) for r in ret),'templates':sum(r['templates'] for r in ret),'packets_template':sum(r['templates']>0 for r in ret),'d24_pairs':sum(r['d24_pairs'] for r in ret),'pair_denominator':36*len(rr)}
   if control:cell['null_free_positions']=sum(r['null_info']['free_positions'] for r in rr);cell['null_changed_positions']=sum(r['null_info']['changed_positions'] for r in rr);cell['null_accepted']=sum(r['null_info']['accepted'] for r in rr);cell['null_duplicate_originals']=sum(r['S']==next(a['S'] for a in rows if not a['control'] and a['trial']==r['trial'] and a['arm']==r['arm']) for r in rr);cell['null_duplicate_packets']=len(rr)-len({sha(r['S']) for r in rr})
   out[f'{arm}/{"null" if control else "original"}/{name}']=cell
 return out
def decide(s,x,status='complete'):
 components={'sign':s['missing']==0 and s['p']<.01,'zero_doubles':x['doubles']==0,'six_floors':all(v>=7 for v in x['floors'].values()) and x['unknown_closure']==0,'ten_coverage':x['coverage_count']==10}
 verdict='CAPPED' if status=='capped' else 'IMPLEMENTATION_FAIL' if status=='implementation_fail' else 'REPLICATES' if all(components.values()) else 'DOES_NOT_REPLICATE'
 return {**components,'verdict':verdict}
def report(rows,status='complete'):
 c=cells(rows);s=signs(rows);return {'cells':c,'signs':s,'decision':decide(s,c['LF3/original/pooled'],status)}
def finalize(path,trial_ids,status='complete'):
 return report(validate(path,trial_ids),status)
def pilot_power(s):
 n=s['decreases']+s['increases']+s['ties'];assert n==8 and s['missing']==0
 t=s['ties']/n;p=s['decreases']/(s['decreases']+s['increases']) if s['decreases']+s['increases'] else 0
 power=0.0
 for k in range(65):
  prob=math.comb(64,k)*(1-t)**k*t**(64-k)
  for wins in range(k+1):
   if sum(math.comb(k,j) for j in range(wins,k+1))/2**k<.01:power+=prob*math.comb(k,wins)*p**wins*(1-p)**(k-wins)
 return {'pilot_n':n,'pilot_signs':s,'tie_rate':t,'p_decrease_given_nontie':p,'pilot_attainable_floor':s['attainable_floor'],'n64_attainable_floor_if_no_ties':2**-64,'n64_plugin_power':power,'conditional':'plug-in probabilities from eight groups; highly uncertain; not a physical guarantee'}
