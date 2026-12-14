import json, random, sys, time, multiprocessing as mp
import w748data as d
from w748lib import Instance
import controls_full as cf
import satenc

def child(q, inv, ys, copies, enc, name, phase):
    from pysat.solvers import Solver
    E = {'A': satenc.EncA, 'C': satenc.EncC}[enc](inv, 3, ys, copies, 37)
    with Solver(name=name, bootstrap_with=E.cnf.clauses) as s:
        if phase:
            s.set_phases([-u for u in E.U])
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
    arm = sys.argv[4] if len(sys.argv) > 4 else 'N'
    p_ = nw if arm == 'N' else nw[:2]
    inst = Instance(c.B, raw, c.direction, c.previous(), 3, p_, copies, 37)
    enc, name, phase = sys.argv[1], sys.argv[2], sys.argv[3] == '1'
    q = mp.Queue(); p = mp.Process(target=child, args=(q, inst.inv, inst.ys, copies, enc, name, phase)); p.start(); p.join(float(sys.argv[5]) if len(sys.argv) > 5 else 120)
    if p.is_alive(): p.kill(); print(enc, name, phase, arm, 'TIMEOUT', flush=True)
    else: print(enc, name, phase, arm, q.get(), flush=True)
