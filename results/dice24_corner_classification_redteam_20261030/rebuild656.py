#!/Users/vycdev/eyeloop/venv/bin/python
import collections, datetime, hashlib, itertools, json, os, pathlib, random, subprocess, sys, time
ROOT=pathlib.Path(__file__).resolve().parents[2]; P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030/generated/main.jsonl')
START=1793355922 # 2026-10-30 10:25:22 UTC
ARMS=('DICE24','DICE24_NULL','K0','K0_NULL'); BASE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
os.environ.update({x:'1' for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE')});os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000')
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(s):
 n=time.time();rec={'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':n-START};print(rec,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
 if n-START>=10800:raise TimeoutError(s)
def lag(b):
 h=[0]*64;o=[0]*64
 for i,j in itertools.combinations(range(len(b)),2):
  x,y=b[i],b[j]; n=min(len(x),len(y)); d=0
  while d<n and x[d]==y[d]:d+=1
  if 0<d<n:
   for p in range(d+1,min(n,d+65)):
    o[p-d-1]+=1;h[p-d-1]+=x[p]==y[p]
 return h,o
def graph(b,H,cap=20000000):
 edges=[];adj=[[] for _ in b];maps=[];extras=[];off=collections.defaultdict(set)
 for z in H:
  i,j,x,y,n=(z[k] for k in ('i','j','start','other_start','length'));a=b[i][x:x+n];c=b[j][y:y+n];f=dict(zip(a,c));inv=dict(zip(c,a))
  assert i<j and len(a)==len(c)==n and n>=24 and all(f[u]==v and inv[v]==u for u,v in zip(a,c)) and sorted(map(list,f.items()))==z['arrows']
  assert (z['end'],z['other_end'],z['offset'],z['distinct'],z['strength'],z['literal_equalities'])==(x+n,y+n,y-x,len(f),n-len(f),sum(u==v for u,v in zip(a,c))) and z['strength']>=3 and z['literal_equalities']*4<=n
  maps.append(f);extras.append((i,j,x,y,n) not in BASE);off[i,j].add(y-x)
  for u,v,p,delta,m in ((i,j,x,y-x,f),(j,i,y,x-y,inv)):
   e=(u,v,p,p+n,delta,m,len(edges));edges.append(e);adj[u].append(e)
 nc=0
 for i in range(len(maps)):
  for j in range(i):
   if extras[i] or extras[j]:
    f,g=maps[i],maps[j]
    for v in f:
     if v in g and g[v] in f and f[v] in g and f[g[v]]!=g[f[v]]:nc+=1
 support=conf=0
 for e in edges:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    labels=set(b[e[0]][lo:hi]) if lo<hi else set();wrong=sum(g[5][f[5][e[5][v]]]!=v for v in labels);conf+=wrong
    if labels and not wrong:support=max(support,len(labels))
 count=nodes=0; unknown=False
 def visit(root,vertex,seen,shift,lo,hi,first,previous,depth):
  nonlocal count,nodes,unknown
  nodes+=1
  if nodes>cap:unknown=True;return
  for e in adj[vertex]:
   if e[6]==previous^1:continue
   l=max(lo,e[2]-shift);r=min(hi,e[3]-shift)
   if l>=r:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:visit(root,e[1],seen|{e[1]},shift+e[4],l,r,first,e[6],depth+1)
   if unknown or count>=70:return
 for root in range(len(b)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or count>=70:break
  if unknown or count>=70:break
 return dict(passages=len(H),extras=sum(extras),closures=count,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if count>=70 else 'EXACT',noncommuting=nc,triangle_agreements=support,triangle_failures=conf,max_offsets=max(map(len,off.values()),default=0))
def classify(g,h,o):
 f=[g['passages']>=18,g['extras']>=13,g['closure_status']!='UNKNOWN' and g['closures']>=69,g['noncommuting']>=119,g['triangle_agreements']>=25 and g['triangle_failures']==0];s=sum(h[:32]);en=sum(o[:4]);ln=sum(o[4:8]);eh=sum(h[:4]);lh=sum(h[4:8]);B=45<=s<=95;A=None if not en else eh*144<=6*en;D=None if not ln else lh*144>=8*ln;J=all(f);R=B and A is True and D is True; O=g['max_offsets']>=4
 return dict(floors=f,S2=s,region='low' if s<45 else 'high' if s>95 else 'inside',early=A,late=D,early_hits=eh,early_opportunities=en,late_hits=lh,late_opportunities=ln,J5=J,R=R,C5=J and R,offset=O,J6=J and O,C6=J and R and O)
def measure(q):
 h,o=lag(q['S']);g=graph(q['S'],q['H']);return {k:q[k] for k in ('trial','id','language','book')}|g|classify(g,h,o)|{'hits':h,'opportunities':o}
def tables(rows,bootstrap=True):
 d={(r['trial'],r['id']):r for r in rows}; assert len(d)==len(rows),'duplicate';ids=sorted({r['trial'] for r in rows});assert all((i,a) in d for i in ids for a in ARMS),'missing arm'
 out={'groups':{},'transitions':{},'blocks':len(ids)};rng=random.Random(65620261030)
 for lang in ('pooled','en','fi'):
  for arm in ARMS:
   v=[r for r in rows if r['id']==arm and (lang=='pooled' or r['language']==lang) and not r.get('FAIL')];n=len(v)
   def pattern(r):return ''.join('U' if x is None else str(int(x)) for x in (r['region']=='inside',r['early'],r['late']))
   j=sum(r['J5'] for r in v);rr=sum(r['R'] for r in v);c=sum(r['C5'] for r in v)
   ratio=lambda x,y:{'numerator':x,'denominator':y,'rate':x/y if y else None}
   out['groups'][arm+'/'+lang]={'n':n,'FAIL':sum(r.get('FAIL',False) for r in rows if r['id']==arm and (lang=='pooled' or r['language']==lang)),'floor_counts':[sum(r['floors'][i] for r in v) for i in range(5)],**{k:sum(r[k] for r in v) for k in ('J5','R','C5','J6','C6','offset')},'C5_per_J5':ratio(c,j),'C5_per_R':ratio(c,rr),'return_patterns':dict(collections.Counter(map(pattern,v))),'within_J5':dict(collections.Counter(pattern(r) for r in v if r['J5'])),'outside_J5':dict(collections.Counter(pattern(r) for r in v if not r['J5'])),'overlapping_failures_within_J5':[sum(r['J5'] and x is not True for r in v for x in [(r['region']=='inside',r['early'],r['late'])[i]]) for i in range(3)],'joint_return':{'00':n-j-rr+c,'01':rr-c,'10':j-c,'11':c},'odds_ratio':(c*(n-j-rr+c)/((j-c)*(rr-c))) if (j-c)*(rr-c) else None,'odds_status':'finite' if (j-c)*(rr-c) else ('infinite' if c*(n-j-rr+c)>0 else 'undefined')}
   group=out['groups'][arm+'/'+lang]
   group['floors_intersect_R']=[sum(r['floors'][i] and r['R'] for r in v) for i in range(5)]
   group['floor_return_patterns']=dict(collections.Counter(''.join(str(int(f)) for f in r['floors'])+'/'+r['region']+'/'+('U' if r['early'] is None else str(int(r['early'])))+'/'+('U' if r['late'] is None else str(int(r['late']))) for r in v))
   group['S2_regions_within_J5']=dict(collections.Counter(r['region'] for r in v if r['J5']))
  for left,right in (('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0'),('DICE24_NULL','K0_NULL')):
   eligible=[i for i in ids if not d[i,left].get('FAIL') and not d[i,right].get('FAIL') and (lang=='pooled' or d[i,left]['language']==lang)]
   fields={'J5':lambda r:r['J5'],'R':lambda r:r['R'],'C5':lambda r:r['C5'],'J6':lambda r:r['J6'],'C6':lambda r:r['C6'],'B':lambda r:r['region']=='inside','A':lambda r:r['early'],'D':lambda r:r['late'],'offset':lambda r:r['offset']}
   for k in range(5):fields['floor'+str(k+1)]=lambda r,k=k:r['floors'][k]
   z={'n':len(eligible)}
   for name,fn in fields.items():
    counts=collections.Counter(('U' if fn(d[i,left]) is None else str(int(fn(d[i,left]))))+('U' if fn(d[i,right]) is None else str(int(fn(d[i,right])))) for i in eligible);z[name]={k:counts[k] for k in ('00','01','10','11')};z[name].update({k:v for k,v in counts.items() if 'U' in k})
   if bootstrap:
    strata=[[i for i in eligible if d[i,left]['language']==l] for l in ('en','fi')];z['bootstrap']={}
    for field in ('J5','R','C5'):
     if not eligible:z['bootstrap'][field]=None;continue
     values=[]
     for _ in range(2000):
      sample=[rng.choice(s) for s in strata for _ in s];values.append(sum(int(d[i,left][field])-int(d[i,right][field]) for i in sample)/len(sample))
     values.sort();z['bootstrap'][field]={'difference':sum(int(d[i,left][field])-int(d[i,right][field]) for i in eligible)/len(eligible),'interval':[values[49],values[1949]],'resamples':2000}
   out['transitions'][left+'/'+right+'/'+lang]=z
 return out
def writer(rows,path,bootstrap=True):
 path.mkdir(parents=True,exist_ok=True);t=tables(rows,bootstrap);dump(path/'tables.json',t);lines=['| Arm | Language | n | J5 | R | C5 | J6 | C6 |','|---|---|---:|---:|---:|---:|---:|---:|']
 for a in ARMS:
  for l in ('pooled','en','fi'):
   r=t['groups'][a+'/'+l];lines.append('| '+' | '.join(map(str,[a,l]+[r[k] for k in ('n','J5','R','C5','J6','C6')]))+' |')
 (path/'report.md').write_text('\n'.join(lines)+'\n');return t
def replay(q,decode=False):
 k=q['key'];out=[]
 for seq in q['S' if decode else 'pt']:
  if q['id']=='DICE24':deck=[k['D'][v['offset']+i] for v,start in zip(k['voices'],k['initial']) for i in v['mul'][start]]
  else:deck=k['deck'][:];prev=None;spare=next(i for i in range(83) if i not in k['read'])
  row=[]
  for val in seq:
   shown=deck[:]
   if q['id']=='K0' and prev is not None and shown.index(prev) in k['read']:
    pos=shown.index(prev);shown[pos],shown[spare]=shown[spare],shown[pos]
   read=k['read_global'] if q['id']=='DICE24' else k['read']
   letter=read.index(shown.index(val)) if decode else val; cipher=val if decode else shown[read[letter]];row.append(letter if decode else cipher)
   if q['id']=='K0':assert prev!=cipher;prev=cipher
   deck=[deck[i] for i in k['actions'][letter]]
  out.append(row)
 return out
def nullcheck(q,p):
 r=q['null_receipt'];mapping=r['P'];assert sorted(mapping)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=v<=100000 for v in r['attempts'])
 for i,(x,y) in enumerate(zip(p['S'],q['S'])):
  assert collections.Counter(x)==collections.Counter(y) and all(a!=b for a,b in zip(y,y[1:]));opening=max(next((k for k,(a,b) in enumerate(zip(x,z)) if a!=b),min(len(x),len(z))) for j,z in enumerate(p['S']) if i!=j);assert x[:opening+1]==y[:opening+1]
 for h in p['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[mapping[v] for v in p['S'][i][start:start+h['length']]]
def physical(q):
 d={(r['trial'],r['id']):r for r in q};chars=0
 for x in q:
  if x['id'].endswith('_NULL'):nullcheck(x,d[x['trial'],x['parent_id']])
  else:assert replay(x)==x['S'] and replay(x,True)==x['pt'];chars+=sum(map(len,x['S']))
 return chars
def discover(q,path):
 dump(path.with_suffix('.in.json'),[{'S':x['S']} for x in q]);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(ROOT/'results/dice24_five_six_floor_fresh_20261030/discover.cjs'),str(path.with_suffix('.in.json')),str(path.with_suffix('.out.json'))],cwd=ROOT,env=os.environ,check=True)
 z=json.loads(path.with_suffix('.out.json').read_text());assert len(z)==len(q) and all(a['H']==b['H'] for a,b in zip(q,z))
def regenerate(q,label):
 folder=G/label;folder.mkdir();dump(folder/'jobs.json',[{'id':x['id'],'trial':x['trial'],'stage':'main'} for x in q if not x['id'].endswith('_NULL')]);
 with (folder/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(folder/'jobs.json'),str(folder/'packets.jsonl'),str(START+10800)],cwd=ROOT,env=os.environ,stdout=f,stderr=f,check=True)
 z=[json.loads(x) for x in (folder/'packets.jsonl').open()];d={(r['trial'],r['id']):r for r in q};assert len(z)==len(q) and all(x==d[x['trial'],x['id']] for x in z);return z
