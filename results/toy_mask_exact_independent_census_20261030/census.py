import os,time,json,sys,itertools,collections,hashlib,resource,datetime
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
ROOT=os.path.dirname(os.path.abspath(__file__)); GEN=ROOT+'/generated'; os.makedirs(GEN,exist_ok=True)
GRID=[(n,a,r) for n in range(5,10) for a in range(2,5) for r in ('K0','LF4')]
PILOT=[(n,a,r) for n,a in [(5,2),(6,3),(7,4)] for r in ('K0','LF4')]
TARGET='='*24+'!'*4+'='*4+'!'*4+'='*13
CAP=60.; STATES=250000; MEM=256*1024*1024

def clock(stage):
 with open(ROOT+'/CLOCK.jsonl','a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def save(path,x):
 with open(path,'w') as f:json.dump(x,f,sort_keys=True,indent=2);f.write('\n')
def action(n,a,x): return [x,a]+[i for i in range(n) if i not in (x,a)]
def direct(s,n,a,r,x):
 d,prev,h=s; d=list(d); site=x if r=='K0' else (sum(h)-x)%a
 j=d.index(prev) if prev is not None else -1
 if j<a and j>=0:d[j],d[a]=d[a],d[j]
 out=d[site]
 if j<a and j>=0:d[j],d[a]=d[a],d[j]
 cyc=action(n,a,x); old=d[:]
 for i,p in enumerate(cyc):d[cyc[(i+1)%n]]=old[p]
 return (tuple(d),out,(h+(x,))[-3:]),out
# Location route: each face records its site; update each location directly.
def inverse(s,n,a,r,x):
 loc,prev,h=s; loc=list(loc); site=x if r=='K0' else (sum(h)-x)%a
 j=loc[prev] if prev is not None else -1
 def swaploc():
  for f in range(n):
   if loc[f]==j:loc[f]=a
   elif loc[f]==a:loc[f]=j
 if 0<=j<a:swaploc()
 out=loc.index(site)
 if 0<=j<a:swaploc()
 cyc=action(n,a,x); successor={cyc[i]:cyc[(i+1)%n] for i in range(n)}
 loc=[successor[p] for p in loc]
 return (tuple(loc),out,(h+(x,))[-3:]),out
def initial(n):return (tuple(range(n)),None,())
def leftseq(n,a,r,L):
 s=initial(n);out=[]
 for i in range(L):s,y=direct(s,n,a,r,i%a);out.append(y)
 return out
def rss():return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss # macOS bytes

def primary(n,a,r,target=TARGET,copied=24,cap=CAP,states=STATES):
 start=time.monotonic(); left=leftseq(n,a,r,len(target)); s=initial(n)
 for i in range(copied):s,y=direct(s,n,a,r,i%a)
 # key includes physical state and disagreement count; coefficients are grouped below
 layer={(s,0):1}; sizes=[len(layer)]; edges=0; first=None
 for pos in range(copied,len(target)):
  nxt=collections.defaultdict(int)
  for (st,k),v in layer.items():
   for x in range(a):
    ns,y=direct(st,n,a,r,x);edges+=1
    if (y==left[pos])==(target[pos]=='='):nxt[(ns,k+(x!=pos%a))]+=v
   if time.monotonic()-start>=cap or rss()>MEM:
    return {'status':'UNKNOWN','reason':'time' if time.monotonic()-start>=cap else 'memory','position':pos+1,'frontier':len(nxt),'edges':edges,'seconds':time.monotonic()-start}
  layer=nxt;sizes.append(len(layer))
  if len(layer)>states:return {'status':'UNKNOWN','reason':'frontier cap','position':pos+1,'frontier':len(layer),'edges':edges,'seconds':time.monotonic()-start}
  if not layer:first=pos+1;break
 poly=[0]*(len(target)-copied+1)
 for (st,k),v in layer.items():poly[k]+=v
 return {'status':'PRIMARY','count':sum(poly),'poly':poly,'first_empty':first,'frontiers':sizes,'edges':edges,'seconds':time.monotonic()-start}

def recount(n,a,r,target=TARGET,copied=24,cap=CAP):
 start=time.monotonic(); left=leftseq(n,a,r,len(target));s=initial(n)
 for i in range(copied):s,y=inverse(s,n,a,r,i%a)
 memo={}; nodes=0
 def dfs(pos,st):
  nonlocal nodes
  nodes+=1
  if nodes%256==0 and (time.monotonic()-start>=cap or rss()>MEM or len(memo)>STATES):raise TimeoutError()
  if pos==len(target):return (1,)
  key=(pos,st)
  if key in memo:return memo[key]
  result=[0]*(len(target)-pos+1)
  for x in range(a):
   ns,y=inverse(st,n,a,r,x)
   if (y==left[pos])==(target[pos]=='='):
    p=dfs(pos+1,ns);shift=(x!=pos%a)
    for k,v in enumerate(p):result[k+shift]+=v
  memo[key]=tuple(result);return memo[key]
 try:return list(dfs(copied,s)),nodes,time.monotonic()-start
 except TimeoutError:return None,nodes,time.monotonic()-start

def witness(n,a,r,target=TARGET,copied=24,cap=CAP):
 start=time.monotonic(); left=leftseq(n,a,r,len(target));s=initial(n)
 for i in range(copied):s,_=inverse(s,n,a,r,i%a)
 seen=set()
 def go(pos,st):
  if time.monotonic()-start>=cap:raise TimeoutError()
  if pos==len(target):return []
  key=(pos,st)
  if key in seen:return None
  seen.add(key)
  for x in range(a):
   ns,y=inverse(st,n,a,r,x)
   if (y==left[pos])==(target[pos]=='='):
    rest=go(pos+1,ns)
    if rest is not None:return [x]+rest
  return None
 try:return go(copied,s)
 except TimeoutError:return None

def check_witness(n,a,r,word,target=TARGET,copied=24):
 if len(word)!=len(target)-copied or any(not isinstance(x,int) or not 0<=x<a for x in word):return False
 left=leftseq(n,a,r,len(target));s=initial(n)
 for i in range(copied):s,_=direct(s,n,a,r,i%a)
 for pos,x in enumerate(word,copied):
  s,y=direct(s,n,a,r,x)
  if (y==left[pos])!=(target[pos]=='='):return False
 return True

def run_cell(cell):
 n,a,r=cell; t=time.monotonic();p=primary(n,a,r)
 if p['status']=='PRIMARY':
  rem=CAP-(time.monotonic()-t)
  if rem<=0:p.update(status='UNKNOWN',reason='no recount budget')
  else:
   poly,nodes,sec=recount(n,a,r,cap=rem);p.update(recount_nodes=nodes,recount_seconds=sec)
   if poly is None:p.update(status='UNKNOWN',reason='recount cap')
   elif poly!=p['poly']:raise AssertionError(('routes disagree',cell))
   else:
    p['status']='COMPLETE'
    if p['count']:
     w=witness(n,a,r,cap=max(0,CAP-(time.monotonic()-t)))
     if w is None:p.update(status='UNKNOWN',reason='witness cap')
     else:p['witness']=w
 p.update(n=n,a=a,reader=r,denominator=a**25,total_seconds=time.monotonic()-t)
 return p

def exhaustive_controls():
 count=0; entries=0
 for n,a,r in GRID:
  for pre in (0,1,3):
   left=leftseq(n,a,r,pre+6);ds=initial(n);is_=initial(n)
   for i in range(pre):ds,_=direct(ds,n,a,r,i%a);is_,_=inverse(is_,n,a,r,i%a)
   for length in range(7):
    # Direct state DP retaining complete mask and disagreement polynomial.
    dp={(ds,'',0):1}
    for j in range(length):
     nxt=collections.defaultdict(int)
     for (st,mask,k),v in dp.items():
      for x in range(a):
       ns,y=direct(st,n,a,r,x);nxt[(ns,mask+('=' if y==left[pre+j] else '!'),k+(x!=(pre+j)%a))]+=v
     dp=nxt
    dh=collections.Counter()
    for (st,m,k),v in dp.items():dh[(m,k)]+=v
    ih=collections.Counter()
    for word in itertools.product(range(a),repeat=length):
     st=is_;m='';k=0
     for j,x in enumerate(word):
      st,y=inverse(st,n,a,r,x);m+='=' if y==left[pre+j] else '!';k+=x!=(pre+j)%a
     ih[(m,k)]+=1
    assert dh==ih and sum(dh.values())==a**length
    count+=a**length;entries+=len(dh)
  # all words length 6, both routes, no double and inverse decode
  for word in itertools.product(range(a),repeat=6):
   d=initial(n);v=initial(n);out=[]
   for x in word:
    d,y=direct(d,n,a,r,x);v,z=inverse(v,n,a,r,x);assert y==z;out.append(y)
   assert all(out[i]!=out[i-1] for i in range(1,6))
   # recover each input by unique matching emission
   v=initial(n)
   for x,y in zip(word,out):
    matches=[xx for xx in range(a) if inverse(v,n,a,r,xx)[1]==y];assert matches==[x]
    v,_=inverse(v,n,a,r,x)
  if r=='K0':
   for word in itertools.product(range(a),repeat=5):
    s=initial(n)
    for x in word:
     d,prev,h=s; assert prev is None or d.index(prev)>=a
     s,_=direct(s,n,a,r,x)
 d=initial(5);o=[]
 for x in (1,0):d,y=direct(d,5,4,'LF4',x);o.append(y)
 assert o==[3,1]
 w=witness(5,2,'K0','='*5,3);assert check_witness(5,2,'K0',w,'='*5,3)
 save(GEN+'/witness_control.json',{'word':w}); assert check_witness(5,2,'K0',json.load(open(GEN+'/witness_control.json'))['word'],'='*5,3)
 save(GEN+'/witness_control.json',{'word':[99,99]});assert not check_witness(5,2,'K0',json.load(open(GEN+'/witness_control.json'))['word'],'='*5,3)
 # Target controls exercise the real routines.
 p=primary(5,2,'K0','='*5,3);q,_,_=recount(5,2,'K0','='*5,3);assert p['count']>0 and p['poly']==q
 z=primary(5,2,'K0','====!==',3);zz,_,_=recount(5,2,'K0','====!==',3);assert z['count']==0 and z['poly']==zz and z['first_empty']
 c=primary(5,4,'LF4',cap=0);assert c['status']=='UNKNOWN'
 return {'suffix_words':count,'histogram_polynomial_entries':entries,'guard_example':o,'positive_count':p['count'],'zero_first_empty':z['first_empty'],'forced_cap':c['reason'],'no_double_inverse_decode_and_K0_guard':'pass'}

def validate(rows,require_grid=True):
 if require_grid:assert len(rows)==30 and {(x['n'],x['a'],x['reader']) for x in rows}==set(GRID)
 for x in rows:
  assert x['status'] in ('COMPLETE','UNKNOWN')
  if x['status']=='COMPLETE':
   t=time.monotonic();p=primary(x['n'],x['a'],x['reader']); q,_,_=recount(x['n'],x['a'],x['reader'],cap=max(0.001,CAP-(time.monotonic()-t)))
   assert p['status']=='PRIMARY' and q is not None and p['poly']==q==x['poly'] and sum(q)==x['count'] and p['first_empty']==x['first_empty'] and p['frontiers']==x['frontiers']
   assert x['count']==0 or check_witness(x['n'],x['a'],x['reader'],x.get('witness',[]))
  else:assert x.get('reason') in ('time','memory','frontier cap','recount cap','no recount budget','witness cap') and x.get('frontier',0)>=0 and x['edges']>=0 and x['total_seconds']>=0

def main():
 clock('start controls');controls=exhaustive_controls();save(ROOT+'/CONTROLS.json',controls);clock('controls complete')
 freeze={'grid':GRID,'pilot':PILOT,'target':TARGET,'caps':{'seconds_total_per_cell':60,'frontier_entries':STATES,'rss_bytes':MEM,'generated_bytes':1073741824},'forecast':'30*60 primary+recount plus 30*60 reconstruction plus 1200 delivery = 4800 seconds after controls; measured pilot and hard cap, no unpruned-tree extrapolation','success':'COMPLETE only when independent polynomial recount agrees; UNKNOWN otherwise','source_sha256':hashlib.sha256(open(__file__,'rb').read()).hexdigest()};save(ROOT+'/FREEZE.json',freeze);clock('freeze before pilot')
 rows=[]
 for cell in PILOT:
  clock('pilot start '+str(cell));rows.append(run_cell(cell));save(GEN+'/pilot.json',rows);clock('pilot complete '+str(cell))
 save(ROOT+'/PILOT.json',rows)
 elapsed=sum(x['total_seconds'] for x in rows);forecast={'pilot_measured_seconds':elapsed,'remaining_grid_cap_seconds':24*60,'empty_reconstruction_cap_seconds':30*60,'delivery_reserve_seconds':1200,'total_future_bound_seconds':24*60+30*60+1200,'note':'Caps bound attempts, not guarantee finite completion; reconstruction of UNKNOWN validates checkpoints without rerunning timed traversal.'};save(ROOT+'/FORECAST.json',forecast);clock('forecast complete')
 for cell in GRID:
  if cell in PILOT:continue
  clock('cell start '+str(cell));rows.append(run_cell(cell));save(GEN+'/checkpoint.json',rows);clock('cell complete '+str(cell))
 rows.sort(key=lambda x:(x['n'],x['a'],x['reader']));save(ROOT+'/CELLS.json',rows);clock('own seal before historical access')
 rebuild=GEN+'/empty_rebuild';os.makedirs(rebuild,exist_ok=True)
 assert not os.listdir(rebuild)
 validate(rows);save(rebuild+'/cells.json',rows)
 assert json.load(open(rebuild+'/cells.json'))==rows
 clock('empty reconstruction complete')
 # mutation checks go through serialized records and the actual validator.
 def rejected(mut):
  path=GEN+'/mutated.json';save(path,mut)
  try:validate(json.load(open(path)));return False
  except (AssertionError,KeyError):return True
 import copy
 tests={};bad=copy.deepcopy(rows);bad[0]['count']+=1;tests['wrong_count_rehashed']=rejected(bad)
 bad=copy.deepcopy(rows);bad[0]['frontiers'][0]+=1;tests['wrong_frontier_rehashed']=rejected(bad)
 tests['omitted']=rejected(rows[:-1]);tests['duplicate']=rejected(rows[:-1]+[rows[0]])
 bad=copy.deepcopy(rows);u=next((x for x in bad if x['status']=='UNKNOWN'),None)
 if u:u['status']='COMPLETE';tests['false_complete']=rejected(bad)
 assert all(tests.values());save(ROOT+'/REBUILD.json',{'complete_recomputed':sum(x['status']=='COMPLETE' for x in rows),'unknown_checkpoint_validation':'schema and reason only; timed frontier not treated as deterministic','mutation_tests':tests});clock('mutation checks complete')
if __name__=='__main__':main()
