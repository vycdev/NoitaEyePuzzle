import json,hashlib,itertools,math,sys,time,collections,subprocess,os
from pathlib import Path
from scipy.stats import beta
P=Path(__file__).resolve().parent; G=P/'generated'; NAMES=['TB3','TB6','141','O3','Q4','TS4']; CAP=100000
I=Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/return_run_census_redteam_20261029/INPUTS.json')
def dump(name,v): (P/name).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def select():
 catalog=json.loads(I.read_text()); out={c:[] for c in NAMES}; pins=[]
 for path in dict.fromkeys(catalog['cohorts'][c]['path'] for c in NAMES):
  f=next(x for x in catalog['files'] if x['path']==path); p=Path(path); assert p.stat().st_size==f['bytes'] and sha(p)==f['sha256']; pins.append(f)
  for line in p.open():
   z=json.loads(line)
   for c in NAMES:
    q=catalog['cohorts'][c]
    if q['path']==path and z.get('id')==('TB3' if c=='141' else c) and z.get('stage')==q.get('stage','confirm') and (c not in ('Q4','TS4') or z.get('control') is False) and len(out[c])<64: out[c].append(z)
 for c in NAMES:
  assert len(out[c])==64 and collections.Counter(z['language'] for z in out[c])=={'en':32,'fi':32}
  for n,z in enumerate(out[c]): z['_cohort']=c; z['_index']=n
 dump('INPUTS.json',{'catalog_sha256':sha(I),'pins':pins,'selection':'first 64 matching original records per cohort in manifest order; Q4 screen; no controls','identities':{c:[{k:z.get(k) for k in ['trial','stage','language','book','source_hash','key_hash']} for z in out[c]] for c in NAMES}})
 with (G/'packets.jsonl').open('w') as f:
  for c in NAMES:
   for z in out[c]: f.write(json.dumps(z,separators=(',',':'))+'\n')
 return out
def conflict(a,b):
 return any(x in b and b[x]!=y for x,y in a.items()) or any(y==v and x!=u for x,y in a.items() for u,v in b.items())
def unionok(ms):
 d={}; r={}
 for m in ms:
  for x,y in m.items():
   if x in d and d[x]!=y or y in r and r[y]!=x: return False
   d[x]=y;r[y]=x
 return True
def graphs(ms): return [{j for j in range(len(ms)) if i!=j and conflict(ms[i],ms[j])} for i in range(len(ms))]
def solve(ms,cap=CAP):
 adj=graphs(ms); n=len(ms)
 # Deterministic greedy clique gives a witnessed lower bound.
 clique=[]
 for v in sorted(range(n),key=lambda x:(-len(adj[x]),x)):
  if all(v in adj[u] for u in clique): clique.append(v)
 colors=[-1]*n
 for v in sorted(range(n),key=lambda x:(-len(adj[x]),x)):
  used={colors[u] for u in adj[v] if colors[u]>=0}; colors[v]=next(k for k in range(n) if k not in used)
 best=colors[:]; upper=max(best,default=-1)+1; nodes=0; capped=False
 def search(cols,used):
  nonlocal best,upper,nodes,capped
  if nodes>=cap: capped=True;return
  nodes+=1
  if used>=upper:return
  if -1 not in cols: best=cols[:];upper=used;return
  vs=[i for i,c in enumerate(cols) if c<0]; v=max(vs,key=lambda i:(len({cols[j] for j in adj[i] if cols[j]>=0}),len(adj[i]),-i))
  banned={cols[j] for j in adj[v] if cols[j]>=0}
  for k in range(min(used+1,upper)):
   if k not in banned:
    cols[v]=k;search(cols,max(used,k+1));cols[v]=-1
    if capped or upper==len(clique): return
 if upper>len(clique): search([-1]*n,0)
 lower=len(clique) if capped else upper
 assert all(clique[j] in adj[clique[i]] for i in range(len(clique)) for j in range(i+1,len(clique)))
 assert all(unionok([ms[i] for i in range(n) if best[i]==k]) for k in set(best))
 return {'lower':lower,'upper':upper,'clique':clique,'colors':best,'nodes':nodes,'capped':capped,'proved':not capped or upper==len(clique)}
def reconstruct(z,h):
 s=z['S'][h['i']]; t=z['S'][h['j']]; m={}; rev={}
 for pos in range(h['start'],h['end']):
  a,b=s[pos],t[pos+h['offset']]; assert (a not in m or m[a]==b) and (b not in rev or rev[b]==a); m[a]=b;rev[b]=a
 assert sorted(m.items())==sorted(map(tuple,h['arrows']));return m
def entry(z,h):
 a=z['pt'][h['i']][h['start']:h['end']];b=z['pt'][h['j']][h['other_start']:h['other_end']]
 return {'equal':a==b,'equal_positions':sum(x==y for x,y in zip(a,b)),'length':len(a),'recorded_edits_intersect':sum(1 for e in z.get('edits',[]) if any(i in e.get('members',[]) for i in (h['i'],h['j'])) and any(max(start,e.get('at',-100))<min(end,e.get('at',-100)+e.get('L',0)) for start,end in [(h['start'],h['end']),(h['other_start'],h['other_end'])])), 'provenance':'recorded edits only; baseline copy origin not assigned'}