def authenticate():
 raw=SRC.read_bytes();assert len(raw)==13538441 and hashlib.sha256(raw).hexdigest()=='b1f730bbfb06e4c9303746b42143848e04f0cf483f25e803d4572f3b27f95cea';q=[json.loads(x) for x in raw.splitlines()];d={(r['trial'],r['id']):r for r in q};ids=sorted({r['trial'] for r in q});assert len(q)==len(d)==512 and len(ids)==128
 for t in ids:
  v=[d[t,a] for a in ARMS];assert all(not x.get('FAIL') for x in v);assert len({x['language'] for x in v})==1 and all(x['book']==v[0]['book'] and x['source_hash']==v[0]['source_hash'] for x in v);assert all(len(x['S'])==9 and all(len(z)==len(w) for z,w in zip(x['S'],v[0]['S'])) for x in v);assert all(d[t,a+'_NULL']['parent_id']==a for a in ('DICE24','K0'))
 assert collections.Counter(d[t,'DICE24']['language'] for t in ids)=={'en':64,'fi':64}
 return q,ids
def controls():
 g=dict(passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=3);h=[0]*64;o=[0]*64
 for i in range(8):o[i]=36
 h[0]=6;h[4]=8;h[8]=31
 x=classify(g,h,o);assert x['C5'] and not x['J6']
 for s in (44,45,95,96):
  y=h[:];y[8]=s-14;assert classify(g,y,o)['region']==('low' if s==44 else 'high' if s==96 else 'inside')
 for change in ({'closures':68},{'closure_status':'UNKNOWN'},{'triangle_agreements':24},{'triangle_failures':1}):assert not classify(g|change,h,o)['J5']
 assert classify(g,h,[0]*64)['early'] is None and not classify(g,h,[0]*64)['R']
 assert lag([[0,1,2,3],[0,4,5,3]])[0][:3]==[0,1,0]
 # Exhaustive literal comparison of independently collected post-divergence events.
 for a in itertools.product(range(2),repeat=5):
  for b in itertools.product(range(2),repeat=5):
   H,O=lag([a,b]);d=next((i for i in range(5) if a[i]!=b[i]),5)
   for k in range(1,65):assert (H[k-1],O[k-1])==((int(a[d+k]==b[d+k]),1) if 0<d<5 and d+k<5 else (0,0))
 def population(same):
  z=[]
  for i in range(128):
   for arm in ARMS:
    j=i<64;r=(i<64) if same else (i>=64);z.append({'trial':i,'id':arm,'language':'en' if i<64 else 'fi','book':'fixture','floors':[j,True,True,True,True],'region':'inside' if r else 'low','early':r,'late':r,'J5':j,'R':r,'C5':j and r,'J6':j,'C6':j and r,'offset':True})
  return z
 a=population(True);b=population(False);ta=writer(a,G/'control_a',False);tb=writer(b,G/'control_b',False)
 for arm in ARMS:
  aa=ta['groups'][arm+'/pooled'];bb=tb['groups'][arm+'/pooled'];assert (aa['J5'],aa['R'],aa['C5'])==(64,64,64) and (bb['J5'],bb['R'],bb['C5'])==(64,64,0);assert bb['overlapping_failures_within_J5']==[64,64,64] and aa['C5_per_J5']['rate']==1 and bb['C5_per_R']['rate']==0
 for bad in (a[:-1],a+[a[0]]):
  try:writer(bad,G/'bad',False)
  except AssertionError:pass
  else:raise AssertionError('bad identities accepted')
 empty=writer([],G/'empty',False);assert empty['groups']['K0/en']['C5_per_R']['rate'] is None
 fail=[dict(v) for v in a];fail[1]['FAIL']=True;assert writer(fail,G/'fail',False)['groups']['DICE24_NULL/pooled']['FAIL']==1
 return {'status':'PASS_PARTIAL','equality_pairs':1024,'boundaries':'PASS','serialized_128_blocks':'PASS','remaining':'graph expected-value fixtures, actual fault injection, exposed corner physical and runner stop controls'}
