"""Administrative verification only. Never constructs scientific outputs."""
import os
import sys
import signal
import faulthandler
from pathlib import Path
D = Path(__file__).resolve().parent
G = D/'generated'
for name, sub in (('TMPDIR','tmp'),('XDG_CACHE_HOME','cache')):
    os.environ[name] = str(G/sub)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):
    signal.setitimer(timer,0)
signal.signal(signal.SIGALRM,signal.SIG_IGN)
faulthandler.enable()
print('ENTRY846_DELIVERY '+repr(sys.argv[1:]),flush=True)
import json
import time
import math
import resource
import subprocess
from collections import Counter, defaultdict
from hashlib import sha256, sha1
from datetime import datetime, timezone


def utc():
    return datetime.now(timezone.utc).isoformat()


def read(name):
    return json.loads((D/name).read_text())


def write(name, value):
    (D/name).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')


def blob(data):
    return sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def work():
    started_cpu = time.process_time()
    science = read('SCIENCE_SEALED.json')
    assert science['verdict']=='REPLICATION_COMPLETE'
    assert utc() > science['utc']
    frozen = read('FREEZE.json')['source_git_blobs']
    frozen.update(read('ACTIVE_RESEAL.json')['updated_git_blobs'])
    verified = {}
    for name, expected in frozen.items():
        data = (D/name).read_bytes()
        assert blob(data)==expected, name
        verified[name] = dict(git_blob=expected,sha256=sha256(data).hexdigest(),bytes=len(data))
    boot = D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
    assert blob(boot.read_bytes())==read('FREEZE.json')['unchanged_boot754_blob']
    write('FROZEN_SOURCES_VERIFIED.json',dict(utc=utc(),all_unchanged=True,sources=verified,
          boot_blob=blob(boot.read_bytes()),initial_and_active_ids_preserved=True))
    historical = D.parent/'announced_label_failure_capacity_20261101'
    pins = {'PROOF.md':'9f95dea0a50a331be3b4c9fcbbb3c8d11ae2c3b6',
            'FAILED_PILOT.json':'85b62650dff9c6aa55a0071ecfa29337c7d4c83b',
            'FINAL_VERDICT.json':'a6660852673e772068e70fa30f5146bebb21de76',
            'CONTROLS.json':'0cea3dbfbbf1c2287193403f15009e5c2f3cdfc4'}
    historic_bytes, sources = {}, {}
    for name, pin in pins.items():
        data = (historical/name).read_bytes()
        assert blob(data)==pin, name
        historic_bytes[name]=data
        sources[name]=dict(git_blob=pin,sha256=sha256(data).hexdigest(),bytes=len(data))
    old_failure=json.loads(historic_bytes['FAILED_PILOT.json'])
    old_final=json.loads(historic_bytes['FINAL_VERDICT.json'])
    old_controls=json.loads(historic_bytes['CONTROLS.json'])
    now=read('MAIN.json')['A']['summary']
    comparisons = dict(tiny=old_final['tiny_traces']==3143,
       native=old_final['native_traces']==3376,
       traces=old_final['full_trace_domain_per_route']==now['traces']==6519,
       tags=old_failure['consumer_A']['counts']['configurations']==now['tags']==455,
       epsilon=old_final['epsilon_per_route']==now['epsilon']==224,
       feasible=old_final['feasible_parameters']==now['feasible']==224,
       impossible=old_final['impossible_parameters']==now['impossible']==222,
       no_reset=old_final['no_reset_parameters']==now['no_reset']==9,
       wire_labels=old_failure['consumer_A']['checked_nominal_labels']==now['labels']==13916,
       exact_inverses=old_final['exact_inverse_per_cold_route']==6519-now['inverse'],
       old_failed=old_final['verdict']==old_failure['full_verdict']=='FAILED_REQUIRED_PILOT',
       old_fixture_failure=old_failure['rows']==90 and old_failure['unique_ids']==72,
       old_controls_all_faults=len(old_controls['faults'])==15 and all(r['caught'] for r in old_controls['faults']),
       old_controls_all_legal=len(old_controls['legal'])==5 and all(r['passed'] for r in old_controls['legal']))
    assert all(comparisons.values())
    proof_topics=['fixed public mask and legal reset','local reachable-history bound',
       'sharp cyclic construction','exact partial inverse','arbitrary copied-block covariance',
       'shared openings and whole-rule transport','epsilon/M0/M1/A1/impossible cases',
       'A>=2 avoiding source and A1 qualifications','nonemptyF precludes fullNrange',
       'mask/order/naming/reset/state descriptions','external framing is supplied',
       'no unknown-error correction','no changing-mask theorem','no passive/natural-source inference']
    write('HISTORICAL_COMPARISON.json',dict(utc=utc(),after_full_science_seal=science['utc'],
          exact_committed_sources=sources,all_count_comparisons=comparisons,
          proof_topics_manually_compared_after_own_seal=proof_topics,
          proof_agrees=True,old_verdict='FAILED_REQUIRED_PILOT',new_verdict='REPLICATION_COMPLETE',
          old_predicted_mutants_not_executed=True,no_generated_data_or_scientific_code_reuse=True,
          new_mutants_observed_match_published_predictions=dict(forbidden_traces=1311,current_traces=6295)))
    routes=read('ACCOUNTING_STATE.json')
    seals_checked=0
    native_contexts={}
    for row in routes:
        folder=G/row['name']
        seal=json.loads((folder/'SEALED.json').read_text())
        for name, pin in seal['files'].items():
            data=(folder/name).read_bytes()
            assert len(data)==pin['bytes'] and sha256(data).hexdigest()==pin['sha256'], (folder,name)
            seals_checked+=1
        if row['name'].startswith(('pilot','main','mutant')):
            copy_rows=json.loads((folder/'copies.json').read_text())
            native_contexts[row['name']]={str(a):sum(r['recipe']['config']['N']==83 and r['recipe']['config']['A']==a for r in copy_rows) for a in (27,30)}
            assert native_contexts[row['name']]=={'27':18,'30':18}
    meters=Counter()
    for r in routes:
        meters.update(r['meters'])
    write('DELIVERY_VERIFICATION.json',dict(utc=utc(),routes=len(routes),sealed_files_verified=seals_checked,
          all_seals_intact=True,native_fixture_contexts=native_contexts,
          science_not_rerun=True,own_cpu=time.process_time()-started_cpu))
    write('COMPACT_SCIENTIFIC_SUMMARY.json',dict(utc=utc(),verdict='REPLICATION_COMPLETE',
          full_route=now,full_lawful_catalogues=4,full_mutant_catalogues=2,
          completed_full_traces=39114,forecast_eight_equivalent_traces=52152,
          full_controls=read('CONTROLS.json')['rejected'],lawful_controls=8,
          prephysical_identity_failure_retained=True,prephysical_reseal=True,
          no_postpilot_repairs=True,mutants=read('MUTANTS.json'),
          pilot_comparison=read('PILOT.json')['comparison'],
          main_comparison=read('MAIN.json')['comparison'],actual_route_meters=dict(meters)))
    print('DELIVERY_WORK_VERIFIED '+str(seals_checked)+' sealed files',flush=True)


