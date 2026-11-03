#!/usr/bin/env python3
"""Synthetic-only stage3 authorization freeze. Does not open any Eye bytes."""
from a27_eye947_common import *
from a27_eye947_recount import gate_audit

def main():
 checkpoint('stage3_freeze_before');assert not(R/'RAW_READ_STARTED.json').exists()and not(G/'EYE_INPUT.json').exists(),'SYNTHETIC_ONLY_FREEZE';started=time.monotonic();selected=read(R/'PILOT_RATE.json')['selected_rules'];rows=[];authorized=[]
 for r in ['B3','L1','H2','T1','H3','B2']:
  if r not in selected:rows.append(dict(rule=r,gate='DEFERRED_TO_LANE3',runner='NOT_RUN',authorized=False));continue
  gate=gate_audit(r);save(R/f'GATE_COLLECTOR_{r}.json',gate)
  if(G/f'gate_{r}/RESULT.json').exists():save(R/f'FROZEN_COLLECTOR_{r}.json',read(G/f'gate_{r}/RESULT.json'))
  if(G/f'gate_{r}/ALL_OUTPUTS_SEALED.json').exists():save(R/f'GATE_OUTPUT_SEAL_{r}.json',read(G/f'gate_{r}/ALL_OUTPUTS_SEALED.json'))
  v=read(R/f'RUNNER_VALIDATION_{r}.json')if(R/f'RUNNER_VALIDATION_{r}.json').exists()else dict(label='NOT_RUN')
  cap_pass=(R/'CAP_CONTROL.json').exists()and read(R/'CAP_CONTROL.json')['label']=='PASS'
  ok=gate['gate_pass']and v['label']=='RUNNER_VALIDATED'and cap_pass
  if ok:authorized.append(r)
  failures=[]
  if gate['plant_passes']<3:failures.append('plant accuracy')
  if any(not g['equivalence_certified']for g in gate['grades']if g['kind']=='PLANT'and g['accepted_keys']):failures.append('equivalence certificate')
  if any(g['accepted_keys']for g in gate['grades']if g['kind']!='PLANT'):failures.append('null accepted')
  rows.append(dict(rule=r,gate='A27_GATE_FAILS'if gate['label']=='A27_GATE_FAIL'else gate['label'],failed_conditions=failures,runner=v['label'],authorized=ok,collector_sha256=sha(R/f'GATE_COLLECTOR_{r}.json'),manifest_sha256=gate['manifest_sha256'],seal_sha256=gate['seal_sha256'],plant_correct=[g['correct']for g in gate['grades']if g['kind']=='PLANT'],null_keys=[g['accepted_keys']for g in gate['grades']if g['kind']!='PLANT']))
 save(R/'GATE_VERDICTS.json',dict(rows=rows))
 from a27_eye947_eye import SEEDS
 files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('a27_eye947_*'))if p.is_file()}
 files.update({str((R/name).relative_to(ROOT)):sha(R/name)for name in ['PINS.json','PILOT_RATE.json','STANDIN_PLAN.json','NULL_BUILD.json','COUNT_CONTROLS.json','ACCESS_BARRIER.json','ADAPTER_SOURCE_PINS.json','PILOT_RATE_INITIAL.json','STAGE1_BUDGET_REPLAN.json','GATE_DOCUMENT_PINS.json','CAP_CONTROL.json']if(R/name).exists()})
 for row in rows:
  if row['authorized']:
   r=row['rule']
   for n in [f'GATE_COLLECTOR_{r}.json',f'GATE_OUTPUT_SEAL_{r}.json',f'FROZEN_COLLECTOR_{r}.json',f'RUNNER_VALIDATION_{r}.json']:files[str((R/n).relative_to(ROOT))]=sha(R/n)
 save(R/'AUTHORIZATION.json',dict(authorized_rules=authorized,rows=rows,files=files,null_seeds=SEEDS,full_key_space='27^6*82*83 nominal keys',partition='729 keyword[0:2] partitions; no supplied symbols',frame='OPENINGS_ONLY; drop c0; original c1 onward',lengths=[98,102,117,101,136,123,118,119,113],search_cap_seconds=900,numerical_workers=1,before_any_eye_access=True))
 lines=['# Step947 frozen conditional A27 Eye authorization','', 'This freeze is synthetic-only and must be committed and successfully pushed before the one raw read. The owner/orchestrator947 direction conditionally authorizes one Eye run for each independently passing gate with a validated runner. No raw Eye ciphertext or data/derived/messages.json has been read or hashed in stages0–3.','', '|Rule|Gate|Runner|Plants correct /1027|Null admitted keys|Authorized|','|---|---|---|---|---|---|']
 for row in rows:lines.append('|'+ '|'.join(map(str,[row['rule'],row['gate'],row['runner'],row.get('plant_correct','—'),row.get('null_keys','—'),row['authorized']]))+'|')
 lines+=['','Authorized rules: '+(', '.join(authorized)or'NONE')+'.','', 'The exact runner, null builder, independent recount, source kernel, validation/collector seals and all package/GATE/config pins are committed in AUTHORIZATION.json and its linked receipts. The runner verifies the pushed protocol commit and re-collects the gate before the parent fit. PINS.json retains every946 GATE SHA.','', 'Alphabet abcdefghijklmnopqrstuvwxyz plus SPACE; full unknown27^6*82*83 nominal key space; integer946 engine unchanged. All729 keyword[0:2] partitions exhaust; LEGALITY acceptance for T1/H2/B3/L1/H3 and unchanged full-text v3 for B2. Ties maximize native four-gram score then lexicographic keyword/multiplier/offset; legality-only scores are zero. No cribs or threshold changes.','', 'Frame copied from933: exact named order east1,west1,east2,west2,east3,west3,east4,west4,east5; drop original c0 and retain c1 onward; lengths98/102/117/101/136/123/118/119/113. One raw read must match published SHA b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08. Cache is then authenticated by its committed access receipt.','', 'Four frozen parent-null seeds per rule:']
 for r,seeds in SEEDS.items():lines.append(f'- {r}: {seeds}')
 lines+=['', 'Null law is byte-identical904/759/discover881 copied from942 into owned sources. Certify all four before fitting: exact nine per-body histograms, fixed opening values and all36first-fork relations, every discovered isomorph block under a common injective/rich bijection, marked/fixed positions and block boundaries, and no adjacent doubles. The actual parent must have exactly18discovered blocks; stand-ins certify all discovered blocks without requiring18. Construction failure ends NULL_BUILD_BLOCKED, with no fit or seed redraw.','', 'Search four nulls then parent, one numerical worker,900machine seconds total per search including label preparation, all729partitions, atomic chunk seals and at most30-second search heartbeats. This task cap is stricter than the historical1200-second chunk watchdog and24/48-hour total caps; any cap/missing chunk is INCOMPLETE, never rejection. No Eye search reruns or changed settings. A capped job only yields a results-only REQUEST_DRAFT, never a scheduler submission.','', 'EYE_EMPTY requires all five searches complete with zero accepted keys. EYE_CANDIDATE requires an accepted parent key independently decrypting/re-encrypting all1027characters plus four empty nulls; exact key/full text/features and hashes are preserved and receive a plain reading verdict. NULL_ACCEPTS takes precedence for any accepted null and prevents parent fitting. INCOMPLETE retains all outputs without exclusion credit. Legality/v3 is not proof of prose; no label declares a solved puzzle.','', 'Existing engine counters are preserved without a new search. partial942(allbodies=true) can skip blocked bodies and aggregates matched characters across bodies. The frozen histogram cannot identify longest legal prefixes per body; these requested diagnostics are UNAVAILABLE_FROM_FROZEN_COUNTERS. Adding instrumentation would violate the frozen-engine/no-new-study restriction, so only the aggregate maximum and histogram will be reported.','', 'No new owner-gate credit attaches to the two-parent runner validation. No private fixture, historical Eye answer or running-job directory is read; all writes are owned947paths. All settings are frozen before actual access.']
 (R/'EYE_RUN947.md').write_text('\n'.join(lines)+'\n');charge('stage3_freeze_audit',time.monotonic()-started);checkpoint('stage3_freeze_prepared',authorized_rules=authorized)
if __name__=='__main__':main()
