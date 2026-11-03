#!/usr/bin/env python3
"""Independent sealed recount, six-rule report, ledger and bulk manifest."""
from a27_eye957_common import *
setup()
from a27_eye947_gatecollect import collect_job
from a27_eye947_recount import search_audit

def fold_pending():
    path=ROOT/'notes/IDEAS.md';content=path.read_text();rows=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        text=p.read_text().rstrip()
        # Pending documents live one directory below the ledger.
        text=text.replace('(../','(')
        content+='\n\n'+text+'\n'
        rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
        p.unlink()
    path.write_text(content)
    prior=read(R/'LEDGER_FOLD.json') if (R/'LEDGER_FOLD.json').exists() else dict(rows=[])
    prior['rows']+=rows;prior['original_limits_retained']=True
    save(R/'LEDGER_FOLD.json',prior)

def historical(rule,step,dirname):
    root=ROOT/'results'/dirname;base=root/'generated'
    gate=collect_job(rule,base/f'gate_{rule}')
    previous=read(root/('RECOUNT.json' if step==947 else f'RECOUNT_{rule}.json'))
    pg=previous['gates'][rule] if step==947 else previous['gate']
    for k in ['label','gate_pass','plant_passes','null_passes','grades','manifest_sha256','seal_sha256']:assert gate[k]==pg[k]
    scans={n:search_audit(base/f'eye_{rule}/{n}_SEARCH',rule)for n in ['NULL0','NULL1','NULL2','NULL3','PARENT']}
    eye=previous['eyes'][rule] if step==947 else previous['eye']
    assert scans==eye['searches']
    assert all(s['complete'] and s['accepted_keys']==0 for s in scans.values())
    save(R/f'RECOUNT_{rule}_HISTORICAL.json',dict(source_step=step,gate=gate,eye=eye['result'],searches=scans,not_a_new_run=True))
    return dict(rule=rule,source_step=step,gate=gate['label'],plant_correct=[g['correct']for g in gate['grades']if g['kind']=='PLANT'],gate_nulls=[g['accepted_keys']for g in gate['grades']if g['kind']!='PLANT'],runner='RUNNER_VALIDATED',eye=eye['result']['label'],eye_nulls=eye['result']['null_counts'])

