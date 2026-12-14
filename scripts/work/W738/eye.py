"""W738 eye run: the ten W713-capped two-table cells, both traversals."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import w738lib as L

SECS = float(sys.argv[2]) if len(sys.argv) > 2 else 180.0   # 30 CPU minutes per traversal over ten cells
AUDIT = int(sys.argv[1]) if len(sys.argv) > 1 else 0


def one(cell):
    b, f, u, q, lag = cell
    y = L.eye_packet(b, f, u)
    t = time.time()
    r = L.solve(y, q, lag, audit=AUDIT, cap=10_000_000, secs=SECS)
    r['wall'] = round(time.time() - t, 2)
    r['cell'] = L.cell_key(cell)
    r['events'] = len(L.events(y, lag))
    return r


if __name__ == '__main__':
    with ProcessPoolExecutor(10) as ex:
        res = list(ex.map(one, L.CELLS))
    for r in res:
        print(json.dumps(r))
    json.dump(res, open(f'eye_{"audit" if AUDIT else "primary"}.json', 'w'), indent=0)
