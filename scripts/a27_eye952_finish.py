#!/usr/bin/env python3
"""Final compact reporting, historical B3 recount, ledger and bulk manifest."""
from a27_eye952_common import *
setup()
from a27_eye947_recount import search_audit
from a27_eye947_gatecollect import collect_job
ORDER=['B3','L1','H2','T1','H3','B2']

def fold_pending():
 ledger=ROOT/'notes/IDEAS.md';content=ledger.read_text();rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  content+='\n\n'+p.read_text().rstrip()+'\n';rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)));p.unlink()
 ledger.write_text(content)
 old=read(R/'LEDGER_FOLD.json')if(R/'LEDGER_FOLD.json').exists()else dict(rows=[])
 old['rows']+=rows;old['original_limits_retained']=True;save(R/'LEDGER_FOLD.json',old)

def main():
 checkpoint('final_recount_report_before');t=time.monotonic();old=ROOT/'results/a27_eye_run_20261102';b=old/'generated';bg=collect_job('B3',b/'gate_B3');previous=read(old/'RECOUNT.json')
 for k in ['label','gate_pass','plant_passes','null_passes','grades','manifest_sha256','seal_sha256']:assert bg[k]==previous['gates']['B3'][k]
 bs={n:search_audit(b/'eye_B3'/f'{n}_SEARCH','B3')for n in ['NULL0','NULL1','NULL2','NULL3','PARENT']}
 assert bs==previous['eyes']['B3']['searches'];assert all(s['complete']and s['accepted_keys']==0 for s in bs.values())
 save(R/'RECOUNT_B3_HISTORICAL.json',dict(gate=bg,eye=previous['eyes']['B3']['result'],searches=bs,not_a_new_run=True))
 save(R/'LEGALITY_DEPTHS_B3.json',dict(searches={n:dict(maximum_aggregate_matched_counter=max(map(int,x['depths']),default=0),histogram=x['depths'])for n,x in bs.items()},historical947=True,per_body='UNAVAILABLE_FROM_FROZEN_COUNTERS'))
 rows=[dict(rule='B3',gate='A27_GATE_PASS',plant_correct=[1027]*4,gate_nulls=[0]*4,runner='RUNNER_VALIDATED',eye='EYE_EMPTY',eye_nulls=[0]*4,source_step=947)]
 for rule in ORDER[1:]:
  if(R/f'RECOUNT_{rule}.json').exists():
   x=read(R/f'RECOUNT_{rule}.json');gate=x['gate'];eye=x['eye']['result'];v=read(R/f'RUNNER_VALIDATION_{rule}.json')if(R/f'RUNNER_VALIDATION_{rule}.json').exists()else dict(label='NOT_RUN')
   row=dict(rule=rule,gate=gate['label'].replace('A27_GATE_FAIL','A27_GATE_FAILS')if gate['label']=='A27_GATE_FAIL'else gate['label'],plant_correct=[g['correct']for g in gate['grades']if g['kind']=='PLANT'],gate_nulls=[g['accepted_keys']for g in gate['grades']if g['kind']!='PLANT'],runner=v['label'],eye=eye['label'],eye_nulls=eye.get('null_counts'),source_step=952)
   failures=[]
   if gate['plant_passes']<3:failures.append('fewer than3/4 plants at1007/1027 correct')
   if any(g['accepted_keys']for g in gate['grades']if g['kind']!='PLANT'):failures.append('one or more gate nulls accepted a key')
   if any(not g['equivalence_certified']for g in gate['grades']if g['kind']=='PLANT'and g['accepted_keys']):failures.append('missing equivalence certification')
   row['failed_conditions']=failures
   save(R/f'GATE_VERDICT_{rule}.json',dict(rule=rule,label=row['gate'],failed_conditions=failures,plant_correct=row['plant_correct'],null_keys=row['gate_nulls'],collector_sha256=gate['collector_sha256']))
   save(R/f'FROZEN_COLLECTOR_{rule}.json',read(G/f'gate_{rule}/RESULT.json'))
   if(R/f'COST_{rule}.json').exists():row['cost']=read(R/f'COST_{rule}.json')
  else:row=dict(rule=rule,gate='DEFERRED_TO_LANE3',plant_correct=None,gate_nulls=None,runner='NOT_RUN',eye='NOT_AUTHORIZED',eye_nulls=None,source_step=952)
  rows.append(row)
 deferred=[x['rule']for x in rows if x['gate']=='DEFERRED_TO_LANE3'];incomplete=[x['rule']for x in rows if x['gate']in ['INCOMPLETE','BUILD_BLOCKED','FAILED_CONTROL']or x['eye']in['INCOMPLETE','NULL_BUILD_BLOCKED','NOT_RUN']and x['gate']=='A27_GATE_PASS']
 label='FAILED_CONTROL'if any(x['label']=='FAILED_CONTROL'for x in read(R/'PINS.json')['rows'])else'INCOMPLETE'if incomplete else'A27_PARTIAL'if deferred else'A27_SIX_DONE'
 candidates=[]
 for row in rows[1:]:
  p=G/f'eye_{row["rule"]}/ALERT_CANDIDATE.json'
  if p.exists():
   alert=read(p)
   for c in alert['candidates']:assert c['reading_verdict']in['readable English','word salad','gibberish'],'PLAIN_READING_REQUIRED'
   candidates.append(dict(rule=row['rule'],alert=alert))
 summary=dict(label=label,rows=rows,deferred_rules=deferred,incomplete_rules=incomplete,candidates=candidates,readable_eye_text=any(c['reading_verdict']=='readable English'for x in candidates for c in x['alert']['candidates']),machine_minutes=total_used()/60)
 save(R/'SUMMARY.json',summary);save(R/'RECOUNT.json',dict(summary_rows=rows,historical_B3='RECOUNT_B3_HISTORICAL.json',new_rules=[f'RECOUNT_{r}.json'for r in ORDER[1:]if(R/f'RECOUNT_{r}.json').exists()],independent_physical=True))
 lines=['# Remaining English A27 short-rule gates and Eye attempts — step952','',f'**{label}. '+('Accepted Eye texts are preserved below.**'if candidates else'No readable Eye text appeared.**'),'',f"Start {read(R/'START.json')['utc']}; lane1. Hard caps: four hours measured awake and230 numerical machine minutes, with20minutes reserved for closeout. This Mac never sleeps, so UTC elapsed is charged awake. At most two numerical gate workers; runner/search/collectors serial. CLOCK.jsonl and MACHINE.jsonl retain stage accounting.",'','|Rule|Gate|Plant correct /1027|Gate null keys|Runner|Eye label|Eye null keys|','|---|---|---|---|---|---|---|']
 for row in rows:lines.append('|'+ '|'.join(map(str,[row['rule'],row['gate'],row['plant_correct'],row['gate_nulls'],row['runner'],row['eye'],row['eye_nulls']]))+'|')
 for row in rows:
  if row.get('failed_conditions'):lines+=['',row['rule']+' failed: '+ '; '.join(row['failed_conditions'])+'.']
 lines+=['','B3 is independently recounted historical947 evidence, not a repeated Eye run. Each new rule uses the unchanged946 all/resume program followed by its separate unchanged collector, then947 synthetic validation and independent recount. All gate outputs seal before answers are opened. The gate requires at least3/4 plants with at least1007/1027 correct characters, exact ciphertext-equivalence certificates for any differences, every recovered key re-encrypting all messages, and all required nulls empty. B2 retains full-text v3; other rules use legality-only acceptance. Four gate books are shared across the non-B2 rules, so this is not independent source replication.','', 'PINS.json authenticates every package/config/engine/model/book and the947 runner/null-builder/adapter/collector pins. Historical936/941/942/946/947 sources and results remain read-only. New launchers redirect only owned storage and task accounting. The unchanged947 runner9000-used safeguard receives total_used-4800, giving this task its13800-second total cap; every individual search remains capped at900 seconds. No scientific setting, engine instrumentation, acceptance, tie, source or null seed was changed.','', 'Each attempted Eye rule first recovers both separately seeded947-contract stand-in parents exactly, and exhausts four certified nulls from each parent empty. These are engineering checks on the shared434/903 books, not additional owner-gate credit. Each passing rule then has its own EYE_RUN952_RULE.md and AUTHORIZATION_RULE.json committed and pushed before that rule may access the Eye packet. FREEZE_PUSHED_RULE.json records the commit. The933 framing drops onlyc0 in named order, retaining1027characters. A shared raw packet is read once after the first freeze; later rules authenticate it only after their own pushed freezes.','', 'All four actual-parent nulls certify before any fit: per-body histograms, fixed openings,36first-fork relations, all18discovered isomorph blocks under the common rich/injective bijection, protected mask/fixed positions and boundaries, and no adjacent doubles. Search order is four nulls then parent. One-shot sentinels forbid reruns. Every accepted key is independently physically decrypted and re-encrypted; a cap/missing partition is INCOMPLETE and earns no rejection credit. No scheduler request is written or submitted.','', 'Timing and admission decisions:','', '|Rule|Gate workers|All incl. first collect (min)|Separate collect (min)|Runner (min)|Eye (min)|Native extra charge (min)|Total machine (min)|','|---|---:|---:|---:|---:|---:|---:|---:|']
 for row in rows[1:]:
  if 'cost'in row:
   c=row['cost'];lines.append(f"|{row['rule']}|{c['workers']}|{c['gate_all_elapsed']/60:.3f}|{c['gate_collect_elapsed']/60:.3f}|{c['runner_elapsed']/60:.3f}|{c['eye_elapsed']/60:.3f}|{c['gate_native_extra']/60:.3f}|{c['machine_seconds']/60:.3f}|")
 lines+=['', 'Full coordinator elapsed is charged plus the sum of all native gate calls, deliberately charging overlap/waiting conservatively. PLAN_RULE.json uses the previous completed rule and frozen946relative rate, scales only the worker portion, and leaves collectors serial. Admission is reconsidered rule by rule; DEFERRED.json names the first budget boundary. Deferred rules have no generated gate or Eye authorization.','', 'Existing aggregate matched-character counters (not per-body longest prefixes):']
 for row in rows:
  dp=R/f'LEGALITY_DEPTHS_{row["rule"]}.json'
  if dp.exists():
   d=read(dp)['searches'];lines+=['',row['rule']+': '+', '.join(f"{n}={s['maximum_aggregate_matched_counter']}"for n,s in d.items())+'.']
 lines+=['', 'Per-body longest legal prefixes remain UNAVAILABLE_FROM_FROZEN_COUNTERS: partial942 may skip bodies awaiting bindings and aggregates matches across bodies. No instrumentation or new depth study was added. Empty searches settle only these exact rules/alphabet/framing/affine naming, with no model-wide exclusion or cipher SIGNAL.']
 if not candidates:lines+=['','No accepted Eye parent key or plaintext exists to report. Public synthetic prose is expected only in the recovery controls.']
 for x in candidates:
  for c in x['alert']['candidates']:lines+=['',x['rule']+' key '+json.dumps(c['key'],sort_keys=True)+'; '+c['reading_verdict']+'.','```','\n'.join(c['text']),'```']
 if(R/'RESUME.json').exists():
  interrupted=sum(json.loads(z)['seconds']for z in(R/'MACHINE.jsonl').read_text().splitlines()if json.loads(z)['stage'].endswith('_interrupted'))
  lines+=['',f'A loop restart terminated the first independent L1 collector and its controller. The completed5832-chunk gate search and its seal were preserved; no gate or Eye search was repeated. The stopped verification is charged {interrupted/60:.6f} machine minutes as a conservative full-elapsed upper bound through the restart audit because its exact termination time is unavailable. The unchanged collector alone was restarted. START.json and the original four-hour deadline remained unchanged; the later45-minute fallback was not activated. Per-rule machine totals include this interruption charge, while the separate-collector column shows the completed resumed call. RESUME.json and RESTART_CHECK.json preserve the receipts.']
 next_task=('Run and independently collect the frozen '+deferred[0]+' A27 gate in lane3, then validate its runner before one conditional Eye attempt.'if deferred else'Compare the remaining documented A27 naming/frame gaps without repeating the completed six-rule base-frame searches.')
 lines+=['', 'No AGENTS.md section was added. All task/temp/cache/bulk writes are repository-local. No private fixture, historical Eye answer, game/login/download requiring login, external research post, running long-job work directory, lane3clone, forbidden948/951path, scheduler request, unrelated process, system/power setting or event log was accessed. Public cached sources and authenticated libraries were copied read-only into952storage. All seeds are unchanged946/947contracts; no new seed outside952range is introduced.','', 'Exact commands and dependencies are in REPRODUCE.md. Generated bulk is ignored with a compact SHA/size manifest. Required artifact/map checks and final usage are in FINAL_CHECKS.json and CLOSE.json.','', 'NEXT: '+next_task]
 (ROOT/'notes/A27_EYE_RUN_REST_20261103.md').write_text('\n'.join(lines)+'\n')
 fold_pending();ledger=ROOT/'notes/IDEAS.md';content=ledger.read_text();intro='''<!-- step952 a27-rest -->
## Daily summary — November 3, 2026 (UTC), step952

We continued the frozen English recovery tests in order, using the measured cost of each finished rule to decide whether the next would fit.
Passing rules also had to recover two artificial messages and reject eight matching shuffled controls before they could be tried on the Eye messages.
Each permitted Eye attempt followed a separately published freeze and used four certified matching shuffled controls.
No readable Eye text appeared, and the report records the completed tests and any tests left deferred.
The next task is to finish the next deferred recovery test before considering its Eye attempt.

## Step952 — Remaining English short-rule gates and conditional Eye attempts

|Date / Tier / ID|Hypothesis and test|Result|Scope|
|---|---|---|---|
'''
 for row in rows[1:]:intro+=f"|2026-11-03 / Tier1 /952-{row['rule']}|Frozen946 whole-key A27 gate; passing rule uses two947stand-in parents, four nulls each, pushed freeze then one Eye run and four parent nulls.|{'NOTHING'if row['eye']=='EYE_EMPTY'else'UNCLEAR'} / {row['gate']}; plants {row['plant_correct']}; gate nulls {row['gate_nulls']}; {row['runner']}; {row['eye']}; Eye nulls {row['eye_nulls']}.|[Report](A27_EYE_RUN_REST_20261103.md); finite frozen base frame/affine naming only; B2retainsv3; no prose/family-exclusion claim.|\n"
 intro+='\n<!-- /step952 a27-rest -->\n\n';ledger.write_text(intro+content)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** Step952: {label}.

