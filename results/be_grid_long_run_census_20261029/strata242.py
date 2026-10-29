import json,collections,itertools,hashlib
from pathlib import Path
P=Path('results/be_grid_long_run_census_20261029');G=P/'generated'/'completion';rows=[json.loads(x) for x in (G/'main_census.jsonl').read_text().splitlines()][:-1];ds=[json.loads(x) for x in (G/'main_detector.jsonl').read_text().splitlines()][:-1]; assert len(rows)==len(ds)==544
for x,y in zip(rows,ds):assert x['identity']==y['identity'];x['offset_hit']=y['max_offsets']>=4
out=[]
for cell in [('T0',None),*itertools.product([0,.25,.5,1],[1,3,6,12])]:
 group=[r for r in rows if (r['identity'][1]=='T0' if cell[0]=='T0' else r['identity'][1]=='cell' and tuple(r['identity'][2:])==cell)]
 assert len(group)==32
 for dimension,values in [('language',sorted({r['language'] for r in group})),('book',sorted({r['book']['id'] for r in group}))]:
  for v in values:
   g=[r for r in group if (r['language'] if dimension=='language' else r['book']['id'])==v]
   out.append({'cell':cell,'stratum':dimension,'value':v,'n':len(g),**{k:sum(r[k] for r in g) for k in ['any13','whole13','mask','fixed_mask','fixed_d24','offset_hit']}})
(P/'COMPLETION_STRATA.json').write_text(json.dumps(out,indent=2)+'\n')
# 32 baseline identities plus 12 nonzero cells per group.
pooled=[r for r in rows if r['identity'][1]=='T0' or r['identity'][2]!=0];assert len(pooled)==416
(P/'COMPLETION_POOLED.json').write_text(json.dumps({'n':len(pooled),**{k:sum(r[k] for r in pooled) for k in ['any13','whole13','mask','fixed_mask','fixed_d24','offset_hit']},'pair_opportunities':sum(len(r['pairs']) for r in pooled),'lag_positions':sum(q['lag_opportunities'] for r in pooled for q in r['pairs']),'mask_opportunities':sum(q['mask_opportunities'] for r in pooled for q in r['pairs']),'window_ends_before_body_end':sum(q['censored'] for r in pooled for q in r['pairs'])},indent=2)+'\n')
files=[]
for f in sorted(G.iterdir()):
 if f.is_file():
  b=f.read_bytes();files.append({'path':str(f),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(P/'COMPLETION_GENERATED_MANIFEST.json').write_text(json.dumps({'files':files},indent=2)+'\n')
