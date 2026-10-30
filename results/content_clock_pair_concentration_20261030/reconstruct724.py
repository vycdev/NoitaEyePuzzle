"""Independent reconstruction of allocation report and whole-block bootstrap."""
import collections,random,math

def reconstruct(rows,draws=2000,seed=72420261030):
 cells={};strata=collections.defaultdict(list)
 for x in rows:
  t=x['trial'];key=(x['language'],x['book']);cells.setdefault(t,{})[x['role']]=x
  if t not in strata[key]:strata[key].append(t)
 comparisons=[('UP_SUM2','K0'),('DOWN_SUM2','K0'),('K0','K0_NULL'),('UP_SUM2','UP_SUM2_NULL'),('DOWN_SUM2','DOWN_SUM2_NULL')]
 contrasts={}
 for a,b in comparisons:
  keys=[t for t in sorted(cells) if a in cells[t] and b in cells[t]]
  contrasts[a+'-'+b]={'n':len(keys),'individual_isolated8':[sum(cells[t][r]['isolated8'] for t in keys) for r in (a,b)],'individual_isolated13':[sum(cells[t][r]['isolated13'] for t in keys) for r in (a,b)]}
  for f in ('isolated8','isolated13'):
   z=contrasts[a+'-'+b];z['difference'+f.removeprefix('isolated')]=sum(int(cells[t][a][f])-int(cells[t][b][f]) for t in keys)/len(keys) if keys else None
 rng=random.Random(seed); vs=collections.defaultdict(list)
 roles=['K0','UP_SUM2','DOWN_SUM2','K0_NULL','UP_SUM2_NULL','DOWN_SUM2_NULL']
 for draw in range(draws):
  ts=[]
  for key in sorted(strata):
   ids=strata[key]
   for _ in ids:ts.append(ids[rng.randrange(len(ids))])
  for a,b in comparisons:
   both=[cells[t] for t in ts if a in cells[t] and b in cells[t]]
   for f in ('isolated8','isolated13'):
    if both:vs[a+'-'+b+':'+f].append(sum(int(q[a][f])-int(q[b][f]) for q in both)/len(both))
  for a in roles:
   arm=[cells[t][a] for t in ts if a in cells[t]]
   for f in ('isolated8','isolated13'):
    for suffix,subset in [('',arm),('_given13',[r for r in arm if r['n13']]),('_given8',[r for r in arm if r['n8']])]:
     if subset:vs[a+':'+f+suffix].append(sum(int(r[f]) for r in subset)/len(subset))
 result={}
 for a in roles:
  for f in ('isolated8','isolated13'):
   for suffix in ('','_given13','_given8'):result[a+':'+f+suffix]=None
 for a,b in comparisons:
  for f in ('isolated8','isolated13'):result[a+'-'+b+':'+f]=None
 for key in result:
  v=sorted(vs[key]);result[key]={'defined':len(v),'undefined':draws-len(v),'percentiles':[v[math.ceil(.025*len(v))-1],v[math.ceil(.975*len(v))-1]] if v else None}
 return contrasts,{'draws':draws,'seed':seed,'intervals':result}
if __name__=='__main__':
 import json,pathlib
 D=pathlib.Path(__file__).parent; rows=json.loads((D/'generated/rehearsal_rows.json').read_text());old=json.loads((D/'ALLOCATION_CONTROLS.json').read_text());c,b=reconstruct(rows)
 assert b==old['bootstrap']
 assert c['UP_SUM2-K0']['difference8']==1 and c['UP_SUM2-UP_SUM2_NULL']['difference8']==1
 (D/'RECONSTRUCTION_CONTROLS.json').write_text(json.dumps({'status':'PASS','rows':len(rows),'all_bootstrap_intervals_match':True,'independent_paired_contrasts':c},indent=2,sort_keys=True)+'\n')
 print('independent reconstruction controls pass')
