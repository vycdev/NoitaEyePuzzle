import sys, time
import both
from both import cells, eye_wires, compile_both, job, native
ws = eye_wires()[:2]
for c in cells([3]):
    if c.name not in sys.argv[1].split(','):
        continue
    t0 = time.time()
    a, b = compile_both(c, ws)
    print(c.name, 'layers', len(a), 'width', max(map(len, a)), 'compile', round(time.time()-t0, 1), flush=True)
    t0 = time.time()
    try:
        line = native([job(a, 37, 19, 10, 2000000)], False, float(sys.argv[2]))[0]
    except Exception as e:
        line = repr(e)[:60]
    print(c.name, 'copy.cpp', line, round(time.time()-t0, 1), flush=True)
