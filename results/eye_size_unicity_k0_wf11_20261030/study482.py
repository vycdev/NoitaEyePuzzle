"""Step482 serial controller. Exact paths only; no Eye symbols or truth inputs."""
from __future__ import annotations
import array, datetime as dt, hashlib, itertools as it, json, math, os, random, struct, subprocess, sys, time
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; GEN=HERE/'generated'
START=dt.datetime.fromisoformat('2026-10-30T04:16:31+00:00'); CAP=14400
FRAME=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/k0_unicity_v2_a3_20261030/FRAMING_CONTROL.json')
PINS=[ROOT/'results/k0_unicity_distance_20261030/support.cpp',ROOT/'results/k0_unicity_distance_20261030/THEORY.md',FRAME,ROOT/'results/wf_corner_confirmation_v3_20261030/keys437.cjs',ROOT/'results/wf_corner_confirmation_v3_20261030/keys426.cjs',ROOT/'results/wf_corner_confirmation_v3_20261030/keys419.cjs',ROOT/'results/wf_corner_confirmation_v3_20261030/keys406.cjs',ROOT/'results/marathon18_late_resync_20261029/encoders.cjs',ROOT/'results/language_prior_rung_c_n9_20261030/LM_ENTROPY.json',ROOT/'results/language_prior_rung_c_n9_20261030/language436.py']
SOURCES={'HR':[[.94,.05,.01],[.02,.90,.08],[.07,.03,.90]],'NR':[[0,.5,.5],[.5,0,.5],[.5,.5,0]]}

