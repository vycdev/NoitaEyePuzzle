"""Fold MULTICERT and the finished lane handoffs into existing map nodes."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=root/'data/research-map.json';d=json.loads(p.read_text());by={n['id']:n for n in d['nodes']}
n=by['tc-k0-unpowered-1234']
if ' Step1383 MULTICERT:' not in n['observed']:
 n['observed']+=' Step1383 MULTICERT: L1249,29cards,namesunknown,449/1027known. Correctness PASS including284812-node binary hash replay. R0/R1/R2/R3 return13/15/16/16 of27 exposed sets, zero false accepts; freeze R2. At900s en1/en0/fi0/null/fi1 certify0/0/2/0/6 texts; Finnish returns1027/1027, truth S rank1; English none; null clean. Required1/3, optional-inclusive2/4. Mean propagated children1.719/1.210/722.501/1.209/756; English has zero scored branch expansions. En1 truth at depth1 rank41 on the unscored plateau. Two S-better en1_top7 texts differ in3/1positions and are legal ciphertext equivalents. Step1381 folded: probes preserve planted values; English0certificates, FI0 exact with2, repaired FI_a exact with5, null0;25% bank unavailable within scope.'
 n['limits']+=' Step1383 is exposed development, including different-law W4 calibration. An initial oracle-format scoring error and its technical en1 call are preserved/excluded; corrected R2 freeze predates every official call. No fresh handoff, Eye access, recovery-gate credit or family exclusion. Child-ranking counts and popped branching expansions are separate.'
n['next']='Owner-directed fair scheduling across equal-S first-row alternatives on en1, preserving frozen S, R2, legal certificates and the matched null.'
for label,path in [('MULTICERT1383 complete rows and frozen consensus','notes/MULTICERT_20261117.md'),('MULTICERT1383 scoring-counter audit','results/multicert_1383_20261117/SCORING_AUDIT.json'),('NOGOODBANK1381 folded handoff','notes/NOGOODBANK_20261117.md')]:
 if not any(e['path']==path for e in n['evidence']):n['evidence'].append(dict(label=label,path=path))
n=by['interpretation']
if ' Step1382 QRORB:' not in n['observed']:
 n['observed']+=' Step1382 QRORB: separate34-orb asset contains the standard URL plus seven remainder bits; the traced caller whitens one pixel without proven display. A fitted row-bank/fine-noise law reconstructs657072 RGB values but yields no extra readable payload or verified Eye link. The saved comment fails consistent repeated-line substitution.'
 n['limits']+=' QRORB is an offline asset/comment audit, not Eye decoding; generator identity and computed native aliases remain unresolved, with no new cipher SIGNAL or recovery credit.'
path='notes/QRORB_20261117.md'
if not any(e['path']==path for e in n.get('evidence',[])):n.setdefault('evidence',[]).append(dict(label='QRORB1382 folded handoff',path=path))
if not any(h['summary'].startswith('MULTICERT1383:') for h in d['history']):d['history'].insert(0,dict(date='2026-11-17',summary='MULTICERT1383: frozen R2 returns16/27 exposed calibration sets with no false accepts. Complete rows recover both Finnish texts exactly and neither English text in900s; required1/3, null clean, no fresh handoff. Finished1381/1382 handoffs folded; no Eye recovery credit.'))
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
p=root/'README.md';s=p.read_text().replace('**MULTICERT: 2/4 development plants return98%; null clean.**','**MULTICERT: 1/3 required plants recover; both Finnish texts exact; null clean.**').replace('2/4 at98%;null clean=True','1/3 required;2/4 with FI1;null clean')
s=s.replace('\n- [Full NOGOODBANK report](notes/NOGOODBANK_20261117.md): finished lane results folded into the ledger.\n','').replace('\n- [Full QRORB report](notes/QRORB_20261117.md): finished lane results folded into the ledger.\n','')
p.write_text(s)
