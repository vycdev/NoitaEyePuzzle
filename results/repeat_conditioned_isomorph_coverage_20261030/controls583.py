#!/usr/bin/env python3
import json,random,datetime,math
from pathlib import Path
from counter583 import count
P=Path(__file__).resolve().parent
# Literals fixed without searching with the instrument. All windows exactly 24.
a=list(range(21))+[0,1,2]; b=list(range(30,51))+[30,31,32]
c=list(range(22))+[0,1];d=list(range(30,52))+[30,31]
e=list(range(24)); f=list(range(30,54));conflict=b[:-1]+[33]
fixtures={'three':[a,b],'two':[c,d],'distinct':[e,f],'conflict':[a,conflict]}
expected={'three':(1,[list(range(24)),list(range(24))]),'two':(0,[[],[]]),'distinct':(0,[[],[]]),'conflict':(0,[[],[]])}
results={}
for k,v in fixtures.items():
 r=count(v,24);assert (r['match_pairs'],r['unions'])==expected[k];assert r==count(v,24,slow=True);results[k]=r
permuted=[[82-x for x in z] for z in fixtures['three']];assert count(permuted,24)==results['three']
r=count(fixtures['three'],24,protected=[3,7]);assert r['conditioned_positions']==38 and r['unions']==expected['three'][1]
rng=random.Random(583000001)
for _ in range(200):
 bodies=[[rng.randrange(5) for _ in range(rng.randrange(6,15))] for _ in range(3)];L=rng.randrange(3,7);cuts={(0,1):rng.randrange(3),(0,2):rng.randrange(3),(1,2):rng.randrange(3)};assert count(bodies,L,cuts)==count(bodies,L,cuts,slow=True)
# Guaranteed positive pattern in independent randomly relabelled windows; negative retains a different pattern.
pairs=[]
for k in range(16):
 labels=rng.sample(range(83),42);a=labels[:21]+labels[:3];b=labels[21:]+labels[21:24];neg=labels[21:]+[labels[21],labels[22],labels[24]]
 positive=count([a,b],24)['conditioned_positions'];negative=count([a,neg],24)['conditioned_positions'];assert (positive,negative)==(48,0);pairs.append([positive,negative])
# Exact one-sided sign test, independently sampling complete paired packets.
hits=0
for _ in range(1000):
 sample=[pairs[rng.randrange(16)] for _ in range(64)]; wins=sum(a>b for a,b in sample);losses=sum(a<b for a,b in sample);n=wins+losses;p=sum(math.comb(n,k) for k in range(wins,n+1))/2**n if n else 1
 hits+=p<.05
power=hits/1000
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if power>=.8 else 'UNPOWERED','fixtures':fixtures,'expected':expected,'observed':results,'permutation_and_mask_pass':True,'finite_oracles':200,'paired_packets':pairs,'bootstrap_repetitions':1000,'power':power,'note':'Sensitivity is only for the deterministic copied-window gain, not for natural sources.'}
(P/'CONTROLS.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(out['status'],power)
