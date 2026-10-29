"""Lane1: fixed finished-handoff snapshot, explicit running-step exclusions."""
from common import *
import re,subprocess
EXCLUDE={187,197,231,235,237,241,245,246,247,248}
def canonical(s):return re.sub(r'\s+',' ',s.strip())
def research_row(line):
 if not line.startswith('|'):return False
 cells=[s.strip() for s in line.strip('|').split('|')]
 if all(not s or re.fullmatch('[-: ]+',s) for s in cells):return False
 return not re.fullmatch(r'(tier|task|item|step|date(?:\s*/\s*tier)?(?:\s*/\s*id)?)',cells[0],re.I)
def main():
 clock('Stage4 before finished-handoff fold and ledger/map update')
 receipt=OUT/'LEDGER_FOLD.json';path=ROOT/'notes/IDEAS.md';old=path.read_text()
 if receipt.exists():
  z=read('LEDGER_FOLD.json')
  for e in z['entries']:
   assert not(ROOT/e['path']).exists()
   if e['integrated_text']:assert e['integrated_text'] in old
  save('FOLD_REPLAY.json',dict(status='PASS',entries=len(z['entries']),duplicate_insertions=0));return
 known={canonical(s) for s in old.splitlines() if s.startswith('|')};entries=[];blocks=[];excluded=[]
 for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  m=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',f.name)
  if not m or int(m[1]) in EXCLUDE:excluded.append(f.name);continue
  relative=str(f.relative_to(ROOT));b=f.read_bytes()
  if subprocess.check_output(['git','show','HEAD:'+relative],cwd=ROOT)!=b:excluded.append(f.name+': uncommitted');continue
  step=int(m[1]);t=b.decode().replace('](../../results/','](../results/').replace('](../notes/','](')
  t=re.sub(r'\]\(\.\./([^/)]+\.md)\)',r'](\1)',t);t=re.sub(r'^#{1,2} ','### ',t,flags=re.M).strip()
  research=[s for s in t.splitlines() if research_row(s)];duplicates=[s for s in research if canonical(s) in known];fresh=[s for s in research if canonical(s) not in known]
  already='sha256:'+sha(b) in old or t in old
  integrated='' if already else '\n'.join(s for s in t.splitlines() if s not in duplicates and (fresh or not s.startswith('|'))).strip()
  if integrated:blocks.append(f'<!-- step252-fold sha256:{sha(b)} step:{step} -->\n\n### Step {step} handoff\n\n{integrated}\n\n<!-- /step252-fold -->')
  known.update(canonical(s) for s in fresh)
  entries.append(dict(step=step,path=relative,bytes=len(b),sha256=sha(b),research_rows=len(research),new_rows=len(fresh) if not already else 0,duplicate_rows=len(duplicates),status='ALREADY_IN_LEDGER' if already else 'FOLDED',integrated_text=integrated,source_commit=subprocess.check_output(['git','log','-1','--format=%H','--',relative],cwd=ROOT,text=True).strip()))
 section='## Source-agreement inversion step252 — October 29, 2026\n\nSynthetic Tier1; **INFEASIBLE for the frozen source grid**, with a failed drift capability check and no new Eye fact, readable discovery, fitted key or recovery credit. [Report](SOURCE_AGREEMENT_INVERSION_20261029.md), [grid](../results/source_agreement_inversion_20261029/GRID.csv), [decision](../results/source_agreement_inversion_20261029/DECISION.json).\n\n'
 section+='''| Date / tier / ID | Hypothesis / expected observation | Finite test | Result / numerical line | Limit |
|---|---|---|---|---|
|2026-10-29 / Tier1 / S2-252-reader-law|Keyed reader weighting removes the uniform-bank error.|96 S0 training keys; zero fitted coefficients; seal then288 saved held-out packets and448 main candidate packets.|UNCLEAR /9/9 held-out cells,28/28 grid cells,36/36 and112/112 bin medians exact;35 non-singleton formula fixtures pass.|Each letter has one fixed reader: this is a known-state identity, not independent predictive success or a source-only law.|
|2026-10-29 / Tier1 / S2-252-Markov-source|Shared natural text with falling edit occupancy supplies later returns while retaining TB3 concentration.|Frozen30 specifications:28 valid x4 pilot+16 fresh main, paired original edit-law controls; e .05/.15/.3/.5/.7, L1/4/12, d0/-.5.|NOTHING /INFEASIBLE0/28;2 e.7/L1 cells mathematically impossible; median S2 18–51, E8.281746–.437879; all28 b/floors pass, zero doubles.|No Eye fit; central95 at n16 is min/max; source/key groups shared across cells; finite law, not all sources or keys.|
|2026-10-29 / Tier1 / S2-252-drift-capability|Negative drift at L12 changes late share by more than cell-to-cell SD.|Frozen4-per-cell pilot, five paired e-level median contrasts; independent mask manipulation audit.|NOTHING /CAPABILITY FAIL: mean change0, SD.041060741;217/224 main drift pairs change both mask/plaintext.|Main grid completed descriptively as frozen; no power-selected32/48-pair efficacy pilot.|
|2026-10-29 / Tier1 / S2-252-late-envelope|TB3 reaches34 late returns with first-eight share<=.227 under some grid source.|Finite main-grid cell medians and448 packet outcomes.|NOTHING /no cell median E8<=.227;92 packet cases qualify, late maximum25 with bins8/0/3/25, S2=36, E8=.222222, b495.774, C6330.210.|Observed finite envelope, not a universal upper bound or proof of cipher-side necessity.|
|2026-10-29 / Tier1 / S2-252-validation|Every packet and export has an exact physical/statistical witness.|1120 corrected pilot/main packets;32 scalar recounts,16 independent structure/map checks,4 complete seed replays,24,024 Markov recurrences.|NOTHING /1,150,240 physical characters pass,8 full replay objects exact, maximum recurrence error1.12e-16; initial224-packet batch quarantined before scoring after missing lazy-import audit.|Preparation correction preserved; all analyzed draws follow corrected input seal; no original recovery gate credit.|
'''
 summary='\n'.join([
  'On October 29, 2026, we tested whether shared natural text with clustered and declining edits could give the leading deck model enough late returns.',
  'None of the twenty-eight valid source settings met the frozen combined rule, and two requested settings were mathematically impossible.',
  'The reader-weighted formula reproduced every checked cell exactly because each supplied-key letter has one fixed reader, so it does not provide an independent forecast.',
  'The drift control failed, although physical replay and independent checks passed for the analyzed artificial messages.',
  'No readable Eye text appeared, finished handoffs were preserved in the ledger, and the next useful test is a fork-relative source law with a verified late-return control.'
 ])
 fold=f'\n## Step252 lane1 finished-handoff fold — October 29, 2026\n\n{len(entries)} finished pending files integrated; {sum(e["new_rows"] for e in entries)} new rows; running steps'+','.join(map(str,sorted(EXCLUDE)))+' excluded without opening their handoffs. Original stops and incomplete conclusions preserved. [Receipt](../results/source_agreement_inversion_20261029/LEDGER_FOLD.json).\n\n'+'\n\n'.join(blocks)+'\n\n'
 rest=old.split('\n\n',1)[1];path.write_text(summary+'\n\n'+section+fold+rest)
 for e in entries:
  if e['integrated_text']:assert e['integrated_text'] in path.read_text()
 for e in entries:(ROOT/e['path']).unlink()
 save('LEDGER_FOLD.json',dict(status='PASS',snapshot_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),excluded_steps=sorted(EXCLUDE),excluded_files=excluded,new_rows=sum(e['new_rows'] for e in entries),deleted_pending=len(entries),entries=entries,ledger_before_sha256=sha(old.encode()),ledger_after_sha256=sha(path.read_bytes())))
 # Extend the existing calibration node, preserving earlier conclusions.
 mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
 node['observed']+=' Step252: the literal reader-bank law is a known-state identity (9/9 saved cells,28/28 fresh grid cells), not independent prediction. The frozen source-agreement grid has0/28 feasible cells,2 impossible .7/L1 definitions, a failed drift control (0 vs SD.04106), and finite packet late maximum25 at E8<=.227; no efficacy pilot or Eye fit.'
 node['limits']+=' Step252 preserves historical motifs/BE3 while replacing the background edit law; cells share16 source/key groups. Its conditional-law exactness gives no state-free forecast. The finite envelope does not exclude all source laws or establish that a cipher-side mechanism is necessary.'
 node['next']='Test a fork-relative delayed-reagreement source law with a verified late-return positive control on fresh TB3 synthetic packets; do not start actual-input fitting or count the known-state law identity as predictive success.'
 evidence=[('notes/SOURCE_AGREEMENT_INVERSION_20261029.md','Step252 frozen source grid and limitations'),('results/source_agreement_inversion_20261029/GRID.csv','Step252 all30 specifications,28 physical cells'),('results/source_agreement_inversion_20261029/INDEPENDENT_AUDIT.json','Step252 physical, Markov, graph and envelope checks'),('results/source_agreement_inversion_20261029/LEDGER_FOLD.json','Step252 finished handoffs; running exclusions preserved')]
 for e in entries:
  for target in re.findall(r'\]\(([^)#]+\.md)(?:#[^)]*)?\)',e['integrated_text']):
   if (ROOT/'notes'/target).is_file():evidence.append(('notes/'+target,f'Step{e["step"]} finished handoff folded by252; original limits preserved'))
 knownpaths={e['path'] for e in node['evidence']}
 for target,label in evidence:
  if target not in knownpaths:node['evidence'].append(dict(path=target,label=label));knownpaths.add(target)
 mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 clock('Stage4 ledger and existing map-node checkpoint')
if __name__=='__main__':main()
