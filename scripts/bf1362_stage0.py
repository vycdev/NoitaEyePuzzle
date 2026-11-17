"""Transfer and pin receipts for the sealed BANK2 synthetic puzzle job; no answers."""
import datetime as dt
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
R = ROOT / 'results/bank2fresh_1362_20261117'
B = Path('results/bank2_1358_20261117')
TAGS = ('EN_b', 'FI_b', 'EN_c', 'FI_c', 'gate_null')
START = '2026-11-17T08:24:35+00:00'


def read(path):
    return json.loads(path.read_text())


def pin(path, relative=None):
    assert 'answers' not in path.parts, 'NO_ANSWER_ACCESS'
    data = path.read_bytes()
    return dict(path=str(relative or path.relative_to(ROOT)), bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest())


def guard(root):
    found = []
    for parent in (root / 'generated/b2_1358/outputs', root / B):
        if parent.exists():
            for path in parent.iterdir():
                if any(path.name.startswith(prefix + tag) for tag in TAGS
                       for prefix in ('fresh_', 'FRESH_SEALED_', 'FRESH_TASK_CLOCK_')):
                    found.append(str(path))
    assert not found, ('STOP_PRIOR_FRESH_ARTIFACT', found)
    return dict(root=str(root), matches=found)


def main():
    R.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc)
    assert (now - dt.datetime.fromisoformat(START)).total_seconds() < 9000
    guards = [guard(SOURCE), guard(ROOT)]
    handoff = read(ROOT / B / 'FRESH_HANDOFF.json')
    freeze = read(ROOT / B / 'FRESH_FREEZE.json')
    adapter = read(ROOT / B / 'SOURCE_LOADER_ADAPTER_FREEZE.json')
    run = read(ROOT / B / 'RUN_FREEZE.json')
    bank = read(ROOT / B / 'BANK_FREEZE.json')
    checks, runtime = {}, {}

    def verify(record, base=ROOT):
        actual = pin(base / record['path'], record['path'])
        assert actual == record, ('STOP_PIN_MISMATCH', str(base), record, actual)
        checks[str(base / record['path'])] = actual
        return actual

    # Walk only these named frozen manifests; skip every answer seal, without stat/hash/open.
    def walk(obj):
        if isinstance(obj, dict):
            if {'path', 'bytes', 'sha256'} <= obj.keys():
                if 'answers' not in Path(obj['path']).parts:
                    verify(obj, SOURCE if obj['path'].startswith('generated/') else ROOT)
            else:
                for key, value in obj.items():
                    if not key.startswith('answer'):
                        walk(value)
        elif isinstance(obj, list):
            for value in obj:
                walk(value)

    for obj in (handoff, freeze, adapter, run, bank):
        walk(obj)
    for name in ('FRESH_HANDOFF', 'FRESH_FREEZE', 'SOURCE_LOADER_ADAPTER_FREEZE',
                 'RUN_FREEZE', 'BANK_FREEZE'):
        rel = B / (name + '.json')
        expected = pin(SOURCE / rel, rel)
        runtime[str(rel)] = verify(expected)

    # Compare the complete runtime helper set against lane 2, in addition to frozen pins.
    helpers = ['b2_1358_common.py', 'b2_1358_run.py', 'b2_1358_stages.py',
               'b2_1358_fresh.py', 'b2_1358_prepare_adapter.py', 'tq1283_common.py',
               'tq1283_model.py', 'tq1283_child.py', 'tq1283_replay.py',
               'rp1348_run.py', 'rx1254_soft.py', 'nh1266_soft.py', 'tt1298_child.py']
    inherited = read(ROOT / B / 'STAGE0.json')
    for record in inherited['checked_source_pins']:
        verify(record)
    for name in helpers:
        rel = Path('scripts') / name
        runtime[str(rel)] = verify(pin(SOURCE / rel, rel))

    readability = read(ROOT / 'results/tcladder_1283_20261110/READABILITY.json')
    expected = {v['path']: v for v in handoff['binaries'].values()}
    expected.update({v['path']: v for v in handoff['language_models']})
    for v in readability['training']:
        rel = Path('generated/b2_1358/books') / Path(v['path']).name
        expected[str(rel)] = dict(v, path=str(rel))
    expected['generated/b2_1358/lm27.npy'] = dict(readability['table'], path='generated/b2_1358/lm27.npy')
    transfer = []
    own_g = ROOT / 'generated/b2_1358'
    own_g.mkdir(parents=True, exist_ok=True)
    (own_g / '.gitignore').write_text('*\n')
    for rel in handoff['artifact_transfer']['copy_before_run']:
        record = expected[rel]
        verify(record, SOURCE)
        destination = ROOT / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE / rel, destination)
        if rel in {v['path'] for v in handoff['binaries'].values()}:
            destination.chmod(0o755)
        runtime[rel] = verify(record)
        transfer.append(record)
    for entry in handoff['cases']:
        origin = Path(entry['input_origin_absolute'])
        record = entry['input']
        assert pin(origin, record['path']) == record
        rel = f'generated/b2_1358/inputs/{entry["tag"]}.json'
        dest = ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origin, dest)
        local = dict(record, path=rel)
        runtime[rel] = verify(local)
        transfer.append(local)
    receipt = dict(status='PASS', start_utc=START, checkpoint_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                   elapsed_awake_seconds=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(START)).total_seconds(),
                   guards=guards, copy_method=handoff['artifact_transfer']['copy_method'],
                   checks=[dict(absolute_path=k, **v) for k, v in sorted(checks.items())],
                   copied=transfer, runtime_pins=list(runtime.values()),
                   answer_seals=[dict(tag=e['tag'], seal=e['answer_seal'], origin=e['answer_origin_absolute'])
                                 for e in handoff['cases'] if 'answer_seal' in e],
                   answer_files_opened_hashed_copied=0, free_bytes=shutil.disk_usage(ROOT).free)
    (R / 'STAGE0.json').write_text(json.dumps(receipt, indent=2, sort_keys=True)+'\n')
    print(json.dumps(dict(status='PASS', checks=len(checks), runtime_pins=len(runtime),
                          copied=len(transfer), free_gib=receipt['free_bytes']/1024**3)))


if __name__ == '__main__':
    main()
