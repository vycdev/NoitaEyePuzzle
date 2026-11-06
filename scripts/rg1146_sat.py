"""Boolean, forward-emission SAT consumer for the Noita wheel puzzle.

One-hot X[p,k] chooses each independent wheel. Every observed glyph contributes
a positive clause listing its forward-emitting wheel values. No inverse chart,
subtraction-of-bank, historical solver or language test is used for legality.
"""
import argparse
import json
import math
import time
from pathlib import Path
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver
from rg1146_model import spec, emissions, observations, decode, encode


def allowed(d, cell):
    table = emissions(d['recipe'],cell['body'],cell['clock'] >= d['switch'],d['n'],d['A'])
    return [k for k, row in enumerate(table)
            if any((v+cell['carry']) % d['n'] == cell['glyph'] for v in row)]


class PuzzleSAT:
    def __init__(self,d,mutant=False):
        self.d=d
        self.solver=Solver(name='g4')
        self.mutant=mutant
        self.cells=[]
        self.local=[[] for _ in range(d['P'])]
        top=d['P']*d['n']
        for p in range(d['P']):
            enc=CardEnc.equals([self.var(p,k) for k in range(d['n'])],bound=1,
                               top_id=top,encoding=EncType.seqcounter)
            top=enc.nv
            self.solver.append_formula(enc.clauses)

    def var(self,p,k):
        return 1+p*self.d['n']+k

    def add(self,cell):
        self.cells.append(cell)
        values=allowed(self.d,cell)
        self.local[cell['phase']].append(values)
        # Mutant disables repeated-observation coupling by dropping all but
        # the first observation of each wheel. It is deliberately too weak.
        if not self.mutant or len(self.local[cell['phase']]) == 1:
            self.solver.add_clause([self.var(cell['phase'],k) for k in values])

    def sat(self,assumptions=()):
        return self.solver.solve(assumptions=list(assumptions))

    def solution(self,ciphertext):
        if not self.sat():
            return dict(status='UNSAT',key_count=0)
        # All positive observation clauses are local to one wheel. Evaluate
        # each literal's clause truth to count projected values exactly. Check
        # the selected minimum through the full SAT formula at every wheel.
        supports=[];key=[];assumptions=[]
        for p,clauses in enumerate(self.local):
            values=[k for k in range(self.d['n']) if all(k in row for row in clauses)]
            assert values
            candidate=values[0]
            assumptions.append(self.var(p,candidate))
            assert self.sat(assumptions)
            key.append(candidate);supports.append(values)
        plaintext=decode(self.d,key,ciphertext)
        assert plaintext is not None and encode(self.d,key,plaintext)==ciphertext
        return dict(status='SAT',key=key,plaintext=plaintext,
                    key_count=math.prod(map(len,supports)),unique=all(len(x)==1 for x in supports),
                    supports=supports)

    def close(self):
        self.solver.delete()


def solve(d,ciphertext,horizon=None,readout=True,death=True):
    start=time.monotonic();s=PuzzleSAT(d);first=None
    try:
        for cell in observations(d,ciphertext,horizon):
            s.add(cell)
            if death and not s.sat():
                first=cell['flat'];break
        result=s.solution(ciphertext) if readout and horizon in (None,1027) else dict(status='SAT' if s.sat() else 'UNSAT')
        result.update(first_death=first,seconds=time.monotonic()-start,checked_cells=len(s.cells))
        return result
    finally:
        s.close()


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');args=p.parse_args()
    packet=json.loads(Path(args.input).read_text())
    result=solve(spec(packet['design']),packet['ciphertext'])
    Path(args.output).write_text(json.dumps(result,sort_keys=True)+'\n')