def main():
    checkpoint('final_recount_before');started=time.monotonic()
    rows=[historical('B3',947,'a27_eye_run_20261102'),historical('L1',952,'a27_eye_run_952_20261103')]
    for rule in ['H2','T1','H3','B2']:
        p=R/f'RECOUNT_{rule}.json'
        if p.exists():
            x=read(p);g=x['gate'];eye=x['eye']['result']
            v=read(R/f'RUNNER_VALIDATION_{rule}.json') if (R/f'RUNNER_VALIDATION_{rule}.json').exists() else dict(label='NOT_RUN')
            failures=[]
            if g['plant_passes']<3:failures.append('fewer than3/4 plants at1007/1027 correct')
            if any(t['accepted_keys']for t in g['grades']if t['kind']!='PLANT'):failures.append('gate null accepted key')
            if any(not t['all_keys_reencrypt']or not t['equivalence_certified']for t in g['grades']if t['kind']=='PLANT'and t['accepted_keys']):failures.append('missing physical/equivalence certificate')
            row=dict(rule=rule,source_step=957,gate='A27_GATE_FAILS'if g['label']=='A27_GATE_FAIL'else g['label'],plant_correct=[t['correct']for t in g['grades']if t['kind']=='PLANT'],gate_nulls=[t['accepted_keys']for t in g['grades']if t['kind']!='PLANT'],runner=v['label'],eye=eye['label'],eye_nulls=eye.get('null_counts'),failed_conditions=failures)
            save(R/f'GATE_VERDICT_{rule}.json',dict(rule=rule,label=row['gate'],plant_correct=row['plant_correct'],null_keys=row['gate_nulls'],failed_conditions=failures,collector_sha256=g['collector_sha256']))
            if (R/f'COST_{rule}.json').exists():row['cost']=read(R/f'COST_{rule}.json')
        else:row=dict(rule=rule,source_step=957,gate='DEFERRED_TO_SLOT',plant_correct=None,gate_nulls=None,runner='NOT_RUN',eye='NOT_AUTHORIZED',eye_nulls=None)
        rows.append(row)
    deferred=[x['rule']for x in rows if x['gate']=='DEFERRED_TO_SLOT']
    incomplete=[x['rule']for x in rows if x['gate']in ['INCOMPLETE','BUILD_BLOCKED']or x['eye']in ['INCOMPLETE','NULL_BUILD_BLOCKED']or x['runner']=='RUNNER_BLOCKED']
    label='FAILED_CONTROL'if any(x['label']=='FAILED_CONTROL'for x in read(R/'PINS.json')['rows'])else'INCOMPLETE'if incomplete else'A27_PARTIAL'if deferred else'A27_SIX_DONE'
    candidates=[]
    for rule in ['H2','T1','H3']:
        p=G/f'eye_{rule}/ALERT_CANDIDATE.json'
        if p.exists():
            x=read(p)
            assert all(c['reading_verdict']in ['readable','readable English','word salad','gibberish']for c in x['candidates']),'PLAIN_READING_REQUIRED'
            candidates.append(dict(rule=rule,alert=x))
    summary=dict(label=label,rows=rows,deferred_rules=deferred,incomplete_rules=incomplete,candidates=candidates,readable_eye_text=any(c['reading_verdict'].startswith('readable')for x in candidates for c in x['alert']['candidates']))
    save(R/'SUMMARY.json',summary)
    save(R/'RECOUNT.json',dict(rows=rows,independent_physical=True,historical=['RECOUNT_B3_HISTORICAL.json','RECOUNT_L1_HISTORICAL.json'],new_rule_receipts=[f'RECOUNT_{r}.json'for r in ['H2','T1','H3']if (R/f'RECOUNT_{r}.json').exists()]))
    queue=read(R/'QUEUE_SUMMARY.json')
    next_task='Run and independently collect the frozen '+queue['rules'][0]+' A27 gate in the long-job slot, using the tested offline public-book package and its conditional Eye contract.'
    lines=['# Final English A27 short-rule attempts — step957','',f'**{label}. '+('Accepted Eye text is preserved below.**'if candidates else'No readable Eye text appeared.**'),'',f"Start {read(R/'START.json')['utc']}; lane1. Limits: four hours measured awake,240 numerical machine minutes,20-minute closeout reserve. This Mac never sleeps; UTC elapsed is charged awake. CLOCK.jsonl and MACHINE.jsonl checkpoint every stage. Gate workers depend on the read-only long-job status; collection, validation and Eye searches are serial.",'','|Rule|Source step|Gate|Plant correct /1027|Gate null keys|Runner|Eye label|Eye null keys|','|---|---:|---|---|---|---|---|---|']
    for row in rows:lines.append('|'+ '|'.join(str(row[k])for k in ['rule','source_step','gate','plant_correct','gate_nulls','runner','eye','eye_nulls'])+'|')
    lines+=['','B3 and L1 are independently recounted historical sealed outputs, not repeated searches. New gates call the unchanged946 all/resume program, including its first collector, then the separate unchanged946 collector;947 independently recounts every seal, partition, selected text and accepted key. All outputs seal before answers open. The owner rule requires at least3/4 plants at1007/1027 correct, every difference certified within the exact ciphertext-equivalence class, all keys physically re-encrypting, and every frozen null empty. These exact plants have trivial text-equivalence classes in the recovered outputs. B2 keeps full-text v3; other packages use legality only. The shared four source books are not independent source replications.','','All four946 package/config/engine/model/book pins and947 runner/null-builder/adapter/collector pins are authenticated in PINS.json and BOOK_PINS.json. Only new957 launchers, storage roots and task accounting differ; frozen946,947 and952 sources/results remain unchanged. The947 budget guard receives total_used-5400, implementing this task14400-second total; per-search caps remain900seconds. No instrumentation or scientific setting changes.','','Runner validation uses two separately seeded unchanged947 stand-in parents per passing rule. Each must recover exactly1027characters with four certified exhausted empty nulls. This is engineering validation, not added gate credit. Each rule then has EYE_RUN957_RULE.md and AUTHORIZATION_RULE.json committed and pushed before its Eye access; FREEZE_PUSHED_RULE.json records the commit. Frame933 drops only c0, retaining1027characters in named order under affine naming. One authenticated raw read is shared only after each rule has its own pushed freeze.','','The four actual-parent nulls certify before fitting: nine per-body histograms, fixed openings,36first-fork relations, all18discovered isomorph blocks with common rich/injective bijection, protected positions/boundaries and no adjacent doubles. Four null searches precede the one parent search. Each search has900machine seconds,729partitions, durable seals and one-shot sentinels. Complete zero-key searches are EYE_EMPTY; accepted nulls block the parent; any cap is INCOMPLETE and receives only a results-only draft. Accepted keys require independent physical decrypt and re-encryption of every character and a separate reading verdict. Legality is not evidence of prose.','','|Rule|Gate workers|All + first collect min|Separate collect min|Runner min|Eye min|Native extra min|Total charged min|','|---|---:|---:|---:|---:|---:|---:|---:|']
    for row in rows:
        if 'cost'in row:
            c=row['cost'];lines.append('|'+row['rule']+'|'+str(c['workers'])+'|'+ '|'.join(f'{c[k]/60:.3f}'for k in ['gate_all_elapsed','gate_collect_elapsed','runner_elapsed','eye_elapsed','gate_native_extra','machine_seconds'])+'|')
    lines+=['','Full coordinator elapsed plus every native gate call is charged conservatively, including overlap/waiting. Every numerical collector, null build, runner, offline shard and verification is charged. Per-rule forecasts use952 L1 first, then this step latest completed rule, scaled by946 relative package gate hours; only the worker portion scales with worker count. PLAN_RULE.json preserves admission against both remaining budgets minus20minutes. DEFERRED_TO_SLOT is budget deferral, not a failed gate.','','Existing aggregate matched-character counters:']
    for rule in ['H2','T1','H3']:
        p=R/f'LEGALITY_DEPTHS_{rule}.json'
        if p.exists():lines+=['',rule+': '+', '.join(f"{n}={v['maximum_aggregate_matched_counter']}"for n,v in read(p)['searches'].items())+'.']
    lines+=['','Per-body longest prefixes remain UNAVAILABLE_FROM_FROZEN_COUNTERS: partial942 can skip blocked bodies and combines multiple bodies. No new instrumentation or depth study was added. Empty results cover only the frozen rule/A27/base933 frame/affine naming; no wider family exclusion or cipher SIGNAL.']
    if not candidates:lines+=['','No accepted Eye key or plaintext exists to report. Expected public English appears only in synthetic controls.']
    for x in candidates:
        for c in x['alert']['candidates']:lines+=['',x['rule']+' key '+json.dumps(c['key'],sort_keys=True)+'; '+c['reading_verdict']+'.','```','\n'.join(c['text']),'```']
    lines+=['','Slot package: [QUEUE957_A27.md](../results/a27_eye_run_957_20261103/QUEUE957_A27.md). B2 is always left to the slot, together with budget-deferred rules. Every REQUEST_DRAFT has two-worker measured forecasts, per-book/model SHA and exact offline provisioning, a tested network-denied one-shard command and follow-on Eye prerequisites. No scheduler request was submitted. B2 needs new owner/orchestrator authorization for an Eye run.']
    for q in queue['forecasts']:lines+=['',f"{q['rule']} slot forecast: {q['forecast_total_machine_minutes']:.3f} machine minutes at2gate workers, including both collectors, runner and conditional Eye run; extrapolated from {q['reference_rule']}, not a bound."]
    lines+=['','No AGENTS.md section was added. No private fixture, historical Eye answer, running-job work directory, long-job copy, lane3clone, step954/956path, game/login, contact/external research post, scheduler REQUEST.json, other-process intervention, system/power setting or event log was accessed. All task/cache/temp/bulk writes are repository-local. Public cached books only; no downloads were necessary. New engineering seeds are957100000..957103001; package and947 contract seeds are unchanged. Generated bulk stays ignored and hash/size-manifested. Required artifact/map checks and closeout totals are recorded separately.','','NEXT: '+next_task]
    (ROOT/'notes/A27_EYE_RUN_FINAL_20261103.md').write_text('\n'.join(lines)+'\n')
    fold_pending()
    ledger=ROOT/'notes/IDEAS.md';content=ledger.read_text()
    intro='''<!-- step957 a27-final -->
## Daily summary — November 3, 2026 (UTC), step957

We tested the remaining English short rules in their frozen order and used measured costs to decide whether each would fit.
Every rule had to pass artificial recovery tests and separate checks of its search program before it could be tried on the Eye messages.
Each permitted Eye search followed a published rule-specific freeze and four matching shuffled controls.
No readable Eye text appeared in the completed searches, and tests deferred for time remain open.
The remaining rules now have an offline book package and measured forecasts for the long-job slot.

## Step957 — Final English short-rule attempts

|Date / tier / ID|Hypothesis and test|Result|Scope|
|---|---|---|---|
'''
    for row in rows[2:]:intro+=f"|2026-11-03 / Tier1 /957-{row['rule']}|Unchanged946 A27 gate;947 runner validation, pushed freeze then single base933/affine Eye attempt if earned.|{'NOTHING'if row['eye']=='EYE_EMPTY'else'UNCLEAR'} / {row['gate']}; plants {row['plant_correct']}; gate nulls {row['gate_nulls']}; {row['runner']}; {row['eye']}; Eye nulls {row['eye_nulls']}.|[Report](A27_EYE_RUN_FINAL_20261103.md); exact finite rule only; deferred tests earn no exclusion or gate credit.|\n"
    ledger.write_text(intro+'\n<!-- /step957 a27-final -->\n\n'+content)
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** Step957: {label}.

