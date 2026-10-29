import json, hashlib, math, itertools, collections, time, datetime, pathlib
P=pathlib.Path(__file__).resolve().parent
SRC=[pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029'),pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029')]
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def save(n,o): (P/n).write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def bfs(read,acts):
 seen=set(read); q=collections.deque(read)
 while q:
  x=q.popleft()
  for a in acts:
   y=a[x]
   if y not in seen:seen.add(y);q.append(y)
 return seen
def orbits(read,acts):
 # Independent undirected component traversal: permutation edges have inverses in finite semigroup.
 n=len(acts[0]); adj=[set() for _ in range(n)]
 for a in acts:
  for x,y in enumerate(a):adj[x].add(y);adj[y].add(x)
 components=[]; todo=set(range(n))
 while todo:
  stack=[min(todo)]; comp=set(stack);todo-=comp
  while stack:
   for y in adj[stack.pop()]:
    if y in todo:todo.remove(y);comp.add(y);stack.append(y)
  components.append(comp)
 return set().union(*(c for c in components if c.intersection(read))),components
def enc(deck,read,acts,word):
 d=deck[:];out=[];queried=set();cells=set()
 for a in word:
  queried.add(d[read[a]]);out.append(d[read[a]])
  for x in range(len(d)): cells.add((a,d[x]))
  d=[d[x] for x in acts[a]]
 return out,queried
def backward(read,acts,word):
 out=[]
 for t,a in enumerate(word):
  x=read[a]
  for b in reversed(word[:t]):x=acts[b][x]
  out.append(x)
 return out
def test():
 start=time.monotonic();cases=0; completions=0; wordchecks=0
 # All pairs of permutations through N=4, each singleton bank; plus every singleton action N=5 and N=6.
 for n in range(1,7):
  perms=list(itertools.permutations(range(n)))
  pairs=itertools.product(perms, repeat=2) if n<=4 else ((p,) for p in perms)
  for acts in pairs:
   for reader in range(n):
    r,cs=orbits([reader],acts);assert r==bfs([reader],acts)
    k=n-len(r);other=sorted(set(range(n))-r)
    count=0
    for perm in itertools.permutations(other):
     a=list(range(n))
     for x,y in zip(other,perm):a[x]=y
     assert sorted(a)==list(range(n)) and all(a[x]==x for x in r)
     count+=1
    assert count==math.factorial(k);completions+=count;cases+=1
 # explicit direction witness: 0 -> 1 -> 2; two noncommuting actions
 a=[1,2,0,3]; b=[0,2,1,3]; assert [a[b[0]],b[a[0]]]==[1,2]
 assert backward([0,3],[a,b],[0,0,0])==[0,1,2]
 # observed same on one-letter training, future differs; unused reader=3
 alt=[1,0,2,3]; assert enc(list(range(4)),[0,3],[a,b],[0])[0]==enc(list(range(4)),[0,3],[alt,b],[0])[0]
 assert enc(list(range(4)),[0,3],[a,b],[0,0,0])[0]!=enc(list(range(4)),[0,3],[alt,b],[0,0,0])[0]
 # closed component invisible alteration, including unused reader; check all words through length 5.
 read=[0,1]; ident=list(range(5)); swap=[0,1,3,2,4]; acts=[ident,ident]; altacts=[swap,ident]
 assert bfs(read,acts)=={0,1} and bfs(read,altacts)=={0,1}
 for length in range(6):
  for w in itertools.product(range(2),repeat=length):
   assert enc(ident,read,acts,w)[0]==enc(ident,read,altacts,w)[0];wordchecks+=1
 assert bfs([0],[[1,2,3,4,0]])==set(range(5))
 return dict(exhaustive_cases=cases,completion_enumerations=completions,word_checks=wordchecks,seconds=time.monotonic()-start,domain='all permutation pairs N<=4, singleton reader; all single permutations N=5,6 and singleton reader',max_word_length=5,direction_witness=True,finite_training_counterexample=True,positive_invisible=True,full_reachable=True)
def inputs():
 result=[]; allp=[]
 for i,root in enumerate(SRC):
  manifest=json.loads((root/'GENERATED_MANIFEST.json').read_text()); files={pathlib.Path(x['path']).name:x for x in manifest['files']}
  for name in ['confirm_packets.jsonl','confirm_scores.jsonl']:
   raw=(root/'generated'/name).read_bytes();ent=files[name];assert len(raw)==ent['bytes'] and sha(raw)==ent['sha256']; result.append({'cohort':121 if i==0 else 141,'file':name,'bytes':len(raw),'sha256':sha(raw),'manifest_sha256':sha((root/'GENERATED_MANIFEST.json').read_bytes())})
  rows=[json.loads(x) for x in (root/'generated/confirm_packets.jsonl').read_text().splitlines()]
  scores=[json.loads(x) for x in (root/'generated/confirm_scores.jsonl').read_text().splitlines()]
  assert len(rows)==len(scores)
  for x,y in zip(rows,scores):
   assert all(x[k]==y[k] for k in ('id','trial','book','language'))
  selected=[x for x in rows if x['id']=='TB3' and x['stage']=='confirm'];assert len(selected)==256
  for x in selected:
   for field,hashfield in (('key','key_hash'),('pt','source_hash')):
    assert sha(json.dumps(x[field],separators=(',',':'),ensure_ascii=False).encode())==x[hashfield]
   assert x['trial']==x['key']['trial'] and x['book']['language']==x['language']
  assert len({x['trial'] for x in selected})==256
  assert collections.Counter(x['language'] for x in selected)=={'en':128,'fi':128}
  allp.append(selected)
 return result,allp
