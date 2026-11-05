"""Exact-path receipts and scheduler observations for Noita puzzle step 1050."""
import sys
sys.dont_write_bytecode = True
import datetime
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/longjob_refill_1050_20261105'
BASE = ROOT/'results/tt1015_remainder_1050/generated'
OLD = ROOT/'results/longjob_handover_1045_20261105'
START = '2026-11-05T04:34:26+00:00'
PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'

def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()

def read(p):
    return json.loads(Path(p).read_text())

def write(p, value):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')
    tmp.replace(p)

def status(stage):
    p = subprocess.run(['/Users/vycdev/eyeloop/longjob_runner.sh', 'status'],
                       capture_output=True, text=True, check=True)
    path = OUT/'SLOT1050.json'
    value = read(path) if path.exists() else dict(checks=[])
    value['checks'].append(dict(utc=utc(), stage=stage, status=p.stdout.strip()))
    write(path, value)
    print(p.stdout.strip(), flush=True)
    return p.stdout.strip()

def check_files(rows, group):
    result = []
    for row in rows:
        path = Path(row['path'])
        p = path if path.is_absolute() else ROOT/path
        expected = row.get('expected') or row.get('sha256')
        actual = sha(p) if p.is_file() else None
        result.append(dict(group=group, path=str(path), expected=expected,
                           sha256=actual, passed=actual == expected,
                           bytes=p.stat().st_size if p.is_file() else None))
    return result

def pins():
    status('stage0_start')
    rows = check_files(read(OLD/'PINS1045.json')['pins'], 'PINS1045')
    rows += check_files(read(OLD/'HASHES1015.json')['files'], 'HASHES1015')
    code = read(OLD/'CODE1045.json')
    rows += check_files(code['closeout_files'], 'CODE1045')
    rows09 = check_files(read(OLD/'READINESS1009.json')['files'], 'PACKAGE1009_hash_only')
    extra = ['results/natural_redteam_1010_20261104/PIPELINE_CERT1010.md',
             'results/natural_redteam_1010_20261104/PINS1010.json',
             'results/natural_redteam_1010_20261104/ORIGINAL_PINS1010.json']
    extras = [dict(path=p, sha256=sha(ROOT/p), bytes=(ROOT/p).stat().st_size) for p in extra]
    write(OUT/'PINS1050.json', dict(start_utc=START, utc=utc(), files=rows,
          hash_only_1009=rows09, additional_certificate_pins=extras,
          status='PASS' if all(x['passed'] for x in rows+rows09) else 'HASH_MISMATCH',
          allowed_1015=all(x['passed'] for x in rows),
          allowed_1009=all(x['passed'] for x in rows09),
          awake_cap_seconds=10800, machine_budget_seconds=7200, closeout_reserve_seconds=1200,
          worker_limit_empty=2, worker_limit_after_acceptance=1,
          owned=['scripts/lj1050_*','results/longjob_refill_1050_20261105/',
                 'results/tt1015_remainder_1050/generated/',
                 'notes/LONGJOB_REFILL_20261105.md','notes/pending/step1050_IDEAS_ROWS.md',
                 'results/longjob/generated/REQUEST.json'],
          eye_access='Frozen1015 historical replay controls and authorized remainder job only; no fitting.',
          clock='UTC elapsed equals measured awake time under supplied never-sleeps premise.'))
    print(json.dumps(dict(checks=len(rows), package_checks=len(rows09),
          mismatches=[x['path'] for x in rows+rows09 if not x['passed']])), flush=True)

if __name__ == '__main__':
    pins() if len(sys.argv) == 1 else status(sys.argv[1])
