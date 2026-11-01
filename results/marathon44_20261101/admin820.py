print('ENTRY820_ADMIN', flush=True)
import faulthandler
import signal
faulthandler.enable()
signal.alarm(0)
import os
import sys
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
import datetime
import hashlib
import json
import resource
from common820 import dump

START = '2026-11-01T10:36:23+00:00'
CUTOFF = '2026-11-01T13:06:23+00:00'
FREEZE = '2c99304e00d738888f6011332af11b493af31bf2'


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def resource_cpu():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime+r.ru_stime


def runtimes():
    return [json.loads(line) for line in (D/'generated/RUNTIME.jsonl').read_text().splitlines()]


def accounting(rows):
    measured = sum(r['inclusive_cpu_s'] for r in rows)
    return {'supervised_measured_cpu_s': measured, 'launches': len(rows),
            'preparation_charge_s': 60, 'delivery_charge_s': 60, 'tail_charge_s': 2*len(rows),
            'conservative_charged_cpu_s': measured+120+2*len(rows),
            'owned_children': sum(len(r['owned']) for r in rows),
            'collected_children': sum(z['collected'] for r in rows for z in r['owned']),
            'startup_stalls': sum(z['startup_stall'] for r in rows for z in r['owned']),
            'relaunches': sum(r['relaunches'] for r in rows),
            'failed_scientific_attempts': sum(z['returncode'] != 0 for r in rows if r['mode'] != 'interrupt' for z in r['owned'])}


def main():
    stage = sys.argv[1]
    rows = runtimes()
    account = accounting(rows)
    stamp = now()
    event = {'stage': stage, 'utc': stamp.isoformat(), 'elapsed_awake_s': (stamp-datetime.datetime.fromisoformat(START)).total_seconds(),
             'freeze_commit': FREEZE, **account}
    assert account['conservative_charged_cpu_s'] < 600
    if stage != 'delivery':
        assert stamp < datetime.datetime.fromisoformat(CUTOFF), 'delivery reserve reached'
    if stage == 'prepilot':
        # Six remaining cold scientific launches, 15CPU each, plus20 failure margin.
        forecast = 2*(account['conservative_charged_cpu_s']+6*15+20)
        event.update(factor_two_cpu_forecast_s=forecast, per_launch_planning_cap_s=15,
                     wall_forecast_s=2*(6*90+60), status='PASS' if forecast < 600 else 'PILOT_TOO_SLOW')
        assert forecast < 600
        assert (datetime.datetime.fromisoformat(CUTOFF)-stamp).total_seconds() > event['wall_forecast_s']
        dump(D/'PREPILOT_GATE.json', event)
    elif stage == 'premain':
        pilot = sum(r['inclusive_cpu_s'] for r in rows if r['label'].startswith('pilot'))
        # Same complete domain twice more plus a full pilot-sized verification allowance.
        forecast = 2*(account['conservative_charged_cpu_s']+2*pilot+30)
        event.update(pilot_inclusive_cpu_s=pilot, factor_two_cpu_forecast_s=forecast,
                     wall_forecast_s=2*(sum(sum(z['wall_s'] for z in r['owned']) for r in rows if r['label'].startswith('pilot'))*2+120),
                     status='PASS' if forecast < 600 else 'PILOT_TOO_SLOW')
        assert forecast < 600
        assert (datetime.datetime.fromisoformat(CUTOFF)-stamp).total_seconds() > event['wall_forecast_s']
        dump(D/'BUDGET_GATE.json', event)
    elif stage == 'delivery':
        a = D/'generated/main_A'
        b = D/'generated/main_B'
        assert (a/'SEALED.json').exists() and (b/'SEALED.json').exists()
        rebuilt = json.loads((D/'REBUILD.json').read_text())
        assert rebuilt['equal']
        decision = json.loads((a/'DECISION.json').read_text())
        dump(D/'SCIENCE_FINAL.json', {**decision, 'accounting': account, 'utc': stamp.isoformat(),
                                     'zero_eye_access': True, 'zero_actual_recovered_bits': True})
        manifest = []
        for path in sorted((D/'generated').rglob('*')):
            if path.is_file():
                data = path.read_bytes()
                manifest.append({'file': str(path.relative_to(D)), 'bytes': len(data),
                                 'sha256': hashlib.sha256(data).hexdigest()})
        dump(D/'GENERATED_MANIFEST.json', {'files': manifest, 'all_logs_closed_before_hashing': True})
        dump(D/'RUNTIME_SUMMARY.json', {'launches': rows, 'accounting': account})
        context = [
            'AGENTS.md', 'notes/IDEAS.md', 'data/research-map.json', 'notes/MARATHON43_20261101.md',
            'notes/OBSERVABLE_ERASURE_REDTEAM_20261101.md', 'notes/TERMINATING_INTERVAL_ENCODER_20261101.md',
            'notes/SHARED_CLASS_PREDICTION_CONTRACT_20261101.md',
            'results/prefix_acceptance_normalizer_20261101/boot754.py']
        dump(D/'INPUT_PINS.json', {'read_only_context': [{'file': f, 'sha256': hashlib.sha256((D.parents[1]/f).read_bytes()).hexdigest()} for f in context],
                                'raw_eye_inputs': [], 'historical_scientific_code_or_bulk': []})
        event['status'] = decision['status']
        dump(D/'DELIVERY.json', event)
    else:
        raise ValueError(stage)
    with (D/'STAGE_CLOCKS.jsonl').open('a') as log:
        log.write(json.dumps(event, sort_keys=True)+'\n')
    admin = {'stage': stage, 'utc': now().isoformat(), 'self_cpu_s': resource_cpu(),
             'note': 'directly awaited administration process; CPU covered by120s preparation/delivery charge'}
    with (D/'ADMIN_CPU.jsonl').open('a') as log:
        log.write(json.dumps(admin, sort_keys=True)+'\n')
    print(json.dumps(event, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
