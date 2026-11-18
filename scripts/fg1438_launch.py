"""Run the pinned 1433 launch checks, then enter the fresh 3/8 puzzle tree."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

import fg1433_launch as route

NAME = 'freshgate38_1438_20261118'
RECEIPTS = Path('results') / NAME
OUTER = RECEIPTS / 'generated'
BULK = Path('generated/fg1438')
TREE = BULK / 'launch_tree'
LOCAL_ANSWERS = BULK / 'answers'
INTERNAL = Path('results/freshgate716c_1412_20261118')
INNER = INTERNAL / 'generated'
PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
ORIGINAL_ANSWER_DIRS = route.answer_dirs


def answers():
    yield from ORIGINAL_ANSWER_DIRS()
    if LOCAL_ANSWERS.exists() or LOCAL_ANSWERS.is_symlink():
        route.require(LOCAL_ANSWERS.resolve() == LOCAL_ANSWERS.absolute() and LOCAL_ANSWERS.is_dir(),
                      'Unsafe fresh answer path')
        yield LOCAL_ANSWERS


def configure_route():
    route.RECEIPTS = BULK
    route.TREE = TREE
    route.FORBIDDEN = (*route.FORBIDDEN, '1436', '1437')
    route.answer_dirs = answers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    root = Path.cwd()
    route.require('-longjob-' in root.name and Path(__file__).resolve().parents[1] == root,
                  'This command requires the root of the isolated job copy')
    route.require(args.verify_only == ('rehearsal_longjob-test' in root.parts),
                  'Verification mode requires the dummy rehearsal tree')
    route.require(os.environ.get('LONGJOB_WORKERS') == '2' and
                  os.environ.get('LONGJOB_NAME') == (NAME + '_dummy' if args.verify_only else NAME),
                  'Unexpected job name or worker count')
    route.require(shutil.disk_usage(root).free >= 6 * 1024**3, 'Fewer than 6 GiB free')
    configure_route()
    amendment = route.load(RECEIPTS / 'LAUNCH_AMENDMENT.json')
    route.require(route.sha(Path(__file__)) == amendment['launch_adapter']['sha256'],
                  'The frozen launch adapter changed')
    route.require(route.sha(Path('scripts/fg1433_launch.py')) == amendment['route']['sha256'],
                  'The frozen 1433 route changed')
    route.require(route.sha(TREE / 'scripts/fg1438_runtime.py') == amendment['prefix_adapter']['sha256'],
                  'The frozen prefix adapter changed')
    OUTER.mkdir(parents=True, exist_ok=True)
    route.require(OUTER.resolve() == OUTER.absolute(), 'Unsafe runner receipt directory')
    journal = OUTER / 'FG1438_START.json'
    receipt = route.purge_answers(amendment, journal, rehearsal=False)
    route.verify_inputs(amendment)
    allowed = {row['path'] for row in amendment['allowlisted_inputs']}
    allowed.add('scripts/fg1438_runtime.py')
    actual = {str(path.relative_to(TREE)) for path in route.source_files(TREE)
              if not path.is_relative_to(TREE / INNER / 'attempts')
              and not path.is_relative_to(TREE / INNER / 'cache')
              and not path.is_relative_to(TREE / INNER / 'tmp')}
    runtime_files = {str(INNER / name) for name in ('LOCK', 'CHECKPOINT.jsonl', 'PROGRESS.json',
                                                   'RESULT.json', 'JOB_SEALED_OUTPUTS.json')}
    route.require(allowed <= actual <= allowed | runtime_files, 'Unexpected file in the input-only tree')
    for name in ('PROGRESS.json', 'RESULT.json'):
        alias = OUTER / name
        target = Path(os.path.relpath(TREE / INNER / name, OUTER))
        if not alias.is_symlink() and not alias.exists():
            alias.symlink_to(target)
        route.require(alias.is_symlink() and alias.readlink() == target, f'Unexpected runner alias {alias}')
    receipt.update(verified_input_files=len(allowed), frozen_job_root=str(TREE))
    route.write(journal, receipt)
    print(f'fg1438: purged {len(receipt["answer_directories"])} answer directories and verified '
          f'{len(allowed)} frozen inputs', flush=True)
    command = [sys.executable, '-B', 'scripts/fg1438_runtime.py']
    if args.verify_only:
        subprocess.run([*command, '--verify-only'], cwd=TREE, check=True, timeout=50)
    else:
        os.chdir(TREE)
        os.execv(command[0], command)


if __name__ == '__main__':
    main()
