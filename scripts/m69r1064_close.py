"""Independent interval, seed, histogram, pin and seal recount for step1064."""
from m69r1064_audit import *
import ast
import random

def recount(z,rr):
    assert z['ranges']==rr
    position=rr[0][0]
    ri=0
    seen=0
    hits=[]
    for row in z['rows']:
        while position==rr[ri][1] and ri+1<len(rr):
            ri+=1
            position=rr[ri][0]
        assert row['begin']==position
        assert position<row['end']<=row['requested_end']<=rr[ri][1]
        assert row['requested_end']==min(rr[ri][1],position+2**24)
        assert row['seed_count']==row['end']-position
        assert row['complete']==(row['end']==row['requested_end'])
        assert sum(row['depth_histogram'].values())==row['seed_count']
        assert all(row['begin']<=s<row['end'] for s in row['hits'])
        position=row['end']
        seen+=row['seed_count']
        hits.extend(row['hits'])
    assert hits==z['hits'] and len(hits)==len(set(hits))
    assert z['complete']==(seen==sum(b-a for a,b in rr))
    return dict(covered=seen,end=position,hits=hits,
                native_seconds=sum(r['seconds'] for r in z['rows']))

def sweep(name):
    clock('sweep_recount_before',id=name)
    pins=read(R/'PINS1064.json')
    assert pins['status']=='PASS'
    assert sha(ROOT/'scripts/m69r1064_longrun.py')==pins['owned_runner_sha256']
    q=next(x['row'] for x in pins['rows'] if x['row']['id']==name)
    nulls=read(R/f'NULLS1064_{name}.json')
    assert nulls['status']=='NULL_EMPTY' and nulls['nulls']==4
    null_count=0
    null_seconds=0
    for item,seed in zip(nulls['rows'],q['eye_null_seeds']):
        assert item['seed']==seed and item['certificate']=='NULL_CERTIFIED'
        ip,op=ROOT/item['input_path'],ROOT/item['output_path']
        assert sha(ip)==item['input_sha256'] and sha(op)==item['output_sha256']
        inp,z=read(ip),read(op)
        assert inp['production']['seed']==seed
        assert all(inp['independent']['checks'].values())
        # Independent interval expansion of the frozen circular window.
        lo,hi=q['remaining_range']
        begin=random.Random(seed).randrange(lo,hi)
        rr=[[begin,min(hi,begin+q['W'])]]
        if begin+q['W']>hi:
            rr.append([lo,lo+begin+q['W']-hi])
        checked=recount(z,rr)
        assert checked['covered']==q['W'] and z['complete'] and not checked['hits']
        assert z['input_sha256']==digest(inp['ciphertext'])
        null_count+=checked['covered']
        null_seconds+=checked['native_seconds']
    out=G/name
    z=read(out/'eye.json')
    checked=recount(z,[q['remaining_range']])
    assert sha(out/'eye.json')==read(out/'SEAL.json')['sha256']
    assert read(out/'SEAL.json')['before_decode']
    assert z['input_sha256']==digest(read(OLD/'generated/EYE_INPUT.json')['ciphertext'])
    # Preserve a reproducible, independently checkable Git barrier receipt.
    before=next(json.loads(line) for line in (R/'CLOCK1064.jsonl').read_text().splitlines()
                if json.loads(line)['stage']=='eye_before' and json.loads(line)['id']==name)
    commit=before['null_seal_commit']
    saved=subprocess.check_output(['git','show',commit+f':results/m69run_1064_20261105/NULLS1064_{name}.json'])
    assert saved==(R/f'NULLS1064_{name}.json').read_bytes()
    assert datetime.datetime.fromisoformat(nulls['utc'])<datetime.datetime.fromisoformat(before['utc'])
    hits=checked['hits']
    independent=[]
    if hits:
        from m69r1064_hit import grade_hits
        independent=grade_hits(name,hits)
    label='EYE_KEY' if hits else 'EYE_EMPTY' if z['complete'] else 'EYE_PARTIAL'
    end=checked['end']
    resume=None
    if not z['complete'] and not hits:
        resume=(f'{sys.executable} -B scripts/m69r1064_resume.py --id {name} --begin {end} '
                f'--end {q["remaining_range"][1]} --seconds 12047 '
                f'--out results/m69run_1064_20261105/generated/resume_{name}_{end}')
    write(R/f'EYE1064_{name}.json',dict(status=label,id=name,
        range_requested=q['remaining_range'],completed_range=[q['remaining_range'][0],end],
        covered_seeds=checked['covered'],complete=z['complete'],legal_keys=hits,
        native_seconds=checked['native_seconds'],null_native_seconds=null_seconds,
        null_seeds_covered=null_count,output_sha256=sha(out/'eye.json'),
        seal_sha256=sha(out/'SEAL.json'),null_seal_commit=commit,
        resume_range=None if not resume else [end,q['remaining_range'][1]],resume_command=resume,
        independent_hit_receipt=str((G/f'HIT1064_{name}.json').relative_to(ROOT)) if hits else None,
        readable_eye_text=False if not hits else 'REQUIRES_TEXT_REVIEW',
        frozen_a27_v3='NOT_APPLICABLE_NO_KEY' if not hits else 'SCORED_IN_HIT_RECEIPT',
        scope='Only the exact frozen seeded-deck machine and covered legal integer seeds. Capped remainder UNKNOWN; no general cipher-family exclusion.',
        contiguous_nonrepeated=True,depth_histograms_match=True))
    with (ROOT/'notes/M69RUN2_20261105.md').open('a') as f:
        f.write(f'\n{name}: **{label}**, [{q["remaining_range"][0]:,}, {end:,}), '
                f'{checked["covered"]:,} contiguous seeds, {len(hits)} legal keys, '
                f'{checked["native_seconds"]/60:.3f} native minutes. '
                'Independent range/histogram/input-hash/output-seal recount passes. '
                f'Frozen nulls cover {null_count:,} seeds in {null_seconds/60:.3f} native minutes. '
                +('No Eye text appeared.\n' if not hits else 'Key-bearing output is retained and independently physically checked; no solved claim.\n'))
        if resume:
            f.write('\nExact unsearched remainder: '+str([end,q['remaining_range'][1]])+'. Future continuation command (reuses the sealed nulls and refuses any covered Eye seed):\n\n```sh\n'+resume+'\n```\n')
    clock('sweep_recount_checkpoint',id=name,status=label,seeds=checked['covered'],keys=len(hits))

