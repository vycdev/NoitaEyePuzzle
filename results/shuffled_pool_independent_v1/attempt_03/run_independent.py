import hashlib,itertools,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
LABELS=range(83)
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):
 with Path(p).open('x',encoding='utf-8',newline='\n') as f: json.dump(x,f,indent=2); f.write('\n')
def pair_failure(row,a,b):
 proj=[(i,x) for i,x in enumerate(row) if x==a or x==b]
 walk=[0]
 for _,x in proj: walk.append(walk[-1]+(1 if x==a else -1))
 lo=min(walk); hi=max(walk)
 if hi-lo<=2: return None
 i=next(i for i,x in enumerate(walk) if x==lo); j=next(i for i,x in enumerate(walk) if x==hi)
 if abs(walk[i]-walk[j])<3:
  i=next(i for i,x in enumerate(walk) if x==hi); j=next(i for i,x in enumerate(walk) if x==lo)
 assert abs(walk[i]-walk[j])>=3
 return {'prefix_indices':[i,j], 'balances':[walk[i],walk[j]], 'source_positions':[None if z==0 else proj[z-1][0] for z in (i,j)],'difference':abs(walk[i]-walk[j])}
def analyze(rows):
 adj={x:set() for x in LABELS}; failures=[]
 for a,b in itertools.combinations(LABELS,2):
  bad=None
  for bi,row in enumerate(rows):
   w=pair_failure(row,a,b)
   if w: bad={'body_index':bi,'witness':w}; break
  if bad is None: adj[a].add(b); adj[b].add(a)
  else: failures.append({'pair':[a,b],**bad})
 badadj={x:set() for x in LABELS}
 fmap={tuple(x['pair']):x for x in failures}
 for a,b in fmap: badadj[a].add(b); badadj[b].add(a)
 left=set(LABELS); chosen=[]
 while left:
  v=min(left,key=lambda x:(-len(badadj[x]&left),x)); chosen.append(v); left.remove(v); left.difference_update(badadj[v])
 wit=[fmap[(min(a,b),max(a,b))] for a,b in itertools.combinations(chosen,2)]
 assert len(wit)==len(chosen)*(len(chosen)-1)//2
 return {'label_count':83,'pair_count':3403,'compatible_edges':sum(map(len,adj.values()))//2,'adjacency':{str(k):sorted(v) for k,v in adj.items()},'incompatible_pairs':failures,'independent_set':chosen,'required_pools_at_least':len(chosen),'selected_pair_witnesses':wit,'selection_rule':'Greedy max remaining incompatibility degree, ties ascending label.','optimality_claimed':False}
def controls():
 n=okn=0
 for z in range(13):
  for w in itertools.product((0,1),repeat=z):
   n+=1; ok=False
   for phase in (0,1):
    for tail in (0,1):
     core=w[phase:len(w)-tail if tail else len(w)]
     if len(core)%2==0 and all(core[i]!=core[i+1] for i in range(0,len(core),2)): ok=True
   p=[0]
   for x in w:p.append(p[-1]+(1 if x==0 else -1))
   assert ok==(max(p)-min(p)<=2)
   r=[0]
   for x in w[::-1]:r.append(r[-1]+(1 if x==0 else -1))
   assert ok==(max(r)-min(r)<=2); okn+=ok
 assert n==8191 and okn==607
 assert pair_failure([0,0,0,1],0,1) is not None and pair_failure([0,1,1,0],0,1) is None
 return {'status':'PASS','binary_strings':n,'accepted':okn,'prefix_range':'PASS','reversal':'PASS','witnesses':'PASS'}
def actual(out):
 p=json.loads((out/'STARTED.json').read_text(encoding='utf-8-sig')); assert p['script_sha256']==sha(__file__)
 raw=(ROOT/p['input_path']).read_bytes(); h=hashlib.sha256(raw).hexdigest(); assert h==p['input_sha256_from_brief']
 rows0=json.loads(raw.decode('utf-8-sig'))['body_rows']; assert [x[0] for x in rows0]==NAMES
 rows=[x[1] for x in rows0]; assert list(map(len,rows))==LENGTHS and sum(map(len,rows))==914
 assert set(itertools.chain.from_iterable(rows))==set(LABELS)
 r=analyze(rows); r.update(status='COMPLETE_NECESSARY_PAIR_BOUND',input_sha256=h,body_names=NAMES,body_lengths=LENGTHS,source_sha256=p['script_sha256'],scope='Pairwise necessary condition only; not pool reconstruction.')
 write(out/'result.json',r); write(out/'COMPLETION.json',{'status':'COMPLETE','result_sha256':sha(out/'result.json'),'input_sha256':h,'pairs_checked':3403,'independent_set_size':len(r['independent_set']),'optimality_claimed':False})
 print(json.dumps({k:r[k] for k in ('status','pair_count','compatible_edges','independent_set','required_pools_at_least')}))
if __name__=='__main__':
 assert not sys.flags.optimize
 if sys.argv[1]=='controls':print(json.dumps(controls()))
 else:actual(Path(sys.argv[2]))


