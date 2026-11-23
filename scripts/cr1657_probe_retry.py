"""Repair the probe quota and continue from the verified reconstruction."""
import ctypes
from pathlib import Path
import os
import resource
import signal
import sys

import cr1657_checks as checks
from cr1657_close import finish_dispatch
import cr1657_run as run
from fm1577_common import ROOT, awake, read, write
from gp1581_runtime import pin
from sm1645_prefix import restrict_worker

QUOTAS = {(0, 'propagation'): 10, (1, 'propagation'): 26,
          (0, 'conflicts'): 2, (1, 'conflicts'): 2}


def probe(output, stop, packet, frontier):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    restrict_worker([output, output.with_suffix('.json.tmp'), packet, frontier])
    checks.STRATA = QUOTAS
    result = checks.spot_check(read(packet), read(frontier), stop, lambda row: write(output, row))
    write(output, result)


def recover():
    def terminate(signum, _frame):
        raise SystemExit(128+signum)

    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, terminate)
    stage = run.OUT/'STAGE1.json'
    preflight = run.OUT/'STAGE1_SPOT_PREFLIGHT.json'
    failed = read(stage)
    assert failed['failed_at'] == 'spot' and failed['runs']['spot']['output'] is None
    diagnostics = (run.WORK/'logs/spot.log').read_text()
    assert 'len(rows) >= STRATA[category]' in diagnostics
    before = read(run.OUT/'FREEZE.json')
    frontier = run.WORK/'outputs/reconstruct.json'
    explicit = read(frontier)
    assert explicit['status'] == 'PASS'
    if not preflight.exists():
        preflight.write_bytes(stage.read_bytes())
    run.before('SPOT_RETRY')
    run.checkpoint('SPOT_QUOTA_AMENDMENT', 'FROZEN',
                   prior=pin(preflight), original_freeze=pin(run.OUT/'FREEZE.json'),
                   explanation='The first sampling preflight found ten distinct root propagation prefixes. No Glucose instance was built and no spot checks ran. Assign the eight excess probes to sub-cubes, retaining 40 cases and the original per-case cap and stop rule.',
                   quotas=[dict(depth=d, method=m, count=n) for (d, m), n in QUOTAS.items()],
                   files=[pin(Path(__file__).resolve())])
    packet = ROOT/run.verify(before['inputs']['fi']['plant']['crop'])['path']
    run.verify(failed['runs']['reconstruct']['output'])
    worker, result, _ = run.child('spot_verified', 'cr1657_probe_retry.py',
                                  awake()+run.CAPS['spot'], packet, frontier)
    details = failed['runs'] | dict(spot_retry=worker, independent_probes=result)
    status = 'PASS' if worker['status'] == 'PASS' and len(result['probes']) == 40 else 'STOPPED'
    run.checkpoint('STAGE1', status, exactness=details, dispatch_awake_seconds=run.spent(),
                   quota_amendment=pin(run.OUT/'SPOT_QUOTA_AMENDMENT.json'))
    if status == 'PASS':
        sys.argv[1:] = ['all']
        finish_dispatch()


if __name__ == '__main__':
    if sys.argv[1:] == ['recover']:
        recover()
    else:
        out, cutoff, packet, frontier = sys.argv[1:]
        probe(Path(out), float(cutoff), Path(packet), Path(frontier))
