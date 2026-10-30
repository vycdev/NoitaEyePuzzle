#!/Users/vycdev/eyeloop/venv/bin/python
import importlib.util,json,pathlib,sys
R=pathlib.Path('results/k0_constructive_witness_independent_redteam_20261030');G=R/'generated';spec=importlib.util.spec_from_file_location('run',R/'census407.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
mode=sys.argv[1];root=G/mode;manifest=json.loads((root/'manifest.json').read_text());rows=[]
for uid,sha in manifest.items():
 p=root/(uid+'.json');assert m.sha(p)==sha;rows.append(json.loads(p.read_text()))
summary=m.aggregates(rows);assert summary==json.loads((root/'summary.json').read_text())
out={'group_count':len(rows),'aggregate':summary,'rows':[]}
for r in rows:
 out['rows'].append({'id':r['id'],'A':r['A'],'forks':r['forks'],'supplied_overlap':r['supplied_overlap'],'null_receipt':r['null_receipt'],'measurements':{v:{k:r[v][k] for k in ('cuts','structure','lag','triangle','best_passage','doubles')} for v in ('original','null')}})
(root/'report.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
if mode=='replay':
 orig=json.loads((G/'main'/'manifest.json').read_text());assert orig==manifest
 print('FULL_RECONSTRUCTION_MATCH',len(rows))
else:print('REPORT_REGENERATED',mode,len(rows))