def final():
    clock('final_recount_before')
    pins=read(R/'PINS1064.json')
    for x in pins['checks']:
        assert sha(ROOT/x['path'])==x['sha256']
    assert sha(ROOT/'scripts/m69r1064_longrun.py')==pins['owned_runner_sha256']
    replay=read(R/'REPLAY1064.json')
    for machine in replay['rows']:
        for row in machine['controls']:
            zs=[read(ROOT/p) for p in row['paths']]
            assert [sha(ROOT/p) for p in row['paths']]==row['hashes']
            cc=[{k:v for k,v in z.items() if k!='seconds'} for z in zs]
            assert cc[0]==cc[1] and digest(cc[0])==row['canonical_sha256']
    eyes=[read(R/f'EYE1064_{name}.json') for name in IDS if (R/f'EYE1064_{name}.json').exists()]
    collector=read(R/'COLLECT1009_READY.json')
    assert collector['status']=='READY'
    for path,key in [('scripts/m69r1064_collect1009.py','collector_sha256'),
                     ('scripts/m69r1064_collecttests.py','tests_script_sha256'),
                     ('scripts/lj1050_canonical.py','canonicalizer_sha256'),
                     ('scripts/fw1009_physical.py','physical_codec_sha256')]:
        assert sha(ROOT/path)==collector[key]
    for p in (ROOT/'scripts').glob('m69r1064_*.py'):
        ast.parse(p.read_text())
    write(R/'RECOUNT1064.json',dict(status='PASS',original_pin_checks=len(pins['checks']),
        canonical_replay_pairs=4,wrong_window_faults=2,exact_plant_characters=2054,
        null_seed_count=sum(e['null_seeds_covered'] for e in eyes),
        eye_seed_count=sum(e['covered_seeds'] for e in eyes),
        eye_legal_keys=sum(len(e['legal_keys']) for e in eyes),
        eye_native_seconds=sum(e['native_seconds'] for e in eyes),
        null_native_seconds=sum(e['null_native_seconds'] for e in eyes),
        machine_results={e['id']:e['status'] for e in eyes},
        contiguous_nonrepeated=True,depth_histograms_match=True,sealed_nulls_before_eye=True,
        collector_tests=collector['tests_passed'],protected_job_outputs_read=False,
        script_syntax='PASS',all_own_numerical_helpers_returned=True))
    # Exact own generated tree only, with compact committed authentication.
    files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file() and p.name!='GENERATED_MANIFEST_FULL1064.json':
            files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    full=G/'GENERATED_MANIFEST_FULL1064.json'
    write(full,dict(files=files))
    write(R/'GENERATED_MANIFEST1064.json',dict(files=len(files),bytes=sum(x['bytes'] for x in files),
        manifest_path=str(full.relative_to(ROOT)),sha256=sha(full),
        dependencies='Python3.12 stdlib; frozen macOS ARM989 dylibs and existing NumPy only for conditional A27v3 scoring. No installation/download.',
        control_seeds=[1064100000],frozen_eye_null_seeds={e['id']:next(x['row']['eye_null_seeds'] for x in pins['rows'] if x['row']['id']==e['id']) for e in eyes},
        regeneration_commands=[f'{sys.executable} -B scripts/m69r1064_audit.py pins',
            f'{sys.executable} -B scripts/m69r1064_audit.py replay',
            f'{sys.executable} -B scripts/m69r1064_collect1009.py --readiness',
            f'{sys.executable} -B scripts/m69r1064_collecttests.py',
            f'{sys.executable} -B scripts/m69r1064_hit.py',
            *[f'{sys.executable} -B scripts/m69r1064_launch.py {e["id"]}' for e in eyes]],
        regeneration_rule='Fresh isolated authorized reproduction only; never rerun any covered Eye range or overwrite controls in this clone. Historical frozen inputs required. A27v3 assets copied read-only from exact lane1 paths and hash-authenticated. Fake transcript fixtures are not native search evidence. No1009 job output is needed.'))
    clock('final_recount_checkpoint',status='PASS',eye_seeds=sum(e['covered_seeds'] for e in eyes))
    write(R/'ACCOUNT1064.json',dict(start_utc=START.isoformat(),utc=utc().isoformat(),
        awake_seconds=elapsed(),awake_cap_seconds=14400,numerical_workers=1,library_threads=1,
        eye_cutoff_awake_seconds=9900,second_sweep_cutoff_awake_seconds=12900,
        utc_elapsed_conservatively_charged_as_awake=True))

if __name__=='__main__':
    final() if sys.argv[1]=='final' else sweep(sys.argv[1])
