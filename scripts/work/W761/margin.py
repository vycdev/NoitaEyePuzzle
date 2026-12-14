"""W761 context only (not part of the decision rule): smallest column count that fits, k = 0 cells.
Eyes (matched decks) versus 1 random head deck per trace. C++ DFS at A = 40, 44, ... until FEASIBLE,
then downward one at a time;
the A below a FEASIBLE that was REJECTed brackets the minimum; caps reported as UNKNOWN."""
import json
import random
import time

import w761lib as V

OUT = V.TR.ROOT / 'results/work/W761'


def bracket(mat, wires, k):
    evl = [e for seq in V.events_physical(mat, wires) for e in seq]
    lo = 37
    hist = []
    for A in range(40, 83, 4):
        r, n, wit = V.decide_cpp(mat['J'], k, evl, A, seconds=30.0)
        hist.append((A, r, n))
        if r == 'FEASIBLE':
            for A2 in range(A - 1, lo, -1):
                r2, n2, _ = V.decide_cpp(mat['J'], k, evl, A2, seconds=30.0)
                hist.append((A2, r2, n2))
                if r2 != 'FEASIBLE':
                    break
            return hist
        if r == 'UNKNOWN':
            return hist
        lo = A
    return hist


def main():
    wires = V.TR.inputs()
    rows = []
    t0 = time.perf_counter()
    for ci, conf in enumerate(V.TR.configs()):
        mat, ev = V.events(conf, wires)
        k = V.kstream(None, len(mat['Fi']))
        rows.append((V.TR.label(conf), 'eyes', bracket(mat, wires, k)))
        rng = random.Random(7619000 + ci)
        got = 0
        while got < 1:
            head = list(mat['B'][:74])
            rng.shuffle(head)
            B = head + list(mat['B'][74:])
            if conf[1] == 1 and B[0] == wires[0][1]:
                continue
            got += 1
            m2, _ = V.events(conf, wires, B=B)
            rows.append((V.TR.label(conf), 'null%d' % got, bracket(m2, wires, k)))
        print(rows[-3:], round(time.perf_counter() - t0, 1), flush=True)
    (OUT / 'margin.json').write_text(json.dumps(rows, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
