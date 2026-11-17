"""Independent replay and compact handoff for the LANGSWAP practice test."""
from ls1354_common import *

def finish():
    elapsed=clock('stage3_before')
    protocol=read(R/'PROTOCOL.json');s0=read(R/'STAGE0.json');f=read(R/'FEATURES.json')
    rows=[json.loads(s) for s in (R/'RUNS.jsonl').read_text().splitlines()]
    assert len(rows)==10 and {r['tag'] for r in rows}=={r['tag'] for r in protocol['runs']}
    for p in s0['pins']:assert pin(ROOT/p['path'])==p
    for p in read(R/'PREPARATION_PINS.json')['pins']:assert pin(ROOT/p['path'])==p
    assert pin(G/'search')==protocol['binary']==s0['binary']
    for r in protocol['inputs']:
        for role in ('input','answer'):assert pin(ROOT/r[role]['path'])==r[role]
    seals={r['tag']:r['output'] for r in map(json.loads,(R/'SEALS.jsonl').read_text().splitlines())}
    audit=[]
    for r in rows:
        op=G/'outputs'/(r['tag']+'.json');assert pin(op)==seals[r['tag']]==r['output']
        p=read(G/'inputs'/(r['input']+'.json'));a=read(G/'answers'/(r['input']+'.json'));out=read(op)
        assert p['readers']==readers(29) and sum(x is not None for row in p['crib'] for x in row)==449
        actual=grade(p,a,out)
        assert all(r[k]==v for k,v in actual.items())
        check=projection(p,out['key'])
        assert check['text']==out['plaintext']
        assert abs(check['objective']-out['objective'])<1e-7 and abs(lm_score(out['plaintext'],p['language'])-out['lm'])<1e-7
        assert check['reader_hits']==out['reader_hits'] and check['crib_hits']==out['crib_hits']
        assert r['charged_seconds']<=1200
        audit.append(dict(tag=r['tag'],legal_key=True,projection_exact=True,objective_exact=True,certificate=r['certified'],reencrypted_messages=9 if r['certified'] else 0))
    children=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    assert sorted(r['pid'] for r in children if r['event']=='launch')==sorted(r['pid'] for r in children if r['event']=='reap')
    swaps=[r for r in rows if r['kind']=='swap']
    count={lang:sum(r['certified'] for r in swaps if r['language']==lang) for lang in ('en','fi')}
    keycount={lang:sum(r['certified'] for r in swaps if r['key_donor'].startswith(lang)) for lang in ('en','fi')}
    controls={r['language']:r for r in rows if r['kind']=='load_control'}
    verdict='TEXT-DRIVEN' if count['fi']>=3 and count['en']<=1 else 'KEY-DRIVEN' if keycount['fi']>=3 and keycount['en']<=1 else 'MIXED OR UNCLEAR'
    if not controls['fi']['certified']:verdict='UNCLEAR: FI LOAD CONTROL FAILED'
    best=f['strongest'];pv=f['pooled']['features'][best]['p_two_sided']
    if verdict=='TEXT-DRIVEN':
        handoff='The best historical marker is letters used at most five times (including absent letters), higher in successful FI texts; the initial predicted direction was wrong. FI uses 20 indices versus EN 24/25, so fewer active move rows is a plausible explanation. Hypothesis for lanes 1/2: delay low-evidence move-row decisions and complete them legally after fitting frequent rows, reopening a row when a suffix needs it; this may reduce irrelevant proposals and increase English certificate rate within 1200 s. Validate on fresh bilingual synthetic plants; no gain measured here.'
        nexttask='Factor unused/low-evidence letter rows out of the 1298 search on fresh bilingual 29-card plants, preserving exact legal completion and the 1200 s cap.'
    elif verdict=='KEY-DRIVEN':
        handoff='The best key marker is zero 3-cycle rows for FI keys versus two for EN keys (all have one identity row). Hypothesis for lanes 1/2: improve proposals that enter or leave 3-cycle move rows while retaining the exact L1249 law; test on fresh keys balanced by row type. A certificate-rate gain is a hypothesis, not a measured improvement.'
        nexttask='Test fresh 29-card keys balanced by zero versus two 3-cycle rows under the unchanged 1298 solver and matched bilingual texts.'
    else:
        handoff='Neither pure explanation passes: English still fails under the Finnish keys, while the Finnish successes do not transfer to the English keys. A fresh crossed design should separate active alphabet size from 3-cycle row composition; this reused quartet does not identify a cause.'
        nexttask='Run a fresh balanced 29-card text-by-key crossed design stratified by active alphabet size and 3-cycle row count.'
    dump('AUDIT',dict(status='PASS',rows=audit,all_ten_controller_children_reaped=True,unchanged_source_and_binary=True,original_and_swapped_input_pins=True,formal_blinding=False,synthetic_only=True,solver_calls=10,source_controls='Stage 0 eight known-key roundtrips do not call solver',harness_corrections='Pre-solver Stage 0 assumed a nonexistent alphabet metadata field; confirmed the shared ABC in source instead. Receipt pin helper made relative paths absolute before hashing. Neither correction changed solver or planted data.'))
    dump('VERDICT',dict(verdict=verdict,certificates_by_text=count,certificates_by_key=keycount,runs_per_direction=4,load_controls=controls,strongest_feature=best,permutation_p=pv,handoff=handoff,next=nexttask,awake_seconds=elapsed,owner_gate_credit=0,Eye_access=False))
    table='|Text → key|Seed|Cert.|Correct/1027|Names/29|Rows/27|Seconds|\n|---|---:|---|---:|---:|---:|---:|\n'
    label=dict(en0='PG74901',en1='PG74902',fi0='Lokki',fi1='Lääkäri')
    for r in rows:
        name=label[r['text_donor']]+' → '+label[r['key_donor']]+(' control' if r['kind']=='load_control' else '')
        table+=f'|{name}|{r["seed"]}|{"yes" if r["certified"] else "no"}|{r["correct"]}|{r["names_right"]}|{r["moves_right"]}|{r["charged_seconds"]:.1f}|\n'
    overview='|Swapped direction|Certified|\n|---|---:|\n'+f'|EN text / FI key|{count["en"]}/4|\n|FI text / EN key|{count["fi"]}/4|\n'
    numruns=len(f['rows']);certs=sum(r['certified'] for r in rows)
    readable=('The unswapped Finnish control recovered readable synthetic text in 87.1 seconds.' if certs == 1 and controls['fi']['certified'] else f'{certs} calls produced certified readable synthetic text.' if certs else 'No call produced certified readable text.')
    load_note='' if controls['fi']['certified'] else 'The failed FI load control means the machine load changed the effective budget under the task\'s rule; Stage2 is unclear.'
    note=f'''# LANGSWAP — step1354, lane3

**{verdict}.** {readable} The frozen comparison gives EN-text/FI-key **{count['en']}/4** and FI-text/EN-key **{count['fi']}/4**; unswapped EN/FI controls are **{int(controls['en']['certified'])}/1** and **{int(controls['fi']['certified'])}/1**. {load_note} This is a reused four-plant practice test, not an Eye result or recovery-gate pass.

{table}
All counts include 449 supplied characters. Uncertified outputs are projections, not valid decodes; planted row matches need not reach 27 for an equivalent legal certificate. Certificate means legal L1249 key, inverse decode agreeing with every supplied prefix, and independent exact physical re-encryption of all nine messages. Seconds include initialization and rounding; each child has the same inclusive 1,200 s cap and first independently detected certificate stop as 1346. One worker and one numerical thread; alternating directions within each seed round.

Stage 0: rebuilt unchanged 1298 binary SHA-256 `a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba`; all four original text/key hashes match committed 1338/1346 receipts. Shared 27-index alphabet `abcdefghijklmnopqrstuvwxyz ` transfers exactly by index. Eight known-key encrypt/decrypt/independent physical roundtrips pass, **8216 characters**, no adjacent doubles. Hamilton recut **[43,45,51,44,59,54,52,52,49] =449/1027**. Swaps pair PG74901↔Lokki and PG74902↔Lääkäri; first two 1346 seeds per plant are unchanged.

Stage 1: PREDICTIONS committed at 548549c0d before the table. **{numruns} endpoints** from 1298 (6), 1324 (3 matched unchanged native continuations), 1326 (3 already-graded terminal cases), 1338 (12), 1346 (12), 1348 (12 new restarts). Complete per-run eight-feature table, pins and all 56 p-values are in FEATURES.json; positive/supplied-key calls, nulls, intermediate snapshots and modified polish/recombination are excluded. 1326 uses original 1298 packets and already-opened answers; protected generated/tc1326 and all banned resume/1350/1351 paths are untouched.

Strongest historical marker: **letters used ≤5 times**, including absent indices, two-sided within-step label-permutation **p={pv:.5f}**, Bonferroni over 8 pooled features **{min(1,pv*8):.5f}** (99999 seeded permutations, plus one). Its direction is opposite the prediction: higher counts accompany success. On the swapped quartet EN has 5/5 such letters and FI 10/9; EN uses 24/25 distinct indices versus FI 20/20. Key composition nearly ties the association: zero 3-cycle rows for FI keys, two for EN; all have one identity row. Counts ≤10, absent-prefix count and true-text LM cost/letter are also tested. Reused text/seed endpoints, unequal rungs/budgets and language-specific LM scales make these p-values descriptive, not causal or independent-source evidence.

{handoff}

Start **2026-11-17T04:37:29Z**; Stage 3 checkpoint **{elapsed:.1f} measured awake seconds** under 14,400 (nonsleeping Mac). AUDIT independently replays every selected projection/objective/certificate and verifies all 10 children reaped. Solver/source/input pins preserved. No Eye access, external research post, shared-ledger edit, venv edit, other-clone write or system change. Bulk/cache/temp: generated/ls1354; compact receipts: results/langswap_1354_20261117. Reproduce: `python -B scripts/ls1354_run.py stage0`, `python -B scripts/ls1354_run.py predictions`, `python -B scripts/ls1354_receipts.py`, `python -B scripts/ls1354_run.py swaps`, `python -B scripts/ls1354_finish.py` in a clean task-output directory with the pinned inherited inputs.

NEXT: {nexttask}
'''
    (ROOT/'notes/LANGSWAP_20261117.md').write_text(note)
    pending=f'''# Step1354 lane3 pending Tier1 rows

The unchanged 1298 solver gave EN-text/FI-key {count['en']}/4 and FI-text/EN-key {count['fi']}/4 certificates at 449/1027 known, producing the frozen verdict {verdict}. All eight known-key transfer controls pass; the historical 48-endpoint association is strongest for ≤5-use letter counts (p={pv:.5f}), with no Eye access or owner-gate credit.

|Date|ID|Hypothesis / expected observation|Test|Result / numerical line|
|---|---|---|---|---|
|2026-11-17|LANGSWAP1354-A|Practice-deck English failure follows text rather than key|Frozen two seeds × four transferred plants, unchanged 1298/L1249/p29/A27, supplied readers, 449 known, 1,200 s/call; two unswapped load controls|{verdict}; EN text/FI key {count['en']}/4, FI text/EN key {count['fi']}/4; EN/FI controls {int(controls['en']['certified'])}/1,{int(controls['fi']['certified'])}/1.|
|2026-11-17|LANGSWAP1354-B|Rare-letter or key row composition tracks certificates|48 committed receipt endpoints, eight features, labels permuted within step|DESCRIPTIVE ONLY;≤5-use counts p={pv:.5f},8-feature correction{min(1,pv*8):.5f}; direction opposite prediction; repeated sources/seeds and differing rungs confound causality.|

Report: notes/LANGSWAP_20261117.md. Receipts: results/langswap_1354_20261117/. Lane1 owns folding and map rebuild.

NEXT: {nexttask}
'''
    (ROOT/'notes/pending/step1354_IDEAS_ROWS.md').write_text(pending)
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,commands=['python -B scripts/ls1354_run.py stage0','python -B scripts/ls1354_run.py predictions','python -B scripts/ls1354_receipts.py','python -B scripts/ls1354_run.py swaps','python -B scripts/ls1354_finish.py'],python=PY,dependencies='Existing Python3.12/numpy/scipy/clang++; one numerical thread; no install',regeneration='Fresh task-output directory; inherited artifacts pinned in STAGE0 and FEATURES; no historical files edited'))
    dump('CLOSE',dict(utc=utc(),awake_seconds=clock('stage3_after'),status='COMPLETE',verdict=verdict,all_controller_children_reaped=True,synthetic_only=True))
    checkpoint('Stage 3 audit and handoff '+verdict)
    print(json.dumps(dict(verdict=verdict,by_text=count,controls={k:v['certified'] for k,v in controls.items()},seconds=elapsed)),flush=True)

if __name__=='__main__':finish()
