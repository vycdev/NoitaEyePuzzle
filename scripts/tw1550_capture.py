"""Capture the opened step 1547 inputs without writing to lane 1."""
from datetime import datetime, timezone
import json
import shutil
import time
from hashlib import file_digest
from pathlib import Path

SOURCE = Path('/Users/vycdev/code/NoitaEyePuzzle')
RECORDS = Path('results/eyegate360_1547_20261121/replacement')
BULK = Path('generated/eg1547/replacement')
TARGET = Path('generated/tw1550/inputs')
manifest = {}


def digest(path):
    with path.open('rb') as handle:
        return file_digest(handle, 'sha256').hexdigest()


def capture(source, name, expected=None, size=None):
    destination = TARGET / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    original = digest(source)
    if expected is not None and original != expected:
        raise ValueError((source, original, expected))
    shutil.copyfile(source, destination)
    actual_size = destination.stat().st_size
    if digest(destination) != original or (size is not None and actual_size != size):
        raise ValueError(destination)
    manifest[str(name)] = {
        'source': str(source), 'bytes': actual_size, 'sha256': original,
        'freeze_hash_verified': expected is not None,
    }


def record(name, expected=None):
    capture(SOURCE / RECORDS / name, Path('records') / name, expected)
    if name.endswith('.json'):
        return json.loads((TARGET / 'records' / name).read_text())


def pinned(info, target):
    capture(SOURCE / info['path'], target, info['sha256'], info['bytes'])


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    (TARGET.parent / '.gitignore').write_text('*\n')
    start = TARGET.parent / 'start.json'
    if not start.exists():
        start.write_text(json.dumps(dict(
            utc=datetime.now(timezone.utc).isoformat(),
            awake_ns=time.clock_gettime_ns(time.CLOCK_UPTIME_RAW),
            free_bytes=shutil.disk_usage(TARGET).free), indent=2) + '\n')
    stage0 = record('STAGE0.json')
    inputs = record('INPUTS.json', stage0['inputs']['sha256'])
    for label in ('en0', 'fi0', 'en1'):
        name = label + '.json'
        capture(SOURCE / BULK / 'evaluator' / name, Path('answers') / name,
                inputs['answer_sha256'][label])
    for label in ('en0', 'fi0', 'en1', 'en0-shuffle'):
        for key in ('packet', 'root', 'prefix'):
            info = inputs['labels'][label][key]
            pinned(info, Path('solver/inputs') / Path(info['path']).name)
    for path, info in inputs['solver_export'].items():
        pinned(info, Path(path).relative_to(BULK))
    stage1 = record('STAGE1.json')
    seal = record('STAGE1_SEAL.json', stage1['output_seal']['sha256'])
    record('PLAN.md', seal['plan']['sha256'])
    record('FREEZE_READY.json')
    record('PINS.json')
    record('STAGE1_PLANTS.json')
    for label in ('en0', 'fi0', 'en1', 'en0-shuffle'):
        row = seal['runs'][label]
        pinned(row['solver_snapshot'], Path('sealed') / (label + '.json'))
        if label == 'en1':
            pinned(row['certificate_file'], Path('sealed/en1.jsonl'))
    for name in ('eg1547_run.py', 'eg1547_checks.py'):
        capture(SOURCE / 'scripts' / name, Path('records') / name)
    core = Path('results/tiecore_1310_20261111/TIE_CORE.json')
    capture(core, Path('records/TIE_CORE.json'))
    (TARGET / 'MANIFEST.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('Captured', len(manifest), 'files,',
          sum(item['bytes'] for item in manifest.values()), 'bytes.')


if __name__ == '__main__':
    main()
