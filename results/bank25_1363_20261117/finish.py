"""Close the synthetic BANK25 development study; no search is called."""
import run as a
from run import *

def main():
    import numpy as np, scipy
    a.np=np
    s=read(R/'STAGE2.json');assert s['status'] in ('STOP','INCOMPLETE_TIME_LIMIT')
    clock('final_audit_before',True)
    # Grade the additional six pool projections only after both arms are sealed.
    extra=[];features=readability_functions()
    for tag in ('FI_a','EN1'):
        if not (R/f'CASE_{tag}.json').exists():continue
        for j in range(6):
            p=G/f'outputs/{tag}_pool{j}.json';g=grade(tag,p)
            g.update(tag=tag,restart=j,A27v3=features(read(p)['plaintext']))
            extra.append(g)
    dump('ADDITIONAL_POOL_GRADES',dict(rows=extra,graded_after_all_case_arm_seals=True))
    # Recheck only the exact historical allowlist; never enumerate old folders.
    checked=[];st0=read(R/'STAGE0.json')
    for v in st0['source_pins']+st0['binaries']+st0['local_binaries']:
        assert pin(ROOT/v['path'])==v;checked.append(v)
    for item in st0['inputs']:
        for field in ('old','new','native'):assert pin(ROOT/item[field]['path'])==item[field]
    for row in st0['roundtrips']:assert pin(ROOT/row['answer']['path'])==row['answer']
    old=read(ROOT/'results/bank2_1358_20261117/STAGE0.json')
    for tag in TAGS:
        for v in old['pools'][tag]['sources']:assert pin(ROOT/v['path'])==v;checked.append(v)
    workers=[json.loads(x) for x in (R/'WORKERS.jsonl').read_text().splitlines()]
    live=set();peak=0
    for x in workers:
        if x['event']=='launch':live.add(x['pid']);peak=max(peak,len(live))
        else:assert x['pid'] in live;live.remove(x['pid']);assert x['returncode']==0
    assert not live and peak<=2
    children=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    assert sorted(x['pid'] for x in children if x['event']=='launch')==sorted(x['pid'] for x in children if x['event']=='reap')
    nonzero=[x for x in children if x['event']=='reap' and x['returncode']]
    assert all(x['label']=='rebase' and x['returncode']==128 for x in nonzero)
    helpers=[json.loads(x) for x in (R/'HELPERS.jsonl').read_text().splitlines()]
    assert sorted(x['pid'] for x in helpers if x['event']=='launch')==sorted(x['pid'] for x in helpers if x['event']=='reap')
    assert all(x['returncode']==0 for x in helpers if x['event']=='reap')
    assert collections.Counter(tuple(x['argv']) for x in helpers if x['event']=='run_start')==collections.Counter(tuple(x['argv']) for x in helpers if x['event']=='run_reaped')
    stage1=read(R/'STAGE1.json')
    for row in stage1['rows']:
        for x in row['endpoints']:assert pin(ROOT/x['output']['path'])==x['output']
    for row in s['rows']:
        tag=row['tag']
        for arm in ('one','two'):
            seal=read(R/f'SEALED_{tag}_{arm}.json')
            for v in [seal['output'],*seal['components'],seal['receipt'],seal['bank']]:assert pin(ROOT/v['path'])==v
    clocks=[json.loads(x) for x in (R/'CLOCK.jsonl').read_text().splitlines()]
    minimum=min(x['free_bytes'] for x in clocks)
    assert minimum>=6*1024**3
    dump('AUDIT',dict(status='PASS',peak_numerical_workers=peak,numerical_threads=1,all_recorded_workers_helpers_children_reaped=True,
        nonzero_children=nonzero,bookkeeping_failure_only=True,solver_recalls=0,minimum_free_bytes=minimum,
        frozen_allowlist_rechecked=checked,known_inputs_unchanged=True,answer_use='Known-key round trips and grading only; no planted answer in search or selection',
        direct_conjugation_checks=sum(x['diagnostic']['conjugation_checks'] for x in stage1['rows']),
        independent_checks='Full legal-universe BFS matches frozen one-step sets, frozen two-step base sizes, frozen two-step equivalence coverage and hypergeometric probabilities. Every graded projection matches independent decode/objective/hit replay; A27v3 matches scalar replay.',
        python=sys.version,numpy=np.__version__,scipy=scipy.__version__,awake_seconds=clock('final_audit_after')))
    if s['status']=='INCOMPLETE_TIME_LIMIT':
        dump('DEV_HANDOFF',dict(created_utc=utc(),unrun=s['unrun'],reason=s['reason'],nominal_worker_seconds_per_case=6960,
            full_case_two_worker_wall_seconds=3780,inputs=[x for x in st0['inputs'] if x['tag'] in s['unrun']],
            commands_for_new_authorized_clock=['run.py pool_child TAG J for J=0..5 (1200,1200,1200,600,600,600 seconds; seeds in STAGE0)',
                'run.make_pool(TAG); run.build_bank(TAG,1); run.build_bank(TAG,2,1); append bank seals only to the own RUN_FREEZE copy',
                'run.py pipeline TAG one and run.py pipeline TAG two,780 seconds each; seal both before run.arm_grades([TAG])'],
            preserve_completed=True,worker_source=pin(R/'run.py'),settings=pin(R/'RUN_FREEZE.json'),policy=pin(R/'CONTINUATION_POLICY.json'),
            transfer='Copy only exact pinned task files into the next executor own clone; never write this source clone. A new owner-authorized task clock is required. No fresh gate yet.'))
    report(stage1,s,minimum)
    dump('BULK_MANIFEST',dict(created_utc=utc(),files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],
        commands_used=[f'{PY} -B results/bank25_1363_20261117/run.py '+x for x in ('stage0','stage1_pool','stage1_grade','stage2_freeze','stage2_pilot')]+
            [f'{PY} -B results/bank25_1363_20261117/continue.py freeze',f'{PY} -B results/bank25_1363_20261117/continue.py main',f'{PY} -B results/bank25_1363_20261117/finish.py'],
        regeneration='Exact per-child argv, budgets and seeds are in WORKERS/HELPERS/CHILDREN plus STAGE0 and RUN_FREEZE. Replay only in a newly authorized task with a fresh clock/output destination; do not overwrite sealed receipts. Timed heuristic outputs are not claimed byte-reproducible across machine load.',
        source_files=[pin(R/n) for n in ('run.py','continue.py','diagnostic.cpp','finish.py','progress.py')]))
    dump('CLOSE',dict(utc=utc(),status=s['status'],certified=s['certified'],completed=s['completed_plants'],unrun=s['unrun'],
        fresh_handoff_exists=False,fresh_solver_calls=0,owner_gate_credit=0,p83_credit=0,tracked_frontier='511/1027 (50%),1298/1326 unchanged',
        awake_seconds=clock('close'),report=pin(ROOT/'notes/BANK25_20261117.md'),pending=pin(ROOT/'notes/pending/step1363_IDEAS_ROWS.md')))

