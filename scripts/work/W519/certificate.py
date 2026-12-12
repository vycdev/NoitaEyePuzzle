"""Audit conditional minima by integer addresses, without route generation."""
from itertools import combinations
from functools import lru_cache
import json
from time import perf_counter
from replay import ROOT, source, SHIFTS


@lru_cache(None)
def addresses(n,w,a):
    others = sorted(set(range(w))-{a})
    q,r = divmod(n,w)
    h = q+(a<r)
    starts = []
    for u in range(w):
        for before in combinations(others,u):
            pos = q*u+len(set(before)&set(range(r)))
            starts.extend([tuple(range(pos,pos+h)), tuple(reversed(range(pos,pos+h)))])
    return starts


def rows_for(w,a,sizes):
    return list(zip(*(addresses(n,w,a) for n in sizes)))


def audit(packet,w,v):
    # Decimal digits in base 10000 encode three independent exception counts.
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
    alphabet = (alphabet+''.join(chr(x) for x in range(32,127) if chr(x) not in alphabet))[:83]
    cost = [int(i>=30)+10**4*int(not(c.isalpha() or c==' '))+
            10**8*int(not(c.isalpha() or c in ' ,.!?:;\'"-')) for i,c in enumerate(alphabet)]
    sizes = list(map(len,packet))
    fixed = [[rows_for(width,i,sizes) for i in range(width)] for width in (w,v)]
    result = []
    for k in [0,1]:
        result.append([[[[999]*3 for _ in range((v,w)[k])] for __ in states] for states in fixed[k]])
    for b,col in enumerate(fixed[1]):
        values = [[tuple(row[j] for j in sub) for row,sub in zip(packet,state)] for state in col]
        for a,items in enumerate(fixed[0]):
            for f,middle in enumerate(items):
                picks = [(i,j//v,SHIFTS[(t*w+a)%30]) for i,coords in enumerate(middle)
                         for t,j in enumerate(coords) if j%v==b]
                for g,dest in enumerate(values):
                    packed = sum(cost[(dest[i][h]-s)%83] for i,h,s in picks)
                    for z in range(3):
                        packed,x = divmod(packed,10000)
                        for cell in (result[0][a][f][b],result[1][b][g][a]):
                            if x<cell[z]:
                                cell[z] = x
    return [[sum(min(sum(edge[z] for edge in state) for state in column) for column in side)
             for z in range(3)] for side in result]


def main():
    start = perf_counter()
    for n in range(1,137):
        for p in range(30):
            rev = sorted(SHIFTS[(p-i)%30] for i in range(n))
            assert rev==sorted(SHIFTS[(p-n+1+i)%30] for i in range(n))
    out = {}
    packet = source()[1]
    ref = json.loads((ROOT/'projection.json').read_text())
    for w in [4,10]:
        val = audit(packet,w,14-w)
        assert val==[ref[str(w)][k] for k in ['first','second']]
        out[str(w)] = val
        print(w,val,flush=True)
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (ROOT/'certificate.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