def extended(q):
 import oracle656 as oracle
 b=[[0,1]*12,[2,3]*12,[4,5]*12]
 def span(i,j):
  m=dict(zip(b[i],b[j]));return dict(i=i,j=j,start=0,end=24,other_start=0,other_end=24,offset=0,length=24,strength=22,distinct=2,literal_equalities=0,arrows=sorted(map(list,m.items())))
 H=[span(0,1),span(1,2),span(0,2)];z=graph(b,H);assert (z['closures'],z['noncommuting'],z['triangle_agreements'],z['triangle_failures'])==(1,0,2,0);assert oracle.recount(b,H)==z;assert graph(b,H,0)['closure_status']=='UNKNOWN'
 broken=H[2].copy();broken['arrows']=[[0,5],[1,4]]
 try:graph(b,H[:2]+[broken])
 except AssertionError:pass
 else:raise AssertionError('invalid physical map accepted')
 by={(x['trial'],x['id']):x for x in q};check=[]
 for t in (616100015,616100009):
  orig=by[t,'DICE24'];nul=by[t,'DICE24_NULL'];assert replay(orig)==orig['S'] and replay(orig,True)==orig['pt'];nullcheck(nul,orig);a=measure(orig);c=measure(nul);assert a['C5'] and not c['C5'] and a['S2']==45 and a['early_hits']==0 and a['late_hits'] in (9,11);check.append({'trial':t,'S2':a['S2'],'early':a['early_hits'],'late':a['late_hits'],'null_C5':c['C5']})
 # Faults exercised against actual classifiers/reporter on a known asymmetric table.
 rows=[]
 for t in range(4):
  for arm in ARMS:
   J=t<2;R=t>=2;rows.append(dict(trial=t,id=arm,language='en',book='fixture',floors=[J,True,True,True,True],region='inside' if R else 'low',early=R,late=R,J5=J,R=R,C5=J and R,J6=J,C6=J and R,offset=True))
 rows[1]['C5']=True
 def checker(reducer,cl,lagger):
  z=reducer(rows)['groups']['DICE24/pooled'];assert z['overlapping_failures_within_J5']==[2,2,2] and z['C5_per_J5']['denominator']==2
  assert reducer(rows)['transitions']['DICE24/DICE24_NULL/pooled']['C5']['01']==1
  g=dict(passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=3);h=[0]*64;o=[36]*64;h[0]=6;h[4]=8;h[8]=31
  assert cl(g,h,o)['J5'] and not cl(g|{'triangle_failures':1},h,o)['J5'] and not cl(g|{'closure_status':'UNKNOWN'},h,o)['J5'];assert lagger([[0,1,2,3],[0,4,5,3]])[0][:2]==[0,1]
 def rep(z):return tables(z,False)
 checker(rep,classify,lag)
 def seq(x):
  z=rep(x);z['groups']['DICE24/pooled']['overlapping_failures_within_J5']=[2,0,0];return z
 def denom(x):
  z=rep(x);z['groups']['DICE24/pooled']['C5_per_J5']['denominator']=128;return z
 def swap(x):return rep([dict(v,id={'DICE24':'DICE24_NULL','DICE24_NULL':'DICE24'}.get(v['id'],v['id'])) for v in x])
 def nc(g,h,o):return classify(g|{'triangle_failures':0},h,o)
 def nu(g,h,o):return classify(g|{'closure_status':'EXACT'},h,o)
 def oj(g,h,o):
  z=classify(g,h,o);z['J5']=z['J5'] and z['offset'];return z
 def wronglag(b):
  h,o=lag(b);return [0]+h[:-1],[0]+o[:-1]
 faults={'sequential':(seq,classify,lag),'constant_denominator':(denom,classify,lag),'role_swap':(swap,classify,lag),'ignored_conflict':(rep,nc,lag),'ignored_unknown':(rep,nu,lag),'offset_in_J':(rep,oj,lag),'wrong_lag':(rep,classify,wronglag)}
 for name,args in faults.items():
  try:checker(*args)
  except AssertionError:continue
  raise AssertionError('fault survived '+name)
 return {'graph_fixture':z,'invalid_physical_map_rejected':True,'synthetic_conflict':'Injected into gate only; inconsistent physical passage maps rejected','corners':check,'faults_rejected':list(faults)}
