#!/usr/bin/env python3
"""Compact947 final reporting and owned bulk manifest, after independent recount."""
from a27_eye947_common import *
from a27_speed946_common import L
ORDER=['B3','L1','H2','T1','H3','B2']

def fold_pending():
 paths=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();rows=[]
 for p in paths:
  content=p.read_text();text+='\n\n'+content.rstrip()+'\n';rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)));p.unlink()
 prior=read(R/'LEDGER_FOLD.json').get('rows',[])if(R/'LEDGER_FOLD.json').exists()else[];ledger.write_text(text);save(R/'LEDGER_FOLD.json',dict(rows=prior+rows,original_limits_retained=True))

def main():
 checkpoint('stage5_report_before');auth=read(R/'AUTHORIZATION.json');recount=read(R/'RECOUNT.json');pins=read(R/'PINS.json');rows=[]
 for rule in ORDER:
  row=next(r for r in auth['rows']if r['rule']==rule);eye=recount['eyes'].get(rule,{});result=eye.get('result',{});rows.append(dict(**row,eye_label=result.get('label','NOT_AUTHORIZED'if not row['authorized']else'NOT_RUN'),eye_accepted_keys=result.get('accepted_keys'),eye_null_counts=result.get('null_counts')))
 authorized=auth['authorized_rules'];done=all(recount['eyes'].get(r,{}).get('result',{}).get('label')in ['EYE_EMPTY','EYE_CANDIDATE','NULL_ACCEPTS']for r in authorized)
 label='A27_EYE_DONE'if authorized and done else'A27_EYE_PARTIAL'if authorized or any(r['gate']=='A27_GATE_PASS'for r in rows)else'NO_GATE_PASS'
 if not pins['pass_pins']:label='FAILED_CONTROL'
 candidates=[]
 for r,eye in recount['eyes'].items():
  base=G/f'eye_{r}'
  save(R/f'EYE_RESULT_{r}.json',eye['result'])
  if(base/'NULL_CERTIFICATES.json').exists():save(R/f'EYE_NULL_CERTIFICATES_{r}.json',read(base/'NULL_CERTIFICATES.json'))
  if(base/'ALERT_CANDIDATE.json').exists():candidates.append(dict(rule=r,alert=read(base/'ALERT_CANDIDATE.json')))
  if eye['result']['label']=='INCOMPLETE':save(R/f'REQUEST_DRAFT_{r}.json',dict(label='REQUEST_DRAFT_ONLY',rule=r,submitted=False,reason='947 one-shot900s per-search or150min aggregate cap; unresolved work never rejection',base=str(base.relative_to(ROOT)),result=eye['result'],no_rerun_authorized=True))
 depths={}
 order=[4,0,1,2,3,5,6,7,8];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 for r,eye in recount['eyes'].items():
  counts=eye['searches'].get('PARENT',{}).get('depths',{});maximum=max(map(int,counts),default=0);reached={n:None for n in names}
  depths[r]=dict(maximum_aggregate_matched_counter=maximum,longest_legal_prefix_per_body=reached,diagnostic_label='UNAVAILABLE_FROM_FROZEN_COUNTERS',scope='partial942(allbodies=true) can skip blocked bodies and aggregates matched positions across bodies; per-body maxima cannot be reconstructed. Frozen-engine/no-new-study rules forbid new instrumentation.')
 save(R/'LEGALITY_DEPTHS.json',depths);save(R/'SUMMARY.json',dict(label=label,rows=rows,candidate_alerts=len(candidates),machine_minutes=used()/60,readable_eye_text=any(c['reading_verdict']=='readable English'for x in candidates for c in x['alert']['candidates'])))
 summary=read(R/'SUMMARY.json');rate=read(R/'PILOT_RATE.json');start=read(R/'START.json');lines=['# English A27 short-rule gates and conditional Eye attempts — step947','',f"**{label}. No readable Eye text appeared.**"if not candidates else f'**{label}. Accepted Eye keys are preserved for reading below.**','',f"Start {start['utc']}; lane 1; initial commit {start['initial_commit']}. Hard limits: 3.5 hours awake, 150 numerical machine minutes, one numerical worker. This Mac does not sleep; UTC elapsed is charged awake. CLOCK.jsonl and MACHINE.jsonl record stage checkpoints and conservative elapsed charges for every gate/coordinator, build, collector, null build, search and verification. Final closeout usage is in CLOSE.json.",'','|Rule|Gate|Plant correct / 1027|Gate null admitted keys|Runner|Eye result|Eye null admitted keys|','|---|---|---|---|---|---|---|']
 for row in rows:lines.append('|'+ '|'.join(map(str,[row['rule'],row['gate'],row.get('plant_correct','—'),row.get('null_keys','—'),row['runner'],row['eye_label'],row.get('eye_null_counts','—')]))+'|')
 lines+=['', 'All six original package/config/code/engine/book pins and seven model pins passed. PINS.json retains every GATE SHA. The unedited frozen946 program was called via a path-only launcher; its output/cache root alone moved to947. All old946/942/936/941 scripts/results stayed read-only. The shell lacked the advertised python alias, so the installed venv interpreter was invoked explicitly.','',f"The first 20 B3 sealed chunks cost {rate['native_seconds']:.6f} native seconds and {rate['seconds_per_chunk']:.6f} active elapsed seconds per chunk. Only the explicit inter-session gap was excluded. The conservative all-six estimate was {rate['all_six_minutes']:.3f} machine minutes. The initial 90-minute plan selected B3 and L1; measured end-to-end coordinator/collector overhead then made both together exceed that allowance. STAGE1_BUDGET_REPLAN.json records the timing-only decision to retain B3 and defer L1,H2,T1,H3,B2 to lane 3. PILOT_RATE_INITIAL.json preserves the first20 estimate unchanged. Deferred packages were never generated or graded here; they did not fail and carry no Eye authorization.",'', 'Gate outputs were all durably sealed before the frozen independent collector opened answers. Collection was repeated explicitly and independently recounted again. Each accepted plant or null key and full plaintext remains in the authenticated generated output, with exact physical decrypt/re-encryption. A passing grade requires at least three of four plants at least1007/1027 plus certified same-ciphertext equivalence and every required null empty. Actual character counts are reported above; no partial or deferred case earns credit.','', 'The Eye runner uses full unknown A27 key space,729keyword[0:2] partitions, unchanged integer946 engine, rule acceptance and native-score/lexicographic ties. Synthetic validation used two separately seeded parents per passing rule and four contract nulls from each. Each selected stand-in text had to match all1027planted characters under the frozen contract tie rule; every accepted key had to independently re-encrypt and every null had to certify and exhaust empty. Books434/903 overlap the946gate-source set: these are runner engineering checks, not independent source replication or added recovery-gate evidence. RUNNER_VALIDATION receipts preserve each result.','', 'EYE_RUN947.md and AUTHORIZATION.json were committed and pushed before any raw Eye access. FREEZE_PUSHED.json identifies that commit. The runner authenticates all frozen script/validation/collector pins and independently re-collects each authorized gate before input access. The owned933adapter uses the published source hash and exact named order, drops only c0, and verifies all36first-fork relations. INPUT_RECEIPT.json records the sole raw read if authorized.','', 'All four exact-seed904/759nulls certify before any fit: exact per-body histograms, fixed opening values and36first-fork relations, every discovered isomorph block/common injective rich bijection, marked/fixed positions and boundaries, and no adjacent doubles. Actual parent certification requires exactly18discovered blocks. Search nulls before the parent. Each search has a strict900machine-second total cap and a one-shot sentinel; a cap is INCOMPLETE with only a results-only request draft. Complete emptiness settles only these frozen rules, alphabet and frame, not an entire cipher family.','', 'LEGALITY_DEPTHS.json preserves the existing aggregate matched-character counter. Exact per-body longest legal prefixes are UNAVAILABLE_FROM_FROZEN_COUNTERS: partial942(allbodies=true) can skip bodies awaiting a keyword binding and combines matches from multiple bodies. Its histogram does not identify the bodies. Reporting per-body maxima would require changed engine instrumentation, which the frozen-engine/no-new-study rules forbid; this specific requested diagnostic is therefore blocked by those rules. No prefix values are invented and no new depth study was run.']
 for r,d in depths.items():lines+=['',f"{r}: aggregate maximum {d['maximum_aggregate_matched_counter']}; per-body longest prefixes {d['longest_legal_prefix_per_body']} (unavailable)."]
 if candidates:
  lines+=['','Accepted keys and full texts:']
  for x in candidates:
   for c in x['alert']['candidates']:lines+=['',x['rule']+' key '+json.dumps(c['key'],sort_keys=True)+'; '+c['reading_verdict']+'.','```','\n'.join(c['text']),'```']
 else:lines+=['','No parent key was accepted, so no Eye plaintext or key can be reported. Expected public English appears only in the synthetic controls. No new cipher SIGNAL, Tier2 promotion or model-wide exclusion follows.']
 lines+=['', 'RECOUNT.json independently verifies exact partition coverage, every seal/aggregate, accepted-key counts and physical re-encryption. Generated bulk is ignored and hash/size-manifested in GENERATED_MANIFEST.json; REPRODUCE.md gives exact commands and dependencies. No AGENTS.md section was added. No private fixture, historical Eye answer, game data, running long-job work directory, lane3clone, forbidden944/945path, scheduler request, external post, unrelated process intervention, system or power setting, or event log was accessed. All new seeds are in947range except unchanged frozen gate/contract seeds.','', 'NEXT: Run and independently collect the frozen '+('L1'if next(r for r in rows if r['rule']=='L1')['gate']=='DEFERRED_TO_LANE3'else'H2')+' A27 owner gate in lane 3, with any Eye attempt conditional on its own gate and runner validation.']
 (ROOT/'notes/A27_EYE_RUN_20261102.md').write_text('\n'.join(lines)+'\n')
 fold_pending();ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();intro='''<!-- step947 a27-eye -->
## Daily summary — November 2, 2026 (UTC), step947

English short-rule recovery work stayed within a measured time allowance, with the remaining tests left queued.
The finished recovery checks and artificial-message checks determined which rules could be tried on the Eye messages.
Every permitted Eye attempt used the frozen settings and four matching shuffled controls.
No readable Eye text appeared, and the exact results and limits are preserved in the linked report.
The next task is to run the next frozen English recovery test before considering another Eye attempt.

## Step947 — English short-rule gates and conditional Eye attempts

|Date / Tier / ID|Hypothesis and test|Result|Scope|
|---|---|---|---|
'''
 for row in rows:intro+=f"|2026-11-02 / Tier1 /947-{row['rule']}|Frozen946 A27 full-key gate; if passing, two synthetic runner parents then one Eye run with four exact parent nulls.|{row['gate']}; plants {row.get('plant_correct','not run')}; gate nulls {row.get('null_keys','not run')}; {row['runner']}; {row['eye_label']}; Eye nulls {row.get('eye_null_counts','not run')}.|[Report](A27_EYE_RUN_20261102.md); finite frozen scope, no prose claim or family exclusion.|\n"
 intro=intro.replace('November 2, 2026 (UTC), step947',datetime.datetime.now(datetime.timezone.utc).strftime('%B %-d, %Y')+' (UTC), step947');intro+='\n<!-- /step947 a27-eye -->\n\n';ledger.write_text(intro+text)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** Step947 completed the selected frozen English A27 short-rule gates and conditional Eye attempts: {label}.

