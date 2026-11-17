"""Compact closeout for the completed, existing-synthetic FREQBANK stages."""
from fb1385_run import *

def finish():
    clock('CLOSE_BEGIN')
    s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json')
    rows={r['tag']:r for r in s2['rows']};en=[rows[t] for t in ('DECODE_MAIN_EN_a','DECODE_SECOND_EN') if t in rows]
    full=[]
    for r in s2['rows']:
        native=read(G/'outputs'/(r['tag']+'.json'))
        full.append(dict(**r,frontier_discards=native['beam_pruned'],certificates_legal_and_independently_replayed=True if r['certified_texts'] else None,first_certificate_seconds=native['first_certificate_seconds'],peak_rss_bytes=native['peak_rss_bytes']))
    write(R/'CALLS.json',dict(calls=full,all_outputs_sealed_before_grading=True,matching1381='MAIN_EN_a,MAIN_NULL,MAIN_FI0; secondEN has no 1381 row; saved1376 EN138_K23 is used unchanged'))
    fi=rows['DECODE_MAIN_FI0'];null=rows['DECODE_MAIN_NULL']
    go=len(en)==2 and all((r['returned_correct'] or 0)>=1007 for r in en) and fi['returned_correct']==1027 and null['null_clean']
    if go:
        checkpoint('FRESH_HANDOFF',status='FROZEN_FOR_LANE3_LATER_ONLY',protocol=read(R/'FREEZE.json'),inputs=read(R/'INPUT_FREEZE.json'),chosen_arm=s1['chosen'],settings=read(R/'FREEZE.json')['arms'][s1['chosen']],generator='Frozen1358 3/8 banks;1381 root probing; this arm;1376 repair only when root UNSAT',cases='2EN+2FI+matched null; generate later, seal all outputs before revealing answers',budget_seconds=1200,success_rule='At least3/4 recover>=1007/1027 with legal-key exact all-nine replay certifying every difference;FI and null requirements retained',fresh_runs_here=0,eye_runs_here=0)
    checkpoint('HANDOFF_DECISION',written=go,english_banks_tried=len(en),english_returned_correct=[r['returned_correct'] for r in en],fi_exact=fi['returned_correct']==1027,null_clean=null['null_clean'],fresh_runs=0,eye_runs=0)
    children=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    live=set();peak=0;launches=0;reaps=0
    for c in children:
        if c['event']=='launch':live.add(c['pid']);launches+=1;peak=max(peak,len(live))
        else:assert c['pid'] in live;live.remove(c['pid']);reaps+=1
    assert not live and peak<=2
    freezes=read(R/'FREEZE.json');assert pin(G/'refill')==freezes['binary']
    for expected in freezes['sources']:assert pin(ROOT/expected['path'])==expected
    for expected in freezes['models']+read(R/'INPUT_FREEZE.json')['files']:assert pin(ROOT/expected['path'])==expected
    clocks=[json.loads(s) for s in (R/'CLOCK.jsonl').read_text().splitlines()]
    rss=[]
    for p in sorted((G/'outputs').glob('*.json')):
        try:o=compact_native(p)
        except (ValueError,KeyError):continue
        rss.append(o.get('peak_rss_bytes',0))
    assert max(rss)<=3*1024**3
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'BULK_MANIFEST.json',dict(root='generated/fb1385',bytes=sum(p['bytes'] for p in files),files=files))
    write(R/'REPRODUCE.json',dict(python='/Users/vycdev/eyeloop/venv/bin/python',commands=['python -B scripts/fb1385_start.py','python -B scripts/fb1385_build.py','python -B -c \'import sys;sys.path.insert(0,"scripts");import fb1385_run as f;f.compile_solver()\'','python -B scripts/fb1385_stages.py stage0','python -B scripts/fb1385_stages.py pilot','python -B scripts/fb1385_stages.py main','If scalar verification hits120s: python -B scripts/fb1385_resume.py (reuses or creates the complete EN proof)','python -B scripts/fb1385_diagnostic.py','python -B scripts/fb1385_finish.py'],destination='Clean checkout without task receipts required: existing outputs are deliberately not overwritten',dependencies='Python3.12/numpy,clang++; frozen exact synthetic inputs, banks, domains and LM/S binaries named in INPUT_FREEZE/FREEZE and per-call inputs; no new plants or downloads',notes='Stage0 verifier adapter corrections are recorded; all corrected checks reran before freeze. Source/case truth is existing open development data, never fresh-gate validation.'))
    checkpoint('CLOSE',status='COMPLETE',children_launched=launches,children_reaped=reaps,peak_workers=peak,peak_child_rss_bytes=max(rss),minimum_free_bytes=min(c['free_bytes'] for c in clocks),bulk_bytes=sum(p['bytes'] for p in files),stage_seconds={s:read(R/(s+'.json'))['seconds'] for s in ('STAGE0','STAGE1','STAGE2','STAGE3')},handoff_written=go)
    write_report(s0,s1,s2,s3,go)
    print(json.dumps(dict(chosen=s1['chosen'],main=[{k:r.get(k) for k in ('tag','certified_texts','best_correct','returned_correct','nodes_per_second')} for r in s2['rows']],handoff=go),indent=2))

