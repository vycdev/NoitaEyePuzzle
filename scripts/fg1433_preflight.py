"""Prepare launch-route receipts from seals and filesystem metadata only."""
from collections import Counter
from datetime import UTC, datetime
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

from fg1433_launch import GATE, JOB, RECEIPTS, TREE, answer_dirs, load, require, sha, source_files, write

PIN_FILES = {
    'arc_frontend_20261102': ('MANIFEST.jsonl',),
    'hybrid_naming_1019_20261104': ('FULL_GENERATED_MANIFEST1019.json',),
    'kalevala_tree_1000_20261104': ('GENERATED_INVENTORY1000.json',),
    'm62_a30_20261103': ('MANIFEST954.json',),
    'marathon68c_982_20261103': ('SHA256_MANIFEST982.jsonl',),
    'marathon72_1002_20261104': ('GENERATED_MANIFEST_FULL1002.json',),
}


def rows(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from rows(child)
    elif isinstance(value, list):
        for child in value:
            yield from rows(child)


def local_pins(directory):
    project = directory.parent.parent
    candidates = sorted(project.glob('*.json'), key=lambda f: (
        f.name != 'SEALED_INPUTS.json', 'MANIFEST' not in f.name, f.name))
    candidates = [f for f in candidates if re.search('MANIFEST|INPUT|SEAL', f.name)]
    candidates += [directory.parent / name for name in PIN_FILES.get(project.name, ())]
    wanted = {str(path): path.stat().st_size for path in source_files(directory)}
    pins = {}
    for manifest in candidates:
        if manifest.is_symlink() or not manifest.is_file():
            continue
        if not wanted.keys() - pins.keys():
            break
        finnish_phase = re.fullmatch(r'(GATE|POWER)_INPUT.*1004\.json', manifest.name)
        with manifest.open() as stream:
            values = map(json.loads, stream) if manifest.suffix == '.jsonl' else (json.load(stream),)
            for value in values:
                for pin in rows(value):
                    name, digest = pin.get('path'), pin.get('sha256')
                    if finnish_phase and {'answer_sha256', 'arm', 'plant'} <= pin.keys():
                        name = f'answers/{finnish_phase[1]}_{pin["arm"]}_{pin["plant"]}.json'
                        digest = pin['answer_sha256']
                    if not isinstance(name, str) or not re.fullmatch(r'[0-9a-f]{64}', digest or ''):
                        continue
                    if '/'+str(directory)+'/' in name:
                        name = name[name.index('results/'):]
                    elif name.startswith('generated/answers/'):
                        name = str(project / name)
                    elif name.startswith('answers/'):
                        name = str(directory.parent / name)
                    if name in wanted and name not in pins and pin.get('bytes', wanted[name]) == wanted[name]:
                        pins[name] = dict(bytes=wanted[name], sha256=digest, hash_source=str(manifest))
    return wanted, pins


def clock():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def main():
    start = load(RECEIPTS / 'START.json')
    require(clock() - start['awake_clock'] < 14400, 'Measured awake cap reached')
    free = shutil.disk_usage('.').free
    require(free >= 6 * 1024**3, 'Fewer than 6 GiB free')
    earlier = Path('results/gate38_1411/generated')
    earlier_receipts = Path('results/guard38_1404_20261118')
    old_seal = earlier / 'JOB_SEALED_OUTPUTS.json'
    require(sha(old_seal) == sha(earlier_receipts / old_seal.name), 'Copied seal differs')
    require(load(earlier / 'RESULT.json')['status'] == 'complete', 'Old gate incomplete')
    require((earlier / 'PROGRESS.json').is_file(), 'Old gate progress missing')
    grade = load(earlier_receipts / 'JOB_GRADE.json')
    require(grade['status'] == 'FAIL' and grade['plant_passes'] == 2, 'Old grade differs')
    require(load(Path('results/clause43_1429_20261118/GATE_HANDOFF.json'))['status'] == 'COLLECTED',
            'Old gate was not collected')
    commits = ['2063835c6', '8ad6c7c68', 'cb8b7e983']
    for rev in commits:
        subprocess.run(['git', 'merge-base', '--is-ancestor', rev, 'HEAD'], check=True)
    files = 0
    for row in rows(load(old_seal)):
        if not {'path', 'sha256', 'bytes'} <= row.keys():
            continue
        file = Path(row['path'])
        require(file.is_relative_to(earlier / 'work') and file.stat().st_size == row['bytes'],
                f'Archived artifact absent or changed size: {file}')
        files += 1
    require(files == 46, 'Unexpected old gate artifact roster')

    paths = list(answer_dirs())
    answer_pins, missing = {}, Counter()
    for directory in paths:
        wanted, pins = local_pins(directory)
        answer_pins.update(pins)
        missing[str(directory)] += len(wanted.keys() - pins.keys())
    missing = +missing
    require(not missing, f'Missing pre-existing answer commitments: {dict(missing)}')
    inventory = RECEIPTS / 'generated/ANSWER_PINS.json'
    write(inventory, answer_pins)

    exported = load(GATE / 'STAGE2.json')['input_only_export']['exported']
    sealed = load(GATE / 'SEALED_INPUTS.json')
    freeze = load(GATE / 'RUN_FREEZE.json')
    expected = [sealed['run_freeze'], *freeze['code'], *freeze['assets'],
                *(item['input'] for item in sealed['rows'])]
    require({item['path']: item for item in exported if item['path'] != str(GATE/'SEALED_INPUTS.json')}
            == {item['path']: item for item in expected}, 'Export differs from input seal')
    require(not any((JOB / name).exists() or (TREE / JOB / name).exists()
                    for name in ('PROGRESS.json', 'RESULT.json', 'attempts')), 'Fresh output already exists')
    amendment = dict(
        utc=datetime.now(UTC).isoformat(), step=1433, gate='freshgate716c_1412_20261118',
        base_request=load(GATE / 'REQUEST_READY.json'),
        amended_command=['/Users/vycdev/eyeloop/venv/bin/python', '-B', 'scripts/fg1433_launch.py'],
        change='Use the whole lane-3 copy for runner intake. Purge answer directories before invoking '
               'the frozen entry point from the existing byte-identical generated launch tree.',
        frozen_settings='All frozen solver bytes, five cases, two slots, 14,400 seconds per case, four '
                        'cutoffs, 18-hour runner cap and R2 grading remain identical.',
        answer_hash_policy='Use pre-existing file commitments without opening evaluator files.',
        answer_inventory_sha256=sha(inventory),
        answer_inventory_bytes=inventory.stat().st_size,
        answer_directories=len(paths), answer_files_with_existing_hash=len(answer_pins),
        historical_answer_files_without_existing_hash=dict(missing),
        allowlisted_inputs=exported,
        collector_job_root_suffix=str(TREE),
        collector_note='Pass the launch tree suffix under the runner clone as --job-root to the '
                       'frozen grader collect. Progress and result links at the outer root are for the runner.',
    )
    write(RECEIPTS / 'LAUNCH_AMENDMENT.json', amendment)
    write(RECEIPTS / 'PRECHECK.json', dict(utc=datetime.now(UTC).isoformat(),
          awake_seconds=clock() - start['awake_clock'], free_bytes=free,
          old_gate='COLLECTED', old_gate_report='FAIL 2/4, null clean',
          old_gate_commits=commits, seal_sha256=sha(old_seal),
          archived_seal_listed_files_size_checked=files,
          actual_input_runs=0, fresh_outputs_exist=False))


if __name__ == '__main__':
    main()
