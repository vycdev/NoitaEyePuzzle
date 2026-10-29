"""Lane1 step122 documentation-only fold; no research packet access."""
from pathlib import Path
import datetime, hashlib, json, re
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
reports={104:'DIFFERENTIAL_REJOIN',109:'TWO_CLASS_DECK',110:'STATIC_BIAS_REDTEAM',111:'RETURN_WINDOW_REDTEAM',112:'RESET_CONTEXT_AVAILABILITY',113:'TWO_CLASS_REDTEAM',114:'FAVOURED_SET_PREFLIGHT',115:'LOCALISATION_CALIBRATION',116:'CUT_ENCODER_SCREEN',117:'TINY_TRACKER_SOLVER'}
files=sorted((R/'notes/pending').glob('*_IDEAS_ROWS.md'),key=lambda p:int(re.search(r'step(\d+)',p.name)[1]))
summary='''On October 29, 2026, we combined ten lane handoffs covering deck differences, return timing, two-class actions and small synthetic solvers.
The two-class audit produced 16 corner cases and 13 stronger cases out of 256, but a late required check leaves its replication procedurally incomplete and its returns still occur too early.
Changing the return window did not remove the finite-deck mismatch, and the favourite-label test failed its random-control calibration.
Other audits stopped for missing paired inputs, a weak feasibility pilot or incomplete controls, while all five resumed encoder screens remained partial.
No readable Eye text appeared, and the next task is to derive which deck differences can sustain a flat return rate using synthetic data only.
'''
blocks=[]; receipts=[]
for f in files:
 step=int(re.search(r'step(\d+)',f.name)[1]);s=f.read_text();rows=sum(line.startswith('|') and not re.match(r'^\|[\s:|-]+\|$',line) for line in s.splitlines())
 # Keep handoff verdicts and prose verbatim; only rebase Markdown links.
 s=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',s)
 if not s.startswith('#'):
  s='### Step '+str(step)+' handoff\n\n'+s
 else:s=re.sub(r'^# ', '### ', s, count=1)
 report=reports.get(step)
 if report:
  rp=R/'notes'/f'{report}_20261029.md';assert rp.is_file(),rp
  s+=f'\nSource report: [{report.replace("_"," ").title()}]({rp.name}).\n'
 blocks.append(s.strip());receipts.append({'step':step,'path':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'pipe_lines_excluding_separators':rows})
assert len(files)==10, 'Unexpected arrival: review before folding'
ideas=R/'notes/IDEAS.md';old=ideas.read_text();old=old[old.index('## '):]
intro='\n## Lane handoffs 104 and 109–117 — October 29, 2026\n\nDocumentation fold only; original verdicts, stop conditions and scope are retained below. No experiment was rerun and no recovery credit is added.\n\n'
ideas.write_text(summary+intro+'\n\n'.join(reversed(blocks))+'\n\n'+old)
p=R/'data/research-map.json';data=json.loads(p.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
new=' Step122 lane1 folds104/109–117: differential law verified3000pairs but lag-only confound; TC109 CORNER LEAD with earlyE8;110 saved replay24/24 INCOMPLETE;111 WINDOW-STABLE,0/36censored atW16/32/64;112 missingB plaintext/key STOP;113 fresh16corner/13triple of256, numerical criteria met but late saved-score check leaves proceduralINCOMPLETE;114 WEAK,uniform14/256flags>8;115 STOP TOO WEAK5/8 versus6/8,original ranking untested;116 five PARTIAL screens;117 INCOMPLETE late control/artificial motifs despite8/8tiny training/heldout.'
node['observed']+=new
node['limits']+=' Handoff folds are documentation, not fresh replication. Step113 and117 late checks do not repair prospective-order failures; step112 missing inputs and115 failed pilot remain stops;114 is not a calibrated Eye statistic.'
node['next']='Derive conditional return-rate theory and validate it on synthetic differential decks; do not infer a universal hazard from support size alone or authorize an Eye fit.'
for step,report in reports.items():
 path=f'notes/{report}_20261029.md'
 if not any(e['path']==path for e in node['evidence']):node['evidence'].append({'path':path,'label':f'Step{step} folded lane handoff and stated limitations'})
data['history'].insert(0,{'date':'2026-10-29','summary':new.strip()});p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
p=R/'README.md';s=p.read_text();a=s.index('**Unsolved;');b=s.index('\n\n',a);s=s[:a]+'''**Unsolved; no readable Eye text or key recovered.** The [lane handoff fold](notes/IDEAS.md#lane-handoffs-104-and-109117--october-29-2026) preserves ten audits: the two-class repeat gives 16 corners and 13 triples /256 but remains procedurally incomplete and returns too early; return-window mismatch is WINDOW-STABLE; favourite-label calibration is WEAK. Missing-input, weak-pilot and late-control stops remain in force. Next: derive the conditional flat-return theory on synthetic decks. See the [research map](research-map.html) and source reports in the ledger.''' +s[b:];p.write_text(s)
for f in files:f.unlink()
(O/'LEDGER_FOLD.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'handoffs':receipts,'count':len(files),'scope':'Documentation fold only; verdicts retained; no reruns'},indent=2)+'\n')
