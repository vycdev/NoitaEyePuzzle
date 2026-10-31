from common781 import *
from independent_source781 import rebuild,books
import subprocess
def independent_census(pt,s):
 # A different traversal: index all qualifying substrings, grow matching anchors
 # in both directions, deduplicate the resulting maximal pair/offset intervals.
 n=24+s;index=collections.defaultdict(list)
 for i,body in enumerate(pt):
  for t in range(len(body)-n+1):index[tuple(body[t:t+n])].append((i,t))
 wins=set()
 for occ in index.values():
  for (i,a),(j,b) in itertools.combinations(occ,2):
   if i==j or a==b:continue
   if i>j:i,j,a,b=j,i,b,a
   lo=0
   while a+lo>0 and b+lo>0 and pt[i][a+lo-1]==pt[j][b+lo-1]:lo-=1
   hi=n
   while a+hi<L[i] and b+hi<L[j] and pt[i][a+hi]==pt[j][b+hi]:hi+=1
   wins.add((i,j,b-a,a+lo+s,a+hi))
 hs=[dict(zip(['i','j','offset','start','end'],w)) for w in sorted(wins)]
 # Separate adjacency traversal, not producer union/find.
 adj=collections.defaultdict(set)
 for h in hs:
  for t in range(h['start'],h['end']):
   a,b=OFF[h['i']]+t,OFF[h['j']]+t+h['offset'];adj[a].add(b);adj[b].add(a)
 seen=set();components=[]
 for root in adj:
  if root in seen:continue
  todo=[root];seen.add(root);c=[]
  while todo:
   a=todo.pop();c.append(a)
   for b in adj[a]:
    if b not in seen:seen.add(b);todo.append(b)
  components.append(c)
 sizes=list(map(len,components));z=graph(hs);assert z['R']==sum(sizes) and z['J']==len(sizes) and z['largest']==max(sizes,default=1)
 return dict(**z,windows=hs,lengths=[h['end']-h['start'] for h in hs])
def run(slot):
 clock('validation_before',slot=slot);bs=books();book_pins={str(k):dict(raw_sha256=v['raw_pin'],normalized_hash=hashlib.sha256(v['text'].encode()).hexdigest(),words=len(v['words'])) for k,v in bs.items()};expected={(r['law'],r['ordinal']):r for r in rows(G/f'census{slot}.jsonl')};counts=collections.Counter();slow=collections.Counter();objects=[]
 for q in rows(G/f'sources{slot}.jsonl'):
  law=q['law'];key=law,q['ordinal'];r=expected[key];assert digest(q)==r['object_hash'] and digest(q['pt'])==r['source_hash'];pt,plan=rebuild(q);assert pt==q['pt'],('independent_source',law,q['trial']);assert plan is None or canon(plan)==canon(q['plan']),('independent_plan',law,q['trial']);assert ties(pt)['no24'];assert len(q['dropped'])==q['attempts']-1;counts[law]+=1
  if q['ordinal']<32:
   for s in [0,3]:assert canon(json.loads(canon(independent_census(pt,s))))==canon(r[f's{s}']),('independent_census',law,q['trial'],s)
   slow[law]+=1
  if q['ordinal']<4:objects.append(dict(law=law,trial=q['trial'],object_hash=digest(q),source_hash=digest(pt),plan_hash=digest(plan)))
 assert len(expected)==sum(counts.values())==13*1024;assert set(counts.values())=={1024};assert set(slow.values())=={32}
 save(f'VALIDATION_SOURCE_PART{slot}.json',dict(status='PASS',sources=sum(counts.values()),per_law=dict(counts),independent_census_per_law=dict(slow),settles=[0,3],book_pins=book_pins,first4_each_law=objects,independent_recipe='Python reconstruction from frozen recipe; JS32-bit RNG independently reproduced, public normalization/word occurrence sampling independently implemented; no source plan used to build text.',prefix_status='Separately replayed below from pinned permitted TB3 factory.'))
 tag=f'prefixcheck{slot}_node';log=(G/f'prefixcheck{slot}.log').open('wb')
 rc=subprocess.run([str(G/'watch781'),tag,'900',str(D/'nodebridge781.py'),tag,str(D/'prefixcheck781.cjs'),str(G/f'sources{slot}.jsonl'),str(G/f'prefixcheck{slot}.json')],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT).returncode;log.close();assert rc==0
 p=read(G/f'prefixcheck{slot}.json');assert p['sources']==13*1024;save(f'VALIDATION_PREFIX_PART{slot}.json',p)
 checkpoint('validation',slot,status='DONE',sources=sum(counts.values()),independent_censuses=sum(slow.values())*2)
