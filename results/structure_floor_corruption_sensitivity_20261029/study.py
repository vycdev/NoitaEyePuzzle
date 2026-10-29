import os,sys,json,hashlib,random,subprocess,math,itertools,datetime,time,collections
from pathlib import Path
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent; G=O/'generated'; G.mkdir(exist_ok=True)
sys.path.insert(0,str(O.parent/'canonical_saved_card_census_20261029'));import counters as C
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated')
Q=[(0,1),(1,10),(1,4),(1,2),(3,4)]
def dump(path,x):Path(path).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def rows(path):return [json.loads(x) for x in Path(path).open() if x.strip()]
def write(path,x):
 with Path(path).open('w') as f:
  for v in x:f.write(json.dumps(v,separators=(',',':'),sort_keys=True)+'\n')
def detect(qs,tag):
 a=G/(tag+'_detect_in.jsonl');b=G/(tag+'_detect_out.jsonl');write(a,[{'uid':i,'S':s} for i,s in enumerate(qs)])
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'detect_282.cjs'),str(a),str(b)],check=True)
 z=rows(b);assert len(z)==len(qs) and all(v['uid']==i for i,v in enumerate(z));return z
# Independent pairwise equality-kernel checker, independent of detector maps.
def valid(S,h):
 a=S[h['i']][h['start']:h['end']];b=S[h['j']][h['other_start']:h['other_end']]
 assert len(a)==len(b)==h['length']
 return all((a[i]==a[j])==(b[i]==b[j]) for i in range(len(a)) for j in range(i))
def double_count(S):return sum(a==b for s in S for a,b in zip(s,s[1:]))
def no_double_at(s,t,v):return (t==0 or s[t-1]!=v) and (t+1==len(s) or s[t+1]!=v)
def edit(S,H,cuts,order,n):
 S=[x[:] for x in S]; log=[];stats=collections.Counter()
 for ix in order[:n]:
  h=H[ix];j=h['j'];s=S[j]
  if not valid(S,h):log.append({'id':ix,'status':'already_broken','edits':[]});stats['already_broken']+=1;continue
  coords=list(range(max(h['other_start'],cuts[j]),h['other_end']));stats['protected_conflicts']+=h['length']-len(coords)
  def candidates(prefer):
   for t in coords:
    old=s[t]
    for v in range(83):
     if v==old or (prefer and not no_double_at(s,t,v)):continue
     s[t]=v;broken=not valid(S,h);s[t]=old
     if broken:return [(t,v)]
   return None
  chosen=candidates(True) or candidates(False)
  if chosen is None:
   # Frozen exhaustive two-coordinate search: distinct allowed sites, 83^2 replacements.
   for prefer in (True,False):
    if chosen:break
    for t,u in itertools.combinations(coords,2):
     ot,ou=s[t],s[u]
     for v in range(83):
      if v==ot:continue
      s[t]=v
      for w in range(83):
       if w==ou:continue
       s[u]=w
       if (not prefer or (no_double_at(s,t,v) and no_double_at(s,u,w))) and not valid(S,h):chosen=[(t,v),(u,w)];break
      s[u]=ou
      if chosen:break
     s[t]=ot
     if chosen:break
  if chosen is None:log.append({'id':ix,'status':'UNBREAKABLE','edits':[]});stats['unbreakable']+=1;continue
  changes=[]
  for t,v in chosen:
   changes.append([j,t,s[t],v]);s[t]=v
  assert not valid(S,h)
  log.append({'id':ix,'status':'broken','edits':changes});stats['broken']+=1
 broken=[i for i,h in enumerate(H) if not valid(S,h)]
 for e in log:e['final_broken']=e['id'] in broken
 return S,log,broken,dict(stats)
def shuffle(trial,n):
 seed=int.from_bytes(hashlib.sha256(json.dumps([282000000,'passages',trial],separators=(',',':')).encode()).digest(),'big');r=random.Random(seed);z=list(range(n));r.shuffle(z);return z
def prepare_packets():
 ids={x['trial'] for x in json.loads((O/'SELECTOR.json').read_text())['identities']};q=[p for p in rows(SRC/'main_v2_packets.jsonl') if p['id']=='TB3' and p['trial'] in ids];assert len(q)==64;return sorted(q,key=lambda p:p['trial'])
def produce(qs,tag):
 d=detect([q['S'] for q in qs],tag+'_original');obs=[]
 for q,z in zip(qs,d):
  H=z['H'];assert H==q['H'];assert all(valid(q['S'],h) for h in H)
  cuts=[max(C.lcp(s,t) for j,t in enumerate(q['S']) if i!=j) for i,s in enumerate(q['S'])]
  order=shuffle(q['trial'],len(H))
  for num,den in Q:
   n=len(H)*num//den;S,log,broken,stats=edit(q['S'],H,cuts,order,n)
   assert num or S==q['S'] and not log
   obs.append({'trial':q['trial'],'language':q['language'],'quota':[num,den],'M':len(H),'selected':n,'order':order[:n],'S':S,'log':log,'broken_original':broken,'counts':stats,'edits':sum(len(e['edits']) for e in log),'doubles':double_count(S)})
 dd=detect([v['S'] for v in obs],tag+'_damaged')
 for v,z in zip(obs,dd):
  v['H']=z['H'];v['cuts']=z['cuts'];v['score']=C.structure_count(v['S'],v['H'])
  # Preserve distinction between unknown and false.
  if v['score']['closure_status']=='UNKNOWN':v['score']['hits']['closures']=None;v['score']['joint']=False if any(x is False for x in v['score']['hits'].values()) else None
  orig=next(q for q in qs if q['trial']==v['trial']);old={tuple(h[k] for k in ('i','j','start','end','other_start','other_end')) for h in orig['H']}
  v['new_passages']=sum(tuple(h[k] for k in ('i','j','start','end','other_start','other_end')) not in old for h in v['H'])
 write(G/(tag+'_observations.jsonl'),obs);return obs
if __name__=='__main__':
 mode=sys.argv[1];q=prepare_packets()
 if mode=='pilot':
  q=[p for lang in ('en','fi') for p in [x for x in q if x['language']==lang][:4]]
 elif mode!='main':raise ValueError(mode)
 t=time.monotonic();z=produce(q,mode);print(json.dumps({'stage':mode,'packets':len(q),'observations':len(z),'seconds':time.monotonic()-t}),flush=True)