The remaining English A27 short-rule gates were handled one at a time under a four-hour awake and230-machine-minute limit. Each passing rule required two separate synthetic runner controls, eight empty matching nulls and its own successfully pushed freeze before one Eye attempt. Exact gate accuracies, Eye/null counts, costs and deferred scopes are in the [step952 report](notes/A27_EYE_RUN_REST_20261103.md) and [six-rule summary](results/a27_eye_run_952_20261103/SUMMARY.json); B3 remains independently recounted historical947evidence.

These results cover only the frozen rules, English alphabet, base framing and affine naming. No broad cipher family is excluded. [Ledger](notes/IDEAS.md), [research map](research-map.html).

NEXT: {next_task}
''')
 (R/'REPRODUCE.md').write_text('''# Step952 reproduction

Use Python3.12 with numpy and clang++17 on Apple Silicon. Set all BLAS/OpenMP thread counts to1; common.py does this. Only owned952paths are writable. Reproduction of synthetic stages must use a fresh copied952generated directory; one-shot Eye searches must never be rerun in this authorized campaign.

1. `python -B scripts/a27_eye952_pins.py` checks/copies public caches and frozen libraries.
2. Before each rule, `python -B scripts/a27_eye952_plan.py RULE` checks long-job status and measured budgets. Do not access long-job work directories.
3. `python -B scripts/a27_eye952_gate.py --rule RULE --mode all --resume --workers W` invokes946unchanged; `--mode collect --workers 1` explicitly repeats its independent collector.
4. `python -B scripts/a27_eye952_runner.py validate RULE` invokes947unchanged on its frozen seeds. No Eye input access.
5. `python -B scripts/a27_eye952_freeze.py RULE`; artifact check, commit/push protocol, record pushed SHA, then the unchanged947frame once and947eye once through952runner. Actual re-execution requires new owner authorization; reproduction commands do not grant it.
6. `python -B scripts/a27_eye952_recount.py RULE` audits sealed outputs; `python -B scripts/a27_eye952_finish.py` recounts947B3 and produces combined report/ledger/bulk manifest. Finish is a one-time ledger writer.

`a27_eye952_control.py RULE` coordinates these stages and rule-by-rule admission. `after-all` is used only to attach after the separately launched first all-mode command. No scientific configuration changes; all seeds remain byte-frozen946/947contracts. Generated FILE_MANIFEST.json contains every952bulk file SHA/size and is itself pinned by GENERATED_MANIFEST.json.
''')
 files=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='FILE_MANIFEST.json'];save(G/'FILE_MANIFEST.json',dict(files=files));save(R/'GENERATED_MANIFEST.json',dict(files=len(files),full_manifest=str((G/'FILE_MANIFEST.json').relative_to(ROOT)),manifest_sha256=sha(G/'FILE_MANIFEST.json'),ignored=True,total_bytes=sum(x['bytes']for x in files),regeneration='REPRODUCE.md'))
 charge('final_recount_report',time.monotonic()-t);checkpoint('final_recount_report_after',label=label)
if __name__=='__main__':main()
