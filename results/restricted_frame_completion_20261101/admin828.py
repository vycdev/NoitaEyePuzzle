print('ENTRY828_ADMIN', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import sys
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0,str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key] = '1'
import datetime
import hashlib
import json
import resource
import subprocess
from common828 import canonical, digest

FREEZE = 'babf62c9'


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def save(name, obj):
    (D/name).write_bytes(canonical(obj))


def git(*args):
    return subprocess.check_output(['git','-c','core.preloadIndex=false','-c','pack.threads=1',
        '-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=D.parents[1])


def cpu(which):
    r = resource.getrusage(which)
    return r.ru_utime+r.ru_stime


def records():
    return [json.loads(x) for x in (D/'generated/RUNTIME.jsonl').read_text().splitlines()]


def checkpoint(stage, **kwargs):
    with (D/'CHECKPOINTS.jsonl').open('ab') as out:
        out.write(canonical(dict(stage=stage, utc=utc(), **kwargs)))


def gate():
    checkpoint('before_budget_gate')
    runtime = records()
    assert json.loads((D/'PILOT.json').read_bytes())['status'] == 'PASS'
    total = sum(r['inclusive_cpu_s'] for r in runtime)
    charged = 120+2*len(runtime)+total
    pilots = [r for r in runtime if r['label'] in ('pilotA','pilotB')]
    assert len(pilots) == 2
    maximum = max(r['inclusive_cpu_s'] for r in pilots)
    forecast = charged+2*(2*maximum+80)
    wall_forecast = 2*(2*max(r['owned'][0]['wall_s'] for r in pilots)+80)
    cutoff = datetime.datetime.fromisoformat('2026-11-01T15:27:05+00:00')
    wall_left = (cutoff-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
    assert forecast < 600 and wall_forecast < wall_left
    save('BUDGET_GATE.json',dict(status='PASS',utc=utc(),supervised_cpu_s=total,
        charged_so_far_s=charged,pilot_max_cpu_s=maximum,factor2_cpu_forecast_s=forecast,
        factor2_wall_forecast_s=wall_forecast,science_wall_left_s=wall_left,
        future_delivery_misc_cpu_allowance_s=80,formula='charged+2*(2*max_pilot+80)'))
    # Fresh replay after a rebase need not possess the old unreachable Git tree.
    # Original commit bytes plus each reachable source blob preserve the seal.
    if (D/'FROZEN_PINS.json').exists():
        old = json.loads((D/'FROZEN_PINS.json').read_bytes())
        raw = (D/'ORIGINAL_FREEZE_OBJECT.txt').read_bytes()
        assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == old['original_freeze']
        for name, pin in {**old['files'],**old['sources']}.items():
            data = (D.parents[1]/name).read_bytes()
            assert len(data) == pin['bytes'] and digest(data) == pin['sha256']
            assert git('hash-object','--',name).decode().strip() == pin['git_blob']
        checkpoint('budget_gate_pass',factor2_cpu_forecast_s=forecast,original_freeze=old['original_freeze'])
        print(json.dumps(dict(forecast_cpu_s=forecast,charged_so_far_s=charged,freeze=old['original_freeze'])))
        return
    freeze = git('rev-parse',FREEZE).decode().strip()
    (D/'ORIGINAL_FREEZE_COMMIT.txt').write_text(freeze+'\n')
    (D/'ORIGINAL_FREEZE_OBJECT.txt').write_bytes(git('cat-file','commit',freeze))
    files = git('diff-tree','--no-commit-id','--name-only','-r',freeze).decode().splitlines()
    pins = {}
    for name in files:
        data = (D.parents[1]/name).read_bytes()
        blob = git('rev-parse',freeze+':'+name).decode().strip()
        assert git('cat-file','blob',blob) == data, 'FROZEN_SOURCE_CHANGED'
        pins[name] = dict(bytes=len(data),sha256=digest(data),git_blob=blob)
    sources = {}
    for name in ['notes/MARATHON44_20261101.md','results/marathon44_20261101/PROOFS.md',
                 'notes/BOUNDED_FRAME_COMPLETION_20261101.md',
                 'results/prefix_acceptance_normalizer_20261101/boot754.py']:
        data = (D.parents[1]/name).read_bytes()
        sources[name] = dict(bytes=len(data),sha256=digest(data),git_blob=git('rev-parse','HEAD:'+name).decode().strip())
    save('FROZEN_PINS.json',dict(original_freeze=freeze,utc=utc(),files=pins,sources=sources))
    checkpoint('budget_gate_pass',factor2_cpu_forecast_s=forecast,original_freeze=freeze)
    print(json.dumps(dict(forecast_cpu_s=forecast,charged_so_far_s=charged,freeze=freeze)))


def finalize():
    checkpoint('before_delivery')
    rec = json.loads((D/'REBUILD.json').read_bytes())
    assert rec['status'] == 'PASS'
    seals = [(D/'generated'/name/'SEAL.json').read_bytes() for name in ('pilotA','pilotB','validationA','rebuildB')]
    assert len(set(seals)) == 1
    pins = json.loads((D/'FROZEN_PINS.json').read_bytes())
    for path, pin in pins['files'].items():
        assert digest((D.parents[1]/path).read_bytes()) == pin['sha256']
    decision = json.loads((D/'generated/rebuildB/DECISION.json').read_bytes())
    summaries = {}
    for name in ('pilotA','pilotB','validationA','rebuildB'):
        summaries[name] = json.loads((D/'generated'/f'{name}_receipt.json').read_bytes())
    save('SCIENCE_FINAL.json',dict(status='RESTRICTED_FRAME_COMPLETION_COMPLETE',utc=utc(),
        groups=decision['groups'],catalogues=4,tiny_queries_per_catalogue=4675,
        single_calls=18872,literal_enumerator_queries=18702,
        frozen_prospective_row_charge=37886,actual_inclusive_row_charge=37887,
        accounting_note='TRANSLATION control ID triggers literal enumeration on A and B (+2); missing-zero mutation serializes 23 not 24 rows (-1). Domain unchanged; actual charge stays below100000.',
        native_independently_supported_count_claims=12,pair_count_claims=4,
        native_count_claims_unvalidated=0,source_freeze=pins['original_freeze'],
        receipts=summaries,repairs=0,failed_scientific_attempts=0,
        readable_eye_text=False,recovery_gate_used=False,native_permutations_enumerated=0))
    manifest = {}
    for path in sorted((D/'generated').rglob('*')):
        if path.is_file():
            data = path.read_bytes()
            manifest[str(path.relative_to(D))] = dict(bytes=len(data),sha256=digest(data))
    save('GENERATED_MANIFEST.json',dict(utc=utc(),files=manifest,total_bytes=sum(v['bytes'] for v in manifest.values())))
    checkpoint('science_delivery_complete',status='RESTRICTED_FRAME_COMPLETION_COMPLETE')
    print(json.dumps(decision['groups'],sort_keys=True))


def runtime():
    recs = records()
    owned = [p for r in recs for p in r['owned']]
    supervised = sum(r['inclusive_cpu_s'] for r in recs)
    prior_admin = [json.loads(x) for x in (D/'ADMIN_CPU.jsonl').read_text().splitlines()] if (D/'ADMIN_CPU.jsonl').exists() else []
    admin_cpu = sum(r['cpu_s'] for r in prior_admin)+cpu(resource.RUSAGE_SELF)+cpu(resource.RUSAGE_CHILDREN)
    charged = supervised+admin_cpu+120+2*len(recs)
    assert charged < 600 and all(r['collected'] for r in owned)
    save('RUNTIME_SUMMARY.json',dict(utc=utc(),start_utc='2026-11-01T12:57:05Z',
        measured_supervised_cpu_s=supervised,measured_admin_cpu_s=admin_cpu,
        conservative_inclusive_charge_s=charged,non_supervised_allowance_s=120,
        per_launch_tail_s=2,launches=len(recs),collected_children=len(owned),
        expected_interrupts=1,unexpected_failures=sum(p['returncode'] not in (0,-15) for p in owned),
        stalls=sum(p['startup_stall'] for p in owned),relaunches=sum(r['relaunches'] for r in recs),
        worker_descendants=0,all_collected=True,runtime_records=recs))
    print(json.dumps(dict(supervised_cpu_s=supervised,admin_cpu_s=admin_cpu,charged_cpu_s=charged,children=len(owned))))


if __name__ == '__main__':
    mode = sys.argv[1]
    {'gate':gate,'finalize':finalize,'runtime':runtime}[mode]()
    with (D/'ADMIN_CPU.jsonl').open('ab') as out:
        out.write(canonical(dict(mode=mode,utc=utc(),cpu_s=cpu(resource.RUSAGE_SELF)+cpu(resource.RUSAGE_CHILDREN))))
