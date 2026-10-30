"""Lane1 administrative integration of committed final handoffs only; no task source/report edits."""
from pathlib import Path
import datetime,hashlib,json,subprocess
H=Path(__file__).resolve().parent;R=H.parents[1]
PAIRS={309:'LF4_BLOCK_NULL_DETECTOR_SENSITIVITY_20261029.md',325:'DISCRIMINATOR_FEATURES_INDEPENDENT_REDTEAM_20261029.md'}
rows=[];addition='\n## Step332 late delivered administrative handoffs — October29,2026\n\n'
for step,note in PAIRS.items():
 p=R/f'notes/pending/step{step}_IDEAS_ROWS.md';note_path='notes/'+note
 for rel in (note_path,str(p.relative_to(R))):subprocess.run(['git','cat-file','-e','HEAD:'+rel],cwd=R,check=True)
 raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest();s=raw.decode().replace('notes/'+note,note)
 addition+=f'<!-- step332-late-fold sha256:{sha} path:{p.relative_to(R)} -->\n\n{s}\n<!-- /step332-late-fold -->\n\n'
 rows.append({'step':step,'path':str(p.relative_to(R)),'sha256':sha,'bytes':len(raw),'committed_note':note_path,'scope':'Administrative handoff only; final note and all task source/results untouched.'})
p=R/'notes/IDEAS.md';intro,rest=p.read_text().split('\n\n',1);p.write_text(intro+'\n\n'+addition+rest)
p=R/'data/research-map.json';d=json.loads(p.read_text());n=next(n for n in d['nodes'] if n['id']=='fingerprint-catalogue');existing={e['path'] for e in n['evidence']}
for row in rows:
 if row['committed_note'] not in existing:n['evidence'].append({'path':row['committed_note'],'label':f"Step332 delivered step{row['step']} handoff; descriptive/INCOMPLETE qualifications retained."})
n['observed']+=' Step332 late administrative fold records309 descriptive block-null sensitivity and325 INCOMPLETE feature draft; no handoff experiments rerun.'
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
for row in rows:(R/row['path']).unlink()
(H/'STAGE0_LATE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'folded':rows,'phase':'Administrative after source freeze; no scientific input/settings/output changes.','excluded_task_source_report_result_paths_untouched':[309,316,323,324,325,326,327,328],'evidence_of_delivery':['8faa360b committed note and final309 handoff','0afacdd4 committed note and incomplete325 handoff available for continuation']},indent=2)+'\n')
