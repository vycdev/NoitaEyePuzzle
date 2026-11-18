"""Launch the frozen Noita puzzle job from its allowlisted tree in a runner copy."""
import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

RECEIPTS = Path('results/fgsubmit_1433_20261118')
GATE = Path('results/freshgate716c_1412_20261118')
JOB = GATE / 'generated'
TREE = JOB / 'launch_tree'
FORBIDDEN = ('cg1426', 'wl1432', 'gd1404')


def load(path):
    return json.loads(path.read_text())


def write(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')
    tmp.replace(path)


def utc():
    return datetime.now(UTC).isoformat()


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(condition, error):
    if not condition:
        raise SystemExit(error)


def answer_dirs():
    # Match the repository's exact results/<task>/generated/answers layout.
    for project in sorted(Path('results').iterdir()):
        if any(name in project.name for name in FORBIDDEN):
            continue
        directory = project / 'generated/answers'
        if directory.exists() or directory.is_symlink():
            require(directory.resolve() == directory.absolute() and directory.is_dir(),
                    f'Unsafe answer path {directory}')
            yield directory


def source_files(directory):
    """Use metadata only. Refuse links and special files."""
    for parent, dirs, files in os.walk(directory):
        for name in sorted(dirs + files):
            path = Path(parent) / name
            require(not path.is_symlink(), f'Unsafe answer entry {path}')
            if name in files:
                require(path.is_file(), f'Unsafe answer entry {path}')
                yield path


def verify_inputs(amendment):
    exported = amendment['allowlisted_inputs']
    require(len(exported) == 16 and len({x['path'] for x in exported}) == 16,
            'Unexpected input inventory')
    for row in exported:
        path = TREE / row['path']
        require(path.is_file() and path.resolve() == path.absolute(), f'Unsafe input {path}')
        require(path.stat().st_size == row['bytes'] and sha(path) == row['sha256'],
                f'Input differs from export: {path}')
    require(not any(TREE.rglob('answers')), 'Answer path in the input-only launch tree')


def purge_answers(amendment, receipt_path, rehearsal):
    previous = load(receipt_path) if receipt_path.exists() else {}
    deleted = {item['path']: item for item in previous.get('answer_directories', [])}
    directories = list(answer_dirs())
    pins = {}
    if not rehearsal:
        inventory = RECEIPTS / 'generated/ANSWER_PINS.json'
        require(sha(inventory) == amendment['answer_inventory_sha256'], 'Answer inventory differs')
        pins = load(inventory)
    for directory in directories:
        rows = []
        for file in sorted(source_files(directory)):
            size = file.stat().st_size
            if rehearsal:
                require(directory == Path('results/fg1433_dummy/generated/answers'),
                        'Rehearsal accepts only synthetic dummy answers')
                row = {'sha256': sha(file), 'hash_source': 'synthetic dummy bytes'}
            else:
                row = pins.get(str(file))
                require(row and row['sha256'] and row['bytes'] == size,
                        f'Missing or inconsistent answer commitment: {file}')
            rows.append(dict(row, path=str(file), bytes=size))
        path = str(directory)
        # Retain the full journal even if a restart finds an interrupted deletion.
        prior = {item['path']: item for item in deleted.get(path, {}).get('files', [])}
        prior.update((item['path'], item) for item in rows)
        deleted[path] = {'path': path, 'files': list(prior.values())}
    receipt = dict(started_utc=previous.get('started_utc', utc()), last_start_utc=utc(),
                   worker_slots=int(os.environ['LONGJOB_WORKERS']),
                   answer_directories=list(deleted.values()), purge_complete=False)
    write(receipt_path, receipt)
    for directory in directories:
        shutil.rmtree(directory)
    require(not list(answer_dirs()), 'Some answer directories remain')
    receipt.update(purge_complete=True, purge_finished_utc=utc())
    write(receipt_path, receipt)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true', help='Validate the dummy rehearsal copy')
    args = parser.parse_args()
    root = Path.cwd()
    require('-longjob-' in str(root) and Path(__file__).resolve().parent.parent == root,
            'This command requires the root of a -longjob- copy')
    require(args.verify_only == ('rehearsal_longjob-test' in root.parts),
            'Rehearsal mode requires the isolated rehearsal directory')
    require(os.environ.get('LONGJOB_WORKERS') in {'1', '2'}, 'Invalid LONGJOB_WORKERS')
    require(shutil.disk_usage(root).free >= 6 * 1024**3, 'Fewer than 6 GiB free')
    amendment = load(RECEIPTS / 'LAUNCH_AMENDMENT.json')
    receipt_path = JOB / 'FG1433_START.json'
    require(receipt_path.parent.resolve() == receipt_path.parent.absolute(), 'Unsafe job receipt path')
    receipt = purge_answers(amendment, receipt_path, args.verify_only)
    verify_inputs(amendment)
    for name in ('PROGRESS.json', 'RESULT.json'):
        alias = JOB / name
        target = Path('launch_tree') / JOB / name
        if not alias.is_symlink() and not alias.exists():
            alias.symlink_to(target)
        require(alias.is_symlink() and alias.readlink() == target, f'Unexpected job alias {alias}')
    receipt.update(verified_input_files=16, frozen_job_root=str(TREE))
    write(receipt_path, receipt)
    print(f'fg1433: removed {len(receipt["answer_directories"])} answer directories; '
          'verified 16 launch files; starting frozen fg1412 entry point.', flush=True)
    command = [sys.executable, '-B', 'scripts/fg1412_job.py']
    if args.verify_only:
        return subprocess.run(command + ['--verify-only'], cwd=TREE, check=True).returncode
    os.chdir(TREE)
    os.execv(command[0], command)


if __name__ == '__main__':
    main()
