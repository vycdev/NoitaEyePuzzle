"""Step 520 continuation: fixed law/menu, preflight, pilot, sealed census, rebuild."""
import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[n]='1'
from sweep520 import *
from collections import defaultdict
import csv, io
from copy import deepcopy
from fractions import Fraction
from moment520 import operators

def independent_k(k,pi,hist,T=64):
 C,B,reward=operators(k,pi);p=np.array(hist,float);p/=sum(p);out=np.zeros(T)
 for K in range(1,T+2):
  weight=p[K] if K<=T else sum(p[T+1:]);H=np.eye(k['N'])
  for t in range(T+1):
   if t:out[t-1]+=weight*reward(H,t<K)
   if t<T:H=(B if t<K else C)(H)
 return out

def tiny_physical(k,pi,khist,T):
 # Merge identical physical deck pairs after explicitly applying each legal path step.
 U=k['actions'];r=k['read'];A=len(r);out=[F(0)]*T
 for K,kw in khist:
  states={(tuple(range(k['N'])),tuple(range(k['N']))):kw}
  for t in range(T+1):
   diff=t<K; pairs=[(a,b,pi[a]*pi[b]/(1-sum(x*x for x in pi))) for a in range(A) for b in range(A) if a!=b] if diff else [(a,a,pi[a]) for a in range(A)]
   if t:out[t-1]+=sum((w*p for (x,y),w in states.items() for a,b,p in pairs if x[r[a]]==y[r[b]]),F(0))
   if t<T:
    nxt=defaultdict(F)
    for (x,y),w in states.items():
     for a,b,p in pairs:nxt[(tuple(x[i] for i in U[a]),tuple(y[i] for i in U[b]))]+=w*p
    states=nxt
 return out

def mathematical_toy(k,counts,hist,T):
 # Exact integer-matrix recurrence independently organized from physical paths.
 return exact_curve(k,counts,hist,T)

def gate(e,l,s):return decision(e,l,s)
def table_validate(rows,ids,laws_,reference=None):
 assert len(rows)==len(ids) and [tuple(r['id']) for r in rows]==ids
 for r in rows:
  assert r['legal'] and len(r['books'])==len(laws_)
  assert [x['book'] for x in r['books']]==[b['book'] for b in laws_]
  bs=[(b['language'],np.array(x['lag'],float)) for b,x in zip(laws_,r['books'])]
  assert all(len(v)==64 and np.isfinite(v).all() and np.min(v)>-1e-10 and np.max(v)<1+1e-10 for _,v in bs)
  ls,bal=combine(bs);assert r['balanced']==stats(bal) and r['languages']=={l:stats(v) for l,v in ls.items()}
 if reference is not None:assert canonical(rows)==canonical(reference)
 return True

def alias_inventory():
 g=defaultdict(list)
 for c in MENU:
  ks=[key(*c,A) for A in (27,30)];assert all(valid(k) for k in ks);g[sha(canonical([k['actions'] for k in ks]))].append(list(c))
 return dict(nominal=len(MENU),distinct=len(g),alias_excess=len(MENU)-len(g),groups=[v for v in g.values() if len(v)>1])

def summarize(rows,certs):
 cert={tuple(c['id']):c for c in certs};out=[]
 for r in rows:
  s=r['balanced'];ms=s['margins'];c=tuple(r['id']);near=abs(ms[0])<=1e-8 or abs(ms[1])<=1e-8 or abs(ms[2])<=1e-6
  apparent=gate(*[F(str(s[x])) for x in ('early','late','S2')])
  if c in cert: verdict='PASS' if cert[c]['decision'] else 'FAIL'
  elif near or apparent:verdict='UNKNOWN'
  else:verdict='FAIL'
  out.append(dict(id=r['id'],balanced=s,languages=r['languages'],decision=verdict,exact_certified=c in cert))
 return out

def frontier(rows):
 # Maximize all three nonnegative-is-good margins, no arbitrary scalar score.
 vals=[r['balanced']['margins'] for r in rows]
 return [r['id'] for i,r in enumerate(rows) if not any(i!=j and all(a>=b for a,b in zip(v,vals[i])) and any(a>b for a,b in zip(v,vals[i])) for j,v in enumerate(vals))]

