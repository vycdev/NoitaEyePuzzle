"""Collect, publish and grade the fresh puzzle run through the frozen fg1412 grader."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

from fg1438_runtime import PREFIXES, configure

ROOT = Path(__file__).resolve().parents[1]
RECEIPTS = ROOT / 'results/freshgate38_1438_20261118'
BULK = ROOT / 'generated/fg1438'
TREE = BULK / 'launch_tree'
ANSWERS = BULK / 'answers'
GRADE_SCRIPT = ROOT / 'scripts/fg1412_grade.py'


def load(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def git_show(ref, path):
    return subprocess.check_output(['git', 'show', f'{ref}:{path.relative_to(ROOT)}'],
                                   cwd=ROOT, timeout=30)


def require_published(path):
    local = RECEIPTS / path.name
    expected = local.read_bytes()
    if path.read_bytes() != expected or any(git_show(ref, local) != expected for ref in ('HEAD', 'origin/main')):
        raise ValueError(f'{local.name} is different locally or unpublished')


def load_grader():
    freeze = load(RECEIPTS / 'GRADING_FREEZE.json')
    for path, spec in ((GRADE_SCRIPT, freeze['grader']), (Path(__file__), freeze['handoff_adapter']),
                       (TREE / 'scripts/fg1438_runtime.py', freeze['framing_adapter'])):
        if digest(path) != spec['sha256'] or path.stat().st_size != spec['bytes']:
            raise ValueError(f'Frozen hash or size changed for {path}')
    sys.path.insert(0, str(TREE / 'scripts'))
    configure()
    grade_spec = importlib.util.spec_from_file_location('fg1412_grade', GRADE_SCRIPT)
    grade = importlib.util.module_from_spec(grade_spec)
    grade_spec.loader.exec_module(grade)
    grade.PREFIXES = PREFIXES
    grade.RECEIPTS = RECEIPTS
    grade.TRACKED_SEAL = RECEIPTS / grade.SEAL_NAME
    grade.REPLAY_SEAL = RECEIPTS / 'WITNESS_REPLAYS.json'
    grade.require_published = require_published
    verify_pin = grade.verify_pin

    def verify_answer_location(expected, path=None):
        relative = Path(expected['path'])
        if path is None and relative.parent == Path('answers'):
            if relative.stem not in grade.CASES[:-1] or relative.suffix != '.json':
                raise ValueError('Unexpected answer manifest path')
            return verify_pin(expected, ANSWERS / relative.name)
        return verify_pin(expected, path)

    grade.verify_pin = verify_answer_location
    return grade


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('collect', 'replay', 'grade'))
    parser.add_argument('--job-root', type=Path, help='Outer copy path reported by the runner')
    args = parser.parse_args()
    os.environ['LONGJOB_WORKERS'] = '1'
    grade = load_grader()
    grade.own_environment(grade.BULK)
    for name in ('RUN_FREEZE.json', 'SEALED_INPUTS.json', 'GENERATION_FREEZE.json',
                 'GRADING_FREEZE.json', 'LAUNCH_AMENDMENT.json'):
        require_published(RECEIPTS / name)
    if args.command == 'collect':
        if args.job_root is None:
            parser.error('collect requires --job-root')
        outer = args.job_root.resolve()
        if not outer.name.startswith(f'NoitaEyePuzzle-longjob-{RECEIPTS.name}'):
            parser.error('unexpected runner copy')
        journal = load(outer / 'results' / RECEIPTS.name / 'generated/FG1438_START.json')
        if not journal['purge_complete'] or journal['frozen_job_root'] != str(TREE.relative_to(ROOT)):
            raise ValueError('Job copy lacks the matching launch receipt')
        grade.collect(outer / TREE.relative_to(ROOT))
    elif args.command == 'replay':
        if grade.REPLAY_SEAL.exists():
            raise ValueError('Preserve the existing cutoff replay seal')
        # Reads only sealed solver outputs. The grader opens answers in the next command.
        grade.prepare_replays(grade.raw_production())
    else:
        grade.require_published(grade.REPLAY_SEAL)
        if (RECEIPTS / 'JOB_GRADE.json').exists():
            raise ValueError('Preserve the existing gate grade')
        grade.production_grade(grade.raw_production())


if __name__ == '__main__':
    main()
