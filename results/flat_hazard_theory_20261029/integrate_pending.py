"""Preserve exact pending handoffs received during publication rebases."""
from pathlib import Path
import json,re,hashlib,datetime,subprocess
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-datetime.datetime.fromisoformat('2026-10-29T14:00:22+00:00')).total_seconds();assert elapsed<10800
files=sorted((R/'notes/pending').glob('*_IDEAS_ROWS.md'),key=lambda p:int(re.search(r'step(\d+)',p.name)[1]))
if not files:print('No pending handoffs.');raise SystemExit(0)
receipts=[json.loads(p.read_text()) for p in O.glob('LEDGER_FOLD*.json')];oldn=max(d.get('total_handoffs_folded',d.get('count',0)) for d in receipts);oldrows=max(d.get('total_tier1_rows_folded',0) for d in receipts)
pins=[];blocks=[];reports=[];nr=0
for f in files:
 orig=f.read_text();step=int(re.search(r'step(\d+)',f.name)[1]);ls=orig.splitlines()
 def sep(line):return bool(re.match(r'^\|\s*[-:]+',line))
 rows=sum(line.startswith('|') and not sep(line) and not(i+1<len(ls) and sep(ls[i+1])) for i,line in enumerate(ls));nr+=rows
 s=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',orig);s=re.sub(r'^# .*\n','',s,count=1).strip()
 targets=re.findall(r'\]\(([^)]+\.md)\)',s)+re.findall(r'notes/([A-Za-z0-9_]+\.md)',s)
 rps=list(dict.fromkeys((R/'notes'/x).resolve() for x in targets if (R/'notes'/x).resolve().is_file()))
 if not rps:
  commit=subprocess.check_output(['git','log','-1','--diff-filter=A','--format=%H','--',str(f.relative_to(R))],cwd=R,text=True).strip()
  names=subprocess.check_output(['git','show','--name-only','--format=',commit],cwd=R,text=True).splitlines();rps=[R/x for x in names if re.match(r'^notes/[^/]+\.md$',x) and x!='notes/IDEAS.md']
 assert rps,(step,'Missing source report')
 reports.extend(rps);blocks.append(f'### Step {step} handoff\n\n{s}\n\nSource report: '+', '.join(f'[{p.name}]({p.name})' for p in rps)+'.');pins.append({'step':step,'path':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'tier1_rows':rows})
n=oldn+len(files);totalrows=oldrows+nr
p=R/'notes/IDEAS.md';s=p.read_text();s=re.sub(r'^On October 29, 2026, we combined[^\n]+',f'On October 29, 2026, we combined {n} lane handoffs containing {totalrows} research rows and studied what a steady return rate can reveal.',s,count=1)
s=re.sub(r'^## Lane handoffs[^\n]+','## Lane handoffs folded during step122 — October 29, 2026',s,count=1,flags=re.M);pos=s.index('### Step ',s.index('## Lane handoffs'));s=s[:pos]+'\n\n'.join(reversed(blocks))+'\n\n'+s[pos:];s=re.sub(r'Fold\d+handoffs/\d+rows',f'Fold{n}handoffs/{totalrows}rows',s);s=re.sub(r'including late119/121/124–\d+','including all arrivals visible at publication rebases',s);p.write_text(s)
p=R/'README.md';s=p.read_text();s=re.sub(r'folded \d+ handoffs containing \d+',f'folded {n} handoffs containing {totalrows}',s);p.write_text(s)
p=R/'data/research-map.json';d=json.loads(p.read_text());node=next(x for x in d['nodes'] if x['id']=='fingerprint-catalogue');summary=f'Step122 publication-rebase fold adds steps{[x["step"] for x in pins]}, {nr}rows; final{n}handoffs/{totalrows}rows. Exact handoff verdicts and stops preserved verbatim; no research rerun or Eye receipt/array read. Scientific study unchanged.';node['observed']+=' '+summary
for rp in reports:
 rel=str(rp.relative_to(R))
 if not any(e['path']==rel for e in node['evidence']):node['evidence'].append({'path':rel,'label':'Publication-rebase lane handoff folded in122'})
d['history'].insert(0,{'date':'2026-10-29','summary':summary});p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
for f in files:f.unlink()
receipt={'utc':now.isoformat(),'handoffs':pins,'snapshot_rows':nr,'total_handoffs_folded':n,'total_tier1_rows_folded':totalrows,'scope':'Documentation integration only; linked raw Eye inputs/receipts not opened.'};num=len(list(O.glob('LEDGER_FOLD_INTEGRATION_*.json')))+1;(O/f'LEDGER_FOLD_INTEGRATION_{num:02}.json').write_text(json.dumps(receipt,indent=2)+'\n')
p=O/'CLOSEOUT.json';d=json.loads(p.read_text());d['handoffs_folded']=n;d['handoff_tier1_rows_folded']=totalrows;d['publication_rebase_sync']={k:v for k,v in receipt.items() if k!='handoffs'};d['publication_rebase_sync']['charged_elapsed_seconds']=elapsed;p.write_text(json.dumps(d,indent=2)+'\n')
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'publication_rebase_handoff_checkpoint','utc':now.isoformat(),'charged_elapsed_seconds':elapsed,'remaining_seconds':10800-elapsed})+'\n')
p=O/'check_fold.py';s=p.read_text();s=re.sub(r'assert len\(checks\)==\d+ and len\(\{x\[\x27step\x27\] for x in checks\}\)==\d+',"assert len(checks)==sum(len(json.loads(p.read_text())['handoffs']) for p in O.glob('LEDGER_FOLD*.json')) and len({x['step'] for x in checks})==len(checks)",s);p.write_text(s)
print(json.dumps({'steps':[x['step'] for x in pins],'new_rows':nr,'handoffs_total':n,'rows_total':totalrows}))
