import os,sys,json,time,math,hashlib,datetime,statistics,itertools,subprocess,importlib.util,copy
from fractions import Fraction
from pathlib import Path
O=Path(__file__).resolve().parent; G=O/'generated';ROOT=O.parents[1]; B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029')
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[v]='1'
os.environ.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='234000000')
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'results/canonical_saved_card_census_20261029'));import counters as C
sys.path.insert(0,str(ROOT/'results/exact_rational_scalar_census_20261029'));import scalars as X
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts');import marathon8b_card_20261029 as card
sp=importlib.util.spec_from_file_location('independent',B/'independent.py');ind=importlib.util.module_from_spec(sp);sp.loader.exec_module(ind)
START=datetime.datetime.fromisoformat('2026-10-29T18:12:10+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); sec=(now-START).total_seconds(); d=dict(stage=stage,utc=now.isoformat(),charged_seconds=sec)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(d)+'\n')
 print(json.dumps(d),flush=True);assert sec<10800;return sec
def dump(p,x):
 def clean(v):
  if isinstance(v,float) and not math.isfinite(v):return '+Infinity' if v>0 else '-Infinity'
  if isinstance(v,dict):return {k:clean(z) for k,z in v.items()}
  if isinstance(v,(list,tuple)):return [clean(z) for z in v]
  return v
 Path(p).write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.resolve()),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def node(jobs,name,salt=234000000):
 src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl');dump(src,jobs)
 env=os.environ.copy();env['EDIT_NAMESPACE']=str(salt)
 with (G/(name+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker_234_v2.cjs'),'batch',str(src),str(dst),str(time.time()+max(1,10800-clock(name+' worker check')-900))],env=env,stdout=f,stderr=f,check=True,timeout=max(1,10800-clock(name+' worker start')-900))
 return rows(dst)
def score(q):
 s=card.score(q)[0]; l=C.lag_count(q['S']);s.update(l);s['marginals']=C.marginals(l['counts'],l['bin_opportunities']);s.update({k:q[k] for k in ['id','trial','book','language']})
 b=X.b(q['S']);f=X.flatness(itertools.chain.from_iterable(q['S']));c=X.c6(q['S']);assert abs(float(b)-s['b'])<1e-9 and abs(float(f)-s['flatness'])<1e-9 and abs(float(c)-q['values']['C6'])<1e-9
 s['b_fraction']=[b.numerator,b.denominator];s['flat_fraction']=[f.numerator,f.denominator];s['C6_fraction']=[c.numerator,c.denominator];s['C6']=float(c)
 s['corner']=b>=Fraction('110.904') and l['S2']<=66;s['triple']=s['corner'] and c>=Fraction('32.5091324');s['onset']=s['triple'] and l['S2']>0 and 1000*sum(l['lag_counts'][:8])<=227*l['S2']
 assert l['S2']==q['values']['S2'];return s
def stats(vals,ref=None):
 a=sorted(x for x in vals if x is not None);n=len(a);lo=(n+39)//40;hi=(39*n+39)//40
 out=dict(n=n,missing=len(vals)-n,infinity=sum(math.isinf(x) for x in a),ranks=[lo,hi] if n else None,interval=[a[lo-1],a[hi-1]] if n else None,median=statistics.median(a) if n else None)
 if ref is not None:out.update(reference=ref,contains=bool(n and a[lo-1]<=ref<=a[hi-1]),le=sum(x<=ref for x in a),ge=sum(x>=ref for x in a))
 return out
def aggregate(a):
 n=len(a); assert n and len({(x['id'],x['trial']) for x in a})==n
 sc={k:stats([x[k] for x in a],v) for k,v in C.SCALARS.items()}; s2=stats([x['S2'] for x in a],66); e8=stats([x['E8'] for x in a],.227); eold=stats([x['E8'] for x in a],15/66)
 marg={k:stats([x['marginals'][i] for x in a],C.PUBLISHED[i]) for i,k in enumerate(C.MARGINAL_NAMES)}
 st={k:dict(hits=sum(x['hits'][k] is True for x in a),required=(n+9)//10) for k in C.FLOORS}
 for z in st.values():z['pass']=z['hits']>=z['required'];z['rate']=z['hits']/n
 joint=all(z['contains'] for z in sc.values()) and s2['contains'] and all(z['pass'] for z in st.values()) and not sum(x['doubles'] for x in a)
 return dict(n=n,counts={k:sum(x[k] for x in a) for k in ['corner','triple','onset']},scalars=sc,S2=s2,E8=e8,E8_historical=eold,C6=stats([x['C6'] for x in a]),marginals=marg,structure=st,zero_doubles=not any(x['doubles'] for x in a),v3=joint and eold['contains'],v5=joint and e8['contains'] and all(z['contains'] for z in marg.values()))
def finalizer(a,path):
 try:
  if not a:raise FileNotFoundError('missing records')
  z=aggregate(a);dump(path,dict(status='PASS',result=z));return 'PASS'
 except FileNotFoundError as e:dump(path,dict(status='INCOMPLETE',reason=str(e)));return 'INCOMPLETE'
 except Exception as e:dump(path,dict(status='DISCREPANCY',reason=str(e)));return 'DISCREPANCY'
def detect(qs,name):
 src=G/(name+'_detector_in.jsonl');dst=G/(name+'_detector_out.jsonl')
 with src.open('w') as f:
  for i,q in enumerate(qs):f.write(json.dumps(dict(uid=i,S=q['S']))+'\n')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'detector_234.cjs'),str(src),str(dst)],check=True,timeout=600)
 return rows(dst)
def fixtures():
 assert Fraction('110.904')==Fraction(13863,125) and Fraction('32.5091324')==Fraction(81272831,2500000)
 assert Fraction(227,1000)==Fraction('0.227');assert not (1000*15<=227*66) and 1000*14<=227*66
 assert C.lag_count([[1,2],[1,3]])['S2']==0 and C.lag_count([[1,2],[1,3]])['E8'] is None
 assert C.lag_count([[1,2,3,4],[1,9,3]])['lag_counts'][:3]==[1,0,0]
 assert X.flatness([0,0,1],2)==Fraction(1,3);assert X.flatness([],83) is None
 assert stats([1,1,None,math.inf],1)['contains'] and stats([None],1)['n']==0
 assert C.marginals([0]*5,[1]*5)==[None]*4
 assert X.c6([[0,1],[1,0]],(0,0),2)==X.direct_c6([[0,1],[1,0]],(0,0),2)
 q=rows(G/'replay_packets.jsonl')[0];v=score(q);assert v['S2'] and C.independent_returns(q['S'])['lag_counts']==v['lag_counts']
 det=detect([q],'fixture');assert det[0]['H']==q['H']
 direct=C.structure_count(q['S'],det[0]['H']);assert all(direct[k]==v[k] for k in ['passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits'])
 # Genuine changed ciphertext: increase late returns and eliminate early returns for the first pair after its exact 24-symbol fork.
 z=copy.deepcopy(q);a,b=z['S'][0],z['S'][1];d=C.lcp(a,b);assert d==24
 for k in range(1,33):b[d+k]=(a[d+k]+1)%83 if k<=8 else a[d+k]
 before=C.lag_count(q['S']);after=C.lag_count(z['S']);assert sum(after['lag_counts'][8:32])>sum(before['lag_counts'][8:32])
 # Actual writer is exercised with a score recomputed from that physical injection.
 modified=copy.deepcopy(v);modified.update(after);modified['marginals']=C.marginals(after['counts'],after['bin_opportunities']);modified['onset']=bool(modified['triple'] and after['S2'] and 1000*sum(after['lag_counts'][:8])<=227*after['S2'])
 assert finalizer([modified],G/'fixture_pass.json')=='PASS';assert json.loads((G/'fixture_pass.json').read_text())['result']['S2']['median']==after['S2']
 assert finalizer([],G/'fixture_missing.json')=='INCOMPLETE';assert finalizer([modified,modified],G/'fixture_corrupt.json')=='DISCREPANCY';bad=copy.deepcopy(modified);del bad['S2'];assert finalizer([bad],G/'fixture_discrepancy.json')=='DISCREPANCY'
 return dict(status='PASS',rational_boundary=True,zero_s2=True,lag_boundaries=True,detector_structure=True,late_return_injected_counts_before=before['S2'],late_return_injected_counts_after=after['S2'],export_rehearsals=['PASS','INCOMPLETE','DISCREPANCY','DISCREPANCY'])
if __name__=='__main__':
 clock('preparation before fixtures');r=fixtures();dump(O/'PREPARATION.json',r);clock('preparation checkpoint')
