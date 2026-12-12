"""Simultaneous passage bounds using capacitated Hall without assigning key letters."""
from itertools import combinations, permutations, groupby
import json
import random
import time
from screen import OUT, BULK, ABC, verse, encode, key, COUNTS, inputs
from bounds import Q, LETTERS, PALS

FULL=63
LIMIT=10**7


def possible(banned,qty=Q):
    # For each subset of letters there must be enough phases
    # permitting at least one of them to exhaust all their copies.
    size=sum(qty)
    for n in range(len(qty),0,-1):
        for group in combinations(range(len(qty)),n):
            bits=banned[group[0]]
            for j in group[1:]:
                bits &= banned[j]
            if bin(bits).count('1')>size-sum(qty[j] for j in group):
                return False
    return True


def reference(masks,qty=Q):
    if 0 in masks:
        return False
    freq=[0]*(1<<len(qty))
    for mask in masks:
        freq[mask]+=1
    for bit in range(len(qty)):
        for mask in range(len(freq)):
            if mask>>bit&1:
                freq[mask]+=freq[mask^(1<<bit)]
    return all(v<=sum(c for j,c in enumerate(qty) if mask>>j&1) for mask,v in enumerate(freq))


def prepare(packet,pal,sign):
    flags=[[sum(1<<j for j,k in enumerate(LETTERS) if ABC[(x-sign*k)%83] in pal) for x in row] for row in packet]
    trans=[{(ABC.index(c)+sign*k)%83 for c in pal} for k in (0,8,10,11,18,20)]
    check=[[sum(1<<j for j,t in enumerate(trans) if x in t) for x in row] for row in packet]
    assert check==flags
    return flags,check


def solve(flags,length,panels,independent,counter):
    # Filter singletons and then extend to increasing panel indices.
    avail=[]
    for i,row in enumerate(flags):
        for j in range(len(row)-length+1):
            segment=row[j:j+length]
            if 0 in segment:
                continue
            counter[0]+=1
            if counter[0]>LIMIT:
                raise TimeoutError
            if independent:
                state=[FULL]*83
                for t,value in enumerate(segment,j):
                    state[t%83]&=value
                if not reference(state):
                    continue
            else:
                state=[0]*6
                for t,value in enumerate(segment,j):
                    for k in range(6):
                        if not (value>>k&1):
                            state[k]|=1<<(t%83)
                if not possible(state):
                    continue
            if panels==1:
                return [(i,j)]
            avail.append((i,j,state))

    def extend(path,state):
        for i,j,extra in avail:
            if i<=path[-1][0]:
                continue
            counter[0]+=1
            if counter[0]>LIMIT:
                raise TimeoutError
            if independent:
                combined=[a&b for a,b in zip(state,extra)]
                if not reference(combined):
                    continue
            else:
                combined=[a|b for a,b in zip(state,extra)]
                if not possible(combined):
                    continue
            if len(path)+1==panels:
                return path+[(i,j)]
            result=extend(path+[(i,j)],combined)
            if result:
                return result
    for i,j,state in avail:
        result=extend([(i,j)],state)
        if result:
            return result
    return None


def tests():
    prng=random.Random(506)
    for i in range(200):
        masks=[prng.randrange(8) for _ in range(7)]
        banned=[sum(1<<t for t,m in enumerate(masks) if not m>>k&1) for k in range(3)]
        truth=any(all(m>>k&1 for m,k in zip(masks,order)) for order in permutations([0,0,1,1,2,2,2]))
        assert possible(banned,[2,2,3])==reference(masks,[2,2,3])==truth
    ranks=list(map(ABC.index,key(COUNTS)[1]))
    for s in (1,-1):
        for source in (list(verse())[:3],list(verse())[9:12]):
            flags,check=prepare([encode(txt,ranks,s) for txt in source],PALS[0],s)
            assert solve(flags,97,3,False,[0]) and solve(check,97,3,True,[0])


def main():
    start=time.perf_counter()
    tests()
    packet=[r[2:] for r in inputs()]
    rows=(BULK/'read.txt').read_text().splitlines()
    out=[]
    for pal in PALS:
        for index,s in enumerate([1,-1]):
            flags,check=prepare(packet,pal,s)
            actual=[]
            for arm in range(index,48,2):
                block=rows[arm*10+1:arm*10+10]
                actual.append(sorted([max((len(list(g)) for ok,g in groupby(t,key=lambda c:c in pal) if ok),default=0)
                                      for t in block],reverse=True))
            counts=[0],[0]
            prev=max(map(len,packet))
            for n in (1,2,3):
                lo=max(a[n-1] for a in actual)
                original=lo
                hi=prev+1
                while hi>lo+1:
                    mid=(lo+hi)//2
                    if solve(flags,mid,n,False,counts[0]):
                        lo=mid
                    else:
                        hi=mid
                prev=lo
                path=solve(flags,lo,n,False,counts[0])
                assert path and path==solve(check,lo,n,True,counts[1])
                assert not solve(check,lo+1,n,True,counts[1])
                entry=dict(palette=len(pal),sign=s,n=n,fixed=original,bound=lo,path=path,
                           cumulative=[a[0] for a in counts])
                print(entry,flush=True)
                out.append(entry)
    seconds=time.perf_counter()-start
    print(seconds)
    (OUT/'windows.json').write_text(json.dumps(dict(entries=out,seconds=seconds))+'\n')


if __name__=='__main__':
    main()
