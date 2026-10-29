"""Fold the three handoffs that arrived on the final required push rebase."""
from pathlib import Path
import json,re,datetime,hashlib
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
reports={137:'BE_TREE_CONDITIONING',141:'TC_BE3_REDTEAM',143:'TC_M24_SELECTED_REDTEAM'}
files=sorted((R/'notes/pending').glob('*_IDEAS_ROWS.md'),key=lambda p:int(re.search(r'step(\d+)',p.name)[1]));assert {int(re.search(r'step(\d+)',p.name)[1]) for p in files}==set(reports),'Review any new arrivals'
blocks=[];pins=[];rows=0
for f in files:
 step=int(re.search(r'step(\d+)',f.name)[1]);orig=f.read_text();ls=orig.splitlines();nr=sum(x.startswith('|') and not re.match(r'^\|\s*[-:]+',x) and not(i+1<len(ls) and re.match(r'^\|\s*[-:]+',ls[i+1])) for i,x in enumerate(ls));rows+=nr
 s=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',orig);s=re.sub(r'^# .*\n','',s,count=1).strip();rp=R/f'notes/{reports[step]}_20261029.md';assert rp.is_file()
 blocks.append(f'### Step {step} handoff\n\n{s}\n\nSource report: [{rp.stem.replace("_"," ").title()}]({rp.name}).');pins.append({'step':step,'path':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'tier1_rows':nr})
assert rows==7,rows
p=R/'notes/IDEAS.md';s=p.read_text();pos=s.index('### Step 140 handoff');s=s[:pos]+'\n\n'.join(reversed(blocks))+'\n\n'+s[pos:];s=s.replace('thirty lane handoffs containing seventy-four research rows','thirty-three lane handoffs containing eighty-one research rows').replace('## Lane handoffs 104 and 109–140','## Lane handoffs 104 and 109–143').replace('Fold30handoffs/74rows','Fold33handoffs/81rows').replace('including late119/121/124–140','including late119/121/124–143');p.write_text(s)
p=R/'README.md';s=p.read_text().replace('folded 30 handoffs containing 74','folded 33 handoffs containing 81');p.write_text(s)
p=R/'data/research-map.json';d=json.loads(p.read_text());n=next(x for x in d['nodes'] if x['id']=='fingerprint-catalogue')
summary=' Step122 final-push rebase fold137/141/143 adds7rows:137 tree-rejection/rollback neither materially differs under frozen rule,not equivalence;141 pre-draw-complete TC+BE3 REPLICATED173corner/139triple/11onsetof256,bothlanguagesS2contain66,butfullprofiledeclines;143 selectedm24redteamINCOMPLETE beforeprecheck,no fresh pilot/main. Final33handoffs81rows;newtheoryresultsunchanged.'
n['observed']+=summary
for step,report in reports.items():n['evidence'].append({'path':f'notes/{report}_20261029.md','label':f'Step{step} final-push rebase handoff folded in122'})
d['history'].insert(0,{'date':'2026-10-29','summary':summary.strip()});p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
for f in files:f.unlink()
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'handoffs':pins,'snapshot_rows':rows,'total_handoffs_folded':33,'total_tier1_rows_folded':81,'scope':'Documentation-only integration after required rebase; no scientific reruns'}
(O/'LEDGER_FOLD_SYNC.json').write_text(json.dumps(receipt,indent=2)+'\n')
p=O/'CLOSEOUT.json';d=json.loads(p.read_text());d['handoffs_folded']=33;d['handoff_tier1_rows_folded']=81;d['late_rebase_sync']={k:v for k,v in receipt.items() if k!='handoffs'};p.write_text(json.dumps(d,indent=2)+'\n')
p=O/'check_fold.py';s=p.read_text().replace("'LEDGER_FOLD_FINAL.json']","'LEDGER_FOLD_FINAL.json','LEDGER_FOLD_SYNC.json']").replace('len(checks)==30','len(checks)==33').replace("for x in checks})==30","for x in checks})==33");p.write_text(s)
p=O/'REPRODUCE.md';s=p.read_text().replace('The `fold*.py` files document','The `fold*.py` and `update_ledger.py` files document');p.write_text(s)
print(json.dumps({'new_handoffs':len(files),'new_rows':rows,'total_handoffs':33,'total_rows':81}))