def report(stage1,s,minimum):
    count=s['certified'];complete=s['completed_plants'];unrun=', '.join(s['unrun']) or 'none'
    first=f"**{s['status']}: two-step recombination certifies {count['two']}/{complete} tested plants, versus {count['one']}/{complete} one-step controls.**"
    if s['status']=='STOP':first+=' '+f"{unrun} is unrun; even its success would give at most {count['two']+len(s['unrun'])}/4 two-step certificates, below the required two."
    else:first+=' The remaining full case cannot fit the carried Stage2 ceiling; no shortened call was launched.'
    lines=['# BANK25 — step 1363, lane 2','',first,'','No new certified readable recovery appeared. Readable synthetic text appears only in the known-key controls and saved 1358 EN_a replay. No Eye input was read, hashed or fitted.','',
        '|Plant|25% pool / one / two / three, /26|Random one / two|3/8 one / two, /26|25% restart endpoints|3/8 counterparts|','|---|---|---|---|---|---|']
    for r in stage1['rows']:
        c=r['depth_coverage'];o=r['old38']
        lines.append(f"|{r['tag']}|{c[0]} / {r['one_coverage']} / {r['two_coverage']} / {c[3]}|{r['random_one']:.2f} / {r['random_two']:.2f}|{o['one_coverage']} / {o['two_coverage']}|"+', '.join(str(x['correct']) for x in r['endpoints'])+'|'+', '.join(str(x['old38_correct']) for x in r['endpoints'])+'|')
    lines+=['','Stage1 GO: EN_a’s two-step bank covers 26/26 and beats random by 6.84 rows. FI0 covers 23/26; three steps cover 24. Its missing letter 5 needs three legal conjugations; letters 7 and 14 have no equivalent row in any pooled conjugacy component. EN_a ranges at depths 0/1/2/3 are 1–6 / 52–272 / 402–1955 / 702–6579 rows per letter. FI0 ranges are 1–6 / 1–229 / 1–756 / 1–756; its frozen repaired two-step bank is 54–1000. Per-letter sizes and exact distances are in STAGE1.json.','',
        'Coverage substitutes one row into the remaining true key and requires exact all-nine encryption. The frozen small-bank fallback applies to depth two; depth three is counting only, without recombination. The direct conjugation definition, full BFS, frozen builder/grader and hypergeometric controls agree. Proposal totals at 25% versus 3/8: EN_a 28,318,012 versus 45,769,988; FI0 28,606,747 versus 40,687,391. Budgets and seeds match; proposal counts do not. This is development evidence, with no causal or family-exclusion claim.','',
        '|Plant|One-step correct / certified|Two-step correct / certified|','|---|---|---|']
    for r in s['rows']:lines.append(f"|{r['tag']}|{r['one']['correct']} / {'yes' if r['one']['certified'] else 'no'}|{r['two']['correct']} / {'yes' if r['two']['certified'] else 'no'}|")
    lines+=['',f"{unrun} is unrun. Each arm uses 180s ascent plus two 300s polishes. Every selected/top/polished projection has frozen A27v3 and independent scalar replay in STAGE2; pool grades are in STAGE1 and ADDITIONAL_POOL_GRADES. Uncertified counts include 253 supplied characters and describe projections, not recovered text.",'',
        'The requested two additional cases need 116 wall minutes after the 26-minute pilot on two workers: 142 minutes total, exceeding Stage 2’s 90-minute ceiling plus unused prior time. The continuation order FI_a then EN1 and futility/time rules were committed before pilot grading. FI_a received its full six-restart pool and both arms; no completed solver call was repeated. A full remaining EN1 case would need 63 minutes, beyond the carried Stage2 ceiling.','',
        'Stage0 PASS: frozen source/binary pins match, four known-key round trips pass 36 messages / 4,108 characters, and the saved EN_a certificate payload replays exactly. Only crib tokens change from the 3/8 inputs: floor(length/4) yields prefixes 24,25,29,25,34,30,29,29,28, totaling 253. Input/text/key hashes are preserved in STAGE0.','',
        '|Cards|Law|Names / readers|Known|Scope|Budget per case|','|---|---|---|---|---|---|',f"|29|L1249|unknown / supplied|253/1,027 (25%)|dev {s['status']}|5,400 worker-s shared pool +780 worker-s/arm|",'',
        f"Fresh handoff: none; no fresh works generated or fresh solver run. Start 2026-11-17T08:30:01Z; closeout {clock('report'):.1f}/14,400 awake seconds. Peak two single-thread numerical workers, all recorded solver children/helpers reaped; minimum disk {minimum/1024**3:.2f}GiB against 6 GiB floor. Bulk/temp/cache only generated/b25_1363. Receipt-only Git/checkpoint repairs required zero solver recalls. Shared lane 1 ledgers and all frozen pins preserved; tracked frontier 511/1,027 (50%), owner/p83 credit zero.",'',
        'NEXT: Run the full-coverage EN_a 25% two-step recombination with true names supplied to isolate the joint naming bottleneck.' if s['status']=='STOP' else 'NEXT: Complete the frozen EN1 case under a new authorized clock to resolve the development rule.','']
    (ROOT/'notes/BANK25_20261117.md').write_text('\n'.join(lines))
    summary='Two-step banks cover all 26 EN_a rows and 23 FI0 rows at 25%, versus 26/26 on both at 3/8. '+f"Matched recombination certifies {count['two']}/{complete} tested plants versus {count['one']}/{complete} one-step controls, with {unrun} unrun and no fresh handoff or Eye access."
    (ROOT/'notes/pending/step1363_IDEAS_ROWS.md').write_text('|Hypothesis|Falsifier|Test|Result|Evidence|\n|---|---|---|---|---|\n|Six-restart pools stay within two conjugations at 25%|Neither pilot covers 24/26 with a 4-row random-bank lift|Frozen 1348 pools and 1358 banks, same dev texts/keys/seeds|GO, synthetic diagnostic only — EN_a 26 versus 19.162 expected; FI0 23 versus 18.315; three-step 26/24|results/bank25_1363_20261117/STAGE1.json|\n'+
        f"|Frozen two-step recombination certifies the 25% rung|Fewer than 2/4 two-step certificates or control not lower|780 worker-s/arm; sealed outputs; physical/equivalence and frozen A27v3 grading|{s['status']} — two {count['two']}/{complete}, one {count['one']}/{complete}; {unrun} unrun|results/bank25_1363_20261117/STAGE2.json|\n\n"+summary+'\n')

if __name__=='__main__':main()
