import json,collections,random,hashlib,sys,time,math
from fractions import Fraction as F
from aggregate import aggregate,SPECS,FLOORS,val
from pathlib import Path
root=Path('results/cohort_v5_stability_20261029');G=root/'generated'
cohorts=collections.defaultdict(list)
for r in map(json.loads,(G/'rows.jsonl').open()):cohorts[r['cohort']].append(r)
for rows in cohorts.values():rows.sort(key=lambda r:r['trial'])
def check(rows,a):
 flags={}
 for k,p in SPECS.items():
  vs=[val(r,k) for r in rows];valid=[v for v in vs if v is not None];n=len(valid);lo=(n+39)//40;hi=(39*n+39)//40
  # Inclusive endpoints contain reference iff fewer than lo values are greater and fewer than n-hi+1 values are smaller.
  flags[k]=bool(n and sum(x<p for x in valid)<hi and sum(x>p for x in valid)<=n-lo)
 for k in FLOORS:flags[k]=sum(bool(r['hits'][k]) and not(k=='closures' and r['closure_status']=='UNKNOWN') for r in rows)>=(len(rows)+9)//10
 flags['zero_doubles']=not any(r['doubles'] for r in rows)
 assert flags==a['flags'],(flags,a['flags'])
 b=all(flags[k] for k in ('flatness','b','bc','T_b','T_bc','EW_b','S2','E8',*FLOORS,'zero_doubles'))
 assert b==a['v3'] and (b and all(flags[k] for k in ('F_early','F_late','slope','ratio')))==a['v5']
def seed(mode,cohort):
 # Paired arms have identical trial and language ordering.
 name='121_pair' if cohort.startswith('tc_late_onset|confirm|TB') else cohort
 return int.from_bytes(hashlib.sha256(('231000000|'+mode+'|'+name).encode()).digest()[:16],'big')
def run(n,tag):
 start=time.monotonic();out=G/(tag+'.jsonl');written=0
 with out.open('w') as f:
  for mode in ('stratified_bootstrap','stratified_subset','unstratified_bootstrap'):
   for name,rows in sorted(cohorts.items()):
    rng=random.Random(seed(mode,name));langs=[[i for i,r in enumerate(rows) if r['language']==lang] for lang in ('en','fi')]
    assert all(len(x)>=64 for x in langs)
    for rep in range(n):
     if mode=='stratified_bootstrap':idx=[rng.choice(g) for g in langs for _ in range(64)]
     elif mode=='stratified_subset':idx=[i for g in langs for i in rng.sample(g,64)]
     else:idx=[rng.randrange(len(rows)) for _ in range(128)]
     sample=[rows[i] for i in idx];a=aggregate(sample);check(sample,a);literal=aggregate(sample,True)
     if rep<32:assert aggregate(list(reversed(sample)))==a
     rec={'mode':mode,'cohort':name,'rep':rep,'indices':idx,'result':a,'literal_v3':literal['v3'],'literal_v5':literal['v5']}
     f.write(json.dumps(rec,separators=(',',':'),allow_nan=True)+'\n');written+=1
 elapsed=time.monotonic()-start;return {'replicates_each':n,'records':written,'seconds':elapsed,'projected_main_seconds':elapsed*4096/n,'path':str(out)}
if __name__=='__main__':
 tag=sys.argv[1];n=int(sys.argv[2]);print(json.dumps(run(n,tag)),flush=True)
