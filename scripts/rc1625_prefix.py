"""Run the stock W4 prefix search with optional step 1585 R1 coordinates."""
import ctypes
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

import cf1583_worker as stock
from cl1466_engine import load_case
from fm1577_common import read, write
from fm1577_worker import limit_reads
import wl1585_coordinates as r1


def build(solver, case, arm):
    if arm == 'stock':
        return stock.build(solver, case, 'W4'), None
    assert arm == 'r1'
    return r1.build(solver, case)


def in_original(pool, values, mapping):
    key, _ = stock.witness(pool, values)
    return key if mapping is None else r1.in_original(key, mapping)


def search(packet, case, arm, stop, publish):
    if arm == 'stock':
        return stock.search('prefix', packet, case, deadline=stop, publish=publish)
    assert arm == 'r1'
    mapping = None

    def constructor(solver, layout, law):
        nonlocal mapping
        assert law == 'W4'
        pool, mapping = build(solver, layout, arm)
        return pool

    original_witness = stock.witness

    def witness(pool, values):
        key, _ = original_witness(pool, values)
        return r1.in_original(key, mapping), None

    with patch.object(stock, 'build', constructor), patch.object(stock, 'witness', witness):
        return stock.search('prefix', packet, case, deadline=stop, publish=publish)


def main(output, stop, arm, path):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([path, output, output.with_suffix('.json.tmp')])
    packet, case = read(path), load_case(path)
    assert not case.names and not case.moves and all(None not in body for body in case.crib)
    began_cpu = process_time()
    built_cpu = None

    def publish(result):
        nonlocal built_cpu
        cpu = process_time()
        if built_cpu is None:
            built_cpu = cpu
        write(output, result | dict(build_cpu_seconds=built_cpu-began_cpu,
                                    solve_cpu_seconds=cpu-built_cpu,
                                    solve_seconds=result['elapsed_seconds']-result['build_seconds']))

    search(packet, case, arm, stop, publish)


if __name__ == '__main__':
    output, stop, arm, path = sys.argv[1:]
    main(Path(output), float(stop), arm, Path(path))