def gate(control_ok,forecast,remaining):return control_ok and forecast<=5400 and forecast<=remaining
def runner_preflight(control_ok,remaining):
 if not gate(control_ok,1200,remaining):return 'STOP'
 return 'READY'
def more_controls():
 assert runner_preflight(False,10800)=='STOP' and runner_preflight(True,1199)=='STOP' and runner_preflight(True,10800)=='READY'
 for width in (24,25):
  b=[[i+100*j for i in range(width)]*2 for j in range(3)]
  def span(i,j):
   f=dict(zip(b[i],b[j]));n=len(b[i]);return dict(i=i,j=j,start=0,end=n,other_start=0,other_end=n,offset=0,length=n,strength=n-width,distinct=width,literal_equalities=0,arrows=sorted(map(list,f.items())))
  z=graph(b,[span(0,1),span(1,2),span(0,2)]);assert (z['closures'],z['triangle_agreements'],z['triangle_failures'],z['noncommuting'])==(1,width,0,0)
 # A noncommuting pair of legal maps, with literal expected count four.
 b=[[0,1,2,3]*6,[1,2,3,0]*6,[1,0,3,2]*6]
 def h(j):
  m=dict(zip(b[0],b[j]));return dict(i=0,j=j,start=0,end=24,other_start=0,other_end=24,offset=0,length=24,strength=20,distinct=4,literal_equalities=0,arrows=sorted(map(list,m.items())))
 assert graph(b,[h(1),h(2)])['noncommuting']==4
 # Explicit equality-pattern enumeration, compared with all candidate intervals.
 import oracle656
 for a in itertools.product(range(2),repeat=5):
  for b in itertools.product(range(2),repeat=5):
   expected=[]
   for delta in range(-4,5):
    lo=max(0,-delta);hi=min(5,5-delta);last=-1
    for left in range(lo,hi):
     legal=[]
     for right in range(left+1,hi+1):
      pairs=list(zip(a[left:right],b[left+delta:right+delta]));legal.append(all((u==x)==(v==y) for u,v in pairs for x,y in pairs))
     end=left+sum(legal)
     if end!=last and end-left>=3:expected.append((left,end,delta))
     last=end
   assert oracle656.tiny_passages(a,b)==expected
 # Strict occupancy edges and truncation.
 g=dict(passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=4);o=[36]*64;h=[0]*64;h[0]=6;h[4]=8;h[8]=31
 assert classify(g,h,o)['R'];h[0]=7;assert classify(g,h,o)['early'] is False;h[0]=6;h[4]=7;assert classify(g,h,o)['late'] is False
 assert lag([[0,1],[0,2]])==([0]*64,[0]*64)
 return {'triangle_24_25':'PASS','noncommuting_literal_4':'PASS','tiny_equality_pairs':1024,'occupancy_equality_and_truncation':'PASS','pre_cohort_runner_stop':'PASS'}