def render(rows,certs):
 sm=summarize(rows,certs);f=frontier(sm);out=io.StringIO();w=csv.writer(out);w.writerow(['w','m','b','language','early','late','ratio','difference','lag9_32','lag33_64','S2','margin_early','margin_ratio','margin_S2','balanced_decision','exact_certified'])
 for r in sm:
  for lang,s in [('balanced',r['balanced'])]+list(r['languages'].items()):w.writerow(r['id']+[lang]+[s[x] for x in ('early','late','ratio','difference','lag9_32','lag33_64','S2')]+s['margins']+[r['decision'],r['exact_certified']])
 return out.getvalue(),dict(rows=len(sm),passed=[r['id'] for r in sm if r['decision']=='PASS'],unknown=[r['id'] for r in sm if r['decision']=='UNKNOWN'],failed=sum(r['decision']=='FAIL' for r in sm),pareto=f,secondary_language_hits=[dict(id=r['id'],language=l) for r in sm for l,s in r['languages'].items() if gate(*[F(str(s[x])) for x in ('early','late','S2')])])

def preflight():
 # Tests written before renewed pilot; fixtures cover reporting as well as gate.
 tests=[((F(1,25),F(1,25),50),False),((F(1,25),F(7,100),96),False),((F(1,25),F(7,100),90),True),((F(0),F(1,100),90),True),((F(0),F(0),0),False)]
 assert all(gate(*x)==expected for x,expected in tests)
 dummy_laws=[{'book':i,'language':'en' if i<3 else 'fi'} for i in range(9)]
 def mk(c,v):
  bs=[(b['language'],np.array([v]*64)) for b in dummy_laws];ls,bal=combine(bs)
  return dict(id=list(c),legal=True,books=[dict(book=b['book'],lag=a.tolist()) for b,(_,a) in zip(dummy_laws,bs)],languages={l:stats(v) for l,v in ls.items()},balanced=stats(bal))
 good=[mk((16,1,0),.01),mk((16,1,1),.02)];ids=[(16,1,0),(16,1,1)];table_validate(good,ids,dummy_laws,good)
 for kind in ('identity','missing','duplicate','rehashed_value'):
  bad=deepcopy(good)
  if kind=='identity':bad[0]['id']=[16,2,0]
  elif kind=='missing':bad.pop()
  elif kind=='duplicate':bad[1]=bad[0]
  else:
   bad[0]=mk((16,1,0),.03);sha(canonical(bad)) # internally consistent forged values, rehashed
  try:table_validate(bad,ids,dummy_laws,good)
  except AssertionError:continue
  raise AssertionError('consumer accepted '+kind)
 csv_text,summary=render(good,[]);assert len(list(csv.reader(io.StringIO(csv_text))))==7 and summary['rows']==2 and len(summary['pareto'])>=1
 # Exercise report consumers with exact pass and zero-early fixtures, not just gate.
 synthetic=deepcopy(good)
 for row,(e,l,s) in zip(synthetic,[(0.,.01,90.),(.04,.07,96.)]):row['balanced'].update(early=e,late=l,S2=s,margins=[.05-e,2*l-3*e,95-s])
 _,z=render(synthetic,[dict(id=synthetic[0]['id'],decision=True)]);assert z['passed']==[synthetic[0]['id']] and z['failed']==1
 # Empty destination read/write, semantic rebuild compare and value fault.
 p=GEN/'preflight_empty';p.mkdir(exist_ok=True);f=p/'fixture.json';assert not f.exists();save(f,good);roundtrip=json.loads(f.read_text());table_validate(roundtrip,ids,dummy_laws,good);f.unlink();p.rmdir()
 return dict(gate_cases=len(tests),consumer_faults=['identity','missing','duplicate','rehashed_value'],csv_rows=6,empty_rebuild='PASS')

def toys():
 out=[]
 for A,counts in [(2,[1,2]),(3,[1,2,3])]:
  N=4; U=[[(i+a+1)%N for i in range(N)] for a in range(A)];k=dict(N=N,A=A,read=list(range(A)),actions=U);hist=[0]*130;hist[1]=1;hist[5]=2;hist[65]=1
  p=[F(x,sum(counts)) for x in counts];physical=tiny_physical(k,p,[(1,F(1,4)),(5,F(1,2)),(65,F(1,4))],64);exact=mathematical_toy(k,counts,hist,64)
  assert physical==exact
  # Show that swapped update orientation is detected by a noncommuting fixture separately.
  out.append(dict(A=A,lags=64,boundary_lags=[1,4,5,8,32,64],match=True,exact_sha256=sha(canonical([str(x) for x in exact]))))
 return out

def pilot(laws_):
 checks=controls();toys_=toys();mx=0.;t=time.monotonic();rows=[]
 for c in [(30,1,0),(38,1,0)]:
  row=cell(c,laws_);rows.append(row)
  for b,stored in zip(laws_,row['books']):
   pi=np.array(b['counts'],float)/b['total'];z=independent_k(key(*c,len(pi)),pi,b['K_histogram']);err=max(abs(z-np.array(stored['lag'])));mx=max(mx,float(err));assert err<1e-11
 cor=rows[0]['balanced'];ref=next(x for x in json.loads((ROOT/'results/marathon29_rising_onset_20261030/PREDICTIONS.json').read_text())['rows'] if x['id']=='COR30');assert abs(cor['early']-ref['early'])<1e-11 and abs(cor['late']-ref['late'])<1e-11
 table_validate(rows,[(30,1,0),(38,1,0)],laws_);return rows,dict(seconds=time.monotonic()-t,independent_K_lags=64,independent_book_cell_comparisons=18,max_error=mx,physical_toys=toys_,previous_controls=checks)

