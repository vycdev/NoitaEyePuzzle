"""Run the unchanged 1298 synthetic puzzle job under its resumed job name.

The original 58 MB state remains an immutable seed. On the first invocation,
copy it into the new job's storage, verifying every file against the collection
manifest. Later invocations use the existing checkpoint without recopying.
"""
import argparse
import hashlib
import json
import os
import runpy
import shutil
import signal
import subprocess
import sys
from pathlib import Path

def run():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--storage', default='results/tctime_1298_resume/generated')
    args = parser.parse_args()
    storage = (root / args.storage).resolve()
    seed = root / 'results/tctime_1298/generated'
    assert storage.is_relative_to(root) and storage != seed
    assert not storage.is_relative_to(seed) and not seed.is_relative_to(storage)
    receipt = json.loads((root / 'results/tccollect_1326_20261116/STATE_COPY_MANIFEST.json').read_text())
    assert receipt['status'] == 'PASS'
    def verify(base):
        expected = {row['path']:row for row in receipt['files']}
        actual = {str(p.relative_to(base)):p for p in base.rglob('*') if p.is_file()}
        assert actual.keys() == expected.keys(), 'RESUME_SEED_FILE_SET_CHANGED'
        for name, path in actual.items():
            assert path.stat().st_size == expected[name]['bytes'], name
            assert hashlib.sha256(path.read_bytes()).hexdigest() == expected[name]['sha256'], name
    if not storage.exists():
        assert shutil.disk_usage(root).free >= 6 * 1024 ** 3, 'DISK_BELOW_6_GIB'
        verify(seed)
        # Stage the full copy before atomically releasing the directory. A
        # killed first-time bootstrap can safely recopy this task-owned path.
        staging = storage.with_name(storage.name + '_tc1326_staging')
        if staging.exists():
            shutil.rmtree(staging)
        staging.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(seed, staging)
        verify(staging)
        staging.rename(storage)
    assert (storage / 'JOB_PLAN.json').is_file()
    workers = min(2, max(1, int(os.environ.get('LONGJOB_WORKERS', '1'))))
    os.environ.update(TT1298_JOB_STORAGE=str(storage), LONGJOB_WORKERS=str(workers),
                      PYTHONDONTWRITEBYTECODE='1')
    os.chdir(root)
    # The frozen initializer catches TimeoutError, including its worker's
    # SIGTERM exception. The controller must still promptly stop/reap workers
    # during initialization. SIGINT raises KeyboardInterrupt there, which is
    # not caught by the initializer; the worker's existing finally block kills
    # and reaps its native child. This affects shutdown only, not puzzle moves,
    # search settings, incumbent selection, or the frozen budget accounting.
    original_popen = subprocess.Popen
    class PuzzleWorker(original_popen):
        def terminate(self):
            self.send_signal(signal.SIGINT)
    subprocess.Popen = PuzzleWorker
    sys.argv = ['scripts/tt1298_longjob.py']
    runpy.run_path(str(root / 'scripts/tt1298_longjob.py'), run_name='__main__')

if __name__ == '__main__':
    run()
