"""Fold two handoffs arriving on the first integration rebase."""
import datetime,hashlib,json,re
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
items=[(118,'DIFFERENTIAL_INFORMATION_REDTEAM_20261029.md'),(120,'RETURN_ONSET_CLASSIFIER_20261029.md')]
# Report path is resolved only from tracked, explicitly named report filenames.
if not (R/'notes'/items[1][1]).exists():
 names=__import__('subprocess').check_output(['git','show','--name-only','--format=','e9d32322'],text=True).splitlines()
 candidates=[x for x in names if x.startswith('notes/') and x.endswith('.md') and '/pending/' not in x]
 assert len(candidates)==1,candidates
 items[1]=(120,Path(candidates[0]).name)
blocks=[];pins=[]
for step,report in items:
 f=R/f'notes/pending/step{step}_IDEAS_ROWS.md';s=f.read_text();pins.append({'step':step,'path':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
 s=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',s);s=re.sub(r'^# .*\n','',s,count=1).strip()
 blocks.append(f'### Step {step} handoff\n\n{s}\n\nSource report: [{report}]({report}).')
p=R/'notes/IDEAS.md';s=p.read_text().replace('combined ten lane handoffs','combined twelve lane handoffs');pos=s.index('### Step 117 handoff');s=s[:pos]+'\n\n'.join(reversed(blocks))+'\n\n'+s[pos:]
s=s.replace('## Lane handoffs 104 and 109–117','## Lane handoffs 104 and 109–120')
s=s.replace('Documentation fold only; original verdicts','Steps 118 and 120 arrived on the first pull/rebase and are included. Documentation fold only; original verdicts')
# Supply table headings where a handoff contained only its single data row.
heads={117:('Date / tier / ID','Hypothesis','Test','Result','Limits'),113:('Audit','Test','Result'),112:('Date / tier / ID','Idea','Test','Result','Limits'),110:('Step','Test','Result','Evidence')}
for step,fields in heads.items():
 start=s.index(f'### Step {step} handoff');stop=s.index('\n### ',start+1) if '\n### ' in s[start+1:] else s.index('\n## ',start+1)
 chunk=s[start:stop];pos=chunk.index('\n|')+1
 chunk=chunk[:pos]+'| '+' | '.join(fields)+' |\n| '+' | '.join('---' for _ in fields)+' |\n'+chunk[pos:];s=s[:start]+chunk+s[stop:]
p.write_text(s)
p=R/'README.md';s=p.read_text().replace('109117','109120').replace('ten audits','twelve audits');p.write_text(s)
p=R/'data/research-map.json';d=json.loads(p.read_text());n=next(n for n in d['nodes'] if n['id']=='fingerprint-catalogue')
n['observed']+=' Late step122 ledger arrivals118/120 folded:118 independently replicates16tiny priors/192joint counts,8capped UNKNOWN;120 return-onset classifier TOO WEAK,tracker flags16/32and14/32<26,validationNOT_RUN.'
for step,report in items:n['evidence'].append({'path':'notes/'+report,'label':f'Step{step} late-arriving handoff folded in step122'})
d['history'].insert(0,{'date':'2026-10-29','summary':'Step122 late ledger arrivals118/120 folded; tiny information replicated within contract, onset classifier TOO WEAK. No new experiment.'});p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
for step,_ in items:(R/f'notes/pending/step{step}_IDEAS_ROWS.md').unlink()
(O/'LEDGER_FOLD_LATE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'handoffs':pins,'total_handoffs_folded':12,'total_tier1_rows_folded':22},indent=2)+'\n')
