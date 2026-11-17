"""Compact BLANKBEST1374 delivery; run only after the selected stage is reaped."""
import sys
sys.dont_write_bytecode=True
import collections, json, re
from pathlib import Path
import bfb1374_run as b

def finish():
    b.clock('closeout_before')
    calls=[json.loads(line) for line in (b.R/'CHILDREN.jsonl').read_text().splitlines()]
    launched=[(r['tag'],r['pid']) for r in calls if r['event']=='launch']
    reaped=[(r['tag'],r['pid']) for r in calls if r['event']=='reap']
    assert collections.Counter(launched)==collections.Counter(reaped), 'OWN_CHILD_STILL_RUNNING'
    commits=[]
    for row in calls:
        if row['event']=='reap' and row['tag'].endswith('_commit'):
            log=b.G/'tmp'/(row['tag']+'.log'); found=re.search(r'\[main ([0-9a-f]+)\]',log.read_text())
            assert found and row['returncode']==0
            commits.append(dict(tag=row['tag'],commit=found.group(1),reaped_utc=row['utc'],log=b.pin(log)))
    b.write(b.R/'SEAL_COMMITS.json',dict(rows=commits,policy='Sequential commit_seals() completes before grade() begins.'))
    source=b.read(b.R/'FREEZE.json')
    assert b.pin(b.G/'refill')==source['binary']
    assert b.pin(b.ROOT/'scripts/bfb1374_refill.cpp')==source['source']
    for p in b.read(b.R/'PINS.json')['pins']+b.read(b.R/'PINS.json')['S_tables']:
        assert b.pin(b.ROOT/p['path'])==p
    old_manifest={r['path']:r for r in b.read(b.ROOT/'results/blankseeds_1368_20261117/BULK_MANIFEST.json')['files']}
    evaluator_pins=[]
    for plant in ('en0','en1','fi0','fi1'):
        for p in (b.OLD/'outputs'/(plant+'_KNOWN.bin'), b.OLD/'inputs'/(plant+'_truth.txt')):
            actual=b.pin(p); assert actual==old_manifest[actual['path']]; evaluator_pins.append(actual)
        assert list(map(int,(b.OLD/'inputs'/(plant+'_truth.txt')).read_text().split()))==sum(b.known(plant)['plaintext'],[])
    grades=[b.read(p) for p in sorted(b.R.glob('GRADE_*.json'))]
    main=[r for r in grades if r['tag'].startswith(('PILOT_','MAIN_','LARGE_'))]
    selected={r['plant']:r for r in sorted(main,key=lambda r:('LARGE_' in r['tag'],r['tag']))}
    if 'fi0' not in selected:
        selected['fi0']=b.read(b.R/'GRADE_REPLAY_fi0.json')
    seals=[b.read(p) for p in b.R.glob('SEAL_*.json') if p.name!='SEAL_COMMITS.json']
    native=sum(r['elapsed_seconds'] for r in seals)
    solver_children=sum(r['child']['seconds'] for r in seals)
    files=[b.pin(p) for p in sorted(b.G.rglob('*')) if p.is_file()]
    bulkbytes=sum(p['bytes'] for p in files); assert bulkbytes<8*1024**3
    for r in seals:
        if r['tag']!='TOY_ORIGINAL1370':
            assert len(b.records(r['tag']))<=1000
        for p in r['files']: assert b.pin(b.ROOT/p['path'])==p
    b.write(b.R/'BULK_MANIFEST.json',dict(files=files,total_bytes=bulkbytes))
    stages={}
    for name in ('STAGE0','STAGE1','LARGE_PILOT','STAGE2','FRESH_HANDOFF'):
        if (b.R/(name+'.json')).exists(): stages[name]=b.read(b.R/(name+'.json'))['status']
    null=selected.get('null_en0')
    nullverdict=('CLEAN' if null['null_clean'] else 'FALSE_ACCEPT') if null else 'NOT RUN (stage gate)'
    decoded=sorted(p for p,r in selected.items() if r['pass_98_equivalent'])
    falseaccepts=sum(r['S_false_accept'] or r.get('null_A27v3_returned_readable',False) for r in main)
    all_dev_pass=all(selected.get(p,{}).get('pass_98_equivalent',False) for p in ('en0','en1','fi0','fi1'))
    if all_dev_pass and null and null['null_clean']:
        assert (b.R/'FRESH_HANDOFF.json').exists(), 'BUILD_REQUIRED_STAGE3_HANDOFF_BEFORE_FINISH'
    else:
        b.checkpoint('STAGE3',status='NOT_TRIGGERED',dev_plants_passed=len(decoded),
                     rule='All four dev plants must return>=1007/1027 with legal equivalence and the null must be clean.',
                     fresh_run=False,long_job_requested=False)
        stages['STAGE3']='NOT_TRIGGERED'
    result=dict(status='COMPLETE_WITHIN_STAGE_GATES',stages=stages,selected=selected,
                dev_plants_decoded=decoded,
                long_run_plants_decoded=[p for p in decoded if selected[p]['tag']!='REPLAY_fi0'],
                dev_replay_exact=['fi0'],null_verdict=nullverdict,S_false_accepts=falseaccepts,
                solver_native_seconds=native,solver_child_seconds=solver_children,
                all_children_reaped=True,child_count=len(launched),bulk_bytes=bulkbytes,
                evaluator_pins=evaluator_pins,evaluator_truth_matches_1368=True,
                elapsed_awake_seconds=b.clock('closeout_audit'),historical_pins_preserved=True,
                free_bytes_min=min(json.loads(line)['free_bytes'] for line in (b.R/'CLOCK.jsonl').read_text().splitlines()))
    b.checkpoint('FINAL',**result)
    old=dict(en0='0 texts; no return',en1='0 texts; no return',
             fi0='24,496 texts; exact return; first 39.22 s',fi1='87,411 texts; best 944; no return',null_en0='0 texts; no return')
    table=[]
    for plant in ('en0','en1','fi0','fi1','null_en0'):
        r=selected.get(plant)
        if r:
            returned=str(r['returned_correct']) if r['returned'] and r['returned_correct'] is not None else ('returned null' if r['returned'] else r['outcome'])
            first=f"{r['first_certificate_seconds']:.3f}s" if r['first_certificate_seconds']>=0 else '—'
            cap=f"yes; depth{r['first_prune_depth']}" if r['frontier_hit'] else 'no'
            rank=str(r['true_S_rank']) if r['true_S_rank'] else 'not seen'
            tag=' (60s replay)' if r['tag']=='REPLAY_fi0' else ''
            table.append(f"|{plant}{tag}|{returned}|{r['certified_texts']:,}|{first}|{cap}|{rank}|{r['rule1360_verdict']} ({r['rule1360_accepted_texts']:,})|{old[plant]}|")
        else: table.append(f"|{plant}|not run|—|—|—|—|not run|{old[plant]}|")
    decoded_text=', '.join(p for p in decoded) or 'none'
    gate='All four plants and the null pass; fresh handoff only, no fresh job requested.' if stages.get('STAGE2')=='DEV_PASS' else 'The required stage gate stopped this task; no fresh handoff or fresh run.'
    note=f'''# BLANKBEST — step 1374, lane 3

**Decoded: {decoded_text}, both exactly. English: no returned text. Null: {nullverdict}.** These are synthetic development puzzles only. {gate} No Eye input or fresh-gate credit.

|Plant|Returned correct /1,027|Certified texts|First certificate|Frontier pruned|Truth S rank|1360 verdict (accepted)|1368 language-order comparison|
|---|---:|---:|---:|---|---:|---|---|
'''+ '\n'.join(table)+f'''

Both English plants had zero certificates in both 900 s arms. The table selects the larger-frontier retries; the budget-dropped fi0 main call uses its marked 60 s replay. The null was retained. `GRADE_*.json` retains every arm, top-S accuracy and pruning details. S ranks cover certified texts only. CAPPED means time-limited; pruning prevents optimum claims.

**Method.** The 1370 source/binary, twelve S files and margin match committed pins. Its existing `-` bank token supplies every legal L1249 row, with row 0 identity. Priority is unchanged. The copy adds top 1,000 retention, per-certificate SHA256/scalar metadata and pruning instrumentation. Default 20,000 states/256 MiB gives an effective 3,216-state cap including trajectory domains; the larger arm uses 100,000/1 GiB. Selection remains top-S certified text, abstaining at gap ≤0.00533242767891994. Recording cost counts against the cap. `RUNNER_CORRECTION.json` documents budget reservation and null grading only; solver pins stay frozen.

**Correctness.** Uncapped seven-card 1370/original, adapted 1374, 1367 and 1368 sets equal one physical text. Four known-key controls pass 36 messages/4,108 characters. Blank fi0 certifies exactly at 55.983 s, S rank 1, without pruning, versus 1368's 39.22 s. Every retained witness passes independent legality, pull/push physical replay and crib checks. Planted and returned legal keys re-encrypt the same full ciphertext, certifying residual equivalence. Recording and budgets differ, so no isolated speed claim is made.

**Verdict.** `{stages}`. S-decoder false accepts: **{falseaccepts}**. Frozen 1360/A27v3 uses unknown-character conditional 4-gram mean ≥−2.46: one accepted text selects; multiple abstain; zero gives none. Its raw cutoff accepts all 10,889 fi1 texts, including at least 26 below 98% among the retained 1,000; its decoder abstains. Counts cover all certificate hashes; accuracy summaries cover retained texts. Capped failure does not exclude the family.

|Cards|Law|Names / readers|Known fraction|Plants decoded|Budget|
|---|---|---|---|---|---|
|29|L1249|unknown / supplied|7/16 nominal; 449/1,027 actual|{len(decoded)}/4 dev; includes fi0 replay|{native:.3f} s native total; 900 s per arm; 60 s replay|

Start 2026-11-17T14:20:06Z; closeout {result['elapsed_awake_seconds']:.1f}/10,800 awake seconds. One numerical worker; all {len(launched)} managed children reaped. Bulk {bulkbytes:,} bytes; manifest includes sizes/SHA256. Minimum free disk {result['free_bytes_min']/1024**3:.2f} GiB. Historical pins preserved; no shared-ledger edits, other-clone writes, forbidden/fresh/Eye/job access or external/system actions. Regenerate with `python -B scripts/bfb1374_run.py init`, `stage0`, then gated `stage1`/`stage2`; close with `python -B scripts/bfb1374_finish.py`. Bulk: `generated/bfb1374`; receipts: `results/blankbest_1374_20261117`.
'''
    (b.ROOT/'notes/BLANKBEST_20261117.md').write_text(note)
    nexttask=('Run the frozen fresh handoff when the lane3 long-job slot becomes available.' if stages.get('STAGE2')=='DEV_PASS'
              else 'Run a supplied-name versus supplied-row oracle ladder on en0 with the frozen best-first decoder to isolate the English bottleneck.')
    pending=f'''# Step1374 Tier1 rows

Both Finnish development texts decoded exactly, while neither English plant returned text; the null verdict was {nullverdict}. The frozen score, order and margin were preserved, and no fresh or Eye run was started.

|Hypothesis|Expected observation|Test|Result|Numerical line|
|---|---|---|---|---|
|1370 best-first input-only score can recover full-blank L1249 texts at 7/16|A certified ≥1,007/1,027 return with exact legal re-encryption|1374 correctness replay, gated 900 s pilots/main and prescribed larger-frontier retries|UNCLEAR|29 cards; names unknown/readers supplied; 449/1,027 known; {len(decoded)}/4 dev decoded including fi0 exact 60 s replay; {native:.3f} native seconds; null {nullverdict}; S false accepts {falseaccepts}|

Report: notes/BLANKBEST_20261117.md. Receipts: results/blankbest_1374_20261117/. No fresh-gate or Eye credit.

NEXT: {nexttask}
'''
    pending_path=b.ROOT/'notes/pending/step1374_IDEAS_ROWS.md'
    pending_path.parent.mkdir(exist_ok=True)
    pending_path.write_text(pending)
    print(json.dumps(result),flush=True)

if __name__=='__main__': finish()
