"""Use the stock prefix worker with optional exact repeated-word implications."""
import ctypes
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

import cf1583_worker as stock
from cl1466_engine import load_case
from fm1577_common import read, write
from fm1577_worker import limit_reads
from rw1632_transport import append


def search(packet, case, arm, stop, publish, expected_sha=None):
    if arm == 'stock':
        return stock.search('prefix', packet, case, deadline=stop, publish=publish)
    assert arm == 'reuse'
    original = stock.build
    metrics = None

    def constructor(solver, layout, law):
        nonlocal metrics
        assert law == 'W4'
        pool = original(solver, layout, law)
        metrics = append(pool)
        if expected_sha is not None:
            assert metrics['dimacs_lines_sha256'] == expected_sha
        return pool

    with patch.object(stock, 'build', constructor):
        return stock.search('prefix', packet, case, deadline=stop,
                            publish=lambda data: publish(data | dict(repeatword={k: v for k, v in metrics.items() if k != 'selection'})))


def main(output, stop, arm, path, expected):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([path, output, output.with_suffix('.json.tmp')])
    packet, case = read(path), load_case(path)
    assert not case.names and not case.moves and all(None not in body for body in case.crib)
    started_cpu = process_time()
    built_cpu = None

    def publish(result):
        nonlocal built_cpu
        cpu = process_time()
        if built_cpu is None:
            built_cpu = cpu
        write(output, result | dict(build_cpu_seconds=built_cpu - started_cpu,
                                    solve_cpu_seconds=cpu - built_cpu,
                                    solve_seconds=result['elapsed_seconds'] - result['build_seconds']))

    search(packet, case, arm, stop, publish, None if expected == '-' else expected)


if __name__ == '__main__':
    output, stop, arm, path, expected = sys.argv[1:]
    main(Path(output), float(stop), arm, Path(path), expected)
