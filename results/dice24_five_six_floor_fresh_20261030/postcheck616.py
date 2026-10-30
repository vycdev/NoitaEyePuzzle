import json,pathlib,copy
from measure import score
from stats616 import tables
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
arch=json.loads((G/'archived.json').read_text());old=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/offset_floor_cross_family_census_20261030/ROWS.json').read_text());lookup={(x['trial'],x['id']):x for x in old if x['study']=='586'}
for q in arch:
 r=score(q);v=lookup[r['trial'],r['id']];assert all(r['floors'][k]==(v['hits'][k] is True) for k in r['floors']);assert r['C5']==v['corner5'] and r['C6']==v['corner6']
# Disk JSON passes all four paired outcomes and zero-event branches through the actual table writer.
base=json.loads((G/'fixture_rows.json').read_text());trials=sorted({x['trial'] for x in base});a=copy.deepcopy(base)
for i,t in enumerate(trials):
 for x in a:
  if x['trial']==t:
   x['gain']=bool((i//2) if x['id']=='DICE24' else (i%2) if x['id']=='K0' else 0)
   x['C5']=bool((i//2) if x['id']=='DICE24' else (i%2) if x['id']=='DICE24_NULL' else 0)
f=G/'arithmetic_fixture.json';f.write_text(json.dumps(a));z=tables(json.loads(f.read_text()),B=50);assert [(p['plus'],p['minus']) for p in z['primary']]==[(1,1),(1,1)]
zero=copy.deepcopy(a)
for x in zero:x['gain']=x['C5']=False
f=G/'zero_fixture.json';f.write_text(json.dumps(zero));z=tables(json.loads(f.read_text()),B=50);assert all(p['p']==1 for p in z['primary'])
(P/'POSTCHECK.json').write_text(json.dumps({'archive_all_floor_and_corner_decisions':'PASS','disk_writer_four_pair_outcomes_and_zero':'PASS','timing':'post-pilot; these specific checks were omitted from the initial pre-pilot fixture rehearsal'},indent=2)+'\n')
