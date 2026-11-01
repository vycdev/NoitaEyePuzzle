"""Frozen recipes only. Neither implementation imports the other."""
from itertools import product

BASE = 82
CAP_DIGITS = 102
CAP_BITS = 2048
CAP_LABELS = 18000
NAMES = ('identity', 'affine17', 'reverse')

def fixtures(a):
    prefix = list(range(12))
    block = [0,1,0,2,0,1,0,2]
    return [[], [0], [a-1], [0]*128, [a-1]*128, [0,1]*64,
            list(range(a)), list(range(a))*2,
            prefix+[0,1,2], prefix+[2,1,0],
            [0]+block+[1,0], [a-1,1]+block+[2,0],
            list(range(a-1,-1,-1)), [a-1,0]*32,
            [0]*(a+1)+[a-1], [(i*i+3*i+1)%a for i in range(97)]]

def cases():
    out = []
    for a,limit in ((2,8),(3,5)):
        for n in range(limit+1):
            for word in product(range(a), repeat=n):
                out.append((f'a{a}_n{n}_'+''.join(map(str,word)),a,list(word)))
    for a in (27,30):
        out.extend((f'a{a}_fixture{i:02}',a,w) for i,w in enumerate(fixtures(a)))
    assert len(out)==907
    return out

CONTROL_ID = 'a2_n5_00000'
