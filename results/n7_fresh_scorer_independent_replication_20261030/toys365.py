"""Finite enumeration checks of source overwrite, edit, and alignment primitives."""
import itertools,json,sys
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from physical365 import align
# Two bodies, two letters, base and independent 1/4 substitutions, followed by
# a shared motif token on selected cells and then a block token on a child.
def enumerate_distribution(motif,block):
    out=defaultdict(F)
    for base,edits,token,last in itertools.product(range(2),itertools.product(range(2),repeat=2),range(2),range(2)):
        q=[base^x for x in edits];w=F(1,2)*F(1,2)*F(1,2)
        for x in edits:w*=F(1,4) if x else F(3,4)
        for i in motif:q[i]=token
        for i in block:q[i]=last
        out[tuple(q)]+=w
    return out

def factor_distribution(motif,block):
    out={}
    for q in itertools.product(range(2),repeat=2):
        mass=F(0)
        for token,last in itertools.product(range(2),repeat=2):
            if any(q[i]!=last for i in block):continue
            if any(q[i]!=token for i in motif if i not in block):continue
            rest=[i for i in range(2) if i not in set(motif)|set(block)]
            mass+=sum((F(1,2)*F(1,4)**sum(q[i]!=base for i in rest)*F(3,4)**sum(q[i]==base for i in rest) for base in range(2)),F())/4
        out[q]=mass
    return out

for motif in ((),(0,),(0,1)):
 for block in ((),(0,),(1,),(0,1)):
    x=enumerate_distribution(motif,block);y=factor_distribution(motif,block)
    assert sum(x.values())==sum(y.values())==1 and all(x[k]==y[k] for k in y)
# One global alignment, including tie-breaking; body-specific fitting would give 0.
a=align([[0,1],[0,1]],[[0,1],[1,0]],2)
assert a['distance']==2 and a['permutation']==[0,1]
print(json.dumps({'overwrite_edit_toys':12,'normalizations':12,'global_alignment_tie':'pass'}))
