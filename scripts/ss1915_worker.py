"""Run one frozen decision inside an XNU-limited worker."""

import ctypes
import json
from pathlib import Path
import resource
import signal
import sys
import time


def main():
    library, requested, *args = sys.argv[1:]
    check_limit = ctypes.CDLL(library).sh1723_footprint_limit
    check_limit.restype = ctypes.c_uint64
    actual = check_limit()
    assert actual == int(requested), (actual, requested)
    assert signal.getitimer(signal.ITIMER_PROF)[0] > 0
    assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
    if args == ['--probe']:
        print(f'FOOTPRINT_ACTIVE {actual}')
        return
    source, target, deadline = args
    signal.setitimer(signal.ITIMER_REAL, max(.001, float(deadline) - time.clock_gettime(time.CLOCK_UPTIME_RAW)))
    work = json.loads(Path(source).read_bytes())
    response = Path(target)
    temporary = response.with_suffix('.tmp')

    def save(data):
        temporary.write_text(json.dumps(dict(footprint_limit_bytes=actual, **data), sort_keys=True) + '\n')
        temporary.replace(response)

    save(dict(status='CAPPED', reason='worker_ready'))
    import ss1915_exact
    from ss1915_smtlib import make_solver

    ss1915_exact.make_solver = make_solver

    def checkpoint(stage, details):
        save(dict(status='CAPPED', reason=stage, diagnostics=details))

    result = ss1915_exact.solve(work['packet'], work['openings'], work['windows'], build_event=checkpoint)
    if 'reader_strides' in result and work['eye']:
        del result['reader_strides']
        result['forced_numeric_stride_differences'] = []
        result['uniqueness'] = 'unresolved; a feasible normalized cycle and powers'
    save(result)


if __name__ == '__main__':
    main()