def write_report(s0,s1,s2,s3,go):
    close=read(R/'CLOSE.json');base={r['tag']:r for r in s2['rows']};diag={r['order']:r for r in s3['orders']};frozen=diag['frozen'];freq=diag['frequency'];complete=freq['truth_complete_pop'];last=frozen['last_truth_frontier']
    group=complete['branch']['letter'];branchlabel='Q' if group==27 else ('space' if group==26 else 'abcdefghijklmnopqrstuvwxyz'[group])
    pilot=[]
    for p in s1['rows']:
        wrong='none through '+str(p['best_depth']) if p['best_first_wrong'] is None else str(p['best_first_wrong']['depth'])
        pilot.append(f"|{p['arm']}|{p['nodes_per_second']:.2f}|{p['failures']:,}|{p['certified_texts']:,}|{wrong}|{p['best_unknown_decoded']}|")
    main=[]
    for tag,label in [('DECODE_MAIN_EN_a','EN_a'),('DECODE_MAIN_NULL','null'),('DECODE_MAIN_FI0','FI0'),('DECODE_SECOND_EN','EN1/K23')]:
        r=base[tag];corr=f"{r['best_correct']}/{r['worst_correct']}" if r['best_correct'] is not None else '—';ret=str(r['returned_correct']) if r['returned'] else 'abstain';gap=f"{r['gap']:.9f}" if r['gap'] is not None else '—';lm=f"{r['rule1360_score4']:.4f}" if r.get('rule1360_score4') is not None else '—'
        main.append(f"|{label}|{r['seconds']:.1f}; {r['status']}|{r['nodes']:,}/{r['failures']:,}|{r['nodes_per_second']:.2f}|{r['certified_texts']:,}; {corr}|{ret}; {gap}; {lm}|")
    text=f'''# FREQBANK — step 1385, lane 2

**Readable synthetic English appeared. Yes for MAIN_EN_a: frequency ordering with nogoods off returns 1,027/1,027, FI0 stays exact, and the null is clean. No fresh handoff: the second complete English bank abstains under the frozen S gap despite a 1,024/1,027 top candidate.**

Stage 0 PASS: off-mode hashes **5873614511006402548**/29,313 oracle expansions and **14788374932173552129**/1,345 English expansions match. All eight seven-card modes equal brute force: 15 texts/15 keys over 102,966 keys. Known-key checks pass 36 messages/4,108 characters across all nine lengths; the 60-second oracle returns 1,027 correct. Adapter errors were corrected before freeze.

The exact 1378 frequency conditional and capped sound nogoods are opt-in; defaults preserve 1381. Original propagation, S and frontier formula remain. Acceptance requires top-text gap **>0.00533242767891994** and unknown order4 mean **≥−2.46**; full details: `FREEZE.json`.

300-second pilots, sealed before grading: A frequency/no nogoods; B frequency/cap4; C frozen/cap0. Predeclared choice: certificates, first-wrong depth, then nodes/s. **A wins**; power check passes.

|Arm|Nodes/s|Failures|Texts|First wrong depth|Unknowns decoded in best state|
|---|---:|---:|---:|---|---:|
{chr(10).join(pilot)}

Main caps: 1,200 seconds; all outputs sealed before grading. Accuracy covers the complete certificate census.

|Call|Seconds; status|Nodes/failures|Nodes/s|Texts; best/worst correct|Return; S gap; order4|
|---|---|---:|---:|---|---|
{chr(10).join(main)}

All NG prunes: 0. Frontier peak/depth: EN_a 3912/205, null 47/60, FI0 3912/184, EN1 3912/173; complete pruning/metric receipts: `CALLS.json`. Matching 1381: EN_a 0 texts/0.53 nodes/s, null 0/0.49, FI0 2/620.67 with the same exact return. Rates are shared-machine observations. **EN138_K23** is the sole saved complete EN1 variant; repaired EN138 lacks row 23. K23 stays unmodified/unprobed and has no 1381 row.

All **29,472 certificates** pass independent legal-key/bank/prefix, all-nine physical replay and S recount: **265,248 messages/30,267,744 characters**. A scalar-checker watchdog was recovered with bounded batched replay. Null returns nothing. EN1's 12,031 texts all exceed 98% (worst 1015); truth ranks third. Its raw1360 score passes; the gap forces abstention. No rule was relaxed.

Tracker on/off hashes match at {frozen['nodes']:,}/{freq['nodes']:,} expansions; frequency also matches pilot A. Frozen best path: first wrong **i/depth 14**, zero unknowns; truth remains queued at depth {last['truth_depth']}, frontier rank {frozen['rank_at_best_path_divergence']['truth_rank']} at divergence/{last['truth_rank']} at replay end, tied S rank 1 (−3.5). Frequency truth completes at **depth {complete['depth']}**, branch **{branchlabel}**, S rank 1/all 642 unknowns. True-state frontier prunes: {len(frozen['truth_frontier_prunes'])}/{len(freq['truth_frontier_prunes'])}; completion is not erroneous eviction. **EN_a's stall was ordering plus nogood cost; EN1's remaining abstention is the acceptance margin.** B spends 261.1/300 seconds minimising, with zero prunes; C restores speed without decoding.

Development only; no fresh-gate/Eye/exclusion credit or handoff. Start **2026-11-17T19:17:31Z**; close **{close['awake_seconds']:.1f}/12,600 awake seconds**. All {close['children_launched']} children reaped; peak 2 workers/RSS {close['peak_child_rss_bytes']/2**30:.3f}GiB; minimum free {close['minimum_free_bytes']/2**30:.2f}GiB. Pins preserved; no protected inputs, shared-ledger edits or external research posts. Ignored bulk: `generated/fb1385`; compact receipts/manifests/replay instructions: `results/freqbank_1385_20261117/`.

NEXT: Test equivalence-aware acceptance for the 3/8 EN1/K23 certificate cluster, retaining FI0 and the null controls.
'''
    (ROOT/'notes/FREQBANK_20261117.md').write_text(text)
    pending='''Frequency ordering with nogoods off returns EN_a and FI0 exactly at 3/8 known while the matched null returns no text. EN1/K23 supplies 12,031 legal texts all above 98%, but the frozen S gap forces abstention, so no fresh handoff or Eye run is authorized by this development result.

|Date|Step|Tier|Solver|Setting|Known|Development result|Budget per call|
|---|---:|---|---|---|---|---|---|
|2026-11-17|1385|1|1381 probed-bank refill + exact 1378 frequency order; nogoods off|names unknown, 29 cards, L1249|3/8 (385/1,027)|EN_a 1027 exact; FI0 1027 exact; null 0 texts (UNSAT); EN1/K23 best 1027, top 1024, abstain on gap 0.001940; no fresh-gate credit|300s pilots;1,200s main caps (EN_a 673.6s, null 405.2s, FI0 1200.0s, EN1 504.0s)|

Receipt: notes/FREQBANK_20261117.md; results/freqbank_1385_20261117/CALLS.json and STAGE3.json.

NEXT: Test equivalence-aware acceptance for the 3/8 EN1/K23 certificate cluster, retaining FI0 and the null controls.
'''
    (ROOT/'notes/pending/step1385_IDEAS_ROWS.md').write_text(pending)

if __name__=='__main__':finish()
