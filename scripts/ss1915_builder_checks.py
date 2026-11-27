from collections import Counter
from random import Random
import json
import time

import z3
from cr1768_geometry import partition
from es1884_load import LENGTHS
from gr1911_model import clause_cells
from ss1915_checks import catalogue
from ss1915_exact import cheap_filter, make_solver as baseline
from ss1915_model import draw, encode
from ss1915_practice import geometry, selected, PREMISES
from ss1915_smtlib import make_solver as fast

rng = Random('ss1915/v1/builder-check')


def compare(packet, openings, windows, n, k):
    _, data = cheap_filter(packet, openings, windows, n)
    assert data is not None
    tick = time.process_time()
    old, *_, oc, ov = baseline(packet, windows, data, n, k)
    baseline_seconds = time.process_time() - tick
    tick = time.process_time()
    new, *_, nc, nv = fast(packet, windows, data, n, k)
    serialized_seconds = time.process_time() - tick
    assert (oc, ov) == (nc, nv)
    for index, (a, b) in enumerate(zip(old.assertions(), new.assertions(), strict=True)):
        assert z3.eq(a, b), (index, a, b)
    return dict(assertions=oc, position_states=ov, baseline_cpu=baseline_seconds,
                serialized_cpu=serialized_seconds)


def make_packet():
    pairs, raw, *_ = geometry()
    equal, forks = clause_cells(pairs, raw)
    cells = [(i, t) for i, length in enumerate(LENGTHS) for t in range(length)]
    idx = {cell: p for p, cell in enumerate(cells)}
    groups = partition(cells, equal)
    while True:
        symbols = {group: rng.randrange(27) for group in set(groups)}
        if all(symbols[groups[idx[a]]] != symbols[groups[idx[b]]] for a, b in forks):
            break
    plain = [[symbols[groups[idx[i, t]]] for t in range(length)] for i, length in enumerate(LENGTHS)]
    return encode(plain, draw('ss1915/v1/builder-check/key')), pairs, raw

def main():
    start = time.process_time()
    tiny = Counter()
    for n, f, length, ties in ((3, 0, 4, False), (3, 1, 5, True), (5, 0, 4, True), (5, 1, 5, False)):
        answers, openings, windows = catalogue(n, f, length, ties)
        for packet in rng.sample(sorted(answers), 32):
            result = compare(packet, openings, windows, n, 2)
            tiny['packets'] += 1
            tiny['assertions'] += result['assertions']
    packet, openings, raw = make_packet()
    full = {}
    for premise in PREMISES:
        full[premise] = compare(packet, openings, selected(raw, premise), 83, 27)
        print(premise, full[premise], flush=True)
    result = dict(tiny=tiny, full=full, command_cpu_seconds=time.process_time()-start,
                  all_z3_assertion_asts_equal=True)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
