"""Solve one W748 instance with a given encoding/solver in a child process with a hard wall kill.
Usage as a module: solve(inst, enc='A', solver='cadical195', seconds=150, proof_path=None)."""
import json
import multiprocessing as mp
import os
import sys
import time


def _child(q, inv, m, ys, copies, cap, enc, solver, proof_path):
    try:
        from pysat.solvers import Solver
        import satenc
        t0 = time.process_time()
        E = {'A': satenc.EncA, 'B': satenc.EncB, 'C': satenc.EncC}[enc](inv, m, ys, copies, cap)
        nv, nc = E.pool.top, len(E.cnf.clauses)
        if proof_path:
            E.cnf.to_file(proof_path + '.cnf')
        with Solver(name=solver, bootstrap_with=E.cnf.clauses, with_proof=bool(proof_path)) as s:
            r = s.solve()
            out = dict(sat=bool(r), vars=nv, clauses=nc, cpu=round(time.process_time() - t0, 3),
                       stats=s.accum_stats())
            if r:
                out['bits'] = E.decode(s.get_model())
            elif proof_path:
                pr = s.get_proof()
                with open(proof_path, 'w') as f:
                    f.write('\n'.join(pr) + '\n')
                out['proof_lines'] = len(pr)
        q.put(out)
    except Exception as e:  # pragma: no cover
        q.put(dict(error=repr(e)))


def solve(inst, enc='A', solver='cadical195', seconds=150, proof_path=None):
    q = mp.Queue()
    p = mp.Process(target=_child, args=(q, inst.inv, inst.m, inst.ys, inst.copies, inst.cap,
                                        enc, solver, proof_path))
    t0 = time.time()
    p.start()
    p.join(seconds)
    if p.is_alive():
        p.kill(); p.join()
        return dict(status='TIMEOUT', wall=round(time.time() - t0, 2))
    out = q.get() if not q.empty() else dict(error='no result')
    out['wall'] = round(time.time() - t0, 2)
    if 'error' not in out:
        out['status'] = 'SAT' if out['sat'] else 'UNSAT'
        if 'bits' in out:
            out['bits'] = {int(k): v for k, v in out['bits'].items()}
    return out
