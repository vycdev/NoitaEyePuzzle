"""Serial, capped, frozen complete reconstruction. Python standard library only."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import sys
import time

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
START = datetime.datetime.fromisoformat('2026-10-29T23:10:06+00:00')
for variable in ['OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
                 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS']:
    os.environ[variable] = '1'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
sys.dont_write_bytecode = True

import controls
import graph_build as build
import graph_verify as verify
import render_report
import finalize


def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')


def pin(path):
    data = Path(path).read_bytes()
    return {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}


def checkpoint(stage):
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now - START).total_seconds()
    item = {'stage': stage, 'utc': now.isoformat(), 'monotonic': time.monotonic(),
            'conservative_awake_seconds': elapsed}
    with (BASE / 'CLOCK.jsonl').open('a') as handle:
        handle.write(json.dumps(item) + '\n')
    if elapsed > 11400:
        raise RuntimeError('delivery reserve reached; remaining research UNKNOWN')
    return item


def freeze():
    checkpoint('freeze_before_graph_main')
    files = sorted(BASE.glob('*.py')) + [BASE / name for name in ['SPEC.json', 'THEORY.md', 'PILOT_AND_CAPS.json', 'SCOPE.json']]
    receipt = {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'files': {str(p.relative_to(ROOT)): pin(p) for p in files},
               'quantifiers': json.loads((BASE / 'SCOPE.json').read_text())['quantifiers'],
               'caps': json.loads((BASE / 'PILOT_AND_CAPS.json').read_text())['caps']}
    dump(BASE / 'FREEZE.json', receipt)
    return receipt


def check_freeze():
    receipt = json.loads((BASE / 'FREEZE.json').read_text())
    for name, expected in receipt['files'].items():
        if pin(ROOT / name) != expected:
            raise ValueError('frozen file changed: ' + name)
    return receipt


def produce(destination):
    check_freeze()
    destination = Path(destination).resolve()
    if not destination.is_relative_to(BASE / 'generated'):
        raise ValueError('destination must be in owned ignored generated directory')
    if destination.exists():
        raise ValueError('reconstruction requires an empty, previously absent destination')
    destination.mkdir(parents=True)
    cache = destination / 'cache'
    cache.mkdir()
    os.environ['TMPDIR'] = str(cache)
    os.environ['XDG_CACHE_HOME'] = str(cache)
    timing, began = {}, time.monotonic()
    try:
        os.nice(5)
        timing['own_priority'] = 'nice(+5) succeeded'
    except OSError as error:
        timing['own_priority'] = type(error).__name__ + ': ' + str(error)
    spec = json.loads((BASE / 'SPEC.json').read_text())
    pilot = json.loads((BASE / 'PILOT_AND_CAPS.json').read_text())
    checkpoint('physical_controls_begin:' + destination.name)
    physical, _ = controls.physical_controls(spec)
    witness = controls.witness(spec, ROOT / 'results/lf4_guard_covariance_redteam_20261029/SMALLEST_WITNESS.json')
    dump(destination / 'physical_controls.json', physical)
    dump(destination / 'witness.json', witness)
    checkpoint('physical_controls_checkpoint:' + destination.name)
    barrier = controls.barrier(spec, pilot['caps'], destination / 'barrier')
    for case in barrier['cases'].values():
        case.pop('timing')
    dump(destination / 'barrier.json', barrier)
    checkpoint('serialized_barrier_checkpoint:' + destination.name)
    oracle = controls.exhaustive_oracle(spec)
    timing['oracle_seconds'] = oracle.pop('seconds')
    dump(destination / 'oracle.json', oracle)
    checkpoint('exhaustive_oracle_checkpoint:' + destination.name)
    graph, timing['graph'] = build.construct(spec, pilot['caps'])
    certificate = build.analyze(graph)
    build.write_packet(destination / 'baseline', graph, certificate)
    checkpoint('complete_graph_checkpoint:' + destination.name)
    replay = finalize.finish(destination / 'baseline', spec)
    dump(destination / 'independent_validation.json', replay)
    dump(destination / 'summary.json', replay['summary'])
    lasso = certificate['lasso']
    bundle = {'physical_controls': physical, 'witness': witness, 'barrier': barrier,
              'oracle': oracle, 'lasso_seed': graph['seeds'][lasso['seed']],
              'lasso_entry': graph['nodes'][lasso['entry']]['state']}
    dump(destination / 'report_inputs.json', bundle)
    (destination / 'SCIENTIFIC_REPORT.md').write_text(render_report.render(bundle, certificate, pilot))
    assert json.loads((destination / 'summary.json').read_text()) == verify.reload_validate(destination / 'baseline', spec)['summary']
    timing['total_seconds'] = time.monotonic() - began
    timing['total_storage_bytes'] = sum(p.stat().st_size for p in destination.rglob('*') if p.is_file())
    if timing['total_storage_bytes'] > pilot['caps']['storage_bytes']:
        raise RuntimeError('aggregate generated graph storage exceeded cap')
    dump(destination / 'TIMING.json', timing)
    checkpoint('independent_replay_report_reload_checkpoint:' + destination.name)
    check_freeze()
    print(json.dumps({'destination': str(destination.relative_to(ROOT)), 'summary': replay['summary'], 'timing': timing}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['freeze', 'produce'])
    parser.add_argument('--dest', type=Path)
    args = parser.parse_args()
    if args.command == 'freeze':
        freeze()
    elif args.dest is None:
        parser.error('produce requires --dest')
    else:
        produce(args.dest)


if __name__ == '__main__':
    main()
