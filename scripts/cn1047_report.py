"""Publish a naming-no-gain checkpoint without starting downstream decodes."""
from cn1047_common import *
from cn1047_closeout import fold
def main():
 clock('closeout_report_start');p=read(R/'PILOT1047.json');assert p['status']=='NAMING_NO_GAIN','Passing pilot requires the full-domain stage, not this stop report'
 t=p['totals'];rec=read(R/'RECOUNT1047.json');assert rec['status']=='PASS';fold();folds=read(R/'LEDGER_FOLD1047.json')
 reason='Neither frozen naming arm met both the >=2 additional owner-rule recoveries and >=3/4short32one-root requirement. Owner/orchestrator Stage2stop forbids full-domain ladder, fresh gate and Eye request admission.'
 write(R/'LADDER1047.json',dict(status='NOT_RUN_NAMING_NO_GAIN',positive_calls=0,negative_calls=0,measured_recoveries=None,exposed_prior1035='0/6at32letters;1/6at115letters',reason=reason,output_seal=None))
 write(R/'GATE_PROTOCOL1047.json',dict(status='NOT_ADMITTED_NAMING_NO_GAIN',protocol_frozen=False,fresh_gate_plants=0,fresh_gate_calls=0,owner_gate_credit=False,reason=reason))
 write(R/'REQUEST_DRAFT_1047.json',dict(status='WITHHELD_NAMING_NO_GAIN_NOT_A_SUBMITTABLE_REQUEST',request_written=False,submission_authorized=False,submitted=False,Eye_fitted_calls=0,Eye_null_calls=0,survivor_count_from1035metadata=218,shape=[16,16,0,0,0,0,0,0,0],Eye_null_seed_rule_if_future_admitted='1047900000+4j+i',stage2=pin(R/'PILOT1047.json'),gate_passed=False,reason=reason,long_job_slot_or_files_touched=False,qualification='Administrative stop receipt only; no executable Eye request, new gate protocol or job instructions drafted after the Stage2stop.'))
 best=max(('A','B'),key=lambda a:(t[a]['owner_passes'],t[a]['short32_passes'],a=='A'));next_task='Measure the extra true card-name information needed to recover fresh one-root CL plants, using a frozen name-reveal ladder and matched synthetic nulls.'
 daily=f'''<!-- BEGIN_DAILY_STEP1047 -->
## Daily summary — November 5, 2026, step 1047

We tested two stronger ways to assign names to the cards in invented puzzle messages while supplying the correct short keyword.
The original search recovered {t['1031']['owner_passes']} of six test texts, the method sharing progress among several searches recovered {t['A']['owner_passes']}, and the method keeping promising partial answers recovered {t['B']['owner_passes']} under the same five-minute positive budgets.
On the four texts with only sixteen opening letters in each of two messages, the three searches recovered {t['1031']['short32_passes']}, {t['A']['short32_passes']}, and {t['B']['short32_passes']} texts respectively.
Neither new method met all of the required recovery checks, so the full keyword search, fresh recovery test and puzzle decode request were stopped.
No readable puzzle text appeared, and the next useful test is to measure how many additional correct card names make these invented-message searches work.
<!-- END_DAILY_STEP1047 -->

<!-- BEGIN_STEP1047 -->
## Step 1047 — Stronger CL card naming

|Date/tier/ID|Hypothesis, expected observation and concrete test|Result and limits|
|---|---|---|
|2026-11-05 / Tier 1 / 1047-CL-REPLICA|Serial12replica exchange may escape the naming wall with the true CL keyword supplied. Freeze unchanged6depth+order5logP and compare300seconds on4English short32+2Finnish capped exposed plants against1031; require2extra owner passes and3/4short32.|UNCLEAR / NAMING_NO_GAIN: A {t['A']['owner_passes']}/6owner passes, {t['A']['short32_passes']}/4short32, gain {t['A']['gain_over_1031']:+d};1031 {t['1031']['owner_passes']}/6and{t['1031']['short32_passes']}/4. Four30second structural nulls per arm emit {t['A']['null_emissions']} texts; capped no-output negatives UNKNOWN for exclusion. All30pilot streams sealed before grading; no fresh owner gate credit.|
|2026-11-05 / Tier 1 / 1047-CL-BEAM|Exact MRV/frontier propagation and a language-guided bounded beam over partial free names may outperform whole-permutation search under identical positive budgets and the same owner-rule pilot.|UNCLEAR / NAMING_NO_GAIN: B {t['B']['owner_passes']}/6owner passes, {t['B']['short32_passes']}/4short32, gain {t['B']['gain_over_1031']:+d};{t['B']['null_emissions']}null emissions.12complete reduced sets per arm,4full-size supplied-key emissions,3sensitive faults and exact150804-evaluation one-replica reduction pass. Beam pruning/search caps exclude no cipher family. Stage3ladder0calls; fresh gate0plants/0calls; Eye0reads/hashes/fits; executable request withheld.|

[Report](CL_NAMING_20261105.md); [pilot and seal](../results/cl_naming_1047_20261105/PILOT1047.json); [controls](../results/cl_naming_1047_20261105/CONTROLS1047.json); [recount](../results/cl_naming_1047_20261105/RECOUNT1047.json); [handoffs](../results/cl_naming_1047_20261105/LEDGER_FOLD1047.json).

NEXT: {next_task}
<!-- END_STEP1047 -->
'''
 lp=ROOT/'notes/IDEAS.md';ledger=lp.read_text();assert '<!-- BEGIN_STEP1047 -->'not in ledger;lp.write_text(daily+ledger)
 rows=[]
 for c in p['grades']:
  if c['case']['kind']!='positive':continue
  a=c['anatomy'];s=c['call']['summary'];g=c['grade'];rows.append(f"|{c['case']['arm']['name']}|{c['case']['case_name']}|{g['correct']}/{g['total']}|{s['seconds']:.3f}|{a['forced_names']}/{a['free_names']}|{a['best_depth']}|{a['evaluations']:,}|{a['beam_expansions']:,}|")
 report=(ROOT/'notes/CL_NAMING_20261105.md').read_text();report=report.replace('No recovery or gate claim is made yet.','These are exposed development cases and carry no fresh owner-gate credit.')
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60;allowance=10.069
 report+='''
## Sealed one-root power pilot

Readable text appears only in synthetic controls or planted cases. **NAMING_NO_GAIN**: neither arm reaches the frozen improvement and short32 requirements. No Eye input is read, hashed, reconstructed or fitted.

|Arm|Owner-rule recoveries|Exact|Short32|Gain over1031|Structural-null emissions|
|---|---:|---:|---:|---:|---:|
'''+''.join(f"|{a}|{t[a]['owner_passes']}/6|{t[a]['exact']}/6|{t[a]['short32_passes']}/4|{t[a].get('gain_over_1031',0):+d}|{t[a]['null_emissions']}/4|\n"for a in('1031','A','B'))+'''
The six positive cases each receive a 300-second cap under all three arms, with identical seed by case. The two structural nulls per alphabet each receive the separately frozen 30-second cap. These conditioned nulls preserve the frozen structures and carry no mixing guarantee. All thirty output streams are sealed before answer-based grading; exposed answers provide procedural separation only, not independent-human or OS blinding. A separate pre-seal check reads only the exposed answer schemas and confirms numeric letter lists; it changes no grader or search. Every actual complete candidate is independently decoded and re-encrypted, and the recount requires positive witnesses to finish within the frozen budget. Capped beam searches can overrun the nominal cap slightly while finishing a batch; their no-output results remain failures and UNKNOWN for exclusion. Residual alternatives count only with two legal complete CL keys producing exactly the same full ciphertext and at least 98% character agreement. Exact answers have trivial residual certificates.

Depth is the total physically decoded prefix length in the best scored state, **not recovered-character accuracy**. Forced/free names describe the supplied-keyword root before search, not a claim that free names are incorrect. A complete permutation assigns all names even when its suffix fails physically. The beam's selected partial-state name count and last improvement times, exchange rates, expansion/pruning counts and progress traces remain in authenticated streams.

|Arm|Case|Correct characters|Seconds|Forced/free names|Best depth|Whole-permutation evaluations|Beam expansions|
|---|---|---:|---:|---:|---:|---:|---:|
'''+ '\n'.join(rows)+f'''

The full-domain 1035 short32 ladder is **NOT_RUN_NAMING_NO_GAIN**, zero calls; this is not a measured 0/6. Its 115-letter companion is not retried. The fresh owner gate is not admitted: zero plants, zero calls, no fresh book downloads. `REQUEST_DRAFT_1047.json` is an administrative withheld-request receipt, **not an executable or submittable Eye request**. The 218 historical survivor entries and seed rule are copied only from committed metadata. No long-job slot/file or other process is accessed.

## Recount, preservation and closeout

RECOUNT1047 independently verifies **{rec['native_calls']} native calls**, **{rec['keyword_visits']:,} keyword visits**, **{rec['nonfault_emissions']} normal witness emissions / {rec['independently_reencrypted_characters']:,} characters**, all30pilot commitments, all four nulls from actual parent/child values, and **{rec['preserved_pins']} preserved source/receipt/input/output pins**. Deliberate fault streams are counted separately: {rec['intentional_fault_emissions']} emissions, {rec['intentional_fault_physical_failures']} physical failures deliberately caught by the controls. No fault output is a recovery or accepted key. Historical sources, receipts, corpora and AGENTS remain unchanged.

Lane1 folds **{folds['count']} delivered pending handoffs**; LEDGER_FOLD1047 preserves original content, labels, limits, SHA256 hashes and Git blobs. Already-folded1045/1046handoffs are not duplicated. The ledger receives two Tier1 rows and five complete plain-English daily sentences. The existing research-map node receives a scoped result, then its build and tests are run. No new cipher SIGNAL or Tier2 promotion is claimed.

At report generation: **{elapsed:.3f} awake minutes**, plus **{allowance:.3f} machine-minute metadata-overlap allowance**, conservatively **{elapsed+allowance:.3f}/200 machine minutes**. The allowance charges the entire Stage0period again and bounds its overlap with compilation, tiny controls and null preparation; scientific benchmark calls are serial throughout. Closeout remains within the same machine/awake caps. No helper from this task remains on completion.

No private fixture/historical Eye answer, game/save/Steam/login, login-dependent download, global install, contact, external research post, unrelated-process action, persistent setting or power/event-log operation occurs. All task writes/temp/cache stay in this repository; source-clone generated data is read-only.

NEXT: {next_task}
'''
 (ROOT/'notes/CL_NAMING_20261105.md').write_text(report)
 mp=ROOT/'data/research-map.json';m=read(mp);node=next(n for n in m['nodes']if n['id']=='short-rule-free-naming-crib');summary=f"Step1047 serial naming benchmark:1031/A/B owner passes{t['1031']['owner_passes']}/{t['A']['owner_passes']}/{t['B']['owner_passes']}of6, short32{t['1031']['short32_passes']}/{t['A']['short32_passes']}/{t['B']['short32_passes']}of4; NAMING_NO_GAIN, no full-domain ladder/fresh gate/Eye fit; four30second structuralnulls per arm, zero normal-output acceptance without physical re-encryption."
 node['observed']+=' '+summary;node['limits']+=' Step1047 uses exposed true-keyword-supplied synthetic cases and capped nulls; no owner-gate credit or family exclusion.';node['next']=next_task;node.setdefault('evidence',[]).append(dict(path='notes/CL_NAMING_20261105.md',label='Step1047 serial replica/beam naming pilot'))
 m['history'].insert(0,dict(date='2026-11-05',summary=summary));m['updated']='2026-11-05';write(mp,m)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**CL naming pilot: original policy {t['1031']['owner_passes']}/6, replica exchange {t['A']['owner_passes']}/6, guided beam {t['B']['owner_passes']}/6; no readable Eye text.**

