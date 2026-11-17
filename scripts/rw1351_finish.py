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
        unique={row['path']:row for row in [seal['final'],*seal['components']]}
        for row in unique.values():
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
    priority();clock('stage3_report_before')
    verdict=read(R/'VERDICT.json');audit_result=read(R/'AUDIT.json')
    assert verdict['status']=='FAIL' and verdict['reason']=='FUTILITY_0_OF_2_FIRST_ROUND'
    grades=[read(R/f'GRADE_{tag}.json') for tag in ('EN_a','FI_a')]
    next_task='Measure whether two legal transposition conjugations cover the missing row effects on these failed synthetic plants before designing another fresh gate.'
    lines=[
      '# ROWGATE — step 1351, lane 2', '',
      '**FAIL: 0/2 fresh plants certified. The round-1 futility rule stops the run: even two remaining successes could only give 2/4, below the required 3/4. The tracked frontier remains 511/1,027 (50%), steps 1298/1326.**', '',
      'No certified readable recovery appeared. Neither selected output re-encrypts exactly. EN_b, FI_b and the matched shuffled-suffix null remain sealed and unrun; no null resume is needed for this failed gate. No Eye ciphertext was read, hashed or fitted.', '',
      '|Case|Certified|Pool-only selected|Recombination top 0 / 1|Polish 0 / 1|Final selected|',
      '|---|---|---:|---:|---:|---:|']
    for g in grades:
        c=g['components']
        lines.append(f"|{g['tag']}|no|{g['pool_only']['correct']}|{c['top0']['correct']} / {c['top1']['correct']}|{c['polish0']['correct']} / {c['polish1']['correct']}|{g['final']['correct']}|")
    lines += ['',
      'All counts are out of 1,027 and include 385 supplied characters. Uncertified outputs are projections. Selection used ciphertext certification and the unchanged objective; answer accuracy was measured only after both pipeline outputs were sealed. EN_a polish added 6 and 9 correct characters to its respective starts; FI_a added 2 and lost 9. The frozen objective selected 467 and 561, rather than the answer-oracle best counts.', '',
      '|Case|Individual restarts certified|Pool union / 26|Expanded neighbour bank / 26|Pool union at restarts 1–6|',
      '|---|---:|---:|---:|---|']
    for g in grades:
        curve=', '.join(map(str,g['pool_coverage_curve']))
        lines.append(f"|{g['tag']}|0/6|{g['pool_union_coverage']}|{len(g['expanded_bank']['expanded_equivalent_rows'])}|{curve}|")
    lines += ['',
      '**Failure component: insufficient row coverage in both cases.** A row counts only if substituting it into the otherwise planted key preserves all nine ciphertexts. The fixed identity row is excluded. The finite post-seal C++ oracle agrees with the Python pool measurement, and its expanded candidate counts exactly match the frozen binary. Even all legal one-transposition neighbours leave eight EN_a and seven FI_a row effects uncovered. This conditional diagnostic does not prove joint key impossibility; unrestricted polish also failed. No diagnostic fed back into search.', '',
      'The unchanged pipeline allocated 6,180 seconds per case: three 1,200-second and three 600-second restarts, 180-second recombination, and two 300-second polishes. Both frozen binaries match their SHA-256 pins. All four fresh known-key controls pass (36 messages, 4,108 characters); saved 1348 EN0 replays 1,027/1,027 with exact physical re-encryption. A successful fresh certificate required a legal key, exact encryption and inverse decoding of all nine messages, at least 1,007 correct characters, and a legal same-ciphertext witness for every residual difference.', '',
      'PG3688/1870 (EN) and PG13564/15023 (FI) were committed by IDs/hashes and pushed before generation. ID, normalized title, provider-alias and normalized-body checks cover the frozen exclusion chain plus contemporaneous lane-1 reservations; 27 distinct excluded public bodies were checked. Public pglaf mirrors resolved Gutenberg HTTP 503 responses. All answers and the null were sealed before any solver call. Separation was procedural, without an OS-isolation claim.', '',
      'Infrastructure: copied binaries initially lacked execute permission. Their completed prefix preparations were reused; the repair delay stayed inside the original first-call caps, reducing available native search time. No seed, model, search setting or budget changed. A concurrent push later required a clean checkpoint rebase; sealed outputs were retained with zero solver recalls. Failed logs and repair receipts are preserved.', '',
      f"Independent audit: {audit_result['keys_replayed']} output keys replayed exactly for text, score and hit counts; all recorded workers/helpers timed and reaped. Peak two numerical workers, one thread each. Start 2026-11-17T03:01:44Z; closeout checkpoint {clock('report_clock'):.1f}/14,400 awake seconds. Initial disk 96.13 GiB; observed minimum {audit_result['minimum_observed_free_bytes']/1024**3:.2f} GiB; launch floor 6 GiB. Bulk/temp/cache only generated/rw1351; compact receipts results/rowgate_1351_20261117. Shared lane-1 ledgers untouched. This is a failed synthetic practice gate, with no model exclusion, Eye run or p83/owner-gate credit.", '',
      'NEXT: '+next_task]
    (ROOT/'notes/ROWGATE_20261117.md').write_text('\n'.join(lines)+'\n')
    pending=[
      '# Step 1351 Tier 1 rows', '',
      '|Hypothesis|Expected observation|Test|Result|Numbers|',
      '|---|---|---|---|---|',
      '|Frozen 1348 row pooling generalizes to unseen 29-card practice messages at 3/8 known|At least 3/4 certified and matched null uncertified/unreadable|Frozen six-restart pool, legal neighbours, names reassignment and polish; fresh 2 EN + 2 FI sealed before calls|NOTHING — fresh gate failed by futility|0/2 completed; EN_a 467/1027, FI_a 561/1027; pool coverage 13/26 and 18/26, expanded 18/26 and 19/26; 6,180 seconds/case|', '',
      'The frozen pipeline certified neither completed fresh practice plant, so the futility rule stopped the gate before round 2 and no certified readable recovery appeared.',
      'The validated frontier remains 511/1,027 (50%) for the 29-card family with supplied readers and unknown names/moves; both failures have insufficient row coverage, and no Eye input was read, hashed or fitted.', '']
    (ROOT/'notes/pending/step1351_IDEAS_ROWS.md').write_text('\n'.join(pending))
    dump('CLOSE',dict(utc=utc(),verdict='FAIL',certified=0,completed=2,readable_certified_recovery=False,unrun=['EN_b','FI_b','null'],tracked_row=dict(cards=29,alphabet=27,known=511,total=1027,fraction='50%',steps='1298/1326',new_row=False),awake_seconds=clock('stage3_report_after'),report=pin(ROOT/'notes/ROWGATE_20261117.md'),pending=pin(ROOT/'notes/pending/step1351_IDEAS_ROWS.md'),next=next_task))
    checkpoint('final replay audit, failed gate report and pending Tier1 row')
if __name__=='__main__':globals()[sys.argv[1]]()
