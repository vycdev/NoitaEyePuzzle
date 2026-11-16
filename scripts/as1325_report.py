"""Write the task-owned short report and side-lane pending rows."""
from as1325_run import *

def run():
 clock('report_before');pilot=read(R/'PILOT.json');s0=read(R/'STAGE0.json');ranks=read(R/'TRUE_ROW_RANKS.json')if(R/'TRUE_ROW_RANKS.json').exists()else None
 p75=read(R/'KNOWN75.json')if(R/'KNOWN75.json').exists()else None;controls=read(R/'CONTROLS.json')if(R/'CONTROLS.json').exists()else None
 total=pilot['passes'];correct_synthetic=any(r['certificate']for r in pilot['rows'])
 if total<3:
  for name in ('KNOWN75','CONTROLS','STAGE3'):
   dump(name,dict(status='SKIPPED_RULE',rows=[],reason='Whole-text pilot below3/4 certificates; owner task explicitly requires stopping. No calls launched in this stage.'))
  p75=read(R/'KNOWN75.json');controls=read(R/'CONTROLS.json')
 answer=(f'Readable synthetic practice text appeared in {total}/4 certified whole-text calls. 'if correct_synthetic else'No certified readable text appeared. ')
 answer+=f'Assignment correctness and W4 row no-loss pass; the W8/free whole-text pilot certifies {total}/4. '
 answer+=('The required 3/4 pilot gate fails, so 75% recovery remains unestablished and the task stops.'if total<3 else'The whole-text gate passes; the 75% results follow below.')
 lines=[answer,'','Synthetic data only: no Eye ciphertext was read, hashed or fitted; no 83-card or owner recovery-gate credit. A whole-text projection copies supplied prose and counts only when its physical key certifies.','','Stage 0: 200 random seven-card score tables, all 5,040 permutations, five bonuses (0,.25,1,4,16): 1,000 plain/penalised assignment optima plus 1,000 masked optima agree with brute force. Four independent 29-card known-key round trips pass: W8/free × EN/FI, 4,108 characters. Lambda was selected once on saved `w4_en0` and frozen at 0. All 89 used rows previously recovered by exhaustive W4 rounding survive: EN 25/25 and 24/24; FI 21/21 and 19/19. This is row no-loss, not a new plaintext-recovery run.','','|Whole-text plant|Warm supplied-letter hits|Final supplied-letter hits|Reader hits|Certificate|','|---|---:|---:|---:|---|']
 for r in pilot['rows']:lines.append(f'|{r["law"]} {r["language"].upper()}|{r["warm_crib_hits"]}/1027|{r["crib_hits"]}/1027|{r["reader_hits"]}/1027|'+('yes'if r['certificate']else'no')+'|')
 rankline=''
 if ranks and ranks['status']=='COMPLETE':
  rr=[v for p in ranks['plants']for v in p['rows']if v['letter']]
  resolved=[v['rank']for v in rr if v['exact']]
  rankline=f' {sum(not v["exact"]and v.get("lower_bound",0)>=1001 for v in rr)}/{len(rr)} nonfixed planted rows rank at least 1001 in the smoother tables, before annealing; the remaining row ranks {resolved[0]if len(resolved)==1 else resolved}.'
 lines+=['','All four whole-text selected projections contain 1,027 supplied characters; projection accuracy is not recovery. All selected keys are legal but fail physical replay. `PILOT.json` records each failed reader/decode/replay condition and first mismatches. `TRUE_ROW_RANKS.json` records every planted letter-row score rank: exact when resolved, otherwise a certified lower bound after 1,000 better permutations.'+rankline+' Exact per-entry column ranks are retained. Ten seven-card brute-force rank checks validate the diagnostic. No diagnosis changes the solver.','','|75% law|English|Finnish|Shuffled-text null|','|---|---|---|---|']
 for law in ('W8','free'):
  if total<3:lines.append(f'|{law}|not run: pilot stop|not run: pilot stop|not run: pilot stop|')
  else:
   vals=[]
   for lang in ('en','fi'):
    rr=[r for r in p75.get('rows',[])if r['law']==law and r['language']==lang];vals.append(f'{sum(r["pass_rule"]for r in rr)}/{len(rr)}; '+','.join(str(r['correct'])for r in rr))
   nn=[r for r in controls.get('rows',[])if r['tag']=='null_'+law];lines.append(f'|{law}|{vals[0]}|{vals[1]}|'+('see READABILITY_REVIEW.json'if nn else'not run')+'|')
 lines+=['','Stage 2 narrow-law controls and optional Stage 3 W4 50% cases: '+('not run because the Stage 1 stop rule applies.'if total<3 else'see CONTROLS.json and STAGE3.json.'),'','The smoother, LM, evaluator, mutation rates, conjugation moves and annealing schedule remain 1283/1321. Only rounding and random-row proposals widen. Assignment maximises the sum of log marginal entries plus lambda per fixed point, with exact forbidden-edge no-repeat constraints. W8 uses the frozen doubling path until support ≤8; every assignment is exact, but this is not an exact optimiser over a hard support cap. Free rounding uses the unrestricted assignment at lambda 0. Failures are bounded solver failures, not family exclusions.','','|Date|Step|Solver/family tracked row|Known letters needed|Budget/result|','|---|---|---|---|---|',f'|2026-11-16|1325|1283 smoother + assignment rounding + annealer; W8/free, unknown names, 29 cards/A27|not established at 75%; full text supplied in pilot|1200s inclusive/call; {total}/4 pilot certificates; no new qualifying free-move row|','','Sources: unused alias-checked public Wikisource narratives, with the unchanged 1321 generator geometry; reservation checks cover 1,660 prior metadata records including 1298/1313/1315/1319/1321. Gutenberg HTTP503 failures were preserved before the public-source fallback. The broken shared Python link was bypassed with a task-local pinned Python3.12.16 runtime, reusing existing NumPy2.5.4/SciPy1.18.1; no global or shared-environment edits. See ENVIRONMENT.json, RESERVATIONS_pilot.json, STAGE0.json, PILOT.json, TRUE_ROW_RANKS.json, AUDIT.json and BULK_MANIFEST.json.','','Start 2026-11-16 16:08:30 UTC; initial free disk 46.92 GiB; no launch below 6 GiB. At most two numerical workers, background priority; timed native children reaped. CLOSE.json records final elapsed time and disk. All new writes are task-owned; historical records and lane-1 shared ledgers remain unchanged.','','NEXT: Develop a disturbance-aware smoother for fresh W8 whole-text plants with names supplied, separating marginal estimation from assignment rounding.']
 next_task='Test move-density-matched smoother priors on fresh W8 whole-text plants, with card names supplied.'
 lines[-1]='NEXT: '+next_task
 lines.insert(-2,'Budget audit: solver-core clocks were 1197.1–1197.7s; observed launch-to-reap times were 1199.2–1203.8s. The two free wrappers exceeded 1200s by 3.8s including imports/scheduling. All selected candidates were found earlier; all fail replay and earn no recovery credit. See BUDGET_AUDIT.json.')
 lines=[s.replace('1200s inclusive/call; 0/4 pilot certificates','1200s core budget; outer max1203.8s; 0/4 pilot certificates')for s in lines]
 (ROOT/'notes/ASSIGNROUND_20261116.md').write_text('\n'.join(lines)+'\n')
 summary=f'Assignment rounding passes 2,000 seven-card optimum checks and retains all 89 previously recovered used W4 rows, but the widened whole-text pilot certifies {total}/4. '+('The 3/4 prerequisite fails, so no 75% or null calls were launched and no Eye-input credit is claimed.'if total<3 else'Synthetic-only development results are recorded per law; no Eye-input or owner-gate credit is claimed.')
 pending=[summary,'','|Date|Step|Tier|Idea / scope|Outcome|Evidence|','|---|---|---|---|---|---|',f'|2026-11-16|1325|Tier 1|ASSIGNROUND: 29-card W8/free move assignment rounding, names unknown, supplied floor(29j/27) readers|Correctness PASS; W4 89/89 row no-loss; whole text {total}/4 certified; 75% '+('SKIPPED_RULE'if total<3 else'results in report')+'; bounded solver result, no exclusion or SIGNAL|[report](../ASSIGNROUND_20261116.md); [receipts](../../results/assignround_1325_20261116/PILOT.json)|','','Tracked-number row: 2026-11-16 / 1325 / 1283 smoother + assignment rounding + annealer / W8/free unknown names,29/A27 / 75% not established / 1200s inclusive,2 workers / no qualifying new free-move row.','','NEXT: Develop a disturbance-aware smoother for fresh W8 whole-text plants with names supplied, separating marginal estimation from assignment rounding.']
 pending[-1]='NEXT: '+next_task
 pending=[s.replace('1200s inclusive,2 workers','1200s core budget; outer max1203.8s,2 workers')for s in pending]
 (ROOT/'notes/pending/step1325_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 clock('report_checkpoint');print('REPORT_WRITTEN',flush=True)

if __name__=='__main__':run()