def analyze(z,hits):
 groups=collections.defaultdict(list)
 for h in hits: groups[(h['i'],h['j'],h['offset'])].append(h)
 out=[]
 for key,hs in groups.items():
  if len(hs)<2:continue
  maps=[reconstruct(z,h) for h in hs]; pairs=[]
  for i,j in itertools.combinations(range(len(hs)),2):
   a,b=maps[i],maps[j]; common=set(a)&set(b); agree={x for x in common if a[x]==b[x]}; disagree=common-agree
   overlap=set(range(hs[i]['start'],hs[i]['end']))&set(range(hs[j]['start'],hs[j]['end']))
   forced={z['S'][key[0]][p] for p in overlap}; assert forced<=agree
   inverse=[(x,u,y) for x,y in a.items() for u,v in b.items() if y==v and x!=u]
   pairs.append({'windows':[i,j],'agreements':sorted(agree),'forced_overlap':sorted(forced),'off_overlap':sorted(agree-forced),'disagreements':sorted(disagree),'inverse_conflicts':inverse,'event':len(agree)>=2 and bool(disagree),'conflict':bool(disagree or inverse),'nonoverlap':not overlap,'separation':max(0,max(hs[i]['start'],hs[j]['start'])-min(hs[i]['end'],hs[j]['end']))})
  out.append({'pair_offset':key,'windows':[{'start':h['start'],'end':h['end'],'domain':len(m),'map':sorted(m.items()),'source':entry(z,h)} for h,m in zip(hs,maps)],'pairs':pairs,'chart':solve(maps)})
 return out
def interval(k,n): return [0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)]
def aggregate(rows):
 ans={}
 for c in NAMES:
  for lang in ['all','en','fi']:
   rr=[r for r in rows if r['cohort']==c and (lang=='all' or r['language']==lang)]; n=len(rr)
   vals={}
   for key,fn in [('opportunity',lambda r:bool(r['groups'])),('conflict',lambda r:any(p['conflict'] for g in r['groups'] for p in g['pairs'])),('event',lambda r:any(p['event'] for g in r['groups'] for p in g['pairs'])),('strict_nonoverlap_event',lambda r:any(p['event'] and p['nonoverlap'] for g in r['groups'] for p in g['pairs']))]:
    k=sum(map(fn,rr)); opp=sum(bool(r['groups']) for r in rr); vals[key]={'count':k,'n':n,'interval95':interval(k,n),'conditional_opportunities':opp,'conditional_count':k}
   ans[c+'/'+lang]=vals
 return ans
def fixtures():
 # Forced overlap, off-overlap, inverse-only, disjoint, duplicates, affine obstruction.
 examples=[([{0:1,1:2},{0:1,1:2}],False),([{0:1,1:2,2:3},{0:1,1:2,2:4}],True),([{0:1},{2:1}],True),([{0:1},{2:3}],False),([{0:1},{0:1}],False)]
 for ms,expected in examples: assert conflict(*ms)==expected and unionok(ms)==(not expected)
 checks=0; pairs=0
 for n in range(1,5):
  maps=[]
  for k in range(n+1):
   for domain in itertools.combinations(range(n),k):
    for image in itertools.permutations(range(n),k): maps.append(dict(zip(domain,image)))
  for a,b in itertools.product(maps,repeat=2): assert conflict(a,b)==(not unionok([a,b]));pairs+=1
  # Every abstract graph on <=4 vertices, exhaustively test coloring partitions via independent partitions.
  for v in range(1,5):
   edges=list(itertools.combinations(range(v),2))
   for mask in range(1<<len(edges)):
    adj=[set() for _ in range(v)]
    for q,(i,j) in enumerate(edges):
     if mask>>q&1:adj[i].add(j);adj[j].add(i)
    vals=[]
    for cols in itertools.product(range(v),repeat=v):
     if all(cols[i]!=cols[j] for i,j in edges if j in adj[i]): vals.append(len(set(cols)))
    best=min(vals); assert 1<=best<=v; checks+=1
 return {'partial_injection_pairs':pairs,'all_graph_partition_enumerations':checks,'examples':len(examples),'statement':'Pairwise union compatibility iff entire union is a function and injective; any partial injection extends by bijecting unused sources and targets. Proper color classes therefore exactly represent arbitrary per-pair permutation completions.'}
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='prepare':
  t=time.monotonic(); dump('CAPABILITY.json',fixtures()); select(); dump('PREPARE.json',{'seconds':time.monotonic()-t,'status':'PASS'})
 elif mode in ('pilot','full'):
  ps=[json.loads(x) for x in (G/'packets.jsonl').open()]; hh=[json.loads(x) for x in (G/'detected.jsonl').open()]; assert len(ps)==len(hh)==384
  inds=[i for i,z in enumerate(ps) if z['_index']<2] if mode=='pilot' else range(384)
  t=time.monotonic(); rows=[]
  for i in inds:
   z,h=ps[i],hh[i]; assert z['trial']==h['trial'] and z['id']==h['id']; rows.append({'cohort':z['_cohort'],'index':z['_index'],'trial':z['trial'],'language':z['language'],'groups':analyze(z,h['H'])})
  with (G/(mode+'_rows.jsonl')).open('w') as f:
   for r in rows:f.write(json.dumps(r,separators=(',',':'))+'\n')
  dump(mode.upper()+'.json',{'seconds':time.monotonic()-t,'packets':len(rows),'aggregates':aggregate(rows),'groups':sum(len(r['groups']) for r in rows),'capped':sum(g['chart']['capped'] for r in rows for g in r['groups'])})
