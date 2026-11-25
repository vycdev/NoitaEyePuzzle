"""Run one checked, memory-bounded puzzle measurement."""

import ctypes
from pathlib import Path
import resource
import signal
import sys
from time import process_time


def check_limit(library, limit):
    inspect = ctypes.CDLL(library).sh1723_footprint_limit
    inspect.restype = ctypes.c_uint64
    assert inspect() == limit, (inspect(), limit)
    assert signal.getitimer(signal.ITIMER_PROF)[0] > 0
    assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
    print(f"FOOTPRINT_ACTIVE {limit}", flush=True)


def membership(public, window_path, answer):
    from pysat.solvers import Solver

    from cz1759_model import encode, fixed_key
    from ft1578_runtime import read
    packet, key = read(public), read(answer)
    counts = []
    for windows in ([], read(window_path)):
        started = process_time()
        with Solver(name="cd195") as solver:
            formula = encode(solver, packet, windows)
            admitted = solver.solve(assumptions=fixed_key(formula, key))
        counts.append(dict(admitted=admitted, cpu_seconds=round(process_time() - started, 6),
                           variables=formula.serial, clauses=formula.tally))
    return dict(without=counts[0], with_windows=counts[1])


def exactness(public, window_path, baseline, answer, planted):
    from pysat.solvers import Solver

    from cz1759_model import encode, fixed_key, physical_windows
    from ft1578_runtime import read
    from zr1750_data import keys, witness

    packet, windows, key = read(public), read(window_path), read(answer)
    oracle_keys = set(keys(packet, Path(baseline)))
    result = []
    for label, additions in (("plain", []), ("copied", windows)):
        expected = set()
        for reset, indices in oracle_keys:
            decoded = witness(packet, reset, indices)
            text = decoded["plaintext"]
            if all(text[i][s:s + width] == text[j][t:t + width]
                   for i, s, j, t, width in additions):
                expected.add((reset, indices))
        actual, started = set(), process_time()
        with Solver(name="cd195") as solver:
            formula = encode(solver, packet, additions)
            admitted = solver.solve(assumptions=fixed_key(formula, key))
            while solver.solve():
                reset_indices, reset = formula.decode_model(solver.get_model())
                item = tuple(reset), tuple(reset_indices)
                assert item not in actual
                assert not physical_windows(packet, witness(packet, *item), additions)
                actual.add(item)
                solver.add_clause([-lit for lit in fixed_key(formula, {
                    "q": reset, "T": [bank[index] for bank, index in zip(
                        formula.banks, reset_indices, strict=True)]
                })])
        should_admit = label == "plain" or planted == "true"
        assert actual == expected and admitted == should_admit
        result.append(dict(arm=label, keys=len(actual), planted_admitted=admitted,
                           cpu_seconds=round(process_time() - started, 6)))
    return result


def root(public, window_path):
    from cz1759_model import RootPropagation, encode
    from ft1578_runtime import read

    packet = read(public)
    results = []
    for windows in ([], read(window_path)):
        started = process_time()
        propagation = RootPropagation()
        formula = encode(propagation, packet, windows)
        domains = propagation.domains(formula.selectors)
        results.append(dict(domains=domains, clauses=formula.tally, variables=formula.serial,
                            cpu_seconds=round(process_time() - started, 6)))
    return dict(without=results[0], with_windows=results[1])


def main():
    library, limit, mode, output, *args = sys.argv[1:]
    check_limit(library, int(limit))
    from ft1578_runtime import environment, write

    environment(Path(output).parent.parent / "cache")
    worker = {"membership": membership, "exactness": exactness, "root": root}[mode]
    write(output, worker(*args))


if __name__ == "__main__":
    main()
