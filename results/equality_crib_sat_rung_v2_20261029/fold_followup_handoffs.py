"""Fold later committed administrative deliveries without overwriting earlier batch receipts."""
from pathlib import Path
import datetime,hashlib,json,os,re,subprocess,sys
H=Path(__file__).resolve().parent;R=H.parents[1];batch=sys.argv[1]
if not batch.isdigit() or int(batch)<2:raise ValueError('batch must be integer>=2')
receipt=H/f'REBASE{batch}_HANDOFFS.json';index=H/f'REBASE{batch}_HANDOFF_INDEX.md'
if receipt.exists():raise ValueError('preserve existing batch; choose next number')
rows=[]
for p in sorted((R/'notes/pending').glob('step*_IDEAS_ROWS.md'),key=lambda x:int(x.name.split('_')[0][4:])):
 rel=str(p.relative_to(R));commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],cwd=R,text=True).strip();names=subprocess.check_output(['git','show','--pretty=format:','--name-only',commit,'--','notes/'],cwd=R,text=True).splitlines();notes=[n for n in names if n.startswith('notes/') and not n.startswith('notes/pending/') and n.endswith('.md') and n!='notes/IDEAS.md' and (R/n).is_file()]
 rows.append({'step':int(p.name.split('_')[0][4:]),'pending':rel,'commit':commit,'notes':notes})
(H/f'ADMIN_REBASE{batch}_ALLOWLIST.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Administrative pending text only; committed report metadata only; no research inputs/source/results read or run.','rows':rows},indent=2)+'\n')
ledger=R/'notes/IDEAS.md';old=ledger.read_text();addition=f'\n## Step332 later administrative deliveries — batch{batch}\n\nOriginal qualifications are preserved verbatim; no experiment was rerun or promoted.\n\n';out=[]
def norm(m):
 url=m.group(1)
 if '://' in url or url.startswith(('#','/')):return m.group(0)
 p,sep,a=url.partition('#')
 if p.startswith(('notes/','results/','scripts/','data/')):t=os.path.normpath(p)
 elif p.startswith('../'):t=os.path.normpath('notes/pending/'+p)
 else:return m.group(0)
 if t.startswith('notes/results/'):t=t[6:]
 if not t.startswith(('notes/','results/','scripts/','data/')):return m.group(0)
 return ']('+os.path.relpath(t,'notes').replace('\\','/')+(sep+a if sep else '')+')'
for x in rows:
 if not x['notes']:continue
 p=R/x['pending'];raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest();s=re.sub(r'\]\(([^)]+)\)',norm,raw.decode('utf-8-sig'))
 if sha not in old:addition+=f"<!-- step332-followup{batch} sha256:{sha} commit:{x['commit']} path:{x['pending']} -->\n\n{s}\n<!-- /step332-followup -->\n\n"
 out.append({**x,'sha256':sha,'bytes':len(raw)})
if not out:print('No eligible delivered handoffs');raise SystemExit(0)
marker='\n## Step332 final-rebase delivered handoffs';ledger.write_text(old.replace(marker,addition+marker,1))
idx=['# Step332 follow-up administrative delivery index','', 'No research files were opened or edited; every qualification remains in IDEAS.','', '|Step|Published note|Commit|Handoff SHA256|','|---|---|---|---|']
for x in out:idx.append('|'+str(x['step'])+'|'+', '.join('['+Path(n).name+'](../../'+n+')' for n in x['notes'])+'|'+x['commit'][:8]+'|'+x['sha256']+'|')
index.write_text('\n'.join(idx)+'\n');receipt.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'count':len(out),'rows':out,'scope':'Administrative only; no scientific result changes.'},indent=2)+'\n')
p=R/'data/research-map.json';d=json.loads(p.read_text());node=next(n for n in d['nodes'] if n['id']=='fingerprint-catalogue');known={e['path'] for e in node['evidence']}
for x in out:
 for n in x['notes']:
  if n not in known:node['evidence'].append({'path':n,'label':'Step332 later delivery; original qualifications retained.'});known.add(n)
node['evidence'].append({'path':str(index.relative_to(R)),'label':f'Step332 administrative delivery batch{batch}.'});node['observed']+=f' Step332 later admin batch{batch} folds{len(out)} further published handoffs without rerunning experiments.';p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
note=R/'notes/EQUALITY_CRIB_SAT_RUNG_V2_20261029.md';s=note.read_text();s=s.replace('**NEXT:**',f'Additional administrative batch{batch} integrated{len(out)} later published handoffs with qualifications preserved. [Index](../results/{H.name}/{index.name}).\n\n**NEXT:**');note.write_text(s)
for name in ('CLOSEOUT.json','DELIVERY.json'):
 p=H/name;q=json.loads(p.read_text());q['administrative_handoffs_folded']=q.get('administrative_handoffs_folded',56)+len(out);q['administrative_update_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 if name=='CLOSEOUT.json':q['awake_s']=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-29T21:49:15+00:00')).total_seconds();q['code']={z.name:{'bytes':z.stat().st_size,'sha256':hashlib.sha256(z.read_bytes()).hexdigest()} for z in sorted(H.glob('*.py'))}
 p.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
for x in out:(R/x['pending']).unlink()
print(json.dumps({'batch':batch,'folded':len(out)}))
