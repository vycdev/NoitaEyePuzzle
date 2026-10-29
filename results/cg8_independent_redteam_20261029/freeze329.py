#!/usr/bin/env python3
import sys,json,hashlib,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import runner329 as R
R.clock('pre-freeze');P=R.P;root=R.ROOT; io=json.loads((R.G/'final_pilot_packets.jsonl.IO.json').read_text()); old=json.loads((root/'results/marathon20_mergeable_decks_20261029/INPUT_CLOSURE.json').read_text());oldmap={x['path'].replace('/Users/vycdev/code/NoitaEyePuzzle-lane4/',str(root)+'/'):x for x in old['files']};pins=[]
for raw in io:
 p=Path(raw)
 if p.is_relative_to(P):continue
 assert raw in oldmap,raw
 b=p.read_bytes();x=oldmap[raw];assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],raw
 pins.append(R.digest(p))
assert len(pins)>=40
ids=json.loads((root/'results/marathon20_mergeable_decks_20261029/SCREEN_PROTOCOL.json').read_text())['trials'];assert len(ids)==len(set(ids))==16
code=['toy329.py','test_toy329.py','source329.cjs','tc109.cjs','export329.cjs','measure329.py','runner329.py','rehearsal329.py','fixtures329.py']
seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'fixed-cohort rerun only; exposed source note/headlines, developmental toy previously run','group_ids':ids,'arms':['LF4','K0','CG8'],'nulls':'one 304 matched block null per arm and group','toy':'uniform common letters for equal blocks, ordered distinct letters for mismatch blocks; exact pair-state integer transfer; separate 4 unequal + 13 common endpoint','schema':'packet jsonl, score jsonl, complete report JSON, per-tick physical witnesses; 96 packet rows in 16 shared groups','comparison':'every common cell/item/count plus run witnesses against sealed predecessor after report seal; exact integer equality and float tolerance 1e-9 absolute/relative; compare packets S/pt/key/H and null S semantically after manifest authentication; chronology discrepancies disclosed','code_pins':[R.digest(P/x) for x in code],'dependency_pins':pins,'pilot':R.digest(P/'PILOT.json'),'rehearsal':R.digest(P/'REHEARSAL.json'),'fixtures':R.digest(P/'FIXTURES.json'),'historical_packet_allowlist':['generated/screen_jobs.json','generated/screen_packets.jsonl'],'historical_outcome_allowlist':['TOY_PROBABILITIES.json','SCREEN.json','RUN_WITNESSES.json','KILL_GATE_CORRECTED.json','COVARIANCE_CORRECTED.json'],'forbidden':'No Eye input, no 327/328 output, no private fixture, no family inference, no recovery gate credit.'}
R.write(P/'FREEZE.json',seal);R.clock('freeze checkpoint');print('PASS dependency pins',len(pins),'groups',len(ids))
