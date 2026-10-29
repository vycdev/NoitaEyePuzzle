"""Lane 1 integration of six delivered and committed handoffs, no running paths."""
from pathlib import Path
import datetime,hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]; H=Path(__file__).resolve().parent
PAIRS={305:'LF4_INDEPENDENT_REPLICATION_20261029.md',311:'CONTEXT_ATLAS_INDEPENDENT_REDTEAM_20261029.md',312:'OUT_OF_CARD_DISCRIMINATORS_20261029.md',313:'FIFO83_MERGER_INDEPENDENT_REDTEAM_20261029.md',314:'LATE_RETURN_MECHANICS_INDEPENDENT_20261029.md',320:'DISCRIMINATOR_CEILING_20261029.md'}
rows=[];addition='\n## Step322 lane-1 delivered handoff fold — October29,2026\n\n'
for step,note in PAIRS.items():
 path=R/f'notes/pending/step{step}_IDEAS_ROWS.md'; note_path='notes/'+note
 for rel in (note_path,str(path.relative_to(R))):subprocess.run(['git','cat-file','-e','HEAD:'+rel],cwd=R,check=True)
 raw=path.read_bytes();sha=hashlib.sha256(raw).hexdigest();s=raw.decode().replace('../../results/','../results/').replace('../'+note,note).replace('notes/'+note,note)
 addition+=f'<!-- step322-fold sha256:{sha} path:{path.relative_to(R)} -->\n\n{s}\n<!-- /step322-fold -->\n\n'
 rows.append({'step':step,'path':str(path.relative_to(R)),'sha256':sha,'bytes':len(raw),'final_note':note_path})
p=R/'notes/IDEAS.md';intro,rest=p.read_text().split('\n\n',1);assert len(intro.splitlines())==5
summary='On October 29, 2026, we added six delivered research handoffs to the shared record.\nAn independent reader comparison met its numerical targets, with a later validation repair qualifying the result.\nThe saved chart and finite return checks agreed, while the full merger study retained an incomplete rehearsal warning.\nTwo measurement studies failed to select a cipher family, and one stopped after its negative control failed.\nNo readable Eye text appeared, and the next study tests whether repeated positions alone identify small synthetic messages.\n'
p.write_text(summary+'\n'+addition+rest)
p=R/'data/research-map.json';data=json.loads(p.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue');existing={e['path'] for e in node['evidence']}
for row in rows:
 if row['final_note'] not in existing:node['evidence'].append({'path':row['final_note'],'label':f"Step322 fold of delivered step{row['step']}; original qualifications retained."})
node['observed']+=' Step322 administrative fold integrates final steps305/311/312/313/314/320, including qualified validation, incomplete rehearsal and failed negative-control limits.'
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
for row in rows:(R/row['path']).unlink()
(H/'STAGE0.json').write_text(json.dumps({'start_utc':'2026-10-29T21:34:47+00:00','checkpoint_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'folded':rows,'running_paths_untouched':[288,291,309,315,316,317,319,320],'note':'Only delivered step320 handoff read/deleted; its task paths unchanged.'},indent=2)+'\n')