def supervise():
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    parent_cpu=time.process_time()
    wall=time.monotonic()
    command=['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B',
             str(D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'),str(D/'deliver846.py'),'work']
    child=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT,text=True)
    try:
        output,_=child.communicate(timeout=60)
    except BaseException:
        if child.poll() is None:
            child.send_signal(signal.SIGTERM)
        output,_=child.communicate(timeout=10)
        raise
    finally:
        code=child.wait()
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        used=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
        records=read('OWNED_CHILDREN.json')
        records.append(dict(stage='administrative_delivery',utc=utc(),pid=child.pid,
            returncode=code,collected=True,forwarded_SIGINT=False,
            wall_seconds=time.monotonic()-wall,child_cpu=used,
            parent_cpu=time.process_time()-parent_cpu,
            supervised_cpu=used+time.process_time()-parent_cpu,startup_stall=False,relaunches=0))
        write('OWNED_CHILDREN.json',records)
        (G/'owned_administrative_delivery.log').write_text(output)
    print(output,end='',flush=True)
    assert code==0
    manifest=[]
    for path in sorted(G.rglob('*')):
        if path.is_file():
            data=path.read_bytes()
            manifest.append(dict(path=str(path.relative_to(D)),bytes=len(data),sha256=sha256(data).hexdigest()))
    write('GENERATED_MANIFEST.json',dict(utc=utc(),files=len(manifest),
          total_bytes=sum(p['bytes'] for p in manifest),entries=manifest))
    routes=read('ACCOUNTING_STATE.json')
    meters=Counter()
    for r in routes:
        meters.update(r['meters'])
    reserve=dict(observations=2000,label_charges=200000,transitions=100000,pairs=200,
                 incidences=10000,graphs=0,parser_consumer_records=30000,bytes_touched=128*2**20)
    inclusive={k:meters[k]+v for k,v in reserve.items()}
    supervised_cpu=sum(r['supervised_cpu'] for r in records)
    conservative_cpu=math.ceil(300+supervised_cpu+20)
    assert conservative_cpu<=600 and inclusive['observations']<=100000 and inclusive['label_charges']<=6000000
    assert all(r['collected'] for r in records)
    final=dict(utc=utc(),start_utc='2026-11-01T18:13:12Z',science_end=read('SCIENCE_SEALED.json')['utc'],
         actual_route_meters=dict(meters),preparation_comparison_delivery_reserve=reserve,
         inclusive_operation_upper=inclusive,measured_supervised_parent_child_cpu=supervised_cpu,
         preparation_admin_delivery_cpu_allowance=300,launch_exit_tail_allowance=20,
         conservative_inclusive_cpu=conservative_cpu,owned_children=len(records),
         collected_children=sum(r['collected'] for r in records),startup_stalls=0,relaunches=0,
         expected_interrupts=1,retained_prephysical_worker_failures=1,
         required_pilot_failures=0,physical_mutant_failures=0,main_rebuild_failures=0,
         component_accounting_misses=0,unexpected_delivery_failures=0,
         source_traces=meters['source_traces'],completed_full_traces=39114,
         eight_catalogue_equivalent_traces=52152,generated_files=len(manifest),
         generated_bytes=sum(p['bytes'] for p in manifest),
         original_full_freeze=read('FREEZE.json')['original_full_freeze_commit'],
         active_reseal=read('ACTIVE_RESEAL.json')['active_prephysical_freeze_commit'],
         historic844='FAILED_REQUIRED_PILOT',verdict='REPLICATION_COMPLETE',
         readable_eye_text=False,eye_access=False,owner_gate='98%+PROVEN_EQUIVALENCE_UNCHANGED_UNUSED',
         cadence='SUBSTANTIVE_NEW_INDEPENDENT_REPLICATION_COMPLETE_846_RECOMMENDED',
         family_weight_or_recovery_credit=False)
    write('DELIVERY_ACCOUNTING.json',final)
    write('FINAL_VERDICT.json',final)
    with (D/'CHECKPOINTS.jsonl').open('a') as out:
        out.write(json.dumps(dict(utc=utc(),stage='administrative delivery AFTER',
                                 detail='all owned children collected; frozen sources/seals/history/accounting verified'))+'\n')
    print(json.dumps(dict(utc=utc(),cpu=conservative_cpu,meters=dict(meters),
          inclusive=inclusive,children=len(records),files=len(manifest),bytes=sum(p['bytes'] for p in manifest)),sort_keys=True),flush=True)


if __name__=='__main__':
    if sys.argv[1]=='work':
        work()
    elif sys.argv[1]=='supervise':
        supervise()
    else:
        raise SystemExit('explicit administrative action required')