The true keyword was supplied on six exposed synthetic cases, with the same five-minute positive budget for every arm. Short32 recoveries were {t['1031']['short32_passes']}/4, {t['A']['short32_passes']}/4 and {t['B']['short32_passes']}/4. Neither new search met the required improvement and short-crib threshold. Four structural nulls per arm emitted no text under separately frozen 30-second caps; capped nulls remain unresolved for exclusion. The full-domain ladder, fresh owner gate and executable Eye request were stopped. No Eye input was read, hashed or fitted.

[Report](notes/CL_NAMING_20261105.md) · [Sealed pilot](results/cl_naming_1047_20261105/PILOT1047.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html) · [Fold receipt](results/cl_naming_1047_20261105/LEDGER_FOLD1047.json)

Earlier Finnish CL result: all 1,480 frozen Eye openings and matched nulls had zero roots; its fresh recovery gate was 2/4 exact. [Previous report](notes/FINNISH_CL_EYE_20261105.md). Historical handoff labels, limits and hashes remain in the ledger and fold receipts.

NEXT: {next_task}
''')
 write(R/'ACCOUNTING1047.json',dict(start_utc=START.isoformat(),report_utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_minutes=elapsed,conservative_metadata_overlap_allowance_minutes=allowance,conservative_machine_minutes=elapsed+allowance,worker_limit=1,maximum_scientific_workers=1,maximum_metadata_plus_scientific_workers=2,cap_machine_minutes=200,closeout_reserve_minutes=20))
 clock('closeout_report_complete',folded=folds['count'])
if __name__=='__main__':main()