def manifest_auth():
 a=json.loads((ROOT/'results/dice24_gate_anatomy_census_20261030/ALLOWLIST.json').read_text());checked=[]
 for k in ('direct_dependencies','source_key_generator_closure'):
  for x in a[k]:
   p=ROOT/x['path'];raw=p.read_bytes();assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256'],x['path'];checked.append(x['path'])
 return {'pinned_manifest':'results/dice24_gate_anatomy_census_20261030/ALLOWLIST.json','checked':checked,'matches':len(checked)}
def main():
 clock('before_authentication');assert runner_preflight(False,10800)=='STOP' and runner_preflight(True,1199)=='STOP';deps=manifest_auth();q,ids=authenticate();d={(r['trial'],r['id']):r for r in q};identity=[{'trial':t,'language':d[t,'DICE24']['language'],'book':d[t,'DICE24']['book']} for t in ids];dump(P/'AUTHENTICATION.json',{'bytes':SRC.stat().st_size,'sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'blocks':128,'languages':{'en':64,'fi':64},'arms':list(ARMS),'identities':identity,'dependencies':deps});clock('authentication_checkpoint')
 clock('before_controls');c=controls();c.update(more_controls());c.update(extended(q));c['status']='PASS';c.pop('remaining');dump(P/'CONTROLS.json',c);clock('controls_checkpoint')
 clock('before_pilot');sample=[]
 for lang in ('en','fi'):sample.extend(t for t in ids if d[t,'DICE24']['language']==lang and len([s for s in sample if d[s,'DICE24']['language']==lang])<2)
 batch=[r for r in q if r['trial'] in sample];start=time.monotonic();rows=[measure(r) for r in batch];chars=physical(batch);discover(batch,G/'pilot_discovery');import oracle656;assert all(oracle656.discover(r['S'])==r['H'] for r in batch);regen=regenerate(batch,'pilot_regeneration_v3');assert {(r['trial'],r['id']):r for r in rows}=={(r['trial'],r['id']):measure(r) for r in regen};writer(rows,G/'pilot',False)
 elapsed=time.monotonic()-start;forecast=2*(elapsed*32)+1200;remaining=START+10800-time.time();passed=gate(True,forecast,remaining);dump(P/'PILOT.json',{'status':'PASS' if passed else 'INCOMPLETE_RUNTIME','trials':sample,'carriers':len(batch),'seconds':elapsed,'forecast_twice_plus_reserve':forecast,'remaining':remaining,'characters':chars});clock('pilot_checkpoint')
 if not passed:return
 clock('before_census');rows=[measure(r) for r in q];dump(G/'rows.json',rows);result=writer(rows,G/'census');dump(P/'TABLES.json',result);clock('census_checkpoint')
 clock('before_validation');import oracle656 as oracle
 selected=[]
 for lang in ('en','fi'):selected.extend([t for t in ids if d[t,'DICE24']['language']==lang][:4])
 subset=[r for r in q if r['trial'] in selected];rowmap={(r['trial'],r['id']):r for r in rows};diff=[]
 for packet in q:
  h,o=lag(packet['S']);indh=[0]*64;indo=[0]*64
  for i,j in itertools.combinations(range(9),2):
   a,b=packet['S'][i],packet['S'][j];n=min(len(a),len(b));p=next((k for k in range(n) if a[k]!=b[k]),n)
   if p and p<n:
    for k in range(1,65):
     if p+k<n:indo[k-1]+=1;indh[k-1]+=int(a[p+k]==b[p+k])
  if (h,o)!=(indh,indo):diff.append({'trial':packet['trial'],'id':packet['id'],'field':'lag'})
 for r in subset:
  H=oracle.discover(r['S']);g=oracle.recount(r['S'],H)
  if H!=r['H']:diff.append({'trial':r['trial'],'id':r['id'],'field':'discovery'})
  for k,v in g.items():
   if v!=rowmap[r['trial'],r['id']][k]:diff.append({'trial':r['trial'],'id':r['id'],'field':k,'oracle':v,'ours':rowmap[r['trial'],r['id']][k]})
 chars=physical(subset);new=regenerate(subset,'validation_regeneration');assert all(measure(x)==rowmap[x['trial'],x['id']] for x in new)
 # Compare archived raw fields and transitions only after own output is written.
 archive=json.loads((ROOT/'results/dice24_five_six_floor_fresh_20261030/ROWS.json').read_text());ad={(r['trial'],r['id']):r for r in archive};fields=('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets','S2','J5','J6','C5','C6')
 for r in rows:
  for k in fields:
   if r[k]!=ad[r['trial'],r['id']].get(k):diff.append({'trial':r['trial'],'id':r['id'],'field':k,'ours':r[k],'archived':ad[r['trial'],r['id']].get(k)})
 old=json.loads((ROOT/'results/dice24_gate_anatomy_census_20261030/TABLES.json').read_text())
 for arm in ARMS:
  for lang in ('pooled','en','fi'):
   for k in ('n','J5','R','C5','J6','C6'):
    if result['groups'][arm+'/'+lang][k]!=old['groups'][arm+'/'+lang][k]:diff.append({'arm':arm,'language':lang,'field':k})
 for left in ('DICE24','K0'):
  for lang in ('pooled','en','fi'):
   for k in ('J5','R','C5'):
    a=result['transitions'][left+'/'+left+'_NULL/'+lang][k];b=old['transitions'][left+'/'+lang][k]
    if any(a[x]!=b.get(x,0) for x in ('00','01','10','11')):diff.append({'arm':left,'language':lang,'field':'transition_'+k,'ours':a,'archived':b})
 dump(P/'VALIDATION.json',{'status':'DISCREPANCY' if diff else 'PASS','differences':diff,'lag_arrays':512,'oracle_blocks':selected,'oracle_carriers':len(subset),'physical_original_characters':chars,'regenerated_packets':len(new),'discovery':'literal independently rebuilt','generator':'shared pinned source/key/null generator; replay only'})
 clock('validation_checkpoint')
if __name__=='__main__':
 try:main()
 except Exception as e:
  dump(P/'FAILURE.json',{'type':type(e).__name__,'message':str(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise
