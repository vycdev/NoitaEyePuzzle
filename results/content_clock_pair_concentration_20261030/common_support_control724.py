"""Test common-support comparisons using whole blocks and their real role membership."""
import json,pathlib,random,collections
D=pathlib.Path(__file__).parent
rows=json.loads((D/'generated/rehearsal_rows.json').read_text())
groups={}
for r in rows:groups.setdefault(r['trial'],{})[r['role']]=r
strata=collections.defaultdict(list)
for t,g in groups.items():strata[(g['K0']['language'],g['K0']['book'])].append(t)
common=[g for g in groups.values() if all(x in g for x in ('K0_NULL','UP_SUM2_NULL','DOWN_SUM2_NULL'))]
assert len(common)==1024
for a,expected in [('UP_SUM2',1),('DOWN_SUM2',0)]:
 assert sum(g[a]['isolated8']-g['K0']['isolated8'] for g in common)/len(common)==expected
# Draw one source block per original stratum slot; all available roles travel together.
rng=random.Random(72420261030);counts=[];differences=[]
for _ in range(2000):
 chosen=[ids[rng.randrange(len(ids))] for _,ids in sorted(strata.items()) for __ in ids]
 subset=[groups[t] for t in chosen if all(x in groups[t] for x in ('K0_NULL','UP_SUM2_NULL','DOWN_SUM2_NULL'))]
 counts.append(len(subset));differences.append(sum(g['UP_SUM2']['isolated8']-g['K0']['isolated8'] for g in subset)/len(subset) if subset else None)
assert min(counts)>0 and set(differences)=={1.0}
# Independent count reconstruction regenerates the identical random draws without role projections.
rng=random.Random(72420261030);independent=[]
for _ in range(2000):
 n=0
 for _,ids in sorted(strata.items()):
  for __ in ids:
   t=ids[rng.randrange(len(ids))]
   if t<1024:n+=1
 independent.append(n)
assert counts==independent
(D/'COMMON_SUPPORT_CONTROL.json').write_text(json.dumps({'status':'PASS','originals':4096,'common':1024,'UP_minus_K0':1,'DOWN_minus_K0':0,'bootstrap_draws':2000,'independent_draw_counts_match':True,'bootstrap_common_count_range':[min(counts),max(counts)],'UP_interval':[1,1]},indent=2)+'\n')
print('common-support control passed')
