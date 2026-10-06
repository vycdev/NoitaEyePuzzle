from pathlib import Path
import json, subprocess, sys, time

root = Path(__file__).resolve().parents[3]
child = root / 'results/hold_priced_scalable_v1/attempt_06/run_controls.py'
out = Path(__file__).with_name('stdout.log')
err = Path(__file__).with_name('stderr.log')
begun = time.monotonic()
try:
    proc = subprocess.run([sys.executable, str(child)], capture_output=True,
                          text=True, timeout=60, cwd=root)
    out.write_text(proc.stdout, encoding='utf-8')
    err.write_text(proc.stderr, encoding='utf-8')
    status = {'status': 'EXITED', 'exit_code': proc.returncode,
              'elapsed_seconds': time.monotonic() - begun}
except subprocess.TimeoutExpired as exc:
    out.write_text((exc.stdout or '') if isinstance(exc.stdout, str) else '', encoding='utf-8')
    err.write_text((exc.stderr or '') if isinstance(exc.stderr, str) else '', encoding='utf-8')
    status = {'status': 'UNKNOWN_EXTERNAL_TIMEOUT', 'exit_code': None,
              'elapsed_seconds': time.monotonic() - begun}
Path(__file__).with_name('bounded_status.json').write_text(json.dumps(status, indent=2) + '\n', encoding='utf-8')
print(json.dumps(status))
sys.exit(status.get('exit_code') or 0)