def execute():
 clock('continuation_preflight_start');laws_=laws();prep=preflight();aliases=alias_inventory();save(D/'CONTINUATION_FREEZE.json',dict(prior_pilot_exposed=True,prior_partial_sweep_discarded=True,unchanged_menu=MENU,source_law_sha256=sha((ROOT/'results/marathon29_rising_onset_20261030/SOURCE_LAWS.json').read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),preflight=prep,alias_inventory=aliases,thresholds='early<=1/20; 2late>=3early, not both zero; S2<=95',arithmetic_uncertainty='Margins bounded conservatively by 1e-8 for rate margins and 1e-6 for S2; exact-certify every apparent pass and all boundary cases within those bounds.'))
 clock('continuation_preflight_checkpoint');clock('continuation_pilot_start');rows,p=pilot(laws_);save(D/'CONTINUATION_PILOT.json',dict(controls=p,rows=[{k:v for k,v in r.items() if k!='books'} for r in rows]));clock('continuation_pilot_checkpoint')
 # Forecast based on original pure production-cell time, plus pilot and certification reservation.
 elapsed=(datetime.now(timezone.utc)-START).total_seconds();forecast=json.loads((D/'PILOT.json').read_text())['two_pass_forecast_seconds'];remaining=LIMIT-elapsed
 if forecast+1800>remaining:
  save(D/'STATUS.json',dict(status='TIME_LIMIT',remaining=remaining,forecast=forecast,nominal=312,unknown=312));return
 clock('continuation_sweep_start');first=[cell(c,laws_) for c in MENU];table_validate(first,MENU,laws_);save(GEN/'table.json',first);seal=sha((GEN/'table.json').read_bytes());save(D/'SEAL.json',dict(table_sha256=seal,rows=312));clock('continuation_sweep_sealed')
 targets=[r for r in first if gate(*[F(str(r['balanced'][x])) for x in ('early','late','S2')]) or abs(r['balanced']['margins'][0])<=1e-8 or abs(r['balanced']['margins'][1])<=1e-8 or abs(r['balanced']['margins'][2])<=1e-6 or r['id']==[30,1,0]]
 save(D/'CERT_TARGETS.json',dict(ids=[r['id'] for r in targets]));clock('exact_certification_start');certs=[]
 for r in targets:
  if (datetime.now(timezone.utc)-START).total_seconds()>LIMIT-1200:raise TimeoutError('delivery reserve reached in exact certification')
  c=certificate(tuple(r['id']),laws_);certs.append(c);save(GEN/'certificates.json',certs);clock('certificate_'+ '_'.join(map(str,r['id'])))
  e,l,s=(float(F(c[x])) for x in ('early','late','S2'));v=r['balanced'];assert abs(e-v['early'])<1e-8 and abs(l-v['late'])<1e-8 and abs(s-v['S2'])<1e-6
 clock('exact_certification_checkpoint');csv_text,summary=render(first,certs);save(D/'SUMMARY.json',summary);(D/'TABLE.csv').write_text(csv_text)
 clock('empty_rebuild_start');laws2=laws();assert canonical(laws_)==canonical(laws2);assert alias_inventory()==aliases
 second=[cell(c,laws2) for c in MENU];table_validate(second,MENU,laws2,first);csv2,summary2=render(second,certs);assert csv2==csv_text and summary2==summary
 cert2=[certificate(tuple(r['id']),laws2) for r in targets];assert certs==cert2
 save(GEN/'rebuild.json',second);save(D/'REBUILD.json',dict(status='PASS',source_laws=True,menu=True,table_semantic=True,table_csv=True,summary=True,certificates=True,table_sha256=sha((GEN/'rebuild.json').read_bytes())))
 save(D/'CERTIFICATES.json',dict(certificates=certs));save(D/'STATUS.json',dict(status='COMPLETE',nominal=312,distinct=aliases['distinct'],passes=len(summary['passed']),unknown=len(summary['unknown']),sealed_sha256=seal));clock('empty_rebuild_checkpoint')
if __name__=='__main__':
 try:execute()
 except Exception as e:
  save(D/'STATUS.json',dict(status='TIME_LIMIT' if isinstance(e,TimeoutError) else 'FAILED_CONTROL',error=repr(e),unfinished=True));raise
