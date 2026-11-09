"""Exact chart completion for the Noita copied-passage puzzle.

A greedy coloring is a replayed upper witness. If it fails, an incremental
SAT solver with one-hot colors and per-chart cardinalities decides completion.
Only the enclosing case deadline may interrupt SAT; no inner two-second cap.
"""
from tk1231_model import *
from collections import deque
from ortools.sat.python import cp_model
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from threading import Timer
class CaseCap(Exception):pass
def remaining(deadline):
    if time.monotonic()>=deadline:raise CaseCap()
    return deadline-time.monotonic()
def completion(roots,cc,n,deadline):
    adj={r:set() for r in roots}
    for c,ns,rs in cc:
        for r in rs:adj[r].update(x for x in rs if x!=r)
    anchor=max((rs for c,ns,rs in cc),key=len,default=[])
    colors={r:i for i,r in enumerate(anchor)}
    # DSATUR gives a full legal witness, never a false infeasibility verdict.
    todo=set(roots)-set(colors)
    while todo:
        remaining(deadline)
        r=max(todo,key=lambda x:(len({colors[y] for y in adj[x] if y in colors}),len(adj[x]),x))
        avail=set(range(n))-{colors[y] for y in adj[r] if y in colors}
        if not avail:break
        colors[r]=min(avail);todo.remove(r)
    if not todo:return colors,dict(method='DSATUR_REPLAYED',vertices=len(roots),edges=sum(map(len,adj.values()))//2)
    ids=IDPool();lit={(r,k):ids.id((r,k)) for r in sorted(roots) for k in range(n)}
    with Solver(name='g4') as sat:
        for r in sorted(roots):
            remaining(deadline);ls=[lit[r,k] for k in range(n)];sat.append_formula(CardEnc.equals(ls,bound=1,vpool=ids,encoding=EncType.seqcounter).clauses)
        # Deduplicated binary exclusions are smaller than repeated chart encodings.
        for r in sorted(roots):
            remaining(deadline)
            for s in adj[r]:
                if r<s:
                    for k in range(n):sat.add_clause([-lit[r,k],-lit[s,k]])
        for k,r in enumerate(anchor):sat.add_clause([lit[r,k]])
        timer=Timer(remaining(deadline),sat.interrupt);timer.daemon=True;timer.start()
        try:ok=sat.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        if ok is None:raise CaseCap()
        stats=dict(method='INCREMENTAL_GLUCose42',vertices=len(roots),edges=sum(map(len,adj.values()))//2,stats=sat.accum_stats())
        if not ok:return None,stats
        model=set(x for x in sat.get_model() if x>0)
        return {r:next(k for k in range(n) if lit[r,k] in model) for r in roots},stats
