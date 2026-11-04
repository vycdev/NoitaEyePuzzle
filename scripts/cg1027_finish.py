"""Closeout report and immutable generated-data manifest; no scientific reruns."""
from cg1027_common import *
def main():
 pilot=read(R/'PILOT1027.json');assert pilot['status']=='FAIL_POWER'
 recount=read(R/'RECOUNT1027.json');assert recount['status']=='PASS'
 clock('stage4_report_before')
 dev=[r for r in pilot['grades']if r['kind']=='development'];power=[r for r in pilot['grades']if r['kind']=='positive'];wrong=[r for r in pilot['grades']if r['kind']=='wrong'];nulls=[r for r in pilot['grades']if r['kind']=='null']
 def s(r):return r['summary']
 def table(rows):return '\n'.join('|'+str(r['plant'])+'|'+str(s(r)['nodes'])+'|'+f"{s(r)['wall_seconds']:.3f}"+'|'+(str(r['correct'])+'/1027'if s(r)['hits']else'no witness')+'|'+s(r)['status']+'|'+str(s(r)['naming_keywords'])+'|'+str(s(r)['language_evaluations'])+'|'for r in rows)
 columns='|Plant|Nodes|Wall seconds|Correct|Status|Keywords reaching naming|Candidate scores|\n|---:|---:|---:|---:|---|---:|---:|\n'
 refresh=read(R/'FRESHNESS1027.json')if(R/'FRESHNESS1027.json').exists()else None
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();machine=2*elapsed
 assert machine<220*60
 write(R/'ACCOUNTING1027.json',dict(start_utc=START.isoformat(),checkpoint_utc=now.isoformat(),awake_minutes=elapsed/60,machine_minutes=machine/60,rule='Charge twice every elapsed UTC second as a conservative upper bound for at most two numerical workers, including reasoning/waits/setup/replays; no sleep or power/event-log audit',awake_limit_minutes=240,machine_limit_minutes=220,closeout_reserve_minutes=20,serial_solver_wall_minutes=recount['serial_solver_wall_seconds']/60,helper_processes='All owned helpers awaited to completion before final manifest'))
 req=read(R/'REQUEST_DRAFT_1027.json');req.update(projected_7670_entry_machine_minutes_from_max_negative=pilot['eye_projected_machine_minutes_max_negative'],pricing='Maximum observed negative call charge times7670; capped calls make exhaustion price unresolved, and no calibrated job is admitted');write(R/'REQUEST_DRAFT_1027.json',req)
 census=read(R/'ROOT_CENSUS1027.json');rootmap={r['name']:r for r in census['negatives']}
 negrows=[]
 for r in wrong+nulls:negrows.append(dict(name=r['name'],kind=r['kind'],full_domain_forced_survivors=rootmap[r['name']]['surviving_keywords'],census_keywords=rootmap[r['name']]['keywords'],words=s(r)['words'],prefix_rejected=s(r)['prefix_rejected'],after_prefix=s(r)['roots_after_prefix'],naming_keywords=s(r)['naming_keywords'],candidate_scores=s(r)['language_evaluations'],nodes=s(r)['nodes'],seconds=s(r)['wall_seconds'],exhaustive=s(r)['exhaustive']))
 write(R/'ANATOMY1027.json',dict(development=dev,power=power,negatives=negrows,all_wrong_empty=all(s(r)['exhaustive']and not s(r)['hits']for r in wrong),all_null_empty=all(s(r)['exhaustive']and not s(r)['hits']for r in nulls),calls_reaching_language=sum(s(r)['language_evaluations']>0 for r in pilot['grades']),wrong_calls_reaching_language=sum(s(r)['language_evaluations']>0 for r in wrong),null_calls_reaching_language=sum(s(r)['language_evaluations']>0 for r in nulls),interpretation='Naming search cost is observed directly on supplied-keyword positive controls. Negative keyword rejection concerns synthetic parents/menu cribs only. Whether actual Eye entries reject under CL is unmeasured: no Eye fit was authorized. Composite wall time includes LM loading/propagation/scoring; these were not separately timed.'))
 frontier=[]
 for r in power:
  a=read(G/f'answers/power{r["plant"]}.json');rank=1
  index=0
  for v in a['w']:index=index*27+v
  rank=index+1;visited=s(r)['words'];frontier.append(dict(plant=r['plant'],planted_keyword_rank=rank,keywords_visited=visited,planted_keyword_reached=visited>=rank,cap_in_planted_keyword=s(r)['status']=='UNKNOWN'and visited==rank))
 write(R/'KEYWORD_FRONTIER1027.json',dict(status='POST_SEAL_DIAGNOSTIC_ONLY',rows=frontier))
 text=f'''# CL language-guided naming — step1027

Readable text appeared only in synthetic tests. No Eye ciphertext was read, hashed or fitted; no readable Eye text appeared. **Power prerequisite FAIL: {pilot['development_recoveries']}/4 exposed and {pilot['power_recoveries']}/2 fresh full-domain recoveries. No owner gate or Eye search ran.**

Start **2026-11-04 20:11:16 UTC**; report checkpoint **{now.isoformat()}**. Awake **{elapsed/60:.3f}/240 minutes**; conservative machine **{machine/60:.3f}/220 minutes**, including closeout. Final accounting charges twice every elapsed second to cover all two-worker overlap, waiting and reasoning; intermediate CLOCK rows retain their one-times elapsed values. The main numerical calls are serial and libraries use one thread. The known 992 replay and metadata/uniform helpers use the second worker alongside the main search. No power/event logs or other-process audit/intervention was used. All owned helpers finish before the final manifest.

Stage0 pins the original981 source/binary, independent992 source/binary and physical encrypter,1013/1019 LDS sources and English/Finnish order-five models,1011 certificate,959 null builder/kernel/detector, and frozen1013 A27 menu/1019 EYE_A27 receipt. The exposed complete-text992 replay is exact. A supplemental exposed1x replay, still within the first15 minutes, exactly reproduces **12,470,940 nodes**, the historical keyword/naming and all1,027 characters; no fresh credit. The initial metadata reader stopped on a UTF-8 BOM and was corrected before new plants or scientific controls. No scientific control failed or was repaired after exposure.

The initial audit spans **8,210** committed metadata manifests across all existing lane clones, including recursive used/reserved-ID fields. Gate books **PG56400/56401/56402/56403** stay unused; power books **PG56404/56406** supply the two fresh plants. IDs and raw/normalized/collapsed hashes passed the initial audit. Expanded refresh: **{refresh['status'] if refresh else 'NOT_AVAILABLE'}**, **{refresh['manifests'] if refresh else 0}** manifests; exact coverage and hashes are in FRESHNESS1027. Normalization and window construction follow the independently implemented1023 source law:36 opening forks and18 copied34-character passages. Seams are disclosed; these are synthetic conditioned prose windows, not continuous documents or a natural-source population claim.

Stage1 **PASS**:12 reduced complete physical-coordinate answer sets covering138,240 nominal keys, four exposed full-size truths and all three injected faults (wrong action table, dropped forced card, language acceptance leak). The reduced sets contain144 legal complete keys. Uniform ordering matches981 witnesses, nodes, branches and keyword coverage on two historical full-text calls. Because those have only one search node, an unchanged-port supplement checks two nontrivial historical calls: **304 and112 nodes**, with identical complete ordered node-state hashes against the reference and original outputs. The supplements add verification, not tuning.

The port keeps981 MRV frontier selection and ranks its legal physical sites using1013's order-five proposed-letter/forced-continuation score in the first frontier body. Increasing exact non-first-choice discrepancy bands preserve every legal branch. No language threshold accepts or rejects a key. Every emitted completion passes a separate physical destination replay. No annealing arm was used. ENGINE_SPEC1027 and BUILD1027 give exact semantics and hashes.1011 is pinned but not applied to CL residuals: pilot credit here requires exact text, and no gate needing a residual certificate was started.

Stage2 inputs were committed before solving, and every output was sealed before grading. The pilot protocol was committed before plant generation; a concurrent push rejection delayed its push until the sealed inputs were committed and rebased, before scientific outputs were graded. This is procedural single-executor separation, not OS or independent-human blinding. The positive cap is300 native seconds, with first-witness early stop; full wall costs include loading/setup.

True supplied keyword,151 letters, free naming; the historical992 baseline is **1/4**. These are exposed development controls, no owner-gate credit.

{columns}{table(dev)}

Full531,441-keyword domain,151 letters, free naming, two fresh English books:

{columns}{table(power)}

The eight wrong-menu calls return **{sum(s(r)['hits']for r in wrong)} keys**, **{sum(s(r)['status']=='UNKNOWN'for r in wrong)} caps**; the four structural-null calls return **{sum(s(r)['hits']for r in nulls)} keys**, **{sum(s(r)['status']=='UNKNOWN'for r in nulls)} caps**. Per-entry prefix survivors and naming/language counts are in ANATOMY1027. Wrong-entry naming survivors: **{[s(r)['naming_keywords']for r in wrong]}**; structural-null naming survivors: **{[s(r)['naming_keywords']for r in nulls]}**. Calls reaching any language score: wrong **{sum(s(r)['language_evaluations']>0 for r in wrong)}/8**, null **{sum(s(r)['language_evaluations']>0 for r in nulls)}/4**. Prefix survivors are weaker than full forced-propagation survival; neither proves a complete key.

A separate no-language root census, validated on12 reduced physical-coordinate controls, exhausts all531,441 keywords for each negative entry. Complete forced-propagation survivor counts are **{[r['surviving_keywords'] for r in census['negatives'] if r['kind']=='wrong']}** for the eight wrong entries and **{[r['surviving_keywords'] for r in census['negatives'] if r['kind']=='null']}** for the four nulls. A surviving root proves no complete key. This audit uses a separate copy of the frozen propagation and never changes the search or the sealed outputs.

Post-seal keyword-frontier diagnostics show both fresh positives reached and capped inside their planted keyword: numeric ranks **{[r['planted_keyword_rank'] for r in frontier]}**, with the same numbers of keywords visited. These evaluator-derived ranks were never sent to the solver.

The maximum observed negative call charge, including any cap, scales to **{pilot['eye_projected_machine_minutes_max_negative']:.3f} minutes** for five1534-entry menus (four nulls plus parent). This is descriptive cap-charge scaling. A capped negative does not supply a measured time to exhaustion or an admitted long-job price. Supplied-keyword caps directly locate substantial cost in naming, not outer-keyword enumeration. Candidate-score counts and repeated LDS bands explain the observed workload; no separate micro-timer was fitted. Synthetic negative legality is measured, while **actual Eye legality under CL remains unmeasured**. This failure supplies no family exclusion or claim that language cannot help CL.

Stage3 is skipped by the explicit power stop. **Gate calls0, Eye-parent calls0, Eye-null calls0, Eye/null keys0, actual-input capped calls0; Eye entries reaching language0.** All1534 parent entries and6136 null entries are unrun, never counted empty. REQUEST_DRAFT_1027 is unsubmitted and uncalibrated; no long-job request was sent. No gate plant or Eye-parent null was generated. The owner98%-plus-proven-equivalence gate is unchanged.

Independent recount **PASS**: **{recount['native_calls_including_992']} native calls** ({recount['calls']} in the main journal, two pinned992 replays and{recount['root_census_calls']} propagation-census calls), **{recount['all_witnesses_including_992']} emitted witnesses / {recount['all_characters_including_992']} independently re-encrypted characters**, plus **6,162** planted-answer characters. Input/output seals, full keyword coverage of exhaustive calls, complete reduced sets, witness plaintext and all published pilot grades are reconstructed. Capped positives remain unknown for exclusion. The first report writer stopped because rebase had removed an empty pending directory; its parent creation was fixed and the report regenerated without any solver replay. Generated books, binaries, inputs, evaluator answers, witness streams, logs and caches are ignored and authenticated in GENERATED_MANIFEST1027; exact commands are in REPRODUCE1027.

Writes are limited to the owned cg1027 scripts, task results, this note and step1027 pending handoff. Shared ledgers/maps/README/AGENTS and other task paths stay unchanged. No private fixture, broad scratch/raw/truth search, historical Eye answer, game/save/Steam/login, global install, contact/external research post, settings, power/event log or unrelated-process intervention occurred. Long-job paths were neither read, written nor signalled. Git push is the requested repository checkpoint. No cipher SIGNAL or Tier2 promotion.

NEXT: Build and independently validate a CL naming annealer on fresh synthetic151-letter plants, with exact physical completion.
'''
 text=re.sub(r'(?<=[a-z])(?=\d)', ' ', text);text=re.sub(r'(?<=\d)(?=[a-z])', ' ', text);text=text.replace('cg 1027','cg1027').replace('1 x replay','1× replay');text=text.replace('encrypter,1013','encrypter, 1013').replace('models,1011','models, 1011').replace('certificate,959','certificate, 959').replace('law:36','law: 36').replace('PASS**:12','PASS**: 12').replace('hashes.1011','hashes. 1011').replace('keyword,151','keyword, 151').replace('domain,151','domain, 151')
 (ROOT/'notes/CL_LANGUAGE_NAMING_20261104.md').write_text(text)
 pending=f'''Adding an English language model to the card-name search passed correctness checks but recovered {pilot['development_recoveries']} of 4 earlier test messages and {pilot['power_recoveries']} of 2 fresh test messages. No Eye text was read or recovered, so the required demonstration failed and no owner gate or Eye search ran.

|Tier1|Hypothesis|Test|Result|Numbers|
|---|---|---|---|---|
|1027-CL-LDS|The validated LDS language order breaks the CL151-letter naming wall|12 complete physical sets,4 exposed truths,3 faults, nontrivial uniform streams,4 exposed300s true-keyword and2 fresh full-domain plants,8 wrong openings and4 matched nulls|UNCLEAR / FAIL_POWER; no gate or Eye fit|Exposed{pilot['development_recoveries']}/4 vs historical1/4; fresh{pilot['power_recoveries']}/2; negative keys{sum(s(r)['hits']for r in wrong+nulls)}; Eye calls0; caps unknown for exclusion|

Report: [CL_LANGUAGE_NAMING_20261104.md](../CL_LANGUAGE_NAMING_20261104.md). Compact receipts: results/cl_language_1027_20261104/.
'''
 # Ensure normal spacing in the plain-English handoff.
 pending=pending.replace('recovered'+str(pilot['development_recoveries'])+'of4','recovered '+str(pilot['development_recoveries'])+' of 4').replace('and'+str(pilot['power_recoveries'])+'of2','and '+str(pilot['power_recoveries'])+' of 2').replace('the151-letter','the 151-letter')
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
 (ROOT/'notes/pending/step1027_IDEAS_ROWS.md').write_text(pending)
 (R/'REPRODUCE1027.md').write_text('''# Regeneration\n\nUse /Users/vycdev/eyeloop/venv/bin/python with PYTHONDONTWRITEBYTECODE=1. Python3.12 standard library and clang++ C++17 suffice; no packages were installed. Source URLs and three source hashes are in RESERVATIONS1027. Pins authenticate the read-only historical inputs from lane1/lane3. No Eye packet is needed.\n\nIn a fresh task directory: cg1027_stage0.py; cg1027_build.py; cg1027_controls.py; cg1027_prepare.py; cg1027_pilot.py prepare; cg1027_pilot.py run; cg1027_uniform_supplement.py; cg1027_replay992.py; cg1027_freshness.py; cg1027_roots.py; cg1027_recount.py; cg1027_finish.py. Preserve existing sealed outputs when auditing; do not overwrite them for another search. Replayed capped node counts vary with shared-machine contention; exact streams and complete-set controls remain deterministic. All seeds are1027xxxxxx. Frozen source assets and actual observed binary hashes, not a newly compiled unpinned replacement, define this result. No actual-input stage is regenerated by these commands.\n''')
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='GENERATED_FILES1027.json'];write(G/'GENERATED_FILES1027.json',dict(files=files));write(R/'GENERATED_MANIFEST1027.json',dict(files=len(files),bytes=sum(p['bytes']for p in files),inventory=pin(G/'GENERATED_FILES1027.json'),regenerate='REPRODUCE1027.md; historical assets remain read-only in exact pinned lane paths',verified=all(sha(p['path'])==p['sha256']for p in files)))
 print('REPORT_AND_MANIFEST_PASS',flush=True)
if __name__=='__main__':main()
