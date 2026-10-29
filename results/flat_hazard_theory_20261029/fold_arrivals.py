"""Integrate four handoffs arriving during the last required Git rebase."""
from pathlib import Path
import re,json,datetime,hashlib
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
reports={144:'SAVED_FAMILY_D66_CENSUS',145:'RETURN_TIMING_FIXTURE_AUDIT',146:'TC_BE3_RATE_MIXTURE',149:'FAVOURED_SET_EYE_TEST'}
files=sorted((R/'notes/pending').glob('*_IDEAS_ROWS.md'),key=lambda p:int(re.search(r'step(\d+)',p.name)[1]));assert {int(re.search(r'step(\d+)',p.name)[1]) for p in files}==set(reports)
blocks=[];pins=[]
for f in files:
 step=int(re.search(r'step(\d+)',f.name)[1]);orig=f.read_text();s=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',orig);s=re.sub(r'^# .*\n','',s,count=1).strip()
 if step==144:s='| Date / tier / ID | Test | Design | Result | Limits |\n| --- | --- | --- | --- | --- |\n'+s
 rp=R/f'notes/{reports[step]}_20261029.md';assert rp.is_file();blocks.append(f'### Step {step} handoff\n\n{s}\n\nSource report: [{rp.stem.replace("_"," ").title()}]({rp.name}).');pins.append({'step':step,'path':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'tier1_rows':1})
p=R/'notes/IDEAS.md';s=p.read_text();pos=s.index('### Step 143 handoff');s=s[:pos]+'\n\n'.join(reversed(blocks))+'\n\n'+s[pos:];s=s.replace('thirty-three lane handoffs containing eighty-one research rows','thirty-seven lane handoffs containing eighty-five research rows').replace('## Lane handoffs 104 and 109–143','## Lane handoffs 104 and 109–149').replace('Fold33handoffs/81rows','Fold37handoffs/85rows').replace('including late119/121/124–143','including late119/121/124–149');p.write_text(s)
p=R/'README.md';s=p.read_text().replace('folded 33 handoffs containing 81','folded 37 handoffs containing 85');p.write_text(s)
p=R/'data/research-map.json';d=json.loads(p.read_text());n=next(x for x in d['nodes'] if x['id']=='fingerprint-catalogue')
summary=' Step122 rebase arrivals144/145/146/149 folded4rows:144 savedD66censusDESCRIPTIVE,closestO3stillmissesfullcard;145 timingfixtures DOCUMENTED CONTRACT DIFFERENCE(empty sentinel),no tested counter disagreement;146 substitutionrate mixture PILOT STOP TOO WEAK p.092;149 prior-gated favoured score source-dependent,one published Eye NO FLAG,uniformE24/128 flags.149Eye receipt/arrays not opened here;documentation handoff only. Final37handoffs85rows;step122scientificresultsunchanged.'
n['observed']+=summary
for step,report in reports.items():n['evidence'].append({'path':f'notes/{report}_20261029.md','label':f'Step{step} rebase-arrival handoff folded in122'})
d['history'].insert(0,{'date':'2026-10-29','summary':summary.strip()});p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
for f in files:f.unlink()
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'handoffs':pins,'snapshot_rows':4,'total_handoffs_folded':37,'total_tier1_rows_folded':85,'scope':'Documentation integration; no linked Eye receipt or raw array was opened.'};(O/'LEDGER_FOLD_ARRIVALS.json').write_text(json.dumps(receipt,indent=2)+'\n')
p=O/'check_fold.py';s=p.read_text();s=re.sub(r"for name in \['LEDGER_FOLD.json'.*?\]:", "for name in sorted(p.name for p in O.glob('LEDGER_FOLD*.json')):",s);s=s.replace("assert len(checks)==33 and len({x['step'] for x in checks})==33","assert len(checks)==37 and len({x['step'] for x in checks})==37");p.write_text(s)
p=O/'CLOSEOUT.json';d=json.loads(p.read_text());d['handoffs_folded']=37;d['handoff_tier1_rows_folded']=85;d['final_arrival_sync']={k:v for k,v in receipt.items() if k!='handoffs'};p.write_text(json.dumps(d,indent=2)+'\n')
print('Folded4arrivals:37handoffs85rows total')