def runpacket(x,idx,cohort):
 k=x['key']; n=83; acts=k['actions']; reads=k['read']; A=len(reads); universe=list(range(n));F=set(k['regionF']);G=set(k['regionN']);deck=k['deck']
 assert A in (27,30) and len(set(reads))==A and set(reads)<=F and len(F)==41 and len(G)==42 and F|G==set(universe) and not F&G
 assert sorted(deck)==sorted(k['S'])==universe and {deck[p] for p in F}==set(k['favorites'])
 for i,a in enumerate(acts):
  p=k['S'][:];assert len(k['pairs'][i])==16
  for u,v in k['pairs'][i]:assert 0<=u<n and 0<=v<n and u!=v;p[u],p[v]=p[v],p[u]
  assert p==a and sorted(a)==universe and all(a[z]!=reads[i] for z in reads)
 r=bfs(reads,acts);rr,comp=orbits(reads,acts);assert r==rr and all(a[z] in r for a in acts for z in r)
 queries=set(); used=set(); count=0
 for word,ct in zip(x['pt'],x['S']):
  d=deck[:];orig=list(range(n));decode=[];outs=[]
  for t,(a,y) in enumerate(zip(word,ct)):
   bank={d[p]:i for i,p in enumerate(reads)};assert y in bank and bank[y]==a
   q=orig[reads[a]];queries.add(q);used.add((a,q));outs.append(d[reads[a]])
   # inverse scatter decoder physical update
   nd=[None]*n; no=[None]*n
   for j,old in enumerate(acts[a]):nd[j]=d[old];no[j]=orig[old]
   d=nd;orig=no;count+=1
  assert outs==ct and all(ct[j]!=ct[j-1] for j in range(1,len(ct)))
  if idx<8:assert [deck[z] for z in backward(reads,acts,word)]==ct
 assert count==1027
 z=n-len(r)
 return dict(cohort=cohort,index=idx,trial=x['trial'],language=x['language'],book=x['book'],key_hash=x['key_hash'],source_hash=x['source_hash'],baseline_source_hash=x['baseline_source_hash'],A=A,readers=len(reads),reachable=len(r),complement=z,reachable_F=len(r&F),reachable_G=len(r&G),orbit_sizes=sorted(map(len,comp),reverse=True),reader_orbit_sizes=sorted((len(c) for c in comp if c&set(reads)),reverse=True),inaccessible_cells=A*z,observed_coordinates=len(queries),observed_action_coordinate_pairs=len(used),log2_unrestricted=A*math.lgamma(z+1)/math.log(2),characters=count,independent_backward=idx<8)
def alternatives(x):
 k=x['key'];n=83;reads=k['read'];r=bfs(reads,k['actions']); counts=[]; witnesses=[]
 pairs=list(itertools.combinations(range(n),2))[:64]
 for a,old in enumerate(k['actions']):
  seen={tuple(old)}
  for pair in pairs:
   transcript=[list(pair)]+k['pairs'][a][1:];p=k['S'][:]
   for u,v in transcript:p[u],p[v]=p[v],p[u]
   if tuple(p) in seen or any(p[q]!=old[q] for q in r) or any(p[q]==reads[a] for q in reads):continue
   assert sorted(p)==list(range(n));seen.add(tuple(p));witnesses.append({'letter':a,'transcript':transcript,'action':p})
  counts.append(len(seen))
 return {'trial':x['trial'],'counts':counts,'bound':math.prod(counts),'witnesses':witnesses}
def main():
 clock('input_authentication_start'); identities,packets=inputs(); save('INPUTS.json',identities);clock('input_authentication_done')
 clock('capability_start'); result=test();assert result['seconds']<60; save('CAPABILITY.json',result);clock('capability_done')
 clock('census_start'); rows=[runpacket(x,i,c) for c,group in zip((121,141),packets) for i,x in enumerate(group)];save('generated/rows.json',rows);clock('census_done')
 stats={}
 for cohort in (121,141):
  for lang in ('en','fi'):
   sub=[x for x in rows if x['cohort']==cohort and x['language']==lang]
   stats[f'{cohort}_{lang}']={k:dict(sorted(collections.Counter(str(x[k]) for x in sub).items())) for k in ('reachable','complement','inaccessible_cells','observed_coordinates','observed_action_coordinate_pairs','reachable_F','reachable_G')}
 for field in ('key_hash','source_hash','baseline_source_hash'):
  stats[field+'_duplicates']=len(rows)-len({x[field] for x in rows})
 alts=[]
 if any(x['reachable']<83 for x in rows):
  alts=[alternatives(x) for group in packets for x in group[:8]]
 save('generated/alternatives.json',alts)
 save('SUMMARY.json',{'n':len(rows),'histograms':stats,'full_reachable':sum(x['reachable']==83 for x in rows),'observed_coordinate_range':[min(x['observed_coordinates'] for x in rows),max(x['observed_coordinates'] for x in rows)],'observed_action_pair_range':[min(x['observed_action_coordinate_pairs'] for x in rows),max(x['observed_action_coordinate_pairs'] for x in rows)],'characters':sum(x['characters'] for x in rows),'backward_packets':sum(x['independent_backward'] for x in rows)})
 clock('census_checkpoint')
if __name__=='__main__':main()
