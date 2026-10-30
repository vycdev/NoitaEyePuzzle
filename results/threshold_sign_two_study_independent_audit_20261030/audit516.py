#!/Users/vycdev/eyeloop/venv/bin/python
"""Finite, score-only threshold-sign recount. No packet or source access."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json, math, statistics, hashlib, itertools, sys, time
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.stats import beta
R=Path(__file__).resolve().parent; G=R/'generated'
A=['OR4_SUF_0.375','OR3_SUF_0.875','OR2_FULL_0.3125']
B=['OR0','OR1','OR2','OR3','OR4','AP0','AP1','AP2','AP3','AP4','R8']
F={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
TH=.227

def dumps(x): return json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n'
def write(p,x): p.write_text(dumps(x))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def tail(k,n): return Fraction(sum(math.comb(n,i) for i in range(k,n+1)),2**n)
def signs(rows,arms):
 out={}
 for arm in arms:
  v=[r['E8'] for r in rows if r['id']==arm]; above=sum(x is not None and x>TH for x in v); below=sum(x is not None and x<TH for x in v); tie=sum(x is not None and x==TH for x in v); undef=sum(x is None for x in v)
  for direction,k in [('above',above),('below',below)]:
   p=tail(k,above+below); out[arm+':'+direction]={'above':above,'below':below,'tie':tie,'undefined':undef,'n':above+below,'raw_fraction':str(p),'raw_p':float(p)}
 order=sorted(out,key=lambda k:(Fraction(out[k]['raw_fraction']),k)); running=Fraction(0)
 for i,k in enumerate(order):
  running=max(running,min(Fraction(1),Fraction(out[k]['raw_fraction'])*(len(order)-i))); out[k]['holm_fraction']=str(running);out[k]['holm_p']=float(running);out[k]['rank']=i+1
 return out

def checked_row(r):
 r=dict(r); counts=r['lag_counts']; assert len(counts)>=32 and all(isinstance(x,int) and x>=0 for x in counts)
 s=sum(counts[:32]); e=sum(counts[:8])/s if s else None
 assert r['S2']==s and (r['E8']==e or (r['E8'] is None and e is None))
 hits={k:r[k]>=v for k,v in F.items()}; hits['closures'] &= r['closure_status']!='UNKNOWN'; hits['triangle_agreements'] &= r['triangle_failures']==0
 joint=all(hits.values()); corner=joint and 55<=s<=80 and e is not None and e<=TH
 r.update(hits=hits,joint=joint,corner=corner)
 return r

def adapter(r):
 return {k:r[k] for k in ('id','trial','language','book','S2','E8','lag_counts','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures') if k in r} | {k:r[k] for k in ('events','risk') if k in r}

def validate(rows,trial_ids,arms):
 seen=set()
 for r in rows:
  key=(r['trial'],r['id']); assert key not in seen; seen.add(key); checked_row(r)
 assert seen==set(itertools.product(trial_ids,arms))
 for t in trial_ids:
  rr=[r for r in rows if r['trial']==t]; assert len({r['language'] for r in rr})==1 and len({json.dumps(r['book'],sort_keys=True) for r in rr})==1

def aggregate(rows,reps=4000):
 rng=np.random.default_rng(516009000); out={}
 for arm in sorted({r['id'] for r in rows}):
  rr=[checked_row(r) for r in rows if r['id']==arm]; n=len(rr); k=sum(r['joint'] for r in rr); vals=[r['E8'] for r in rr if r['E8'] is not None]
  groups=[[r['E8'] for r in rr if r['language']==lang] for lang in ('en','fi')]; ci=None
  if all(groups) and all(x is not None for g in groups for x in g):
   ds=[]
   for _ in range(reps): ds.append(statistics.median([g[int(i)] for g in groups for i in rng.integers(0,len(g),len(g))]))
   ci=[float(x) for x in np.quantile(ds,[.025,.975])]
  ev=[sum(r.get('events',[0]*64)[i] for r in rr) for i in range(64)]; risk=[sum(r.get('risk',[0]*64)[i] for r in rr) for i in range(64)]; e1,e2=sum(ev[:4]),sum(ev[4:8]);q1,q2=sum(risk[:4]),sum(risk[4:8]);h=(e2/q2)/(e1/q1) if e1 and q1 and q2 else None
  out[arm]={'n':n,'S2':statistics.median(r['S2'] for r in rr),'E8':statistics.median(vals) if vals else None,'E8_CI':ci,'joint':k,'joint_CI':[float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.],'corner':sum(r['corner'] for r in rr),'floor_hits':{f:sum(r['hits'][f] for r in rr) for f in F},'events':ev,'risk':risk,'H':h}
 return out

def decision(c,control=True):
 best=min(A,key=lambda a:(-c[a]['corner'],c[a]['E8'] if c[a]['E8'] is not None else math.inf,abs(c[a]['S2']-67),A.index(a)))
 kill=c[best]['corner']>0 and c[best+'_NULL']['corner']>=c[best]['corner']; esc=[a for a in A if c[a]['E8'] is not None and c[a]['E8']<=TH and 55<=c[a]['S2']<=80 and c[a]['joint']>=10]; no=all(c[a]['E8_CI'] is not None and c[a]['E8_CI'][0]>TH for a in A)
 v='FAILED_CONTROL' if not control else 'NULL_REACHES' if kill else 'NO_TWO_LEVER_ESCAPE' if no else 'TWO_LEVER_ESCAPE' if esc else 'TWO_LEVER_PARTIAL'
 return {'best':best,'null_kill':kill,'escape':esc,'verdict':v,'hazard_mismatch':[a for a in esc if c[a]['H'] is not None and c[a]['H']<=1] if v=='TWO_LEVER_ESCAPE' else []}

def report(x):
 return '\n'.join(f"{stage}: {a}: n={z['n']} S2={z['S2']} E8={z['E8']} joint={z['joint']} corner={z['corner']}" for stage in sorted(x['cells']) for a,z in sorted(x['cells'][stage].items()))+'\n'
def build(data,studies,reps=4000):
 cells={}; tests={}; boundary=[]
 for stage,rows in data.items():
  rows=[checked_row(r) for r in rows]; cells[stage]=aggregate(rows,reps); tests[stage]=signs(rows,A if stage.startswith('484') else B)
  for r in rows:
   if r['S2']:
    exact=Fraction(sum(r['lag_counts'][:8]),r['S2']); rational=(exact>Fraction(227,1000))-(exact<Fraction(227,1000)); numeric=(r['E8']>TH)-(r['E8']<TH)
    if rational!=numeric: boundary.append({'stage':stage,'id':r['id'],'trial':r['trial'],'exact':str(exact),'binary64':r['E8']})
 x={'cells':cells,'tests':tests,'boundary_disagreements':boundary,'family':{'484':'six threshold directions per stage','419':'22 threshold directions pilot descriptive'}}
 if '484main' in cells: x['decision']=decision(cells['484main'])
 if '419pilot' in cells: x['419_stop']={'K0_joint':cells['419pilot']['K0']['joint'],'required':2,'main':'NOT_RUN'}
 x['prose']=report(x);return x

def verify(data,x,reps=4000): assert x==build(data,None,reps), 'semantic recalculation mismatch'

def instrument():
 # Literal enumeration is independent of the combinatorial tail implementation.
 for n in range(13):
  vectors=list(itertools.product((0,1),repeat=n))
  for k in range(n+1): assert tail(k,n)==Fraction(sum(sum(v)>=k for v in vectors),len(vectors))
 assert [tail(k,4) for k in (0,1,2,3,4)]==list(map(Fraction,['1','15/16','11/16','5/16','1/16']))
 # Six equal p values are adjusted monotonically and ties stable.
 fake=[{'id':a,'E8':.3} for a in A for _ in range(4)]; t=signs(fake,A); assert all(t[a+':above']['holm_fraction']=='3/8' for a in A)
 for a in A: assert t[a+':below']['holm_fraction']=='1'
 # Opposing comparator fixtures: threshold and paired signs point opposite ways.
 for arm,nat in ((.3,.4),(.2,.1)):
  for a in A:
   rows=[{'id':a,'E8':arm,'trial':i} for i in range(32)]; observed=signs(rows,[a]); direction='above' if arm>TH else 'below'; paired='above' if arm>nat else 'below'; assert direction!=paired and observed[a+':'+direction]['raw_fraction']==str(Fraction(1,2**32))
 # Full-schema rows, serialized through producer, validator, reporter and empty rebuild.
 def row(t,a,val=.2,s=60):
  count=[0]*64; count[0]=round(val*s);count[8]=s-count[0]
  return {'id':a,'trial':t,'language':'en' if t%2==0 else 'fi','book':{'id':t},'S2':s,'E8':count[0]/s if s else None,'lag_counts':count,'events':[0]*64,'risk':[0]*64,**{k:v for k,v in F.items()},'closure_status':'EXACT','triangle_failures':0}
 arms=A+[a+'_NULL' for a in A]; rows=[row(i,a) for i in range(32) for a in arms]; validate(rows,range(32),arms)
 raw=json.loads(dumps({'484main':[adapter(r) for r in rows]})); result=build(raw,None,4); verify(raw,json.loads(dumps(result)),4)
 base=checked_row(row(0,A[0],.2,60)); assert base['corner']; z=row(0,A[0]);z['closure_status']='UNKNOWN';assert not checked_row(z)['joint'];z=row(0,A[0]);z['triangle_failures']=1;assert not checked_row(z)['joint'];z=row(0,A[0]);z['extras']=12;assert not checked_row(z)['joint']
 for s in (55,80): assert checked_row(row(0,A[0],.2,s))['corner']
 z=row(0,A[0],0,0);assert checked_row(z)['E8'] is None
 # Literal threshold tie, undefined, and fractional boundary.
 tt=signs([{'id':'X','E8':.227},{'id':'X','E8':None},{'id':'X','E8':.3}],['X']);assert (tt['X:above']['tie'],tt['X:above']['undefined'])==(1,1)
 c=result['cells']['484main'];
 for a in A: c[a+'_NULL']['corner']=0
 assert decision(c)['verdict']=='TWO_LEVER_ESCAPE';assert decision(c,False)['verdict']=='FAILED_CONTROL'
 for a in A: c[a]['corner']=0;c[a+'_NULL']['corner']=0;c[a]['E8']=.3;c[a]['E8_CI']=[.3,.4]
 assert decision(c)['verdict']=='NO_TWO_LEVER_ESCAPE';c[A[0]]['E8_CI']=[.227,.4];assert decision(c)['verdict']=='TWO_LEVER_PARTIAL';c[A[0]]['corner']=1;c[A[0]+'_NULL']['corner']=1;assert decision(c)['verdict']=='NULL_REACHES'
 # Rehashed corruptions go through numerical recomputation, not a checksum check.
 good=build(raw,None,4); rejects=[]
 for name,change in [('denominator',lambda x:x['tests']['484main'][A[0]+':above'].__setitem__('n',31)),('direction',lambda x:x['tests']['484main'][A[0]+':above'].__setitem__('raw_p',0.123)),('family',lambda x:x['family'].__setitem__('484','paired')),('holm',lambda x:x['tests']['484main'][A[0]+':above'].__setitem__('holm_p',.1)),('order',lambda x:x['tests']['484main'][A[0]+':above'].__setitem__('rank',99)),('verdict',lambda x:x['decision'].__setitem__('verdict','WRONG')),('prose',lambda x:x.__setitem__('prose','wrong'))]:
  bad=json.loads(dumps(good));change(bad); payload=dumps(bad);hashlib.sha256(payload.encode()).hexdigest()
  try: verify(raw,json.loads(payload),4)
  except AssertionError: rejects.append(name)
 assert len(rejects)==7
 for badrows in (rows[:-1],rows+[rows[0]],rows[:1]+[dict(rows[1],id='SWAPPED')]+rows[2:]):
  try: validate(badrows,range(32),arms);raise RuntimeError('failed to reject identity')
  except AssertionError: pass
 write(R/'INSTRUMENT.json',{'sign_vectors_exhausted':sum(2**n for n in range(13)),'opposed_32_group_controls':'PASS both directions','serialized_empty_rebuild':'PASS','corruptions_rejected':rejects,'identity_controls':'PASS','verdict_controls':'PASS','sensitivity':'deterministic fixtures only; no population power'})

P503=R.parent/'calibrated_key_source_independent_audit_20261030'
P484=Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/key_source_calibrated_window_fresh_run_20261030')
P419=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/structured_key_dose_frontier_20261030')

def projection():
 manifest503=json.loads((P503/'GENERATED_MANIFEST.json').read_text()); manifest419=json.loads((P419/'GENERATED_MANIFEST.json').read_text()); auth=[]
 def authenticate(p,expected):
  d=sha(p);assert d==expected;auth.append({'path':str(p),'sha256':d,'bytes':p.stat().st_size})
 def from503(name):
  ent=next(x for x in manifest503['files'] if x['path']=='generated/'+name); p=P503/ent['path'];authenticate(p,ent['sha256']);return json.loads(p.read_text())
 data={}
 for stage in ('pilot','main'):
  rows=from503(stage+'_full_sealed_rows.json'); graph=from503(stage+'_full_shared_graph.json'); gm={(r['trial'],r['id']):r for r in graph};assert len(gm)==len(graph)==len(rows)
  result=[]
  for r in rows:
   g=gm[(r['trial'],r['id'])]; q=adapter(r|g); z=checked_row(q);assert z['hits']==r['hits'] and z['joint']==r['joint'] and z['corner']==r['corner'];result.append(q)
  data['484'+stage]=result
 p=P419/'generated/pilot_scores.jsonl';ent=next(x for x in manifest419['files'] if x['path']==str(p));authenticate(p,ent['sha256']);rows=[]
 with p.open() as f:
  for line in f:
   r=json.loads(line); assert r['control']==r['id'].endswith('_NULL'); q=adapter(r); z=checked_row(q);assert z['joint']==r['joint']; rows.append(q)
 data['419pilot']=rows
 proto484=json.loads((P484/'PROTOCOL.json').read_text());proto419=json.loads((P419/'PILOT_PROTOCOL.json').read_text())
 for p in (P484/'PROTOCOL.json',P419/'PILOT_PROTOCOL.json',P419/'PILOT_CASES.csv'):
  auth.append({'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size,'authentication':'recorded; protocol/group identity cross-check'})
 for stage in ('pilot','main'):
  names=['NAT']+A+(['PLANT_FULL'] if stage=='pilot' else []); names += [n+'_NULL' for n in names];validate(data['484'+stage],proto484[stage+'_trials'],names)
 names=['K0']+B;names += [n+'_NULL' for n in names];validate(data['419pilot'],proto419['trials'],names)
 return data,auth

def pilot(data):
 subset={}
 for stage,rows in data.items():
  selected=[next(r['trial'] for r in rows if r['language']==lang) for lang in ('en','fi')];subset[stage]=[r for r in rows if r['trial'] in selected]
  validate(subset[stage],selected,sorted({r['id'] for r in rows}))
 # Exercises the same serialized adapter, reducer, reporting and comparison route.
 x=build(json.loads(dumps(subset)),None,100);verify(subset,json.loads(dumps(x)),100)
 return subset,x

if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='instrument': instrument()
 elif cmd=='pilot':
  start=time.monotonic();data,auth=projection();subset,x=pilot(data);write(G/'pilot_rows.json',subset);write(G/'pilot_result.json',x);write(R/'INPUT_AUTHENTICATION.json',auth);write(R/'PILOT_SEAL.json',{'rows_sha256':sha(G/'pilot_rows.json'),'result_sha256':sha(G/'pilot_result.json'),'counts':{k:len(v) for k,v in subset.items()},'elapsed_seconds':time.monotonic()-start,'forecast':'two full reductions plus 4000 bootstrap draws and rebuilds; measured in full stage; no sampling changes'})
 elif cmd=='full':
  data,auth=projection();write(G/'score_projection.json',data);t=time.monotonic();x=build(data,None);write(G/'sealed_result.json',x);write(R/'CENSUS_SEAL.json',{'projection_sha256':sha(G/'score_projection.json'),'result_sha256':sha(G/'sealed_result.json'),'counts':{k:len(v) for k,v in data.items()},'elapsed_seconds':time.monotonic()-t})
 elif cmd=='rebuild':
  data=json.loads((G/'score_projection.json').read_text());x=build(data,None);write(G/'rebuild_result.json',x);assert (G/'rebuild_result.json').read_bytes()==(G/'sealed_result.json').read_bytes();verify(data,x);write(R/'REBUILD.json',{'sealed_sha256':sha(G/'sealed_result.json'),'rebuild_sha256':sha(G/'rebuild_result.json'),'byte_identical':True})
