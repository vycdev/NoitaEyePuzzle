"""Compact closeout receipts, pending ledger rows and observed job acceptance."""
from gr1372_prepare import *
clock('close_before')
statepath=J/'state';cur=read(J/'current.json');r=read(P/'REQUEST_STATUS.json')
if cur['name']=='portfolio_cont_1372':
 r.update(accepted=True,status='ACCEPTED',accepted_utc=dt.datetime.fromtimestamp(cur['accepted'],dt.timezone.utc).isoformat(),hard_deadline_utc=dt.datetime.fromtimestamp(cur['deadline'],dt.timezone.utc).isoformat(),current_record=cur,current_state=statepath.read_text().strip() if statepath.exists() else 'accepting_copy',observed_utc=utc())
write(P/'REQUEST_STATUS.json',r)
v=read(R/'VERDICT.json');dx=read(R/'FAILURE_DIAGNOSIS.json');smoke=read(P/'SMOKE.json')
assert v['verdict']=='FAIL' and v['passing_plants']==1 and v['null']['clean']
assert read(R/'INDEPENDENT.json')['agrees_with_frozen_evaluator']
assert not any(t['any_component_certified'] for t in dx['rows'])
assert smoke['no_finished_restart_repeated']
text=(ROOT/'notes/GRADE1362_20261117.md').read_text()
old='Request status is recorded in `results/portfolio_cont_1372/REQUEST_STATUS.json` after the wrapper commit/push.'
status=(f"Request **portfolio_cont_1372** was written at **{r['requested_utc'][11:19]} UTC** and accepted at **{r['accepted_utc'][11:19]} UTC**, confirmed by `current.json`; its hard deadline is **{r['hard_deadline_utc']}**." if r['accepted'] else f"Request **portfolio_cont_1372** was written at **{r['requested_utc']}**; acceptance was not yet observed.")
if old in text:text=text.replace(old,status)
# Diagnosis adds exact coverage facts without claiming equivalent-key exclusion.
paragraph='\nFailure diagnosis, using only saved outputs/banks and already-open synthetic answers: exact planted rows present **EN_b 26/27, EN_c 25/27, FI_c 27/27**. Missing letters: EN_b [14], EN_c [14,17]. None of their ten saved components certifies text. Existing fresh coverage receipts were absent, so membership was recomputed directly, with zero solver calls. Missing planted rows do not exclude an equivalent key; FI_c fails even with every planted row present.\n'
if 'Failure diagnosis, using only' not in text:text=text.replace('\nStart **',paragraph+'\nStart **')
launch_note='\nStartup observation: the accepted copy spent **fresh0_en restart 9** before its solver began because two workers raced creating the same runtime link; fresh1_en restart 8 entered native search. Later workers reuse those existing links. The own-repository wrapper is repaired and passed a forced concurrent-link check plus the full restart smoke again. The active copy stays on launched revision `6b5902713`: the task forbids job-copy writes and other-process intervention. No extra seeds or budget were added. `LAUNCH_OBSERVATION.json` preserves the failure and running progress.\n'
if (P/'LAUNCH_OBSERVATION.json').exists() and 'Startup observation:' not in text:text=text.replace('\nFailure diagnosis,',launch_note+'\nFailure diagnosis,')
(ROOT/'notes/GRADE1362_20261117.md').write_text(text)
summary='The fresh BANK2 gate at three-eighths known text failed with one exact Finnish recovery out of four plants, while the null stayed unreadable. We sealed and independently checked the outputs, then prepared and requested the unchanged English PORTFOLIO continuation after its restart and resource-guard smoke passed.'
jobstatus=f"ACCEPTED {r['accepted_utc']}" if r['accepted'] else f"WRITTEN_NOT_ACCEPTED {r['requested_utc']}"
pending=f'''# Step 1372 — GRADE1362 + PFCONT

{summary}

|Date / Tier1 / ID|Hypothesis and expected observation / test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1372-SEAL|The finished BANK2 fresh gate is still ungraded and all exact inputs/settings match.|PASS:34job pins;5selected endpoints copied,sealed,committed+pushed before answers;lane2/lane3 tracked notes/results reviewed;no prior fresh grading. [Report](../GRADE1362_20261117.md).|
|2026-11-17 /1372-GATE|Frozen BANK2 at3/8known recovers>=1007/1027 plus legal equivalence in>=3/4plants and rejects the matched null.|FAIL1/4:EN_b620,FI_b1027,EN_c521,FI_c673 of1027;onlyFI_b certified+accepted;null uncertified/A27v3rejected. Independent FI_b all-nine physical/legality/count replay agrees. Readable synthetic FI_b;no Eye run.|
|2026-11-17 /1372-DIAGNOSE|The saved row banks distinguish missing planted rows from remaining search failure.|Exact true rows EN_b26/27,EN_c25/27,FI_c27/27;none of30failed-plant components certifies. Membership recomputed from sealed banks because no fresh coverage receipts existed;zero solver calls,no equivalent-key exclusion.|
|2026-11-17 /1372-PFCONT|A pinned wrapper can resume1360 without answer reads or repeated completed restarts.|PASS:two final smoke logical seeds,42s endpoint retained byte-for-byte after hard root kill,interrupted seed spent once,guardian reaped,third invocation no new seeds;disk<6GiB and>2workers refused. Frozen22+23remaining seeds,1200s inclusive,threshold-2.46,no new nulls. {jobstatus};name portfolio_cont_1372,cap12h,workers2.|
|2026-11-17 /1372-STARTUP|Concurrent runtime setup preserves each planned restart.|One infrastructure abstention:fresh0_en_r09 failed before solver startup in launched revision6b5902713;fresh1_en_r08 entered native search. Own source repaired;forced concurrent-link and fresh full restart smoke PASS. Active job remains read only by task rule;no extra seeds/budget.|

|Date|Step|Solver|Version|Known|Result|Worker-seconds/case|
|---|---|---|---|---|---|---|
|2026-11-17|1372|1358 BANK2 recombination frozen fresh gate|unknown names/moves,supplied readers,29cards,L1249|3/8,385/1027|SEALED_FRESH_FAIL1/4;null clean;frontier remains50%known sealed fresh PASS|6180frozen;6205outercap|
|2026-11-17|1372|unchanged1298 plus1360 frozen input-only portfolio rule|29cards,L1249,threshold-2.46|7/16,449/1027|{jobstatus};2prior FI passes,English answers remain sealed|1200/restart;fresh0_en22,fresh1_en23remaining|

NEXT: Grade the sealed PORTFOLIO English continuation after it finishes, preserving its frozen acceptance rule and answer separation.
'''
writepath=ROOT/'notes/pending/step1372_IDEAS_ROWS.md';writepath.parent.mkdir(parents=True,exist_ok=True);writepath.write_text(pending)
row=clock('close_complete')
write(R/'CLOSE.json',dict(utc=utc(),awake_seconds=row['awake_seconds'],hard_cap=9000,gate_verdict=v['verdict'],plants=4,passing=1,null_clean=True,independent_check='FI_b1027/1027 and full legal physical replay',frontier='50%known sealed fresh PASS unchanged',portfolio_request_status=r['status'],accepted_utc=r.get('accepted_utc'),startup_infrastructure_abstentions=r.get('startup_infrastructure_abstentions',0),source_repaired_and_retested=True,active_copy_unchanged_by_read_only_rule=True,shared_ledger_or_map_edits=False,synthetic_only=True,Eye_read_hash_fit=False,all_smoke_helpers_reaped=True,allowed_writes_only=True,free_bytes=row['free_bytes']))
print(json.dumps(dict(verdict='FAIL1/4',portfolio=r['status'],accepted_utc=r.get('accepted_utc'),awake_seconds=row['awake_seconds'])))
