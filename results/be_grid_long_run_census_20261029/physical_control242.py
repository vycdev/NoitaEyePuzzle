import json,random,hashlib,sys
from pathlib import Path
P=Path('results/be_grid_long_run_census_20261029');G=P/'generated'/'completion';G.mkdir(exist_ok=True)
source=Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/be_rate_length_map_20261029/generated/pilot.jsonl');buf=source.read_bytes();assert len(buf)==607447 and hashlib.sha256(buf).hexdigest()=='e79e27d33cc044dc1b84f30c9549ebb46b2cb676bf57fe9100cb62590c8937c1'
key=json.loads(buf.splitlines()[0])['key'];r=random.Random(242000000);A=len(key['read']);N=83
# Reconstruct every action from its declared common shuffle and sixteen transpositions.
assert sorted(key['deck'])==list(range(N)) and len(set(key['read']))==A
for a,pairs in enumerate(key['pairs']):
 assert len(pairs)==16;T=list(range(N))
 for i,j in pairs:assert i!=j and 0<=i<N and 0<=j<N;T[i],T[j]=T[j],T[i]
 assert [key['S'][v] for v in T]==key['actions'][a]
 assert all(key['actions'][a][p]!=key['read'][a] for p in key['read'])
def step(deck,a):return deck[key['read'][a]],[deck[i] for i in key['actions'][a]]
def fill(deck,pt,out,n):
 for _ in range(n):
  a=r.randrange(A);c,deck=step(deck,a);pt.append(a);out.append(c)
 return deck
# Source 0: four disjoint blocks, each deliberately contains >=3 repeated labels.
d=key['deck'][:];p0=[];s0=[]
for k in range(4):
 start=20+70*k;d=fill(d,p0,s0,start-len(p0));seen=set();reps=0
 for t in range(30):
  opts=[a for a in range(A) if d[key['read'][a]] in seen and d[key['read'][a]]!= (s0[-1] if s0 else -1)]
  a=r.choice(opts) if opts and reps<5 else r.randrange(A);c,d=step(d,a);reps+=c in seen;seen.add(c);p0.append(a);s0.append(c)
 assert reps>=3
fill(d,p0,s0,310-len(p0))
# Grow target from each block's initial state; retries never affect other processes.
d=key['deck'][:];p1=[];s1=[]
for k in range(4):
 start=20+70*k;offset=3+4*k;target=start+offset;d=fill(d,p1,s1,target-len(p1));initial=d[:];prior=s1[-1]
 for attempt in range(20000):
  deck=initial[:];f={};used=set();pp=[];ss=[]
  for c in s0[start:start+30]:
   candidates=[a for a in range(A) if deck[key['read'][a]]!= (ss[-1] if ss else prior) and (deck[key['read'][a]]==f[c] if c in f else deck[key['read'][a]] not in used and deck[key['read'][a]]!=c)]
   if not candidates:break
   a=r.choice(candidates);v,deck=step(deck,a);f[c]=v;used.add(v);pp.append(a);ss.append(v)
  if len(pp)==30:break
 else:raise RuntimeError(('failed plant',k))
 p1.extend(pp);s1.extend(ss);d=deck
fill(d,p1,s1,310-len(p1))
# Pair 2,3: common prefix, unequal at 5, then 13 shared faces.
d2=key['deck'][:];d3=key['deck'][:];p2=[];p3=[];s2=[];s3=[]
for t in range(19):
 if t<5:
  a=r.randrange(A);b=a
 elif t==5:
  a,b=r.sample(range(A),2)
 else:
  bank={d3[pos]:b for b,pos in enumerate(key['read'])};choices=[(a,bank[d2[pos]]) for a,pos in enumerate(key['read']) if d2[pos] in bank and d2[pos]!=s2[-1] and d2[pos]!=s3[-1]]
  if not choices:raise RuntimeError(('empty run intersection',t))
  a,b=r.choice(choices)
 c,d2=step(d2,a);v,d3=step(d3,b);p2.append(a);p3.append(b);s2.append(c);s3.append(v)
assert s2[:5]==s3[:5] and s2[5]!=s3[5] and s2[6:19]==s3[6:19]
fill(d2,p2,s2,310-len(p2));fill(d3,p3,s3,310-len(p3))
pts=[p0,p1,p2,p3]
for i in range(5):
 pt=[];out=[];fill(key['deck'][:],pt,out,310);pts.append(pt)
def encode(pt):
 d=key['deck'][:];out=[]
 for a in pt:c,d=step(d,a);out.append(c)
 return out
S=[encode(pt) for pt in pts];assert S[:4]==[s0,s1,s2,s3]
# Break each full planted strip by replacing its 15th token, plus the run.
broken=[p[:] for p in pts]
for k in range(4):
 q=20+70*k+3+4*k+14;broken[1][q]=(broken[1][q]+1)%A
broken[3][12]=(broken[3][12]+1)%A
B=[encode(pt) for pt in broken]
assert all(all(x!=y for x,y in zip(s,s[1:])) for s in S+B)
with (G/'physical_controls_input.jsonl').open('x') as f:
 for label,v in [('positive',S),('broken',B)]:f.write(json.dumps({'uid':[label], 'S':v},separators=(',',':'))+'\n')
with (G/'physical_control_witness.json').open('x') as f:json.dump({'key_hash':hashlib.sha256(json.dumps(key,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),'positive_pt':pts,'broken_pt':broken,'run':[5,6,19],'offsets':[3,7,11,15]},f)
print('physical key/action legal and roundtrip construction passed')