def dump(p,x): p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def load(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);t=(now-START).total_seconds();row={'stage':stage,'utc':now.isoformat(),'awake_seconds':t,'remaining_seconds':CAP-t}
 with (HERE/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 if t>CAP-300:raise RuntimeError('overall time cap: final 300 seconds reserved')
 return row

def stationary(p):
 # Exact rational stationary distribution for the frozen rational transition matrix.
 from fractions import Fraction as F
 q=[[F(str(x)) for x in row] for row in p];v=[]
 for j in range(3):
  a,b=[x for x in range(3) if x!=j]
  v.append(q[a][j]*q[b][j]+q[a][j]*q[b][a]+q[a][b]*q[b][j])
 z=sum(v);v=[x/z for x in v];return [float(x) for x in v],[str(x) for x in v]

def entropy(p):return -sum(x*math.log2(x) for x in p if x)
def source_meta():
 out={}
 for name,p in SOURCES.items():
  pi,exact=stationary(p);h=sum(pi[a]*entropy(p[a]) for a in range(3));out[name]={'P':p,'pi':pi,'pi_exact':exact,'h':h,'D_A':math.log2(3)-h,'H_initial':entropy(pi)}
 return out

def exact_pair_counter(raw):
 # Same adapter for serialized real enumerator results and branch fixtures.
 a=raw['accepted'];t=raw['planted_typical'];assert len(a)==len(t)
 assert all(isinstance(x,int) and x>=0 for x in a)
 assert all(x in (0,1) for x in t)
 assert all(x>=y for x,y in zip(a,t))
 return [x-y for x,y in zip(a,t)]

def aggregate(rows):
 import statistics
 curves=[]
 for col in zip(*(exact_pair_counter(r) for r in rows)):curves.append(statistics.median(col))
 return {'median_spur':curves,'Lstar':next((i for i,x in enumerate(curves) if x==0),None)}

def finalizer(control,power,valid,intervals):
 if not control:return 'FAILED_CONTROL'
 if not power:return 'PILOT_STOP'
 if not valid:return 'MODEL_INVALID'
 if any(lo<=867<=hi or hi>2*max(lo,1e-30) for lo,hi in intervals):return 'EXTRAPOLATION_UNSTABLE'
 above=[lo>1027 for lo,hi in intervals]
 if all(above):return 'BOTH_ABOVE'
 if above[0]:return 'K0_ABOVE_WF_BELOW'
 if above[1]:return 'WF_ABOVE_K0_BELOW'
 return 'BOTH_BELOW'

def prose(v,a):return f"Verdict: {v}. Median spurious pairs: {a['median_spur']}; L*: {a['Lstar']}."

def rehearsal():
 cases=[('FAILED_CONTROL',False,False,False,[(900,1000)]*2),('PILOT_STOP',True,False,False,[(900,1000)]*2),('MODEL_INVALID',True,True,False,[(900,1000)]*2),('EXTRAPOLATION_UNSTABLE',True,True,True,[(800,900),(300,400)]),('EXTRAPOLATION_UNSTABLE',True,True,True,[(100,201),(300,400)]),('BOTH_ABOVE',True,True,True,[(1100,1200),(1200,1300)]),('K0_ABOVE_WF_BELOW',True,True,True,[(1100,1200),(300,400)]),('WF_ABOVE_K0_BELOW',True,True,True,[(300,400),(1100,1200)]),('BOTH_BELOW',True,True,True,[(300,400),(500,600)])]
 out=[]
 for num,(expected,c,p,v,intervals) in enumerate(cases):
  # Artificial integer solution totals, not fake physical plants.
  raw=[{'accepted':[9,5,1],'planted_typical':[1,1,1]} for _ in range(8)]
  path=GEN/f'rehearsal_{num}.json';dump(path,raw);a=aggregate(load(path));assert a['Lstar']==2
  verdict=finalizer(c,p,v,intervals);text=prose(verdict,a);path.with_suffix('.txt').write_text(text);assert expected in path.with_suffix('.txt').read_text();assert expected==verdict
  out.append({'expected':expected,'actual':verdict,'counter_aggregator_report':True})
 # Reachability boundaries: 8/8 rows, effect 2 integer chars, non-overlapping point CIs.
 assert bootstrap([10]*8)[1]<bootstrap([12]*8)[0]
 dump(HERE/'REHEARSAL.json',{'passed':True,'branches':out,'power_fixture':{'n':8,'Lstars':[10,12],'CIs':[[10,10],[12,12]]},'scope':'serialized exact-count adapter -> aggregator -> actual finalizer -> numerical report; synthetic arithmetic fixtures only'})

def bootstrap(v):
 import statistics
 rng=random.Random(482000099);x=sorted(statistics.median(rng.choices(v,k=len(v))) for _ in range(2000));return [x[49],x[1950]]

def freeze():
 clock('before Stage0 design and branch rehearsal');GEN.mkdir(exist_ok=True);rehearsal();fr=load(FRAME);sm=source_meta();pred=[]
 for n in (4,5,6):
  a=3;raw=math.perm(n,a)*2*((n-a)*math.factorial(n-1)//2)**a
  for name,s in sm.items():pred.append({'family':'K0','N':n,'source':name,'precount_gauge_upper':raw,'key_bits_proxy':math.log2(raw),'L_uni_requested_D':math.log2(raw)/s['D_A'],'L_uni_support_D':math.log2(raw)/(math.log2(n-1)-s['h'])})
  for name in sm:pred.append({'family':'WF11','N':n,'source':name,'L_uni_requested_D':0 if n==6 else None,'reason':'N4 out-of-range reader; N5 no-double violation; legal N6 has one map; full positive comparison is undefined'})
 pins=[{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in PINS]
 own=[HERE/x for x in ['study482.py','counter482.cpp','pilot482.cpp','wf482.cjs']]
 cfg={'start':START.isoformat(),'cap_seconds':CAP,'seed_floor':482000000,'one_worker':True,'sources':sm,'typical_set':'P_S(text)>=2^(-H_exact(prefix)-0.15*unique_edges); exclude planted pair only if it belongs to this set','predictions_before_counts':pred,'framing':{k:fr[k] for k in ['published_lengths','scaled_lengths','scaled_lcp_upper_triangle','scaled_unique_trie_edges','forks']},'key_definition':'388 distinct named finite-word encryption maps after physical coordinate gauge; factorization is not a key class; initial deck D=id and all ordered readers; same-parity complete actions',
 'design_limits_before_draw':['WF11 fixed readers [0,2,4] require N>=5 and small odd-N closure may violate no-double; no replacement geometry or shuffled deck will be imported. Empty legal domains are negative-only and cannot supply pilot plants.','Pure NR A3 has zero probability on the ternary framed forks. Retain this as a negative control. A separately labelled fork-exception diagnostic draws uniform distinct child labels at all forks; its finite entropy is computed exactly. It cannot validate the unmodified NR source on the framed tree.','NR source is invariant under all six input renamings. Named key/plaintext pairs therefore have at least five alternatives for every NR-typical planted plaintext. The requested zero-spur threshold may be infinite despite finite random-cipher prediction.'],
 'stage1_cells':[[3,2],[4,2],[4,3],[5,2],[5,3]],'N6_K0_forecast':'enumerate only if measured N5 seconds times exact coordinate-count ratio times 2 fits remaining minus 3600s and 2GB at observed bytes/state; otherwise skip optional N6',
 'growth_forms':['b0+b1*N+b2*A','b0+b1*log2(N!)+b2*A*log2(N!)'],'growth_train':[[3,2],[4,2],[4,3]],'growth_holdout':[[5,2],[5,3]],'growth_uncertainty':'maximum absolute held-out log2 error; diagnostic fits only unless both pilot gates pass',
 'pilot':'8 fresh plants per feasible K0 x source x N4/N5 x single-stream length60/framed depth34; NR framed fork-exception diagnostics separately marked; lengths10..60 evaluated on streams and every available framed prefix. WF11 N4/N5 negative-only because required unchanged law has empty legal support. Additional 8 high-redundancy one-bit key-subset plants per N compare uniform first-half classes against full class support.',
 'power':'K0 and WF11 first-zero median L* differ by >=2 with nonoverlapping percentile bootstrap CIs, OR exactly one-bit support reduction gives >=1-character median L* shift with nonoverlapping CIs; any L* not observed by60 is right-censored, never assigned61 as a measured length.',
 'validation':'every finite positive median Spur at heldout N5 lengths10..60 must have abs(log2 median - (log2 K_eff - L D_A))<=2; zero medians use prediction<=2 as an upper-bound diagnostic. Near-zero right side does not imply a finite observed L*. Tree uses exact source entropy and unique-edge count. Both sources and unmodified framed laws required for full validation.',
 'verdict_order':['FAILED_CONTROL','PILOT_STOP','MODEL_INVALID','EXTRAPOLATION_UNSTABLE','BOTH_ABOVE','K0_ABOVE_WF_BELOW','WF_ABOVE_K0_BELOW','BOTH_BELOW'],
 'stage3':'32 fresh plants per cell and N83 unicity extrapolation ONLY if full required domain, power and validation gates all pass. No N83 extrapolation from an invalid/missing model.',
 'capacity':'conditional Shannon budget B<=E*(log2 A-h); per-letter update budget (B-log2(83!))/A, clipping negative as impossible under the proxy; also report no fixed labelling overhead and ciphertext-aware log2(82)-h. This is capacity arithmetic, not proof of determinability.',
 'source_pins':pins,'code_pins':[{'path':p.name,'sha256':sha(p)} for p in own],'reachable_checks':{'framing_A3':7776,'infeasible_A2':'negative only','positive_WF_required_grid':'UNREACHABLE under unchanged frozen engine; record FAILED_CONTROL, finish independent K0 science','pilot_bootstrap_sizes':'2-character effect and nonoverlap reachable with8; passed serialized fixture','NR_ternary_fork':'negative only; fork-exception separately reported'}}
 dump(HERE/'FREEZE.json',cfg);clock('Stage0 checkpoint: design frozen; domain restriction recorded before plants')


def verify():
 f=load(HERE/'FREEZE.json')
 for x in f['code_pins']:assert sha(HERE/x['path'])==x['sha256'],x
 for x in f['source_pins']:assert sha(Path(x['path']))==x['sha256'],x


def read_auto(n,a):
 import numpy as np
 path=GEN/f'K0_N{n}_A{a}.bin'
 with path.open('rb') as f:
  nn,aa,k,m=struct.unpack('<4I',f.read(16));assert (nn,aa)==(n,a);keys=np.fromfile(f,dtype='<u8',count=k);colors=np.fromfile(f,dtype='<u4',count=k);delta=np.fromfile(f,dtype='<u4',count=k*a).reshape(k,a)
 reps=np.zeros(m,dtype=np.int64);reps[colors]=np.arange(k);return keys,colors,delta,reps

def key_unpack(k,n,a=3):
 k=int(k);r=[];u=[]
 for _ in range(a):r.append(k&7);k>>=3
 for _ in range(a):
  row=[]
  for _ in range(n):row.append(k&7);k>>=3
  u.append(row)
 return r,u

def topology(frame=True):
 if not frame:return [{'parent':i-1,'depth':i+1,'members':[0]} for i in range(60)]
 fr=load(FRAME);sizes=fr['scaled_lengths'];lcp=[[0]*9 for _ in range(9)];q=iter(fr['scaled_lcp_upper_triangle'])
 for i in range(9):
  lcp[i][i]=sizes[i]
  for j in range(i+1,9):lcp[i][j]=lcp[j][i]=next(q)
 nodes=[];previous={}
 for d in range(1,max(sizes)+1):
  todo={i for i in range(9) if sizes[i]>=d};current={}
  while todo:
   i=min(todo);group=sorted(j for j in todo if lcp[i][j]>=d);todo.difference_update(group);parent=previous.get(i,-1);idx=len(nodes);nodes.append({'parent':parent,'depth':d,'members':group})
   for j in group:current[j]=idx
  previous=current
 assert len(nodes)==231;return nodes

def choice(rng,prob):
 x=rng.random();s=0
 for j,p in enumerate(prob):
  s+=p
  if x<s:return j
 return len(prob)-1

def make_job(n,source,framed,trial,half=False):
 keys,colors,delta,reps=read_auto(n,3);rng=random.Random(trial);cls=rng.randrange(len(reps)//2 if half else len(reps));r,u=key_unpack(keys[reps[cls]],n);nodes=topology(framed);meta=source_meta()[source];p=meta['P'];pi=meta['pi'];children={}
 for i,x in enumerate(nodes):children.setdefault(x['parent'],[]).append(i)
 plain=[None]*len(nodes);deck=[None]*len(nodes);dist=[None]*len(nodes);costs=[0.]*(max(x['depth'] for x in nodes)+1)
 for par,kids in children.items():
  if len(kids)>1:
   labels=rng.sample(range(3),len(kids));law=[1/3]*3;hc=math.log2(math.perm(3,len(kids)))
  else:
   law=pi if par<0 else p[plain[par]];labels=[choice(rng,law)];hc=entropy(law) if par<0 else sum(dist[par][a]*entropy(p[a]) for a in range(3))
  for j,(idx,a) in enumerate(zip(kids,labels)):
   node=nodes[idx];d=list(range(n)) if par<0 else deck[par];node['cipher']=d[r[a]];plain[idx]=a;deck[idx]=[d[u[a][x]] for x in range(n)];dist[idx]=pi if par<0 else law if len(kids)>1 else [sum(dist[par][b]*p[b][a] for b in range(3)) for a in range(3)];node['fork']=len(kids);node['fixed']=hc if j==0 and len(kids)>1 else 0.;costs[node['depth']]+=hc if j==0 else 0
 # Every ordinary edge contributes conditional entropy; branching entropy enters once.
 for d in range(1,len(costs)):costs[d]+=costs[d-1]
 thresholds=[];edges=[]
 for d,H in enumerate(costs):
  E=sum(x['depth']<=d for x in nodes);edges.append(E);thresholds.append(H+.15*E)
 # Independent face-location decoding and physical re-encryption of every edge.
 loc=[];decoded=[]
 for j,node in enumerate(nodes):
  par=node['parent'];positions=list(range(n)) if par<0 else loc[par];a=r.index(positions[node['cipher']]);assert a==plain[j];inv=[0]*n
  for x,y in enumerate(u[a]):inv[y]=x
  loc.append([inv[x] for x in positions]);decoded.append(a)
 if framed:
  bodies=[[plain[j] for j,x in enumerate(nodes) if i in x['members']] for i in range(9)]
  cbody=[[x['cipher'] for x in nodes if i in x['members']] for i in range(9)];expected=load(FRAME)['scaled_lcp_upper_triangle']
  def lcp(x,y):return next((j for j,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))
  assert [lcp(x,y) for i,x in enumerate(bodies) for y in bodies[i+1:]]==expected
  assert [lcp(x,y) for i,x in enumerate(cbody) for y in cbody[i+1:]]==expected
  assert all(all(a!=b for a,b in zip(x,x[1:])) for x in cbody)
 return {'id':f'N{n}_{source}_{"tree" if framed else "stream"}_{"half" if half else "full"}_{trial}','N':n,'source':source,'framed':framed,'half':half,'trial':trial,'truth':cls,'nodes':nodes,'plain':plain,'threshold':thresholds,'entropy':costs,'edges':edges,'pi':pi,'P':p,'K_eff':len(reps),'NR_fork_exception':bool(framed and source=='NR')}

def pilot():
 verify();clock('before Stage2 independent feasible-cell pilot');jobs=[]
 for n in (4,5):
  for si,source in enumerate(SOURCES):
   for framed in (False,True):
    for t in range(8):jobs.append(make_job(n,source,framed,482100000+n*10000+si*1000+int(framed)*100+t))
  for t in range(8):jobs.append(make_job(n,'HR',False,482300000+n*10000+t,True))
 dump(GEN/'jobs.json',jobs)
 for n in (4,5):
  selected=[j for j in jobs if j['N']==n];p=GEN/f'jobs_N{n}.txt'
  with p.open('w') as f:
   f.write(str(len(selected))+'\n')
   for j in selected:
    f.write(f"{j['id']} {len(j['nodes'])} {len(j['threshold'])-1} {j['truth']}\n")
    f.write(' '.join(map(str,j['pi']))+'\n');f.write(' '.join(str(x) for row in j['P'] for x in row)+'\n')
    for x in j['nodes']:f.write(f"{x['parent']} {x['cipher']} {x['depth']} {x['fork']} {x['fixed']}\n")
    f.write(' '.join(map(str,j['threshold']))+'\n')
  subprocess.run([str(GEN/'pilot482'),str(GEN/f'K0_N{n}_A3.bin'),str(p),str(GEN/f'counts_N{n}.jsonl')],check=True,env=os.environ)
  clock(f'Stage2 N{n} feasible-cell counts checkpoint')
 dump(HERE/'PILOT_SEAL.json',{'files':[{'path':p.name,'sha256':sha(p)} for p in [GEN/'jobs.json',GEN/'counts_N4.jsonl',GEN/'counts_N5.jsonl']],'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'not_blinded':'complete enumeration with supplied planted labels; no recovery claim'})

if __name__=='__main__':
 {'freeze':freeze,'verify':verify,'pilot':pilot}[sys.argv[1]]()
