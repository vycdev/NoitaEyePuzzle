"""Audited literal-only boundary: spec816.py read 2026-11-01 10:37 UTC.
No historical scientific function imported. Recipes transcribed verbatim in meaning.
"""
from itertools import product
BASE=82
NAMES=('identity','affine17','reverse')
MAX_BITS=2048
MAX_LABELS=100000

def fixtures(a):
    p=list(range(12)); b=[0,1,0,2,0,1,0,2]
    return [[],[0],[a-1],[0]*128,[a-1]*128,[0,1]*64,
            list(range(a)),list(range(a))*2,p+[0,1,2],p+[2,1,0],
            [0]+b+[1,0],[a-1,1]+b+[2,0],list(range(a-1,-1,-1)),
            [a-1,0]*32,[0]*(a+1)+[a-1],[(i*i+3*i+1)%a for i in range(97)]]

def cases():
    out=[]
    for a,lim in ((2,8),(3,5)):
        for n in range(lim+1):
            for w in product(range(a),repeat=n):
                out.append((f'a{a}_n{n}_'+''.join(map(str,w)),a,list(w)))
    for a in (27,30):
        out.extend((f'a{a}_fixture{i:02}',a,w) for i,w in enumerate(fixtures(a)))
    assert len(out)==907
    return out

def domain():
    return [(cid,a,w,name) for cid,a,w in cases() for name in NAMES]

def perm(c,name):
    return c if name=='identity' else ((17*c+9)%83 if name=='affine17' else 82-c)

def analytic_budget():
    # Numerical source outcomes are not used: only frozen word LENGTHS and the proof.
    total=0
    for _,a,w in cases():
        Q=(a+1)**(len(w)+1); N=1; m=0
        while N<2*Q: N*=82; m+=1
        total+=3*m
    assert total<=12250
    # Four complete builds (controls A/B and production A/B), each with replay.
    # All isolated control/pilot/probe encodes and replays share the 1500-label reserve.
    assert 8*total+1500<=MAX_LABELS
    return {'per_full_encode_bound':total,'full_encode_equivalents':8,
            'isolated_allowance':1500,'total_bound':8*total+1500,
            'retained_bits':2048,'max_source_length':128}
