"""Lane1 fold and five-sentence daily summary; safe to rerun after rebase."""
import sys,pathlib,re
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common880 import *
DLED=ROOT/'notes/IDEAS.md';s=DLED.read_text();folded=[]
for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
 pin=filepin(p)
 def link(m):
  t=m.group(1)
  return ']('+os.path.normpath(os.path.join('pending',t))+')' if t.startswith('.') else m.group(0)
 block=re.sub(r'\]\(([^)]+)\)',link,p.read_text());s+='\n\n'+block;folded.append(pin);p.unlink()
prior=read(D/'PENDING_FOLD.json')['folded'] if (D/'PENDING_FOLD.json').exists() else []
write(D/'PENDING_FOLD.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),folded=prior+folded))
f=read(D/'FINAL.json');u=f['unlocks'];E=f['coverage']
description={'SPEED_ONLY':'searched much faster without reaching the next recovery level','WALL_STANDS':'left the measured recovery limit unchanged','WALL_MOVED':'recovered more unknown actions','R1_CLEARS':'passed the all-action recovery test','PILOT_FLAT':'stopped after the pilot showed too little benefit','INCOMPLETE':'stopped at the recorded time limit','FAILED_CONTROL':'stopped after a validation failure'}[f['label']]
summary='''## Daily summary — November 2, 2026 (UTC), step880

We made the artificial-message solver reuse earlier card paths and tested whether learning from mistakes helps it search.
The faster version preserved every legal key in eight complete small catalogues and matched the original search one node at a time.
Four separate artificial messages showed that many rare-letter action choices remain interchangeable, giving descriptive totals between 551 and 746 action bits.
The fresh comparison DESCRIPTION, and the all-action pilots recovered PILOTS of two messages under the supplied bank and labels.
No Eye message was read or fitted, and no readable null output was observed in this step.

'''.replace('DESCRIPTION',description).replace('PILOTS',str(f['rung']['pilots']))
# Replace only the current daily-summary block, preserving every historical row.
if s.startswith('## Daily summary'):
 pos=s.find('\n<!-- ')
 if pos<0:pos=s.find('\n## Step')
 if pos<0:raise RuntimeError('No unambiguous daily summary boundary')
 s=summary+s[pos+1:]
else:s=summary+s
marker='<!-- step880 solver-learning -->'
if marker not in s:
 s=s.replace(summary,summary+f'''{marker}
## Step880 — Incremental paths, learned conflicts and effective action classes

|Date / Tier / ID|Question and test|Result and evidence|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /880-PI|Reuse card paths with a reversible trail; compare every anchor and complete tiny catalogue.|PI matches P node for node; fixed-point audit agrees; pilot maximum k8speed ratio {f['pilot']['max_k8_speed_ratio']:.2f}×. [Report](SOLVER_LEARNING_20261102.md).|Supplied labels/bank/origin, synthetic only.|
|2026-11-02 / Tier1 /880-PIN|Action-domain nogoods, replay-minimized explanations and non-chronological backjumps.|Eight1575-image catalogues retain all keys and exact text counts; nine real-path fault controls caught. Learning distributions and costs in report.|No language/equalities in primary arms; PINR unbuilt.|
|2026-11-02 / Tier1 /880-E|Four fresh EN/FI plants, other26actions supplied,108exact one-letter class counts; unused entries counted combinatorially.|E={', '.join(f"{p['E']:.2f}" for p in E)}bits; mutable coverage={', '.join(f"{100*p['mutable']:.2f}%" for p in E)};0censored.|Coordinate-wise descriptive, not joint-class dimension or recovered bits.|
|2026-11-02 / Tier1 /880-curve|Frozen paired curve and independent k27pilots, with seals and physical replay.|{f['label']}; UNLOCK {u}; k27 {f['rung']['pilots']}/2; fresh {f['rung']['fresh']}; readable nulls {len(f['readable_nulls'])}.|No weights changed,0Eye bits, no Eye read/hash/fit or recovery gate.|
|880-U1 / unstarted|Dependency-local explanations replacing conflict replay minimization.|UNBUILT; not started.|Next agent-only task.|
|880-U2 / unstarted|Joint action-class counts across multiple rare letters.|UNBUILT; not started.|Descriptive identifiability follow-up.|
|880-U3 / unstarted|Restart/activity ordering PINR with complete catalogue controls.|UNBUILT; not started.|Requires new direction.|

The ladder, thresholds,10×test and Emeasure are post hoc to874. Runtime bookkeeping repairs and deterministic capped-node replay are logged. [Compact receipts](../results/solver_learning_20261102/REPRODUCE.md).

''',1)
DLED.write_text(s);checkpoint('ledger_complete',folded=len(folded));print('folded',len(folded),flush=True)
