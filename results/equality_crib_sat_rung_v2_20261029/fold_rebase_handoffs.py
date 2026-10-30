"""Integrate only committed administrative handoffs discovered in the final rebase."""
from pathlib import Path
import datetime,hashlib,json,os,re,subprocess
H=Path(__file__).resolve().parent;R=H.parents[1];allow=json.loads((H/'ADMIN_REBASE_ALLOWLIST.json').read_text());ledger=R/'notes/IDEAS.md';original=ledger.read_text();addition='\n## Step332 final-rebase delivered handoffs — October30,2026\n\nThese are administrative integrations of published handoffs, including their incomplete, invalid, capped and procedural qualifications. No experiments were rerun and no result was promoted.\n\n';receipts=[];evidence=[]

def normalize_url(m):
 url=m.group(1)
 if '://' in url or url.startswith(('#','/')):return m.group(0)
 path,sep,anchor=url.partition('#')
 if path.startswith(('notes/','results/','scripts/','data/')):target=os.path.normpath(path)
 elif path.startswith('../'):target=os.path.normpath('notes/pending/'+path)
 else:return m.group(0)
 if target.startswith('notes/results/'):target=target[6:]
 if not target.startswith(('notes/','results/','scripts/','data/')):return m.group(0)
 rel=os.path.relpath(target,'notes').replace('\\','/')
 return ']('+rel+(sep+anchor if sep else '')+')'

for x in allow['handoffs']:
 p=R/x['pending'];notes=x['committed_note_candidates']
 if not p.is_file() or not notes:
  receipts.append({**x,'folded':False,'reason':'No remaining pending file or no committed final note in delivery commit.'});continue
 for rel in [x['pending'],*notes]:subprocess.run(['git','cat-file','-e','HEAD:'+rel],cwd=R,check=True)
 raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest();already=sha in original;s=raw.decode('utf-8-sig');s=re.sub(r'\]\(([^)]+)\)',normalize_url,s)
 if not already:addition+=f"<!-- step332-rebase-fold sha256:{sha} commit:{x['commit']} path:{x['pending']} -->\n\n{s}\n<!-- /step332-rebase-fold -->\n\n"
 receipts.append({**x,'folded':True,'already_present_by_raw_sha256':already,'sha256':sha,'bytes':len(raw),'scope':'Only administrative handoff read/deleted; all note/source/results content untouched.'});evidence.extend(notes)
marker='\n## Step332 late delivered administrative handoffs'
if marker not in original:raise ValueError('missing insertion anchor')
ledger.write_text(original.replace(marker,addition+marker,1))
index=['# Delivered handoffs integrated during step332 closeout','', 'Published handoff text was preserved in notes/IDEAS.md, including every qualification. These are documentation integrations only. No other lane’s scientific source/results/report content was opened or edited.','', '|Step|Published note|Delivery commit|Handoff SHA256|','|---|---|---|---|']
for x in receipts:
 if x['folded']:index.append('|'+str(x['step'])+'|' + ', '.join('['+Path(n).name+'](../../'+n+')' for n in x['committed_note_candidates'])+'|'+x['commit'][:8]+'|'+x['sha256']+'|')
(H/'REBASE_HANDOFF_INDEX.md').write_text('\n'.join(index)+'\n')
p=R/'data/research-map.json';d=json.loads(p.read_text());node=next(n for n in d['nodes'] if n['id']=='fingerprint-catalogue');existing={e['path'] for e in node['evidence']}
for note in dict.fromkeys(evidence):
 if note not in existing:node['evidence'].append({'path':note,'label':'Step332 final-rebase published handoff; original qualifications retained.'});existing.add(note)
node['evidence'].append({'path':str((H/'REBASE_HANDOFF_INDEX.md').relative_to(R)),'label':'Step332 final-rebase administrative handoff index and provenance.'})
node['observed']+=f" Step332 final rebase integrates{sum(x['folded'] for x in receipts)} additional published handoffs administratively; original incomplete/invalid/capped/procedural qualifications preserved."
node['limits']+=' The final-rebase handoff fold is documentation only, not a new replication or result promotion by step332.'
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
(H/'REBASE_HANDOFFS.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'folded':sum(x['folded'] for x in receipts),'rows':receipts,'no_experiments_rerun':True,'all_other_task_note_source_results_files_unmodified':True},indent=2)+'\n')
for x in receipts:
 if x['folded']:(R/x['pending']).unlink()
print(json.dumps({'folded':sum(x['folded'] for x in receipts),'skipped':sum(not x['folded'] for x in receipts),'report_note_evidence':len(set(evidence))}))
