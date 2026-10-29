"""Administrative fold of final handoffs received in the stage0 push rebase."""
from pathlib import Path
import subprocess,json,hashlib,datetime
H=Path(__file__).resolve().parent;R=H.parents[1]
PAIRS={315:'SPARSE_CHART_CONVENTION_SENSITIVITY_20261029.md',317:'MARATHON20_MERGEABLE_DECKS_20261029.md',319:'PERSISTENT_MASK_LAW_INDEPENDENT_REDTEAM_20261029.md',321:'NATURAL_MASK_RESOLUTION_INDEPENDENT_REDTEAM_20261029.md'}
rows=[];addition='\n## Step322 late delivered handoffs received during stage0 rebase\n\n'
for step,note in PAIRS.items():
 rel=f'notes/pending/step{step}_IDEAS_ROWS.md';p=R/rel
 for x in (rel,'notes/'+note):subprocess.run(['git','cat-file','-e','HEAD:'+x],cwd=R,check=True)
 raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest();s=raw.decode().replace('../'+note,note)
 addition+=f'<!-- step322-late-fold sha256:{sha} path:{rel} -->\n\n{s}\n<!-- /step322-late-fold -->\n\n';rows.append({'step':step,'handoff':rel,'sha256':sha,'bytes':len(raw),'final_note':'notes/'+note})
p=R/'notes/IDEAS.md';intro,rest=p.read_text().split('\n\n',1);p.write_text(intro+'\n\n'+addition+rest)
p=R/'data/research-map.json';data=json.loads(p.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue');existing={e['path'] for e in node['evidence']}
for row in rows:
 if row['final_note'] not in existing:node['evidence'].append({'path':row['final_note'],'label':f"Step322 fold of final step{row['step']} received in push rebase; original limits retained."})
node['observed']+=' Four additional final handoffs315/317/319/321 arrived in the stage0 push rebase and were integrated administratively; their experiment/source paths were not modified.'
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
for row in rows:(R/row['handoff']).unlink()
(H/'STAGE0_LATE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'folded':rows,'scope':'Final committed handoffs only; no task source/receipt edits.'},indent=2)+'\n')
