"""Operational sparse-cell checker, including existential chained primers.

Unlike a fixed full-packet cut, a removed previous-last observation becomes an
unknown source rank and its emitted value is recomputed. This checks true sparse
certificates rather than silently keeping a deleted glyph as side information.
"""
import z3
from rg1146_model import LENGTHS,bank,chart,slot,encode


def sparse(d,atoms,timeout_ms=10000):
    solver=z3.Solver();solver.set(timeout=timeout_ms)
    n=d['n'];a=d['A'];keys=[z3.Int('wheel_'+str(p)) for p in range(d['P'])]
    for x in keys:solver.add(x>=0,x<n)
    ranks={};values={};carries={0:z3.IntVal(0)}
    def element(items,index):
        value=z3.IntVal(items[-1])
        for i in reversed(range(len(items)-1)):value=z3.If(index==i,items[i],value)
        return value
    def carry(b):
        if b not in carries:carries[b]=emission(b-1,LENGTHS[b-1]-1)
        return carries[b]
    def emission(b,t):
        if (b,t) in values:return values[b,t]
        rank=z3.Int(f'rank_{b}_{t}');ranks[b,t]=rank;solver.add(rank>=0,rank<a)
        raw=(element(bank(d['recipe'],n,a),rank)+keys[slot(d,b,t)])%n
        if t>=d['switch']:
            raw=element(chart(b,n),raw)
            if d['chained'] and b:raw=(raw+carry(b))%n
        values[b,t]=raw
        return raw
    for cell in atoms:solver.add(emission(cell['body'],cell['clock'])==cell['glyph'])
    verdict=solver.check()
    if verdict==z3.unknown:return dict(status='UNKNOWN',reason=solver.reason_unknown())
    if verdict==z3.unsat:return dict(status='UNSAT')
    model=solver.model()
    key=[model.eval(k,model_completion=True).as_long() for k in keys]
    pt=[[0]*length for length in LENGTHS]
    for (b,t),rank in ranks.items():pt[b][t]=model.eval(rank,model_completion=True).as_long()
    ct=encode(d,key,pt)
    assert all(ct[c['body']][c['clock']]==c['glyph'] for c in atoms)
    return dict(status='SAT',key=key,plaintext=pt,
                literal_observed_cells_match=True)
