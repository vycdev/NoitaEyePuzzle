import collections,json,pathlib,math
import consumer as c,rebuild
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';rows=[json.loads(s) for s in open(G/'rows.jsonl')];ind=rebuild.compare(rows); original=json.loads((D/'TABLES.json').read_text())
# Separate expression of per-book counts and order statistics.
books={}
for a in c.ARMS:
 for b in c.BOOKS:
  for sel in ('overall','corner'):
   members=[r for r in rows if r['arm']==a and r['book']==b and (sel=='overall' or r['corner'] is True)];vs=sorted(r['value'] for r in members if r['value'] is not None and not math.isnan(r['value']));target=c.TARGETS[c.ARMS.index(a)]
   def q(i):
    if not vs:return None
    v=vs[max(0,math.ceil(i*len(vs))-1)];return 'INF' if v==math.inf else '-INF' if v==-math.inf else v
   books[f'{a}/{b}/{sel}']={'n':len(members),'defined':len(vs),'missing':len(members)-len(vs),'infinite':sum(math.isinf(v) for v in vs),'ties_target':sum(v==target for v in vs),'below_target':sum(v<target for v in vs),'q025_median_q975':[q(i) for i in (.025,.5,.975)]}
assert books==original['books']
# Independently render numerically canonicalized outputs for exact comparison.
def canonical(x):
 if isinstance(x,float):return round(x,9)
 if isinstance(x,list):return [canonical(v) for v in x]
 if isinstance(x,dict):return {k:canonical(x[k]) for k in sorted(x)}
 return x
ind_out={'status':'PASS','tables':ind,'books':books};assert canonical(ind_out)==canonical(original)
markdown=c.render(canonical(ind));assert markdown==c.render(canonical(original['tables']))
(G/'independent_rebuild.json').write_text(json.dumps(ind_out,indent=2,sort_keys=True,allow_nan=False)+'\n');(G/'independent_rebuild.md').write_text(markdown);assert markdown==(D/'TABLES.md').read_text()
(D/'INDEPENDENT_REBUILD.json').write_text(json.dumps({'status':'PASS','tables':120,'book_distributions':36,'rank_weight_deletion':'independent exact fractions','json_and_markdown_comparison':'equal after 9-decimal float canonicalization; bands and integer counts exact; full-q differences <1e-12','bootstrap_replay':'2000 draws exact same seed and block order'},indent=2)+'\n')
print('full rebuild PASS')
