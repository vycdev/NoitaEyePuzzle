"""Independent measurement and serialized consumers for step746; no producer imports."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[_k]='1'
import pathlib,json,hashlib,datetime,time,math,collections,itertools,ctypes,statistics
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
START=datetime.datetime.fromisoformat('2026-10-30T21:36:33+00:00'); CAP=14400; RESERVE=1500
PY='/Users/vycdev/eyeloop/venv/bin/python'
ORDER=['K0','R_6_3','R_8_0','R_6_2','R_4_3']; SCOPES=['all','en','fi']
L=[98,102,117,101,136,123,118,119,113]; OFF=[sum(L[:i]) for i in range(9)]; N=sum(L)
OPEN=[24,24,24,5,9,5,20,20,20]
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
COHORTS={'661':'repeat_map_delay_tension_20261030','644':'r63_held_out_card_20261030'}
BULK={k:pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results')/v/'generated/main' for k,v in COHORTS.items()}
T={'R':363,'J':111,'M':252}
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def load(p):return json.loads(pathlib.Path(p).read_text())
def save(name,x,d=D):
 p=pathlib.Path(d)/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def stream(p):
 with pathlib.Path(p).open() as f:
  for line in f:
   if line.strip():yield json.loads(line)
def digest(p):
 h=hashlib.sha256();size=0
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b);size+=len(b)
 return {'path':str(p),'bytes':size,'sha256':h.hexdigest()}
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);used=(now-START).total_seconds();q={'stage':stage,'utc':now.isoformat(),'charged_awake_seconds':used,'remaining_seconds':CAP-used}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(q)+'\n')
 print(canonical(q),flush=True)
 if used>CAP-(0 if delivery else RESERVE):raise TimeoutError('delivery reserve '+stage)
 return time.monotonic()
def lib():
 z=ctypes.CDLL(str(G/'instrument748.dylib'));z.discover746.argtypes=[ctypes.POINTER(ctypes.c_int)]*3+[ctypes.c_int,ctypes.POINTER(ctypes.c_int),ctypes.c_int];z.floors746.argtypes=[ctypes.POINTER(ctypes.c_int)]*3+[ctypes.c_int,ctypes.POINTER(ctypes.c_longlong)];return z
LIB=None
def ints(v):return (ctypes.c_int*len(v))(*v)
def bodies(S):
 assert list(map(len,S))==L
 assert all(type(x)is int and 0<=x<83 for s in S for x in s)
 return ints([x for s in S for x in s])
def discover(S,minimum=24):
 global LIB
 if LIB is None:LIB=lib()
 out=(ctypes.c_int*(90*5000))();n=LIB.discover746(bodies(S),ints(OFF),ints(L),minimum,out,5000);assert n>=0
 H=[]
 for k in range(n):
  v=list(out[k*90:(k+1)*90]);i,j,a,b,d,dist,eq=v[:7]
  H.append({'i':i,'j':j,'start':a,'end':b,'other_start':a+d,'other_end':b+d,'offset':d,'length':b-a,'distinct':dist,'strength':b-a-dist,'literal_equalities':eq,'arrows':[[x,y] for x,y in enumerate(v[7:]) if y>=0]})
 return H

def passages(S,H):
 es=[]
 for h in H:
  i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];z=h['length']
  assert 0<=i<j<9 and h['end']==a+z and h['other_end']==b+z and h['offset']==b-a
  assert 0<=a<a+z<=L[i] and 0<=b<b+z<=L[j]
  f=dict(h['arrows']);assert len(set(f.values()))==len(f)
  assert all(f[S[i][a+t]]==S[j][b+t] for t in range(z))
  assert len(f)==h['distinct'] and h['strength']==z-len(f)
  assert h['literal_equalities']==sum(S[i][a+t]==S[j][b+t] for t in range(z))
  es.extend((OFF[i]+a+t,OFF[j]+b+t) for t in range(z))
 return es

def union(es,n=N,fault=None):
 p=list(range(n));counts=[1]*n
 def root(x):
  while p[x]!=x:x=p[x]
  return x
 if fault=='opening':es=list(es)+[(0,OFF[1])]
 for x,y in es:
  a,b=root(x),root(y)
  if a!=b:
   if counts[a]<counts[b]:a,b=b,a
   p[b]=a;counts[a]+=counts[b]
 h=collections.Counter(counts[x] for x in range(n) if p[x]==x);r=sum(k*v for k,v in h.items() if k>1);j=sum(v for k,v in h.items() if k>1)
 if fault=='singleton':j+=h.get(1,0)
 return {'R':r,'J':j,'M':r-j+(fault=='rank'),'component_histogram':{str(k):v for k,v in sorted(h.items())}}
def bfs(es,n=N):
 g=[set() for _ in range(n)]
 for a,b in es:g[a].add(b);g[b].add(a)
 remaining=set(range(n));hist=collections.Counter()
 while remaining:
  start=remaining.pop();q=collections.deque([start]);size=0
  while q:
   x=q.popleft();size+=1
   for y in g[x]:
    if y in remaining:remaining.remove(y);q.append(y)
  hist[size]+=1
 j=sum(v for k,v in hist.items() if k>=2);r=sum(k*v for k,v in hist.items() if k>=2)
 return {'R':r,'J':j,'M':sum((k-1)*v for k,v in hist.items()),'component_histogram':{str(k):v for k,v in sorted(hist.items())}}
def lag(S):
 hit=[0]*64;opp=[0]*64
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j];d=next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if d==0 or d==min(len(a),len(b)):continue
  for pos in range(d+1,min(len(a),len(b),d+65)):
   ix=pos-d-1;opp[ix]+=1;hit[ix]+=a[pos]==b[pos]
 s=sum(hit[:32]);return {'lag_counts':hit,'opportunities':opp,'S2':s,'E8':sum(hit[:8])/s if s else None,'occupancy_1_4':sum(hit[:4])/sum(opp[:4]) if sum(opp[:4]) else None,'occupancy_5_8':sum(hit[4:8])/sum(opp[4:8]) if sum(opp[4:8]) else None}
def floors(S,H):
 global LIB
 if LIB is None:LIB=lib()
 vv=[]
 for h in H:
  f=dict(h['arrows']);vv.extend([h['i'],h['j'],h['start'],h['end'],h['offset'],int((h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE)]+[f.get(x,-1) for x in range(83)])
 ans=(ctypes.c_longlong*9)();rc=LIB.floors746(bodies(S),ints(OFF),ints(vv),len(H),ans);assert rc==0
 names=['passages','extras','closures','noncommuting','triangle_agreements','triangle_failures'];z=dict(zip(names,map(int,ans[:6])));z['closure_status']=['EXACT','AT_LEAST','UNKNOWN'][ans[6]];z['max_offsets']=int(ans[7]);return z

def joined(z,fault=None):
 hits={k:z[k]>=v and not(k=='closures' and z['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and z['triangle_failures']!=0) for k,v in FLOORS.items()}
 joint=all(hits.values());s=z['S2'];band=(45<s<=95) if fault=='band' else 45<=s<=95
 archived=joint and band and z['occupancy_1_4']<=6/144 and z['occupancy_5_8']>=8/144
 # Task's one-sided scalar corner is distinct from PROTOCOL_661's group_corner.
 scalar=z['b']>=110.904 and (True if fault=='corner' else s<=66)
 context=scalar and joint
 point=all(z[k]>=v for k,v in T.items())
 return {'hits':hits,'joint':joint,'group_corner':archived,'E':archived and point,'point':point,'band':band,'scalar_corner':scalar,'context_corner':context,'banded_context_corner':context and s>=45,'context_E':context and point}

def role_digest(r):return hashlib.sha256(canonical({k:r[k] for k in ('id','trial','language','source_hash','key_hash')}).encode()).hexdigest()
def score(p,check_bfs=True):
 S,H=p['S'],p['H'];bodies(S)
 if not p['control']:assert p['key']['id']==p['id']
 else:assert p['id']==p['parent_id']+'_NULL'
 es=passages(S,H);z=union(es)
 if check_bfs:assert z==bfs(es)
 z.update(lag(S));z.update(floors(S,H));counts=collections.Counter(x for i,s in enumerate(S) for x in s[OPEN[i]:]);n=sum(counts.values());z['b']=(83*sum(x*x for x in counts.values())-n*n)/n
 z.update({k:p[k] for k in ('id','trial','language','control','book','source_hash')});z['key_hash']=p.get('key_hash');z['doubles']=sum(a==b for s in S for a,b in zip(s,s[1:]));z['passage_histogram']=dict(collections.Counter(str(h['length']) for h in H));z.update(joined(z));z['role_digest']=role_digest(z);return z

def adapter(rs,order=None):
 seen=set()
 for r in rs:
  key=r['id'],r['trial'];assert key not in seen;seen.add(key)
  assert r['role_digest']==role_digest(r),'role corruption'
  h={int(k):v for k,v in r['component_histogram'].items()};assert sum(k*v for k,v in h.items())==N
  assert r['R']==sum(k*v for k,v in h.items() if k>1) and r['J']==sum(v for k,v in h.items() if k>1) and r['M']==r['R']-r['J']
  assert all(r[k]==v for k,v in joined(r).items())
 if order is not None:assert order==ORDER,'report order'
 return True

def paired(a,b):
 assert len(a)==len(b);w=sum(x and not y for x,y in zip(a,b));l=sum(y and not x for x,y in zip(a,b));m=w+l
 from scipy.stats import binom
 return {'n':len(a),'wins':int(w),'losses':int(l),'both':sum(x and y for x,y in zip(a,b)),'neither':sum(not x and not y for x,y in zip(a,b)),'p':float(binom.sf(w-1,m,.5)) if m else 1.}
def cp(k,n):
 if n==0:return None
 from scipy.stats import beta
 return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def event(k,n):return {'count':int(k),'n':n,'exact95':cp(k,n),'zero_is':'upper bound, not population zero' if k==0 else None}
def quant(v,p):
 v=sorted(x for x in v if x is not None);return v[min(len(v)-1,max(0,math.ceil(p*len(v))-1))] if v else None
def dist(v):return {'n':sum(x is not None for x in v),'q025':quant(v,.025),'median':quant(v,.5),'q975':quant(v,.975)}
def by_pair(rs,a,b,scope='all'):
 by={(r['id'],r['trial']):r for r in rs if scope=='all' or r['language']==scope};ts=sorted(t for name,t in by if name==a and (b,t) in by);return [(by[a,t],by[b,t]) for t in ts]
def test_pairs(ps,f):return paired([bool(a[f]) for a,b in ps],[bool(b[f]) for a,b in ps])
def state(path):
 z=load(path);seal=load(str(path)+'.seal');assert hashlib.sha256(canonical(z).encode()).hexdigest()==seal['sha256'];return z

def tension(rs,ledger):
 st=state(ledger);out={}
 for scope in SCOPES:
  rr=[r for r in rs if scope=='all' or r['language']==scope];primary=test_pairs(by_pair(rr,'K0','R_6_3'),'E');below=primary['p']<.01;kn=sum(r['id']=='K0' for r in rr);ke=sum(r['id']=='K0' and r['E'] for r in rr);rn=sum(r['id']=='R_6_3' and r['E'] for r in rr);eligible=[]
  for a in ORDER:
   if a in ('K0','R_8_0'):continue
   ps=by_pair(rr,a,'K0');ae=sum(x['E'] for x,y in ps);ct=test_pairs(ps,'group_corner');ok=bool(ps) and ae>=4 and ae*kn>=ke*len(ps) and ct['p']<.01
   eligible.append({'arm':a,'n':len(ps),'E':ae,'corner_test':ct,'qualifies':ok})
  overrides=st.get('tension_override');bad=any(v['role']=='VERDICT' and v['status']!='DONE' for v in st['entries'])
  if bad:v='FAILED_CONTROL'
  elif overrides in ('UNPOWERED','DEFINITION_ARTEFACT'):v=overrides
  elif below and any(x['qualifies'] for x in eligible):v='REPAIRED'
  elif below:v='TENSION_HOLDS'
  elif rn>=4:v='NO_TENSION'
  else:v='INCONCLUSIVE'
  out[scope]={'verdict':v,'primary':primary,'delayed_arms':eligible}
 return out

def replication(controls,complete,archive_verdict,new_verdict,discrepancies,subset=False):
 if not controls:return 'FAILED_CONTROL'
 if not complete:return 'INCOMPLETE'
 if archive_verdict!=new_verdict:return 'DISAGREES_VERDICT'
 if discrepancies:return 'DISAGREES_COUNT'
 if subset:return 'AGREES_SUBSET'
 return 'AGREES_ALL'
def necessary_cap(n,ka=None,kb=None):
 # Most favorable paired table under fixed marginal counts. Independent overlap
 # is a stated plug-in integer table, not an additional power assumption.
 if ka is None:ka=n
 if kb is None:kb=0
 nested=min(ka,kb);ind=round(ka*kb/n) if n else 0
 out={'n':n,'arm_events':ka,'baseline_events':kb,'minimum_favorable_discordances':7,'unconstrained_minimum_p':2.**(-n) if n<1075 else 0.,'underflow_if_zero':n>=1075}
 for name,both in [('independent_plugin',ind),('maximally_nested',nested)]:
  t=paired([True]*(ka-both)+[False]*(kb-both),[False]*(ka-both)+[True]*(kb-both));out[name]={'wins':ka-both,'losses':kb-both,'both':both,'p':t['p'],'reachable_at_fixed_margins':t['p']<.01}
 return out

def band_final(rs661,rs644,ledger,field='banded_context_corner'):
 st=state(ledger);bad=any(x['role']=='VERDICT' and x['status']!='DONE' for x in st['entries']);ps=by_pair(rs661,'R_6_3','K0');ns=by_pair(rs644,'R_6_3','R_6_3_NULL');common=[(a,b) for a,b in ns if a['band'] and b['band']]
 # Cap is calculated and saved separately before final tests are interpreted.
 cap=necessary_cap(len(common));k=test_pairs(ps,field);q=test_pairs(common,field)
 if bad:label='FAILED_CONTROL'
 elif not ps or not ns:label='INCOMPLETE'
 elif len(ps)<7 or len(common)<7:label='UNPOWERED'
 elif k['p']>=.01:label='K0_EDGE_LOST'
 elif q['p']>=.01:label='CROSSING_ONLY'
 else:label='EDGE_HOLDS'
 return {'label':label,'field':field,'vs_K0':k,'vs_own_null_in_band_common':q,'own_null_all_common':test_pairs(ns,field),'cap':cap}
def sensitivity_label(points,reference):
 return 'DEFINITION_ROBUST' if all(reference[str(k)]['R_6_3']['J']['q975']<v['J'] and reference[str(k)]['K0']['J']['q025']<=v['J']<=reference[str(k)]['K0']['J']['q975'] for k,v in points.items()) else 'DEFINITION_SENSITIVE'
def render(z,order=ORDER):
 assert order==ORDER
 lines=['|Scope|Arm|n|Corners|E|Context corner|Banded context|','|---|---|---:|---:|---:|---:|---:|']
 for scope in SCOPES:
  for arm in order:
   if arm not in z.get(scope,{}):continue
   q=z[scope][arm];lines.append('|'+ '|'.join(map(str,[scope,arm,q['n'],q['group_corner']['count'],q['E']['count'],q['context_corner']['count'],q['banded_context_corner']['count']]))+'|')
 return '\n'.join(lines)+'\n'
def summary(rs):
 out={}
 for scope in SCOPES:
  out[scope]={}
  for arm in sorted(set(r['id'] for r in rs)):
   vs=[r for r in rs if r['id']==arm and (scope=='all' or r['language']==scope)];n=len(vs)
   if not n:continue
   z={'n':n}
   for f in ('joint','group_corner','E','point','context_corner','banded_context_corner','context_E'):z[f]=event(sum(r[f] for r in vs),n)
   z['features']={f:{'overall':dist([r[f] for r in vs]),'corners':dist([r[f] for r in vs if r['group_corner']])} for f in ('R','J','M','S2','E8')}
   z['pooled_component_sizes']=dict(sum((collections.Counter(r['component_histogram']) for r in vs),collections.Counter()));out[scope][arm]=z
 return out

def cross_table(ps,field='group_corner'):
 cells={f'{a},{b}':[] for a,b in itertools.product(('in','out'),repeat=2)}
 for a,b in ps:cells[('in' if a['band'] else 'out')+','+('in' if b['band'] else 'out')].append((a,b))
 out={key:test_pairs(v,field) for key,v in cells.items()}
 out['directions']={side:sum(a['band'] and (b['S2']<45 if side=='null_below45' else b['S2']>95) for a,b in ps) for side in ('null_below45','null_above95')}
 out['null_below_band']={f:event(sum(b[f] for a,b in ps if b['S2']<45),sum(b['S2']<45 for a,b in ps)) for f in ('joint','scalar_corner','context_corner','group_corner')}
 out['null_below_band']['b']=dist([b['b'] for a,b in ps if b['S2']<45]);out['null_below_band']['b_pass']=event(sum(b['b']>=110.904 for a,b in ps if b['S2']<45),sum(b['S2']<45 for a,b in ps))
 return out

def band_tables(rs):
 out={}
 for scope in SCOPES:
  rr=[r for r in rs if scope=='all' or r['language']==scope];out[scope]={}
  for arm in ORDER:
   vs=[r for r in rr if r['id']==arm]
   if not vs:continue
   row={'n':len(vs)}
   for name,pred in [('below45',lambda r:r['S2']<45),('45to66',lambda r:45<=r['S2']<=66),('67to95',lambda r:67<=r['S2']<=95),('above95',lambda r:r['S2']>95)]:
    selected=[r for r in vs if pred(r)];row[name]={'n_in_bin':len(selected)}
    for f in ('group_corner','E','scalar_corner','context_corner','context_E'):
     count=sum(r[f] for r in selected);row[name][f]=event(count,len(vs));row[name][f]['conditional_exact95']=cp(count,len(selected))
    if arm!='K0':
     pairs=by_pair(rr,arm,'K0');row[name]['vs_K0']={f:paired([bool(a[f] and pred(a)) for a,b in pairs],[bool(b[f] and pred(b)) for a,b in pairs]) for f in ('group_corner','E','context_corner','context_E')}
   out[scope][arm]=row
 return out

def census(rs):
 out={}
 for scope in SCOPES:
  out[scope]={}
  for arm in sorted(set(r['id'] for r in rs)):
   vs=[r for r in rs if r['id']==arm and (scope=='all' or r['language']==scope)];z={}
   for name,pred in [('marginal',lambda r:True),('corners',lambda r:r['group_corner']),('E',lambda r:r['E']),('context_corners',lambda r:r['context_corner'])]:
    v=[r for r in vs if pred(r)];n=len(v);hist=[{int(k):c for k,c in r['component_histogram'].items() if int(k)>1} for r in v]
    def qci(xs):
     if not xs:return {'n':0,'median':None,'median_exact95':None}
     from scipy.stats import binom
     s=sorted(xs);nn=len(s);k=int(binom.ppf(.025,nn,.5));lo=s[max(0,k-1)] if k else None;hi=s[min(nn-1,nn-k)] if k else None
     return {'n':nn,'median':quant(xs,.5),'central95':[quant(xs,.025),quant(xs,.975)],'median_exact95':[lo,hi],'interval_method':'distribution-free order statistics; None means unbounded at this n'}
    means=[r['R']/r['J'] if r['J'] else None for r in v];max5=[max(h,default=1)<=5 for h in hist]
    z[name]={'n':n,'counts_by_size':{str(k):qci([h.get(k,0) for h in hist]) for k in range(2,10)},'counts_size10plus':qci([sum(c for k,c in h.items() if k>=10) for h in hist]),'classes_above5':qci([sum(c for k,c in h.items() if k>5) for h in hist]),'mean_class_size':qci([x for x in means if x is not None]),'undefined_mean':sum(x is None for x in means),'max_class_le5':event(sum(max5),n),'max_class_le5_and_Jge111':event(sum(ok and r['J']>=111 for ok,r in zip(max5,v)),n)}
   out[scope][arm]=z
 return out

def bootstrap_contrast(ps,field,seed=746050000,draws=2000):
 import numpy as np
 if not ps:return {'n':0,'draws':draws,'interval':None}
 # A row is a complete source block. Sample whole blocks, carrying both roles.
 x=np.asarray([int(a[field])-int(b[field]) for a,b in ps]);rng=np.random.default_rng(seed);vals=[]
 for _ in range(draws):vals.append(float(x[rng.integers(0,len(x),len(x))].mean()))
 return {'n':len(x),'draws':draws,'seed':seed,'mean_difference':float(x.mean()),'percentile95':[float(y) for y in np.quantile(vals,[.025,.975])],'unit':'paired whole source block'}

def slow_discover(S,minimum=24):
 # Independent Python audit: slice prefixes, incrementally test equality partitions.
 cuts=[]
 for j,s in enumerate(S):
  lengths=[]
  for t in S[:j]:
   d=0
   for x,y in zip(s,t):
    if x!=y:break
    d+=1
   lengths.append(d)
  cuts.append(max(lengths,default=0))
 result=[]
 for i,j in itertools.combinations(range(9),2):
  for delta in range(1-len(S[i]),len(S[j])):
   low=max(0,-delta,cuts[i],cuts[j]-delta);high=min(len(S[i]),len(S[j])-delta);previous=None
   if high-low<minimum:continue
   for a in range(low,high):
    pairs=[];fx={};fy={};b=a
    for b in range(a,high):
     x,y=S[i][b],S[j][b+delta]
     if (x in fx and fx[x]!=y) or (y in fy and fy[y]!=x):break
     fx[x]=y;fy[y]=x;pairs.append((x,y))
    else:b=high
    length=b-a;eq=sum(x==y for x,y in pairs)
    if b!=previous and length>=minimum and eq*4<=length and length-len(fx)>=3:
     result.append({'i':i,'j':j,'start':a,'end':b,'other_start':a+delta,'other_end':b+delta,'offset':delta,'length':length,'distinct':len(fx),'strength':length-len(fx),'literal_equalities':eq,'arrows':[list(v) for v in sorted(fx.items())]})
    previous=b
 return result

def physical(p):
 # Direct physical card arrays. Producer's codec/independent inverse codec unused.
 k=p['key'];size=len(k['deck']);A=len(k['read']);chars=0
 def walk(seq,decode):
  deck=k['deck'][:];queue=[None]*k['d'];history=[];last=None;out=[]
  for value in seq:
   shift=0 if k['kind']=='K0' else sum(history) if k['kind']=='LF4' else sum(a+1 for a in queue if a is not None)
   sites=[]
   for a in range(A):
    site=2*((a+shift)%(size//2)) if k['kind']=='RAIL' else k['read'][(shift-a if k['kind']=='LF4' else a+shift)%A]
    if k['guard'] and last is not None and deck[site]==last:site=k['spare']
    sites.append(site)
   if decode:
    pos=deck.index(value);a=sites.index(pos);out.append(a);c=value
   else:a=value;c=deck[sites[a]];out.append(c)
   emitted=a if not k['d'] else queue.pop(0)
   pull=k['S'] if emitted is None else k['actions'][emitted];deck=[deck[p] for p in pull]
   if k['d']:queue.append(a)
   if k['kind']=='LF4':history=(history+[a])[-3:]
   last=c
  return out
 for pt,S in zip(p['pt'],p['S']):assert walk(pt,False)==S and walk(S,True)==pt;chars+=len(pt)
 return chars
