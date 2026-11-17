"""Independent sealed-key replay, compact report and task-owned bulk manifest."""
from rw1351_common import *
import types
def audit():
    priority();clock('stage3_audit_before')
    sealed=read(R/'SEALED_INPUTS.json')
    for v in sealed['plants']:
        for field in ('input','answer'):assert pin(ROOT/v[field]['path'])==v[field]
    assert pin(ROOT/sealed['null']['input']['path'])==sealed['null']['input']
    tables={lang:{k:v for k,v in np.load(G/f'lm_{lang}.npz').items()} for lang in ('en','fi')}
    ns=dict(globals());ns['np']=types.SimpleNamespace(load=lambda path:tables['en' if '_en.' in str(path) else 'fi'],argmax=np.argmax)
    defs(ROOT/'scripts/tq1283_replay.py',{'projection'},ns)
    checks=[];actual=[];physical_chars=0
    for tag in TAGS+['null']:
        sp=R/f'SEALED_{tag}.json'
        if not sp.exists():continue
        seal=read(sp);p=read(G/f'inputs/{tag}.json')
        grade=read(R/f'GRADE_{tag}.json');assert seal['sealed_utc']<grade['graded_utc']
        for row in [seal['final'],*seal['components']]:
            path=ROOT/row['path'];assert pin(path)==row
            o=read(path);v=ns['projection'](p,o['key'])
            assert legal(o['key'],29) and v['text']==o['plaintext']
            assert abs(v['objective']-o['objective'])<1e-7
            assert v['reader_hits']==o['reader_hits'] and v['crib_hits']==o['crib_hits']
            lm=sum(float(tables[p['language']][f'lp{min(i+1,4)}'][tuple(body[max(0,i-3):i+1])]) for body in o['plaintext'] for i in range(len(body)))
            assert abs(lm-o['lm'])<1e-7
            cert=certificate(p,o['key'],o['plaintext'])
            if cert:
                assert physical(o['plaintext'],o['key'],29)==p['ciphertext'];physical_chars+=1027
            checks.append(dict(path=row['path'],projection_and_objective_exact=True,certified=cert))
        if tag!='null':
            a=read(G/f'answers/{tag}.json');f=read(ROOT/seal['final']['path'])
            count=sum(x==y for r,s in zip(a['plaintext'],f['plaintext']) for x,y in zip(r,s))
            assert count==grade['final']['correct']
            if grade['final']['certified']:
                assert count>=1007 and certificate(p,f['key'],f['plaintext'])
                assert physical(a['plaintext'],a['key'],29)==physical(f['plaintext'],f['key'],29)==p['ciphertext']
            actual.append(dict(tag=tag,correct=count,certified=grade['final']['certified'],grade_matches=True))
    launch_counts={};peaks={}
    for name in ('CHILDREN','HELPERS'):
        path=R/(name+'.jsonl')
        if not path.exists():continue
        events=list(map(json.loads,path.read_text().splitlines()))
        launched=[v['pid'] for v in events if v['event']=='launch'];reaped=[v['pid'] for v in events if v['event']=='reap']
        assert sorted(launched)==sorted(reaped),(name,'UNREAPED')
        for v in events:
            if v['event']!='reap' or v['returncode']==0:continue
            admin=read(R/'CHECKPOINT_REPAIR.json') if (R/'CHECKPOINT_REPAIR.json').exists() else {}
            if name=='CHILDREN' and any(v==row for row in admin.get('failed_administrative_reaps',[])):continue
            repair=R/f'REPAIR_{v.get("label","")}.json'
            assert name=='CHILDREN' and repair.exists() and v['returncode']==1 and v['utc']<read(repair)['utc'],('UNEXPECTED_CHILD_FAILURE',v)
        launch_counts[name]=len(launched)
        if name=='CHILDREN':
            live=set();peak=0
            for v in events:
                if v.get('label') not in TAGS+['null']:continue
                if v['event']=='launch':live.add(v['pid']);peak=max(peak,len(live))
                else:live.remove(v['pid'])
            assert peak<=2;peaks['numerical_workers']=peak
    for field,name in (('binary','search'),('recombination_binary','recombine')):
        assert pin(G/name)['sha256']==FREEZE[field]['sha256']
    assert pin(ROOT/'results/rowpool_1348_20261117/FREEZE.json')==read(R/'STAGE0.json')['freeze']
    for row in read(R/'FROZEN_LM_CHECK.json')['tables']:assert pin(ROOT/row['path'])==row
    for row in read(R/'STAGE0.json')['dependencies']:assert pin(ROOT/row['path'])==row
    clocks=list(map(json.loads,(R/'CLOCK.jsonl').read_text().splitlines()))
    dump('AUDIT',dict(status='PASS',keys_replayed=len(checks),checks=checks,final_grades=actual,certified_physical_characters=physical_chars,all_outputs_sealed_before_grades=True,all_recorded_children_timed_and_reaped=True,children=launch_counts,peak=peaks,minimum_observed_free_bytes=min(v['free_bytes'] for v in clocks),frozen_binaries_and_dependencies_unchanged=True,owner_gate_credit=0,p83_credit=0))
    dump('BULK_MANIFEST',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(v in ('tmp','cache') for v in p.relative_to(G).parts)],excluded='Task-local tmp/cache only',regeneration=[f'{PY} -B scripts/rw1351_common.py stage0',f'{PY} -B scripts/rw1351_select.py choose',f'{PY} -B scripts/rw1351_select.py generate',f'{PY} -B scripts/rw1351_run.py run',f'{PY} -B scripts/rw1351_finish.py audit'],preservation='Regenerate in a fresh isolated checkout with a new authorized task clock; preserve these sealed outputs. Timing-limited output varies with machine load.',dependencies='Python3.12 numpy scipy; frozen1298 and1348 macOS arm64 executables; at most2 workers,1 numerical thread each.',sources='Four public Project Gutenberg works; public mirror URLs and original/header/normalized pins in SOURCES.json; inherited public geometry only. No Eye ciphertext read/hash/fit.'))
    clock('stage3_audit_after')
