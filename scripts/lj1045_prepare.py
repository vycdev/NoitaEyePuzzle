"""Exact-path handover pins and hash-only package checks for puzzle step1045."""
import datetime
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANE1 = Path('/Users/vycdev/code/NoitaEyePuzzle')
OUT = ROOT / 'results/longjob_handover_1045_20261105'
R15 = Path('results/tolerant_windows_1015_20261104')
R09 = Path('results/finnish_wordstart_1009_20261104')
START = '2026-11-05T01:55:40+00:00'


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()


def read(p):
    return json.loads(Path(p).read_text())


def write(p, o):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, indent=2, sort_keys=True) + '\n')


def status(stage):
    # The sole permitted live-slot operation before terminal status.
    s = subprocess.run(['/Users/vycdev/eyeloop/longjob_runner.sh', 'status'],
                       text=True, capture_output=True, check=True).stdout.strip()
    p = OUT / 'SLOT1045.json'
    rows = read(p)['checks'] if p.exists() else []
    rows.append(dict(utc=utc(), stage=stage, status=s))
    write(p, dict(checks=rows))
    print(s, flush=True)
    return s


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    pins = []
    for p in [ROOT/'results/joint_long_964_20261103/QUEUE964.md',
              Path('/Users/vycdev/eyeloop/longjob/current.json'),
              ROOT/'scripts/jl964_collect_external.py', ROOT/R15/'REQUEST_DRAFT_1015.json',
              Path('/Users/vycdev/eyeloop/LONGJOB.md'),
              ROOT/'results/cl_short_1035_20261104/SCOPE_AUDIT1035.json']:
        pins.append(dict(path=str(p), bytes=p.stat().st_size, sha256=sha(p)))
    write(OUT/'PINS1045.json', dict(start_utc=START, pinned_utc=utc(), pins=pins,
          owned=['scripts/lj1045_*', 'results/longjob_handover_1045_20261105/',
                 'results/tt1015_remainder_1045/generated/', 'notes/LONGJOB_HANDOVER_20261105.md',
                 'notes/pending/step1045_IDEAS_ROWS.md', 'results/longjob/generated/REQUEST.json'],
          input_rule='Exact task paths only; no protected running copy/aliases before terminal status.',
          eye_access='Hash/copy sealed packet; run only already-completed calls in controls; no new Eye calls in this step.',
          workers_while_964_running=1, machine_budget_seconds=9000, closeout_reserve_seconds=1200))
    draft = read(ROOT/R15/'REQUEST_DRAFT_1015.json')
    pairs = [(R15/'REQUEST_DRAFT_1015.json', sha(ROOT/R15/'REQUEST_DRAFT_1015.json')),
             (Path(draft['bulk_path']), draft['bulk_sha256']),
             (R15/'generated/REQUEST_DRAFT_1015_AS_RUN_FULL.json', draft['as_run_bulk_sha256']),
             (Path(draft['engine_path']), draft['engine_sha256']),
             (Path(draft['eye_packet_path']), draft['eye_packet_sha256']),
             (R15/'EYE_RUN1015.json', draft['eye_protocol_sha256']),
             (R15/'GATE_ADMISSION1015.json', draft['gate_admission_sha256']),
             (Path(draft['null_jobs_path']), draft['null_jobs_sha256']),
             (R15/'EYE_NULL_CERTIFICATES1015.json', draft['null_certificates_sha256'])]
    pairs += [(Path(a['menu_path']), a['menu_sha256']) for a in draft['arms']]
    receipts = []
    for rel, expected in pairs:
        src, dst = LANE1/rel, ROOT/rel
        actual = sha(src) if src.exists() else None
        match = actual == expected
        # Never overwrite an existing differing historical artifact.
        local_before = sha(dst) if dst.exists() else None
        if match and (local_before is None or local_before == expected):
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
        local = sha(dst) if dst.exists() else None
        receipts.append(dict(path=str(rel), expected=expected, lane1_sha256=actual,
                             local_sha256=local, passed=match and local == expected))
    # Engine action tables are runtime dependencies named by the frozen Eye protocol.
    proto = read(ROOT/R15/'EYE_RUN1015.json')
    for t in proto['tables']:
        rel = R15/f'generated/tables/{t["A"]}_M61_A4.actions'
        src, dst = LANE1/rel, ROOT/rel
        actual = sha(src)
        if actual == t['sha256'] and not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        local = sha(dst) if dst.exists() else None
        receipts.append(dict(path=str(rel), expected=t['sha256'], lane1_sha256=actual,
                             local_sha256=local, passed=actual == local == t['sha256']))
    # Historical null calls and their sealed outputs will be reused, never rerun as new work.
    extras = [R15/'generated/calls1015.jsonl', R15/'generated/eye_rows.jsonl',
              R15/'EYE_NULL_OUTPUT_SEAL1015.json', R15/'EYE_INPUT_SEAL1015.json',
              R15/'GATE_RESULT1015.json', R15/'GATE1015.json',
              R15/'EYE_RESULT1015.json', R15/'MENU1015.json',
              Path('scripts/tol1001_physical.py')]
    for rel in extras:
        src, dst = LANE1/rel, ROOT/rel
        expected = sha(src)
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        receipts.append(dict(path=str(rel), expected=expected, lane1_sha256=expected,
                             local_sha256=sha(dst), passed=sha(dst) == expected))
    passed = all(x['passed'] for x in receipts)
    write(OUT/'HASHES1015.json', dict(utc=utc(), status='PASS' if passed else 'HASH_MISMATCH_1015',
          files=receipts, stage1_and_stage3_allowed=passed))
    # Hash-only1009 inspection. No engine, bundle job, or Eye search is executed.
    q = read(ROOT/R09/'REQUEST_DRAFT_1009.json')
    build = read(ROOT/R09/'PACKAGE_BUILD1009.json')
    bp = ROOT/R09/'generated/LONGJOB_BUNDLE1009.json'
    checks = []
    def check(rel, expected=None):
        p = ROOT/rel
        actual = sha(p) if p.exists() else None
        checks.append(dict(path=str(rel), expected=expected, sha256=actual,
                           bytes=p.stat().st_size if p.exists() else None,
                           passed=actual is not None and (expected is None or actual == expected)))
    check(R09/'REQUEST_DRAFT_1009.json')
    check(R09/'PACKAGE_BUILD1009.json')
    check(bp.relative_to(ROOT), q['bundle_sha256'])
    if bp.exists():
        b = read(bp)
        for e in b['dependencies']+b['shards']:
            check(Path(e['path']), e['sha256'])
        assert b['shards'] == build['shards']
    for key, path in [('frozen_input_pins_sha256', R09/'INPUTS1009.json'),
                      ('frozen_menu_metadata_sha256', Path('results/finnish_natural_1004_20261104/MENU1004.json')),
                      ('kill_resume_receipt_sha256', R09/'KILL_RESUME1009.json'),
                      ('restart_io_receipt_sha256', R09/'RESTART_IO1009.json'),
                      ('stop_rule_test_receipt_sha256', R09/'STOP_RULE_TEST1009.json')]:
        check(path, q[key])
    ready = build['complete'] and q['validation_passed'] and all(c['passed'] for c in checks)
    write(OUT/'READINESS1009.json', dict(utc=utc(), hash_only=True, no_run=True,
          submission_ready=ready, submission_authorized_this_step=False,
          files=checks, shards=len(build['shards']), total_calls=q['total_calls'],
          explanation='All packaged dependencies/shards and validation receipt hashes match.' if ready
          else 'Missing or differing package paths listed in files; do not submit.'))
    status('stage0_checkpoint')
    print(json.dumps(dict(hashes1015_pass=passed, readiness1009=ready, files1009=len(checks))))


if __name__ == '__main__':
    import sys
    status(sys.argv[2] if len(sys.argv)>2 else 'manual') if '--status' in sys.argv else prepare()