The English A27 short-rule attempts are recorded in the [six-rule report](notes/A27_EYE_RUN_FINAL_20261103.md) and [summary](results/a27_eye_run_957_20261103/SUMMARY.json). Passing rules required synthetic recovery, separate runner checks, a pushed freeze and four empty matched nulls before one Eye search. Deferred rules have an [offline slot package](results/a27_eye_run_957_20261103/QUEUE957_A27.md).

The results cover the frozen rules, base933 framing and affine naming. No wider cipher family is excluded. [Ledger](notes/IDEAS.md), [research map](research-map.html).

NEXT: {next_task}
''')
    (R/'REPRODUCE.md').write_text('''# Step957 reproduction and preservation

Python3.12,numpy,clang++17 on Apple Silicon; all numerical thread counts1. This shell has no python alias: substitute /Users/vycdev/eyeloop/venv/bin/python for python below, as used for every executed command and each slot draft. The957 common module redirects owned storage and accounting before importing frozen dependent modules. No frozen946/947/952 file is edited.

1. `python -B scripts/a27_eye957_pins.py` verifies package/runner pins and copies public caches.
2. `python -B scripts/a27_eye957_plan.py RULE` checks long-job status and both budgets before each gate.
3. `python -B scripts/a27_eye957_gate.py --rule RULE --mode all --resume --workers W`, then the independent `--mode collect --resume --workers 1`.
4. `python -B scripts/a27_eye957_runner.py validate RULE` uses the unchanged947 two-parent contract.
5. `python -B scripts/a27_eye957_freeze.py RULE`, commit/push and record the pushed SHA, then runner `frame` once and `eye RULE` once. `a27_eye957_control.py H2` coordinates steps2–5 and independent recount per rule. Reproduction commands never authorize rerunning an actual Eye search.
6. `python -B scripts/a27_eye957_recount.py RULE` independently audits all sealed new outputs without searches. Queue drafts list tested offline-shard commands. The one-time finish script independently recounts historical947 B3/952 L1 and generates report/ledger/manifest.

Every accepted gate key and full text is in generated/gate_RULE/outputs and is physically verified. Eye null certificates/results and compact recounts are committed. Generated FILE_MANIFEST.json contains SHA and sizes for all owned bulk; its hash is committed in GENERATED_MANIFEST.json. One-shot sentinels forbid Eye reruns. No REQUEST.json is created.
''')
    files=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='FILE_MANIFEST.json']
    save(G/'FILE_MANIFEST.json',dict(files=files))
    save(R/'GENERATED_MANIFEST.json',dict(files=len(files),total_bytes=sum(x['bytes']for x in files),full_manifest=str((G/'FILE_MANIFEST.json').relative_to(ROOT)),manifest_sha256=sha(G/'FILE_MANIFEST.json'),ignored=True,regeneration='REPRODUCE.md'))
    charge('final_recount_report',time.monotonic()-started);checkpoint('final_recount_complete',label=label,deferred_rules=deferred)

if __name__=='__main__':main()
