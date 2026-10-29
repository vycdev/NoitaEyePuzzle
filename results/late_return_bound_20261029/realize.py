"""Exact synthetic key-realization check for the relaxation witness.

This is a necessary subproblem, not a source-law optimization or recovery gate.
Input: one supplied S0 plaintext packet and a specified collision word.
All output labels in the witness have unknown initial sites. Their card paths
share fixed inverse letter permutations, so satisfying the constraints gives a
complete physical fixed-action encoder (remaining labels complete arbitrarily).
"""
from common import *
import z3
import argparse
import time
from validate import physical,recount

def solve(packet_index,N,seconds):
    inputs=[json.loads(s) for s in (GEN/'inputs.jsonl').read_text().splitlines()]
    q=inputs[packet_index]
    pt=q['pt'];A=len(q['key']['read'])
    assert N>=A+1 and N<=83
    S=json.loads((GEN/'relaxation_words.json').read_text())
    colors=sorted(set(x for s in S for x in s))
    assert len(colors)<=N
    solver=z3.Solver()
    solver.set(timeout=int(seconds*1000),threads=1,random_seed=256000000+N+packet_index)
    V=[z3.Function(f'V{a}',z3.IntSort(),z3.IntSort()) for a in range(A)]
    # Gauge: readers0..A-1. A common coordinate conjugation puts any
    # injective reader bank in this form without changing equality scores.
    for a in range(A):
        cells=[V[a](i) for i in range(N)]
        solver.add(z3.Distinct(cells))
        for c in cells:solver.add(c>=0,c<N)
        solver.add(V[a](a)>=A)  # universal no-double in inverse form
    start={c:z3.Int(f'initial_color{c}') for c in colors}
    solver.add(z3.Distinct(list(start.values())))
    for x in start.values():solver.add(x>=0,x<N)
    terms={};observations=0;term_count=0
    # Each color follows its own physical-card path under the same key.
    for body,(word,out) in enumerate(zip(pt,S)):
        for c in colors:
            last=max((t for t,x in enumerate(out) if x==c),default=-1)
            pos=start[c]
            prefix=()
            for t in range(last+1):
                if out[t]==c:
                    solver.add(pos==word[t]);observations+=1
                if t==last:break
                prefix=prefix+(word[t],)
                key=c,prefix
                if key not in terms:
                    # Named finite-domain terms prevent UF arithmetic from
                    # inventing out-of-range sites between observations.
                    v=z3.Int(f'p{term_count}')
                    solver.add(v==V[word[t]](pos),v>=0,v<N)
                    terms[key]=v;term_count+=1
                pos=terms[key]
    name=f'REALIZE_{packet_index}_{N}'
    dump(name+'_MODEL.json',dict(packet_index=packet_index,N=N,A=A,
        trial=q['trial'],terms=term_count,observations=observations,
        assertions=len(solver.assertions()),timeout_seconds=seconds,
        input=pin(GEN/'inputs.jsonl'),witness=pin(GEN/'relaxation_words.json'),
        scope='one packet; no S0-law optimum follows even if SAT'))
    # Exact logical formula is kept as ignored reproducible bulk.
    (GEN/(name+'.smt2')).write_text(solver.sexpr())
    clock(name+' before SMT')
    begin=time.monotonic();result=solver.check();elapsed=time.monotonic()-begin
    out=dict(status=str(result),seconds=elapsed,N=N,A=A,terms=term_count,
             packet_index=packet_index,trial=q['trial'],statistics=str(solver.statistics()))
    if result==z3.unknown:out['reason']=solver.reason_unknown()
    elif result==z3.sat:
        m=solver.model();inverse_actions=[[m.eval(V[a](i)).as_long() for i in range(N)] for a in range(A)]
        deck=[None]*N
        for c in colors:deck[m.eval(start[c]).as_long()]=c
        remaining=iter(x for x in range(N) if x not in colors)
        for i in range(N):
            if deck[i] is None:deck[i]=next(remaining)
        U=[[v.index(i) for i in range(N)] for v in inverse_actions]
        key=dict(deck=deck,read=list(range(A)),actions=U)
        actual=physical(key,pt)
        assert actual==S
        out.update(physical_exact=True,scalars=recount(actual),
                   caveat='only this source packet has a realization; independent-key S0-law performance is unmeasured')
        dump('generated/'+name+'_key.json',key)
    dump(name+'.json',out)
    clock(name+' checkpoint '+str(result))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--packet',type=int,default=0)
    p.add_argument('--N',type=int,default=83);p.add_argument('--seconds',type=int,default=300)
    a=p.parse_args();clock('before realization model construction')
    solve(a.packet,a.N,a.seconds)
