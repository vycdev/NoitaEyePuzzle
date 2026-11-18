"""Compact BANKREBUILD receipts and owner-lane pending rows; no shared ledgers."""
from rb1388_run import *

def sealcap():
 # Use only after the Stage1 tool session has returned and all task children ended.
 assert not (R/'STAGE1.json').exists()
 assert list(R.glob('POOL_CAPPED_*.json')) or awake()>=read(R/'STAGE1_BEGIN.json')['deadline_awake']-2
 remaining=[pid for pid in ownpids() if rss(pid)>0];assert not remaining,('OWN_CHILDREN_STILL_RESIDENT',remaining)
 checkpoint('STAGE1',status='OUTPUTS_SEALED',stopped_for='Frozen remaining restart or decode cannot fit190-minute stage cap',launched=[t for t in TAGS if (R/('BANK_'+t+'.json')).exists()],cases=[read(R/('CASE_'+t+'.json')) if (R/('CASE_'+t+'.json')).exists() else dict(tag=t,status='INCOMPLETE_TIME_LIMIT') for t in TAGS],partial_pools=[pin(p) for p in sorted(R.glob('POOL_CAPPED_*.json'))],no_further_solver_calls=True)

def summarize():
 began=clock('CLOSE_BEGIN');data=read(R/'GRADES.json');rows=data['rows'];by={r['tag']:r for r in rows}
 trigger=all(by[t].get('pass98') for t in ('EN_b','FI_c','EN_c')) and by['gate_null'].get('null_clean')
 if trigger:
  checkpoint('STAGE2_TRIGGER',status='REQUIRED',condition=True)
  raise RuntimeError('STAGE2_HANDOFF_REQUIRED_BEFORE_CLOSE')
 checkpoint('STAGE2',status='NOT_TRIGGERED',handoff_written=False,worker_hours_estimate=None,reason='Requires EN_b,FI_c,EN_c all returned>=98% and a clean gate_null',conditions={t:by[t].get('pass98') for t in ('EN_b','FI_c','EN_c')},null_clean=by['gate_null'].get('null_clean'),smoke_run=False,no_long_job_requested=True)
 missing=[];audit=[]
 for pid in sorted(ownpids()):
  value=rss(pid);audit.append(dict(pid=pid,resident_bytes=value))
  if value:missing.append(pid)
 assert not missing,('OWN_CHILDREN_STILL_RESIDENT',missing)
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not p.is_relative_to(G/'cache')]
 checkpoint('BULK_MANIFEST',files=files,total_bytes=sum(p['bytes'] for p in files),reuse='Keep generated/rb1388 in this clone. Every final/prefix bank, row-seed pool, pool output and certificate stream stays here; no long-job copy owns these files.')
 completed=[r for r in rows if r.get('certificates') is not None and r['tag']!='gate_null'];passed=[r for r in completed if r.get('pass98')];readable=any(r.get('readable_certificates_under_frozen_floor',0)>0 for r in rows if r['tag']!='gate_null')
 builder={t:by[t].get('builder_worker_seconds',sum(read(p)['seconds'] for p in R.glob('POOL_'+t+'_*.json'))) for t in TAGS}
 null=by['gate_null'].get('null_clean');nullword='clean' if null is True else 'FAILED' if null is False else 'unmeasured (time cap)'
 def num(v):return '—' if v is None else str(v)
 table=['|Case|New /1372 coverage|Repair|Certs; best/worst|Return correct|Diagnosis|','|---|---|---|---|---|---|']
 for t in TAGS:
  r=by[t];rr=r.get('repair') or {};repair=','.join(map(str,rr.get('repair_set',[]))) or ('not needed' if rr.get('status')=='NOT_NEEDED' else '—');cov=f"{num(r.get('bank_coverage'))}/{num(r.get('old1372_coverage'))}";ct=num(r.get('certificates'))
  table.append(f"|{t}|{cov}|{repair}|{ct}; {num(r.get('best_correct'))}/{num(r.get('worst_correct'))}|{num(r.get('returned_correct'))}|{r.get('diagnosis','Time cap')}|")
 headline=(f'Readable synthetic candidates appeared; {len(passed)}/{len(completed)} completed rebuilt-bank plant decodes returned>=98%.' if readable else f'No readable text returned from {len(completed)} completed rebuilt-bank plant decodes.')+f' The null is {nullword}. No fresh handoff was triggered.'
 seconds=clock('REPORT_NUMBERS');workertext='; '.join(f'{t} {builder[t]:.1f}s' for t in TAGS if builder[t]) or 'none'
 tracking=f'2026-11-17 | 1388 | frozen1358 builder +1376 repair +1381 probing +1385 frequency A +R2 | L1249, names unknown, 29 cards | 3/8 | dev {len(passed)}/{len(completed)} completed plant decodes >=98% on rebuilt builder-made banks; remaining cases time-limited; null {nullword} | 1,200 s per decode | builder worker-seconds: {workertext}'
 text=f'''# BANKREBUILD — step 1388, lane 2

**{headline}** This is opened development evidence; no Eye input, fresh-gate, model-exclusion or owner-gate credit.

Stage 0 passed: five answer-free packet pins; exact EN_a expansion replay (`dcc5a545…`); 18 known-key message round trips /2,054 characters across all nine lengths in both languages; seven-card repair/probing/frequency decoding equals 102,966-key brute force (15 texts/15 keys); saved1378 R2 selections reproduce1,022 English and1,027 Finnish by identical returned-text hashes and order4 scores. The saved1378 framing has449 supplied positions, versus BANK2's385; a replay adapter mismatch and a missing extracted constant were corrected before any rebuild. The later independent row-universe check matches frozen1376 exactly, including row order, and the toy's complete legal sets.

**R2 was selected before rebuilding:** zero false accepts on1385's four saved sets; returns EN_a1,014, FI01,027, EN1/K231,027; null abstains. R2 retains its frozen top20 consensus/medoid,2% cluster diameter and−2.46 order4 floor.

{chr(10).join(table)}

Coverage counts all27 rows, including fixed identity; exact per-letter raw unions after every restart and expanded unions are in the grade receipts. Bank and decoder outputs were sealed before any new-case answer was opened. Every returned residual is accompanied by a legal alternative key and independent all-nine exact re-encryption; full certificate accuracy ranges and replay counts are recorded, rather than inferred from a top1000 sample.

Builder worker-seconds, including all six prefix expansions: **{workertext}**. Each complete builder uses the original six1,200/1,200/1,200/600/600/600-second inclusive restarts and unchanged two-step expansion. Completed per-call budgets and queue time are distinct. One-letter repair uses27×60s only after root UNSAT; the added pair menu is capped900s and marked CAPPED. Probing has1,200 worker-seconds; frequency decoding has1,200s, nogoods off. Shared numerical slots enforce two one-thread workers. A scheduling-only controller migration retained every completed restart and charged the interrupted probe lifetime; completed sound snapshots were reused. The sandbox had rejected an earlier priority pause; no unrelated process was changed.

Stage2 requires all three specified plants and a clean null; the condition failed, so no freeze, handoff, fresh works, smoke job, cost estimate or long-job request was produced. The exact time-limited stage/case statuses are in [GRADES](../results/bankrebuild_1388_20261117/GRADES.json). Retained banks, pools, bytes and SHA256 are in [BULK_MANIFEST](../results/bankrebuild_1388_20261117/BULK_MANIFEST.json); bulk remains ignored under `generated/rb1388`, outside any disposable job copy.

Start **{START_UTC}**; report checkpoint **{seconds:.1f}/14,400 awake seconds**, `CLOCK_UPTIME_RAW`; initial free disk82.02GiB,6GiB launch floor. Stage1 retains its190-minute ceiling, including a five-minute grading reserve. Input reads in other clones were limited to the five required lane3 packets and the expressly required saved1378 en0/fi0 certificates plus their corresponding framing; no1378 answer file was read. No protected input, unopened plant, game, account, external research post, shared ledger or other clone was changed. Only own task helpers ran; no resident task child remains at this checkpoint.

Tracked number: **{tracking}**.
'''
 (ROOT/'notes/BANKREBUILD_20261117.md').write_text(text)
 summary=f'Rebuilt frozen1358 development banks and tested the prescribed repair, probing, frequency-order and R2 pipeline; {len(passed)}/{len(completed)} completed plant decodes returned at least98%, with null {nullword}. R2 passed the required saved-set regrades, all reusable banks and pools remain in lane2, and time-limited cases earn no gate credit.'
 tabletracking=tracking.replace('|','\\|')
 pending=f'''{summary}

|Date|Step|Hypothesis / expected observation / test|Tier1 result|Tracked number|
|---|---|---|---|---|
|2026-11-17|1388|Frozen builder-made replacement banks plus input-only repair, probing and frequency order should preserve >=98% R2 returns; test opened1372 cases in fixed order with a matched null.|UNCLEAR — development only; see [report](../BANKREBUILD_20261117.md).|{tabletracking}|
'''
 (ROOT/'notes/pending/step1388_IDEAS_ROWS.md').write_text(pending)
 children=[json.loads(v) for v in (R/'CHILDREN.jsonl').read_text().splitlines()];launch=[v for v in children if v.get('event')=='launch'];reap=[v for v in children if v.get('event')=='reap']
 checkpoint('CLOSE',status='RESEARCH_FINISHED',readable_text_appeared=readable,readable_text_returned=any(r.get('returned') for r in completed),completed_plants=len(completed),plants98=len(passed),null_clean=null,recorded_launches=len(launch),recorded_reaps=len(reap),resident_children=missing,pid_audit=audit,stage2_handoff_written=False,worker_seconds_builder=builder,tracking=tracking,source_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('rb1388_*'))],notes=pin(ROOT/'notes/BANKREBUILD_20261117.md'),pending=pin(ROOT/'notes/pending/step1388_IDEAS_ROWS.md'))
 write(R/'REPRODUCE.json',dict(interpreter=PY,commands=[f'{PY} -B scripts/rb1388_run.py init',f'{PY} -B scripts/rb1388_run.py stage0',f'{PY} -B scripts/rb1388_run.py pools EN_b',f'{PY} -B scripts/rb1388_pipeline.py stage1',f'{PY} -B scripts/rb1388_grade.py all',f'{PY} -B scripts/rb1388_close.py summarize'],clean_task_paths_required=True,existing_bulk='Preserve this clone generated/rb1388. Existing timed outputs are not disposable and should not be rerun merely for byte equality.',frozen_builder=pin(ROOT/'results/bank2_1358_20261117/FRESH_HANDOFF.json'),pins=pin(R/'DEPENDENCIES.json')))
 print(json.dumps(dict(plants98=len(passed),completed=len(completed),null=null,awake_seconds=clock('CLOSE_END'),builder=builder)),flush=True)

if __name__=='__main__':
 if sys.argv[1]=='sealcap':sealcap()
 elif sys.argv[1]=='summarize':summarize()
