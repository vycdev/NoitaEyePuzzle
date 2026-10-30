import csv, json, pathlib, hashlib, subprocess, collections, sys
from fractions import Fraction
from audit import actions, readrows, summarize, prose
P=pathlib.Path(__file__).parent; G=P/'generated'; L=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); Q=L/'results/rising_hazard_theory_20261030'; commit='2f2c5f41'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def committed(rel):
 data=subprocess.check_output(['git','-C',str(L),'show',commit+':'+str(rel)])
 assert data==(L/rel).read_bytes();return hashlib.sha256(data).hexdigest()
rel=pathlib.Path('results/rising_hazard_theory_20261030')
auth={str(x):committed(rel/x) for x in ['EXACT_SUMMARY.json','T2_MINIMAL_WITNESS.json','GENERATED_MANIFEST.json']}
manifest=json.loads((Q/'GENERATED_MANIFEST.json').read_text()); ent=next(x for x in manifest['files'] if x['path'].endswith('/exhaustive.csv')); p=Q/'generated/exhaustive.csv';assert p.stat().st_size==ent['bytes'] and sha(p)==ent['sha256'];auth['exhaustive.csv']=sha(p)
own=dict(readrows(G/'exhaustive.csv')); producer={}; counts=collections.Counter(); moments=0
with p.open() as fp:
 for row in csv.DictReader(fp):
  n=int(row['N']);c=row['class'];ts=actions_cache[n,c] if False else None
  key0=(n,c)
  if key0 not in counts: counts[key0]=0
  # Mapping is reconstructed from published lexicographic action definition, not row position.
  if key0 not in globals().get('_cache',{}):globals().setdefault('_cache',{})[key0]=actions(n,c)
  ts=_cache[key0];a=ts[int(row['i'])];b=ts[int(row['j'])];key=(n,c,a,b)
  assert key not in producer
  v=[int(row[x+str(i)]) for x in 'orf' for i in range(1,9)];producer[key]=v;counts[key0]+=1
  assert key in own and own[key]==v
  u=[[ (z+1)%n for z in t] for t in (a,b)];iv=[0]*n
  for i,z in enumerate(u[0]):iv[z]=i
  d=[iv[z] for z in u[1]]; assert int(row['support'])==sum(i!=z for i,z in enumerate(d))
  cur=[256*(i==d[i]) for i in range(n)]
  for ell in range(8):
   assert cur[0]+cur[2]==2*v[ell]
   cur=[(cur[u[0][i]]+cur[u[1][i]])//2 for i in range(n)]
   moments+=1
assert set(own)==set(producer)
s=summarize(own.items());ps=json.loads((Q/'EXACT_SUMMARY.json').read_text());pw=json.loads((Q/'T2_MINIMAL_WITNESS.json').read_text())
for x,y in zip(s['cells'],ps['classes']):
 assert (x['N'],x['cls'],x['actions'],x['sets'],x['min_early'],x['rising'],x['undefined'])==(y['N'],y['cls'],y['actions'],y['ordered_sets'],y['minimum_early_occupancy'],y['H_above_1'],y['H_undefined'])
 assert [Fraction(z,256) for z in x['min']]==[Fraction(str(z)) for z in y['occupancy_min']]
 assert [Fraction(z,256) for z in x['max']]==[Fraction(str(z)) for z in y['occupancy_max']]
w=s['witness'];assert all(w[k]==pw[k] for k in ['N','cls','T0','T1','risk','first','H']);assert [str(Fraction(z,256)) for z in w['occupancy']]==pw['occupancy']
result={'authentication':auth,'sets':len(own),'integer_cells':len(own)*24,'moment_cells':moments,'mismatches':0,'summary_and_witness_match':True,'attribution':'producer N83 full even/odd 42/41 differs from theory 41/42; both checked separately'}
(G/'comparison.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
