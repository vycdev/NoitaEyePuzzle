"""Write the TCALT report from audited, compact receipts."""
from ta1302_common import *

def report():
    s=read(R/'STAGE1.json');audit=read(R/'AUDIT.json');close=read(R/'CLOSE.json')
    assert not s['allows_stage2'] and audit['status']=='PASS'
    levels=sorted(s['levels'],key=lambda x:(x['side'],x['level']))
    rows=[]
    for x in levels:
        label='Naming' if x['side']==0 else 'Moves'
        denom=59 if x['side']==0 else 27;mean=sum(x['counts'])/len(x['counts'])
        rows.append(f"|{label}|{x['level']} {'moves' if x['side']==0 else 'names'}|{mean:.2f}/{denom} ({min(x['counts'])}–{max(x['counts'])})|{100*x['mean_input_fraction']:.2f}% → {100*x['mean_output_fraction']:.2f}%|{'YES' if x['contracts'] else 'NO'}|")
    moves=[r for r in s['rows'] if r['side']==1]
    statuses=collections.Counter(r['status'] for r in moves)
    certificates=sum(r['certificate'] for r in s['rows'])
    outer=[r for r in moves if r.get('reason')=='STRICT_OUTER_300S_TIMEOUT']
    capnote=(f" One call was killed/reaped at {outer[0]['outer_wall_including_kill_reap_seconds']:.3f} s; its pretimeout rounded proposal was retained with zero key credit and no rerun." if outer else '')
    free=audit['minimum_free_bytes']/1024**3
    text=f'''# TCALT — step 1302, lane 2

**The power check fails; whole-text alternation is not admitted.** No tested naming level contracts on all three plants, and the severe move level also fails. Stage 2 dev59 and Stage 3 fresh59/83 plants/nulls were therefore **not run**. No new readable text appeared; all 1,027 letters were supplied. No Eye data was read, hashed or fitted.

Six probes per row: archived EN, fresh EN and fresh FI from 1299, with two seeds each. Naming is the unchanged C-arm Hungarian occurrence assignment; moves use pinned 1256 soft/round/top-eight/64-beam/retractable-row completion and the verified inverse-name adapter.

|Half recovered|Wrong input components|Correct output: mean (range)|Fraction correct, input → output|Contracts?|
|---|---:|---:|---:|---|
{chr(10).join(rows)}

Raw move counts include T0; fractions exclude it (26 variable rows). PROTOCOL required positive mean gain pooled **and on each plant**: severe k=20 naming **or** j=30 moves, otherwise both halves contract at reachable milder levels. Neither clause passes. Small pooled naming gains at k=5/20 fail the per-plant rule; k=20 gives only 13.83 names, versus 28–30 in the failed annealer outputs. No naming level passes, so the milder route fails regardless of starts. Random perturbations do not exclude every structured annealer basin.

Move completions: **{statuses.get('SAT',0)} SAT / {statuses.get('UNSAT',0)} UNSAT / {statuses.get('CAPPED',0)} CAPPED**. **{certificates}/42** selections re-encrypt all nine messages. Without a completed key, selection is the top-ranked legal rounded proposal. Original move equality is diagnostic; legal equivalents count. No identity-frequency prior is added. Calls have 300 s inclusive caps, ≤120 s soft; the prior known-name repair needed 444.4 s. Caps remain UNKNOWN; no exclusion or gate credit.{capnote}

**Checks pass:** 25 inherited pins, unchanged adapter/naming functions, known-key59/83 round trips, requested read-only audit, and exact fresh-EN C/TCROUND scores **18,225.16272580067**. All 42 seed packets and selections replay independently over **43,134 characters**; all 24 naming optima match SciPy using independent push paths. All **{audit['children_reaped']}/{audit['children_launched']}** timed monitored children are reaped; ≤2 single-thread numerical workers; minimum free disk **{free:.2f} GiB**, above the 6 GiB floor.

Start **{START.isoformat()}**; audit checkpoint **{close['utc']}**, **{close['charged_awake_seconds']:.1f} awake s** against 14,400 s. Closeout uses the same cap. L1249/A27/nine resets, LMs and certifier are unchanged. No installs/downloads, private fixture access, shared-ledger edits or prohibited actions.

Receipts: `results/tcalt_1302_20261111/`; ignored bulk: `generated/ta1302/`. Protocol, seeds, selected keys, per-case means, seals, audit and provenance are retained. Zero-search restoration/replay: `~/eyeloop/venv/bin/python -B scripts/ta1302_replay.py`. Intermediate runtime traces are hashed, not claimed byte-restorable.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-11|1302|Exact naming + 1256 move-completion basin pilot|L1249/A27/nine resets, p59; names unknown only in naming half|1,027 supplied; no joint dev/fresh rung admitted; p83 tracked number unchanged|20 s naming, 300 s move call; ≤2 workers; 2,400 s joint budget not used|

NEXT: Test short-prefix continuation for joint naming and move recovery on fresh 59-card L1249 plants.
'''
    (ROOT/'notes/TCALT_20261111.md').write_text(text)
    pending=ROOT/'notes/pending/step1302_IDEAS_ROWS.md';pending.parent.mkdir(parents=True,exist_ok=True)
    pending.write_text(f'''# Step 1302 pending rows

The frozen basin test does not support alternating whole-text naming and move completion from the 1299 near-misses: none of the tested naming levels contracts on all three plants, and the severe move level fails. The 42 synthetic probes yield {certificates} legal all-nine-message replays; dev and fresh recovery at 59/83 cards were not admitted, and no new readable text or Eye result appeared.

|Date / tier / step|Hypothesis and expected observation|Test and result|
|---|---|---|
|2026-11-11 / Tier 1 / 1302 / TCALT|Alternating exact naming and legal move completion can improve both components near the joint annealer outputs; at least one severe-error half should contract, or both reachable mild-error halves should.|NO_CONTRACTION under frozen rule: 24 naming probes at k=2/5/10/20 wrong moves; 18 move probes at j=5/15/30 wrong names; {certificates}/42 legal replays; SAT/UNSAT/CAPPED={statuses.get('SAT',0)}/{statuses.get('UNSAT',0)}/{statuses.get('CAPPED',0)}. Stage2 dev and Stage3 fresh59/83 not run; capped completion UNKNOWN, no model exclusion or owner-gate credit. [Report](../TCALT_20261111.md).|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-11|1302|Exact naming + pinned1256 move-completion basin pilot|L1249/A27/nine resets, p59|1,027 supplied; joint59 and fresh83 untested; tracked83 number unchanged|20s naming /300s move call, two workers; conditional2400s joint budget unused|

NEXT: Test short-prefix continuation for joint naming and move recovery on fresh 59-card L1249 plants.
''')
    print('REPORT WRITTEN',len(text.split()),'words')

if __name__=='__main__':report()
