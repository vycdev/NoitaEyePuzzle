import json, pathlib, collections, hashlib
import redteam as r
r.check('separate_consumer_before')
d=r.G/'separate_consumer';d.mkdir()
graphs=r.lines(r.G/'graphs.jsonl'); source=r.lines(r.SRC/'generated/main.jsonl'); by={(x['trial'],x['id']):x for x in source}; rows=[]
for g in graphs:
 q=by[g['trial'],g['id']]; spans=g['spans']; p=r.partition_spans(spans); edges=r.extract(spans); hist=collections.Counter(map(len,p));R=sum(n*c for n,c in hist.items() if n>1);J=sum(c for n,c in hist.items() if n>1)
 assert r.coord(p)==g['partition']
 rows.append({k:q[k] for k in ('trial','id','language','book')}|{'status':'OK','R':R,'J':J,'M':R-J,'singletons':hist[1],'classes':len(p),'direct':len(edges),'closure':sum(len(c)*(len(c)-1)//2 for c in p),'histogram':{str(k):v for k,v in sorted(hist.items())}})
assert rows==json.loads((r.G/'rows.json').read_text())
r.save(d/'rows.json',rows);s=r.writer(rows,d/'SUMMARY');assert s==json.loads((r.P/'SUMMARY.json').read_text()) and (d/'SUMMARY.md').read_bytes()==(r.P/'SUMMARY.md').read_bytes()
ref=r.lines(r.REF/'generated/main/graphs.jsonl'); refby={(x['trial'],x['id']):x for x in ref}; bad=[]
for g in graphs:
 q=refby[(g['trial'],g['id'])];origins=[[pair[0],pair[1],ids] for pair,ids in g['origins']]
 if origins!=q['origins']:bad.append([g['trial'],g['id']])
assert not bad
prior=json.loads((r.ROOT/'results/dice24_five_six_floor_fresh_20261030/ROWS.json').read_text()); priorby={(x['trial'],x['id']):x for x in prior};assert len(priorby)==512
for q in source:
 p=priorby[q['trial'],q['id']];assert all(p[k]==q[k] for k in ('trial','id','book','language')) and not q.get('FAIL') and p.get('status','OK')=='OK'
r.save(r.P/'CONSUMER_VALIDATION.json',{'separate_program':True,'empty_owned_storage':True,'rows_json_summary_json_markdown_reconstructed':True,'all_512_origin_multiplicities_match_643':True,'all_512_616_metadata_status_match':True,'origin_discrepancies':bad})
r.check('separate_consumer_after')
files=[]
for p in sorted(r.G.rglob('*')):
 if p.is_file():files.append({'path':str(p.relative_to(r.ROOT)),'bytes':p.stat().st_size,'sha256':r.sha(p)})
r.save(r.P/'GENERATED_MANIFEST.json',{'files':files,'bytes':sum(x['bytes'] for x in files)})