def supplement():
    # Small post-seal finite verification only; never a pipeline input.
    from rw1351_run import expanded_coverage
    priority();clock('postseal_coverage_before')
    for tag in TAGS:
        path=R/f'GRADE_{tag}.json'
        if not path.exists():continue
        g=read(path)
        if 'expanded_bank' not in g:
            p=read(G/f'inputs/{tag}.json');a=read(G/f'answers/{tag}.json')
            v=expanded_coverage(p,a,tag,g['pool_union_rows']);g['expanded_bank']=v
            if not g['final']['certified']:g['failure_component']='coverage_present_but_recombination_missed' if len(v['expanded_equivalent_rows'])==26 else 'expanded_candidate_coverage_too_low'
            dump('GRADE_'+tag,g)
    clock('postseal_coverage_after')
def report():
    clock('stage3_report_before');v=read(R/'VERDICT.json');a=read(R/'AUDIT.json')
    grades=[read(R/f'GRADE_{t}.json') for t in TAGS if (R/f'GRADE_{t}.json').exists()]
    wins=sum(g['final']['certified'] for g in grades)
    readable=any(g['final']['certified'] for g in grades)
    if v['status']=='FAIL':
        lead=f'**FAIL: the frozen pipeline certified {wins}/{len(grades)} completed fresh plants. '+('Round1 was0/2, so the futility rule stopped the run: even two remaining successes could only give2/4.' if v['reason']=='FUTILITY_0_OF_2_FIRST_ROUND' else 'At least3/4 were required.')+' The tracked frontier remains511/1027 (50%),1298/1326.**'
    elif v['status']=='PENDING_NULL':lead=f'**PENDING NULL: {wins}/4 fresh plants certify, but the matched null remains sealed because fewer than6500 seconds remained. No new tracked row until the null passes; exact remaining6180worker-seconds are in RESUME.json.**'
    elif v['status']=='PASS':lead=f'**PASS: {wins}/4 fresh plants certify and the matched null is uncertified and rejected by frozen readability. New practice row:29cards,385/1027 (3/8) known, supplied readers, names/moves unknown,6180worker-seconds/case.**'
    else:lead=f'**{v["status"]}: {wins}/{len(grades)} completed fresh plants certify; time-limit details are in VERDICT.json. The tracked frontier stays50%.**'
    lines=['# ROWGATE — step1351, lane2','',lead,'',('Readable synthetic practice text was recovered.' if readable else 'No certified readable recovery appeared.')+' No Eye ciphertext was read, hashed or fitted.','', '|Case|Certified|Correct /1027|Pool union /26|Best pool-only|Recombined +polish|', '|---|---|---:|---:|---:|---:|']
    for tag in TAGS:
        g=next((g for g in grades if g['tag']==tag),None)
        if g:
            lines.append(f'|{tag}|'+('yes' if g['final']['certified'] else 'no')+f'|{g["final"]["correct"]}|{g["pool_union_coverage"]}|{g["pool_only"]["correct"]}'+(' certified' if g['pool_only']['certified'] else '')+f'|{g["recombined_with_polish"]["correct"]}'+(' certified' if g['recombined_with_polish']['certified'] else '')+'|')
        else:lines.append(f'|{tag}|not run|—|—|—|—|')
    lines+=['','Every reported certificate requires a legal L1249 key, exact encryption and independent inverse decoding of all nine messages, supplied-prefix agreement, at least1007/1027 correct, and both legal keys producing identical full ciphertext. Counts for uncertified outputs are projections, including385 supplied characters.','']
    for g in grades:
        c=g['components'];top=max(c['top0']['correct'],c['top1']['correct']);polish=max(c['polish0']['correct'],c['polish1']['correct'])
        lines.append(f'{g["tag"]}: pool restarts individually certified {sum(r["certified"] for r in g["pool"])}/6; union curve '+', '.join(map(str,g['pool_coverage_curve']))+f'/26. Recombination retained-top maximum {top}/1027; polished maximum {polish}/1027. '+('Final certificate passes; residuals='+str(1027-g['final']['correct'])+'.' if g['final']['certified'] else 'Failure component: '+g['failure_component'].replace('_',' ')+'.'))
    lines+=['','Pool coverage is oracle grading after the full pipeline is sealed: a substituted row must preserve encryption with every other planted component fixed. Incomplete original-pool coverage does not prove absence from the larger legal-neighbour search set. No coverage result was fed back into the search.','']
    if (R/'GRADE_null.json').exists():
        n=read(R/'GRADE_null.json');lines.append(f'Null: certified={n["certified"]}, frozen EN A27v3 readable={n["readable"]}; independent scalar readability agrees.')
    else:lines.append('Null: generated and sealed; not run. '+('Futility made3/4 impossible.' if v.get('reason')=='FUTILITY_0_OF_2_FIRST_ROUND' else 'See the gate verdict and any RESUME.json.'))
    lines+=['','The four works were reserved by IDs/hashes and pushed before generation: PG3688/1870 (EN), PG13564/15023 (FI). IDs, title/provider aliases and normalized hashes were checked against the frozen exclusion chain and lane1 source reservations;27 distinct old bodies were normalized from hash-checked public corpus files. Gutenberg returned503; its public pglaf mirror supplied the works. All four known-key round trips pass (36messages,4108characters); both binaries match the freeze byte for byte; saved1348 EN0 replays1027/1027. Answers were sealed before any solver, and pipeline outputs before grading; separation is procedural, without an OS-isolation claim.','',f'Independent audit passes for{a["keys_replayed"]} keys and{a["certified_physical_characters"]} certified-output characters. Max2 numerical workers, one thread each; all recorded helper/worker children timed and reaped. Start2026-11-17T03:01:44Z; research/report clock {clock("report_clock"):.1f}/14400awake seconds; minimum observed disk {a["minimum_observed_free_bytes"]/1024**3:.2f}GiB (6GiB launch floor). Bulk/cache/temp only generated/rw1351; compact receipts results/rowgate_1351_20261117. Shared lane1 ledgers untouched. No owner-gate/p83 credit or model exclusion.','']
    nexttask='Run the sealed matched null with the unchanged6180worker-second pipeline and frozen readability rule.' if v['status']=='PENDING_NULL' else 'Test whether the frozen legal-neighbour bank contains ciphertext-equivalent rows for every letter in these failed fresh plants, separating candidate coverage from recombination search.'
    lines.insert(-1,'Infrastructure correction: binary copies initially lacked executable permission; two controllers exited before native execution. Completed prefix preparation was reused, and repair/idle time was charged inside the original first1200second allocations. Seeds, binary bytes, solver settings and all later caps stayed unchanged; failed logs are preserved.')
    lines.insert(-1,'')
    lines.append('NEXT: '+nexttask)
    (ROOT/'notes/ROWGATE_20261117.md').write_text('\n'.join(lines)+'\n')
    pending=['# Step1351 Tier1 rows','', '|Hypothesis|Expected observation|Test|Result|Numbers|','|---|---|---|---|---|',f'|Frozen1348 row pooling generalizes to fresh29-card practice puzzles at3/8 known|At least3/4 certified plus unreadable, uncertified matched null|Unchanged six-restarter pool +legal-neighbour recombination +two polishes; frozen seeds, sealed fresh2EN+2FI|'+('SIGNAL (practice only)' if v['status']=='PASS' else 'UNCLEAR (null pending)' if v['status']=='PENDING_NULL' else 'NOTHING')+f'|{wins}/{len(grades)} completed;6180worker-seconds/case; tracked '+('385/1027' if v['status']=='PASS' else '511/1027 unchanged')+'|','',f'The frozen row-pool pipeline certified{wins}/{len(grades)} completed fresh synthetic practice plants; '+('readable synthetic text appeared.' if readable else 'no certified readable recovery appeared.')+' '+('The matched null is pending.' if v['status']=='PENDING_NULL' else 'The gate verdict is'+v['status']+'.'), 'The tracked known-text frontier '+('moves to385/1027 (3/8) for this29-card practice family.' if v['status']=='PASS' else 'remains511/1027 (50%) for this29-card practice family.')+' No Eye input was read, hashed or fitted; see notes/ROWGATE_20261117.md.','']
    pending=pending[:5]+['',f'The frozen row-pool pipeline certified {wins}/{len(grades)} completed fresh synthetic practice plants, '+('with readable synthetic text recovered' if readable else 'with no certified readable recovery')+f'; the recorded verdict is {v["status"]}.', 'The tracked known-text frontier '+('moves to 385/1027 (3/8)' if v['status']=='PASS' else 'remains 511/1027 (50%)')+' for this 29-card practice family, and no Eye input was read, hashed or fitted.','']
    (ROOT/'notes/pending/step1351_IDEAS_ROWS.md').write_text('\n'.join(pending))
    dump('CLOSE',dict(utc=utc(),verdict=v['status'],certified=wins,completed=len(grades),readable_synthetic_recovery=readable,awake_seconds=clock('stage3_report_after'),report=pin(ROOT/'notes/ROWGATE_20261117.md'),pending=pin(ROOT/'notes/pending/step1351_IDEAS_ROWS.md'),next=nexttask))
    checkpoint('final audit report and pending Tier1 rows')
if __name__=='__main__':globals()[sys.argv[1]]()
