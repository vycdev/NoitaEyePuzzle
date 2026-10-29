"""Finite realization controls with genuine impossible output patterns."""
from common import *
from realization_audit import build
from full_bank_witness import cycle
from validate import physical
from fractions import Fraction as F
import z3

def main():
    clock('Stage2 finite negative audit before')
    rows=[]
    pt=[[0,0,0,0],[0,1,0,0]]
    impossible=[[0,1,0,2],[0,3,1,2]]
    for N in (4,5,6):
        s,*_=build(pt,impossible,N,2)
        s.set(timeout=10000)
        result=s.check()
        assert result==z3.unsat
        key=dict(deck=list(range(N)),read=[0,1],
            actions=[cycle(N,[0,1,2]),cycle(N,[1,2,3])])
        good=physical(key,pt)
        q,*_=build(pt,good,N,2);q.set(timeout=10000)
        assert q.check()==z3.sat
        rows.append(dict(N=N,impossible='UNSAT',supplied_legal_key='SAT'))
    # Same per-letter action marginals but different joint action-key laws.
    P=[2,3,0,1];Q=[3,2,0,1]
    coupled=[(P,P),(Q,Q)];opposite=[(P,Q),(Q,P)]
    def firstlaw(law):
        return F(sum(inverse(a)[b[0]]==0 for a,b in law),len(law))
    def inverse(a):return [a.index(i) for i in range(len(a))]
    assert firstlaw(coupled)==1 and firstlaw(opposite)==0
    dump('FINITE_NEGATIVE_AUDIT.json',dict(status='PASS',disagreements=0,
        controls=rows,negative_word=impossible,source=pt,
        negative_proof='repeated0 sees A,B,A,C; a fixed permutation returning A after2 steps must emit B at step3, not C',
        joint_action_law_witness=dict(P=P,Q=Q,marginals_identical=True,
            coupled_return_probability=1,anticoupled_return_probability=0)))
    clock('Stage2 finite negative audit checkpoint PASS')

if __name__=='__main__':main()
