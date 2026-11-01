"""Administrative failed-pilot delivery only; no constructor/oracle/science imports.

Reads already sealed bytes and receipts. This is NOT a pilot repair, rerun,
scientific rebuild, physical control or authorizing forecast.
"""
print('ENTRY844 failure delivery', flush=True)
import os
import signal
signal.alarm(0)
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'), XDG_CACHE_HOME=str(ROOT/'generated/cache'))
import faulthandler
faulthandler.enable()
import hashlib
import json
import math
import resource
from datetime import datetime, timezone


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'))


def read(path):
    return json.loads(path.read_text())


def cpu():
    u = resource.getrusage(resource.RUSAGE_SELF)
    return u.ru_utime+u.ru_stime


def main():
    began, cpu_start = datetime.now(timezone.utc).isoformat(), cpu()
    freeze = read(ROOT/'FREEZE.json')
    for pin in freeze['pins']:
        raw = (ROOT.parents[1]/pin['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin['sha256']
    assert hashlib.sha256((ROOT.parent/'prefix_acceptance_normalizer_20261101/boot754.py').read_bytes()).hexdigest() == freeze['unchanged_boot_sha256']
    controls = read(ROOT/'generated/controls/RESULT.json')
    failed = read(ROOT/'generated/FAILED_pilot.json')
    assert failed['exception'] == 'AssertionError'
    assert not (ROOT/'generated/main').exists()
    assert not (ROOT/'generated/pilot/mask').exists()
    assert not (ROOT/'generated/pilot/skip').exists()
    assert not (ROOT/'generated/AUTHORIZING_FORECAST.json').exists()
    sa = read(ROOT/'generated/pilot/A/SEALED.json')
    sb = read(ROOT/'generated/pilot/B/SEALED.json')
    assert not sa['consumer']['accepted'] and not sb['consumer']['accepted']
    assert sa['files'] == sb['files']
    compared_bytes = 0
    for name in sa['files']:
        suffix = '.md' if name == 'report' else '.json' if name == 'consumer' else '.jsonl'
        ra = (ROOT/'generated/pilot/A'/(name+suffix)).read_bytes()
        rb = (ROOT/'generated/pilot/B'/(name+suffix)).read_bytes()
        assert ra == rb
        compared_bytes += len(ra)+len(rb)
    copies = [json.loads(line) for line in (ROOT/'generated/pilot/A/copy.jsonl').read_text().splitlines()]
    groups = {}
    for row in copies:
        groups.setdefault(row['id'], []).append(row)
    duplicate_groups = [dict(id=ident, members=[dict(N=x['N'], A=x['A'], F=x['F']) for x in rows])
                        for ident, rows in groups.items() if len(rows) > 1]
    diagnosis = dict(original_freeze=freeze['original_freeze'], delivery_started=began,
                     failed_pilot_utc=failed['utc'], consumer_A=sa['consumer'], consumer_B=sb['consumer'],
                     already_sealed_integrity_comparison=dict(streams=9, bytes=compared_bytes//2, all_equal=True,
                        credit='BYTE_INTEGRITY_ONLY_NOT_PILOT_ACCEPTANCE_OR_MAIN_REBUILD'),
                     duplicate_copy_id_groups=duplicate_groups, rows=len(copies), unique_ids=len(groups),
                     cause='copy:{N}:{block}:{entering} omits A/F; the two N83 fixture families collide; dict consumer retains the later family',
                     scientific_repair=False, science_after_failed_pilot=False,
                     physical_mask_mutant='NOT_RUN_RULE_STOP', physical_skip_mutant='NOT_RUN_RULE_STOP',
                     main='NOT_RUN_RULE_STOP', main_empty_rebuild='NOT_RUN_RULE_STOP',
                     authorizing_forecast='NOT_REACHED', full_verdict='FAILED_REQUIRED_PILOT',
                     raw_constructor_headline='SHARP_FIXED_MASK_CAPACITY (UNACCEPTED, not final verdict)')
    assert len(duplicate_groups) == 18 and len(groups) == 72
    assert all(row['covariance'] and row['partition_equal'] and row['opening_equal'] for row in copies)
    (ROOT/'FAILED_PILOT.json').write_text(dump(diagnosis)+'\n')
    (ROOT/'CONTROLS.json').write_text(dump(controls)+'\n')
    supervisors = [read(ROOT/'generated'/(name+'_SUPERVISOR.json')) for name in ('probe', 'controls', 'pilot')]
    measured = sum(s['parent_cpu']+sum(a['child_cpu'] for a in s['attempts']) for s in supervisors)
    children = sum(len(s['attempts']) for s in supervisors)
    meters = {key: controls['meters'][key]+failed['meters'][key] for key in failed['meters']}
    manifest = []
    for path in sorted((ROOT/'generated').rglob('*')):
        if path.is_file():
            data = path.read_bytes()
            manifest.append(dict(path=str(path.relative_to(ROOT)), bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
    (ROOT/'GENERATED_MANIFEST.json').write_text(dump(manifest)+'\n')
    admin_bytes = compared_bytes+sum(row['bytes'] for row in manifest)
    account = dict(utc=datetime.now(timezone.utc).isoformat(), meters=meters,
                   supervised_parent_and_child_cpu=measured, delivery_helper_cpu=cpu()-cpu_start,
                   preparation_admin_delivery_allowance=280, launch_tail_allowance=children,
                   conservative_inclusive_cpu=math.ceil(measured+(cpu()-cpu_start)+280+children),
                   conservative_label_charge=meters['labels']+100000,
                   conservative_transition_charge=meters['transitions']+1000,
                   conservative_incidence_charge=meters['incidences']+1000,
                   conservative_parser_consumer_charge=meters['parser_consumer']+10000,
                   conservative_byte_charge=meters['bytes']+admin_bytes+8*1024**2,
                   graph_work=0, owned_children=children, collected_children=children,
                   startup_stalls=sum(a['startup_stall'] for s in supervisors for a in s['attempts']),
                   relaunches=sum(len(s['attempts'])-1 for s in supervisors),
                   unexpected_worker_failures=1, expected_interrupt_exit=130,
                   physical_source_traces=13210, observation_occurrences=meters['observations'],
                   planned_six_catalogue_traces=39114, completed_full_catalogue_traces=13038,
                   generated_files=len(manifest), generated_bytes=sum(row['bytes'] for row in manifest))
    assert account['conservative_inclusive_cpu'] <= 600
    assert account['observation_occurrences'] <= 100000
    assert account['conservative_label_charge'] <= 6000000
    assert account['conservative_byte_charge'] <= 512*1024**2
    (ROOT/'DELIVERY_ACCOUNTING.json').write_text(dump(account)+'\n')
    verdict = dict(verdict='FAILED_REQUIRED_PILOT', scope='PROOF_AND_INVERSE_PARTIAL',
                   original_freeze=freeze['original_freeze'], freeze_utc=freeze['utc'],
                   gates=dict(small_faults='15/15_CAUGHT', lawful_routes='5/5_PASS',
                              cold_AB='BOTH_REJECT_18_COPY_RECORDS', physical_mutants='NOT_RUN_RULE_STOP',
                              main='NOT_RUN_RULE_STOP', main_rebuild='NOT_RUN_RULE_STOP'),
                   theorem='A<=M-1 sharp for nonempty fixed-mask channel, legal supplied reset',
                   full_trace_domain_per_route=6519, exact_inverse_per_cold_route=6519,
                   tiny_traces=3143, native_traces=3376, epsilon_per_route=224,
                   feasible_parameters=224, impossible_parameters=222, no_reset_parameters=9,
                   repair_after_pilot=False, readable_eye_text=False, eye_access=False,
                   owner_gate='98%+PROVEN_EQUIVALENCE_UNCHANGED_UNUSED', family_credit=False,
                   cadence='COMPLETED837_NEXT_DUE842_UNCHANGED',
                   account=account)
    (ROOT/'FINAL_VERDICT.json').write_text(dump(verdict)+'\n')
    print(dump(dict(verdict=verdict['verdict'], diagnosis=diagnosis['cause'], account=account)), flush=True)


if __name__ == '__main__':
    main()
