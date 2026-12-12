"""Price and independently certify punctuation required in longest triples."""
import json
import time
from itertools import combinations
from bounds import Q, LETTERS, PALS, certificate
from screen import OUT, ABC, verse, encode, key, COUNTS, inputs
from windows import FULL, possible, prepare, reference, LIMIT


def triples(packet,sign,length,second):
    rows=prepare(packet,PALS[2],sign)[int(second)]
    single=[]
    for i,row in enumerate(rows):
        for j in range(len(row)-length+1):
            segment=row[j:j+length]
            if 0 in segment:
                continue
            if second:
                state=[FULL]*83
                for t,value in enumerate(segment,j):
                    state[t%83]&=value
            else:
                state=[0]*6
                for t,value in enumerate(segment,j):
                    for k in range(6):
                        if not (value>>k&1):
                            state[k]|=1<<(t%83)
            single.append(((i,j),state))
    check=reference if second else possible
    def merge(a,b):
        if second:
            return [x&y for x,y in zip(a,b)]
        return [x|y for x,y in zip(a,b)]
    visits=0
    feasible=set()
    for (x,a),(y,b) in combinations(single,2):
        if x[0]==y[0]:
            continue
        visits+=1
        if visits>LIMIT:
            raise TimeoutError
        joint=merge(a,b)
        if not check(joint):
            continue
        for z,c in single:
            if z[0]<=y[0]:
                continue
            visits+=1
            if visits>LIMIT:
                raise TimeoutError
            if check(merge(joint,c)):
                feasible.add((x,y,z))
                if len(feasible)>10000:
                    raise TimeoutError
    return feasible,visits


def charge(packet,locations,n,sign):
    cols=[[] for _ in range(83)]
    for i,j in locations:
        for t in range(j,j+n):
            cols[t%83].append(packet[i][t])
    def penalty(rank):
        c=ABC[rank]
        return 0 if c in PALS[1] else 1 if c in PALS[2] else 1000
    costs=[[sum(penalty((v-sign*k)%83) for v in col) for k in LETTERS] for col in cols]
    val,p=certificate(costs,Q)
    assert val<1000
    forced=sum(all(penalty((v-sign*k)%83) for k in LETTERS) for col in cols for v in col)
    allowed=[[{(r+sign*k)%83 for r,c in enumerate(ABC) if c in pal} for pal in PALS[1:]]
             for k in LETTERS]
    due=sum(x*y for x,y in zip(p,Q))
    masks=[]
    for col in cols:
        values=[p[i]+sum(x not in ordinary for x in col)+999*sum(x not in extended for x in col)
                for i,(ordinary,extended) in enumerate(allowed)]
        due-=min(values)
        masks.append(sum(1<<j for j,x in enumerate(values) if x==min(values)))
    assert reference(masks) and -due==val and forced<=val
    return val,forced,p


def main():
    start=time.perf_counter()
    ranks=[ABC.index(c) for c in key(COUNTS)[1]]
    out=[]
    for sign,n in [(1,49),(-1,57)]:
        for plant in [list(verse())[:3],list(verse())[9:12]]:
            assert charge([encode(t,ranks,sign) for t in plant],[(0,0),(1,0),(2,0)],n,sign)[0]==0
        packet=[r[2:] for r in inputs()]
        paths,count=triples(packet,sign,n,False)
        assert paths and (paths,count)==triples(packet,sign,n,True)
        values=[charge(packet,path,n,sign) for path in sorted(paths)]
        best=min(values)
        floor=min(v[1] for v in values)
        print(sign,n,count,len(paths),best,floor,flush=True)
        out.append(dict(sign=sign,n=n,checked=count,feasible=len(paths),minimum=best[0],forced=floor,
                        path=sorted(paths)[values.index(best)],prices=best[2]))
    seconds=time.perf_counter()-start
    print(seconds)
    (OUT/'punctuation.json').write_text(json.dumps(dict(results=out,seconds=seconds))+'\n')


if __name__=='__main__':
    main()