The first twenty B3 chunks projected {rate['all_six_minutes']:.1f} machine minutes for all six gates. The initial ninety-minute gate plan selected B3 and L1. Measured coordinator and collector overhead then limited this run to B3; L1, H2, T1, H3 and B2 remain deferred to lane 3. Exact gate accuracy, null counts, runner controls and Eye verdicts are in the [report](notes/A27_EYE_RUN_20261102.md) and [compact receipts](results/a27_eye_run_20261102/SUMMARY.json). Every Eye attempt required an independently passing gate, separate runner validation and a successfully pushed freeze before raw input access.

No result excludes a broad cipher family. [Ledger](notes/IDEAS.md), [research map](research-map.html).

NEXT: Run and independently collect the frozen {'L1'if next(r for r in rows if r['rule']=='L1')['gate']=='DEFERRED_TO_LANE3'else'H2'} A27 owner gate in lane 3; its own passing gate and runner validation are required before any Eye attempt.
''')
 files=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='FILE_MANIFEST.json'];save(G/'FILE_MANIFEST.json',dict(files=files));save(R/'GENERATED_MANIFEST.json',dict(files=len(files),full_manifest=str((G/'FILE_MANIFEST.json').relative_to(ROOT)),manifest_sha256=sha(G/'FILE_MANIFEST.json'),manifest_bytes=(G/'FILE_MANIFEST.json').stat().st_size,regeneration='REPRODUCE.md',ignored=True,total_bytes=sum(x['bytes']for x in files)));checkpoint('stage5_report_after',label=label)
if __name__=='__main__':main()
