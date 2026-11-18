"""Freeze and export the input-only Noita long-job intake."""
import argparse
from pathlib import Path
import shutil

from fg1412_common import (
    BUDGET, BULK, CUTOFFS, FLOOR, MIN_CORRECT, MIN_PLANTS, RECEIPTS, ROOT, branch,
    committed, free_disk, load, pin, require, utc, verify_pin, write,
)

FREEZE = RECEIPTS / 'RUN_FREEZE.json'
INPUTS = RECEIPTS / 'SEALED_INPUTS.json'
CODE = ('fg1412_common.py', 'fg1412_job.py', 'lb1394_common.py', 'lb1394_job.py')


def freeze():
    require(not FREEZE.exists(), 'Preserve existing run freeze')
    stage = RECEIPTS / 'STAGE0.json'
    upstream = load(stage)
    require(upstream['status'] == 'PASS', 'Stage 0 pins must pass')
    write(FREEZE, dict(stage0=pin(stage), code=[pin(ROOT / 'scripts' / name) for name in CODE],
                       assets=upstream['active_assets'], interpretation='Frozen frequent search plus R2',
                       runtime_flags=[], one_worker_per_case=True, beam_width=20_000, beam_bytes=256 << 20,
                       seconds_per_case=BUDGET, cutoffs_seconds=list(CUTOFFS), cutoff_is_inclusive=True,
                       score=dict(rule='R2', top=20, agreement=.98, readability_floor=FLOOR),
                       equivalence='Both legal keys must independently re-encrypt all nine messages to the same ciphertext.',
                       success=dict(plants_required=MIN_PLANTS, correct_required=MIN_CORRECT,
                                    null_r2='abstain', null_readable_certificates=0),
                       tip='Commit the input seal before decoding and the output seal before opening answers.',
                       utc=utc()))


def copy_pinned_files(target, specs):
    for spec in specs:
        free_disk()
        path = Path(spec['path'])
        require(not path.is_absolute() and '..' not in path.parts, 'Expected a repository-relative intake path')
        source = ROOT / verify_pin(spec)['path']
        dest = target / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            shutil.copy2(source, dest)
        verify_pin(spec, dest)


def export(target):
    for path in (FREEZE, INPUTS):
        committed(path)
        committed(path, 'origin/main')
    require(not target.exists() and target.is_relative_to(BULK), 'Choose a fresh task-local intake directory')
    freeze, sealed = load(FREEZE), load(INPUTS)
    require(sealed['run_freeze'] == pin(FREEZE) and sealed['answers_sealed'] and not sealed['decode_started'],
            'Input seal differs from the runtime freeze')
    specs = [pin(FREEZE), pin(INPUTS), *freeze['code'], *freeze['assets'],
             *(entry['input'] for entry in sealed['rows'])]
    copy_pinned_files(target, specs)
    files = {path.relative_to(target) for path in target.rglob('*') if path.is_file()}
    require(files == {Path(spec['path']) for spec in specs}, 'Export contains an unlisted file')
    return dict(exported=specs, files=len(files), input_seal_commit=branch(
                ['log', '-1', '--format=%H', 'origin/main', '--', str(INPUTS.relative_to(ROOT))]).decode().strip())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['freeze', 'export'])
    parser.add_argument('--target', type=Path, default=BULK / 'launch_tree')
    args = parser.parse_args()
    if args.command == 'freeze':
        freeze()
    else:
        details = export(args.target.resolve())
        print(f"Exported {details['files']} allowlisted files from input seal {details['input_seal_commit']}.")
