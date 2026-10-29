import json,hashlib,statistics
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated'
rows=json.loads((G/'rows.json').read_text());result=json.loads((P/'RESULT.json').read_text())
def desc(vals):
 v=sorted(x for x in vals if isinstance(x,(int,float)));return {'n':len(v),'min':v[0] if v else None,'median':statistics.median(v) if v else None,'max':v[-1] if v else None,'undefined':len(vals)-len(v)}
tables={}
for h in (2,4):
 for c in (False,True):
  a=[x for x in rows if x['h']==h and x['control']==c]
  tables[f'H{h}_control_{c}']={'n':len(a),'metrics':{k:desc([r[k] for r in a]) for k in ['S2','E8','C6','b','flatness','bc','T_b','T_bc','EW_b','guards']},'marginals155':[desc([r['marginals155'][i] for r in a]) for i in range(4)],'structure':{k:sum(r['hits'][k] is True for r in a) for k in a[0]['hits']},'opening_tree_rejections':sum(r['attempts']-1 for r in a)}
(P/'DESCRIPTIVE.json').write_text(json.dumps(tables,indent=2)+'\n')
items=[]
for f in sorted(G.rglob('*')):
 if f.is_file():
  with f.open('rb') as fd:h=hashlib.file_digest(fd,'sha256').hexdigest()
  items.append({'path':str(f.relative_to(P)),'bytes':f.stat().st_size,'sha256':h})
(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':items,'total_bytes':sum(x['bytes'] for x in items)},indent=2)+'\n')
