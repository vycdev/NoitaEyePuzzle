"""Resume only the unfinished frozen synthetic K_fresh1 call; seal before grading."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / 'results/kp_redteam_965_20261103'
G = D / 'generated'

def pin(p):
    p = Path(p)
    return dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size,
                sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def write(p, obj):
    p.write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n')

if __name__ == '__main__':
    tag = 'K_fresh1'
    inp = G / 'inputs' / (tag + '.txt')
    out = G / 'outputs' / (tag + '.json')
    seal = G / 'outputs' / (tag + '.SEAL.json')
    assert not out.exists() and not seal.exists(), 'Never replace a sealed output'
    assert inp.read_text().splitlines()[0] == '990 965401003 9'
    binary = G / 'solver_final'
    assert pin(binary)['sha256'] == 'e3aa27d45a98d94fabb2efd5b4d2e3bd4d4c14d6bd1db1ef103cd2cf203e409e'
    write(D / 'RESUME_FREEZE.json', dict(tag=tag, input=pin(inp), binary=pin(binary),
          cap_seconds=990, seed=965401003, workers=1,
          utc=dt.datetime.now(dt.timezone.utc).isoformat(),
          old_log_preserved=True, no_answer_read=True))
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               VECLIB_MAXIMUM_THREADS='1', MKL_NUM_THREADS='1',
               TMPDIR=str(G / 'tmp'))
    tic = time.monotonic()
    with (G / 'outputs' / (tag + '.resume.log')).open('w') as log:
        subprocess.run([str(binary), str(inp), str(out)], stdout=log, stderr=log,
                       env=env, check=True, timeout=1020)
    write(seal, dict(tag=tag, input=pin(inp), output=pin(out), binary=pin(binary),
          utc=dt.datetime.now(dt.timezone.utc).isoformat(),
          wall_seconds=time.monotonic()-tic))
    print('K_fresh1 sealed', flush=True)
