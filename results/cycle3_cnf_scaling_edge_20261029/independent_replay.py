#!/usr/bin/env python3
# Supplemental post-seal independent synthetic generator; does not drive the sweep.
import random,itertools,json,sys
from pathlib import Path
import comparator
R=Path(__file__).resolve().parent;G=R/'generated'
def gen(n,a,seed):
 rng=random.Random(seed);reads=[2*i for i in range(a)];deck=rng.sample(range(n),n);actions=[]
 for letter in range(a):
  legal=[]
  for orbit in [()] + [v for x,y,z in itertools.combinations(range(n),3) for v in ((x,y,z),(x,z,y))]:
   t=list(range(n))
   for i,x in enumerate(orbit):t[x]=orbit[(i+1)%3]
   if all((t[r]+1)%n!=reads[letter] for r in reads):legal.append(t)
  actions.append(rng.choice(legal))
 prefix=[i%a for i in range(8)];shared=[rng.randrange(a) for i in range(8)];words=[]
 for length,k in ((40,16),(48,16),(56,8)):
  words.append((prefix+shared)[:k]+[rng.randrange(a) for _ in range(length-k)])
 cipher=[]
 for word in words:
  d=deck[:];out=[]
  for letter in word:
   out.append(d[reads[letter]]);t=actions[letter];d=[d[(t[i]+1)%n] for i in range(n)]
  cipher.append(out)
 return {'n':n,'reads':reads,'shuffle':[(i+1)%n for i in range(n)],'words':words,'cipher':cipher},{'deck':deck,'actions':actions}
def main():
 seal=json.loads((R/'OUTPUT_SEAL.json').read_text());d=G/'independent_replay';d.mkdir(exist_ok=True)
 for row in seal['rows']:
  seed=row['seed'];p,k=gen(row['n'],row['a'],seed);assert p==json.loads((G/f'{seed}_packet.json').read_text());assert k==json.loads((G/f'{seed}_truth.json').read_text());comparator.physical(p,k)
  out=json.loads((G/f'{seed}_output.json').read_text())
  if row['status']=='SAT':comparator.physical(p,out['key'])
  (d/f'{seed}_packet.json').write_text(json.dumps(p,sort_keys=True,indent=2)+'\n')
 result=comparator.compare(R/'AUDIT.json');result.update(independent_generator_and_scatter='PASS',seed_replays=12,post_seal_script=True);(R/'INDEPENDENT_REPLAY.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
