"""Existence tests on panels sharing each block's grille."""
import itertools
import json
import time
from functools import reduce
from operator import and_

from envelope import ALL, COUNT, membership
from grille import KEY, OUT, legal, packet, path, rotate, verse
from placement import PROFILES

CLOCKS = list(itertools.product(range(8),[1,-1],[False,True]))
BOTH = (1<<(2*COUNT))-1


def clock_masks(block,start,sign):
    live = [ALL]*32
    phase = [ALL]+[0]*7
    for p in range(4):
        for i,x in enumerate(block):
            active = membership()[rotate(i,-sign*p)]
            use = [bitset&active for bitset in phase]
            phase = [(prior^use[j]) | use[j-1] for j,prior in enumerate(phase)]
            # Exclude every clock whose key would produce a disallowed
            # character on the current cell at the current visit number.
            shifts = {k for k in KEY if (x-k)%83 not in PROFILES[1]}
            if not shifts:
                continue
            for idx,(k,d,z) in enumerate(CLOCKS):
                base = k if z else k+start*d
                for j,mask in enumerate(use):
                    if mask and KEY[(base+j*d)%8] in shifts:
                        live[idx] &= ~mask
    return live


def compatible(row):
    result = []
    for start in range(0,len(row),36):
        part = row[start:start+36]
        plus,minus = [clock_masks(part,start,d) for d in [1,-1]]
        result.append([p|(m<<COUNT) for p,m in zip(plus,minus)])
    return result+[[BOTH]*32]*(4-len(result))


def controls():
    en,fi = verse()
    for setting in ['BCA+','ACB-']:
        valid = BOTH
        for n,text in [(97,en),(122,fi),(135,en)]:
            for i in range(len(text)-n+1):
                row = [0]*n
                for b in range(0,n,36):
                    for j,k in enumerate(path(setting,0,min(n-b,36))):
                        row[b+k]=(text[i+b+j]+KEY[(b+j)%8])%83
                if legal(row,66):
                    break
            else:
                raise RuntimeError(setting)
            for block in compatible(row):
                valid &= block[0]
        assert valid


def main():
    t = time.perf_counter()
    controls()
    masks = list(map(compatible,packet()[2]))
    local = [[] for _ in range(4)]
    possible,fixed = [],[]
    for n in (2,3):
        for subset in itertools.combinations(range(9),n):
            by_block = [0]*4
            same = 0
            for idx in range(32):
                common = BOTH
                for b in range(4):
                    ok = reduce(and_,(masks[i][b][idx] for i in subset))
                    if ok:
                        by_block[b] |= 1<<idx
                    common &= ok
                if common:
                    same |= 1<<idx
            for dest,val in zip(local,by_block):
                dest.append(val)
            possible.append(reduce(and_,by_block))
            fixed.append(same)
    stats = {}
    for kind,flags in [('ordinal',possible),('fixed',fixed)]:
        for n,vals in [(2,flags[:36]),(3,flags[36:])]:
            stats[kind+str(n)] = dict(original=sum(x&1 for x in vals),groups=sum(bool(x) for x in vals),
                                      settings=sum(bin(x).count('1') for x in vals))
    elapsed = time.perf_counter()-t
    print(stats,elapsed)
    (OUT/'shared.json').write_text(json.dumps(dict(any_block=local,possible=possible,fixed=fixed,
                                                 stats=stats,seconds=elapsed))+'\n')


if __name__=='__main__':
    main()
