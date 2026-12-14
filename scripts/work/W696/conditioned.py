"""Sensitivity only. Preserve both common cards and the deal."""
import time
from inputs import banks, source, panels, save, BOOKS
from checks import indices
from run import nulls

if __name__ == '__main__':
    start = time.perf_counter()
    tables, _ = banks()
    ix = {n: indices(source(n)[0]) for n in BOOKS}
    ct, _ = panels()
    assert ct[0][:2] == ct[1][:2] == bytes([66,5])
    before = time.perf_counter()
    result = nulls(tables, ix, ct, (5,))
    result.update(run_s=time.perf_counter()-before, total_s=time.perf_counter()-start)
    save('conditioned.json', result)
    print(result['all'], result['maxima'], result['total_s'])
