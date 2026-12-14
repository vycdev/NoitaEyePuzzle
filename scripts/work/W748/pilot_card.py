import json, random, sys, time, multiprocessing as mp
import w748data as d
from w748lib import Instance
import controls_full as cf
import satenc

def child(q, inv, ys, copies, name):
    from pysat.solvers import Solver
    E = satenc.EncA(inv, 3, ys, copies, 82)   # no effective counter; native atmost below
    with Solver(name=name, bootstrap_with=E.cnf.clauses) as s:
        s.add_atmost(E.U, 37)
        t0 = time.process_time(); r = s.solve()
        q.put((r, round(time.process_time()-t0, 2), s.accum_stats()))

if __name__ == '__main__':
    rng = random.Random(748 + 1)
    c = list(d.cells(3))[0]
    nw = None
    while nw is None:
        nw = cf.null_nine(rng, c)
    raw = d.deal(d.STOPS[c.stop])[1]
    copies = [(0, 1, k - c.start) for k in d.COPY]
    inst = Instance(c.B, raw, c.direction, c.previous(), 3, nw, copies, 37)
    for name in sys.argv[1].split(','):
        q = mp.Queue(); p = mp.Process(target=child, args=(q, inst.inv, inst.ys, copies, name)); p.start(); p.join(float(sys.argv[2]))
        if p.is_alive(): p.kill(); print(name, 'TIMEOUT', flush=True)
        else: print(name, q.get(), flush=True)
