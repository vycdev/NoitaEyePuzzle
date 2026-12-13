"""Audit all retained maximizers with ordinary 82-entry streams and scalar scores."""
from draws import *
import math
import time
from collections import defaultdict


def reduced(plain,b,v,d):
    counts=[0]*29
    seen=set()
    cost=[0]*29
    result=[]
    # Sort positive letters from scratch. Newly observed names use the shift.
    for x in plain:
        if x not in seen:
            seen.add(x)
            other=x
        else:
            index=sorted(seen,key=lambda k:(-counts[k],k)).index(x)
            other=sorted(seen,key=lambda k:(-cost[k],k))[index]
        counts[x]+=1+(x+b)%9
        y=(other+d)%82
        result.append(y)
        cost[other]+=1+(y+v)%9
    return result


def compare(cases):
    total=0
    for case in cases:
        for a,b in running.PAIRS:
            w=emit(case['plain'],(a,b,case['key'][2]))
            ranks=running.ranks(w)
            # All generating pairs, 8 rivals per wire covering every a'
            # and b' marginal, plus all 64 at the actual generating pair.
            for u,v in running.PAIRS:
                if (a,b)!=tuple(case['key'][:2]) and v!=1+(u+a+b)%8:continue
                for plain,z in zip(case['plain'],ranks):
                    assert reduced(plain[1:],b,v,a-u)==running.restore(z,(u,v))
                total+=1
    return total


def terms(row,lm):
    n,f,c=lm
    row=bytes(row)
    for i in range(len(row)-3):
        q=row[i:i+4]
        yield -math.log((f[q]+1)/(c[q[:3]]+n) if max(q)<n else 1e-9)*1e6


def witness(books,replay,delta,band,b,v,j,record,full):
    saved,r,i,l=record
    src=['EN','FI'][band//2]
    true=books[src][r][i:i+LENGTHS[j]]
    assert r in DEVELOPMENT[band%2] and len(true)==LENGTHS[j]
    a=max(1,1+delta)
    u=a-delta
    raw=running.mix(true[1:],(a,b))
    other=running.restore(raw,(u,v))
    if full:
        w=audit.forward([true],(a,b,true[0]))
        assert audit.invert(w,(u,v,0))[0][1:]==other
    cost=sum(math.floor(t)+1 for t in terms(true,replay[src]))
    vals=[]
    for lang in ['EN','FI']:
        lm=replay[lang]
        fixed=sum(math.floor(t) for t in terms(other,lm))
        initial=min(math.floor(next(terms([h]+other[:3],lm))) for h in range(29))
        vals.append(cost-fixed-initial)
    assert max(vals)==saved and vals.index(saved)==l,(vals,record)


def main():
    start=time.process_time()
    books,_,replay=sources()
    total=compare(generate(books,'development',False))
    rows=defaultdict(list)
    for line in (BULK/'bounds.txt').read_text().splitlines():
        if line.startswith('cpu'):
            cpu=float(line.split()[2])
            continue
        d,h,b,v,*vals=map(int,line.split())
        assert len(vals)==36
        records=[vals[k:k+4] for k in range(0,36,4)]
        rows[d,h].append((sum(vals[::4]),b,v,records))
    summaries=[]
    assert len(rows)==60
    checked=0
    for (d,h),items in rows.items():
        assert len(items)==(64 if d else 56)
        assert len({(b,v) for score,b,v,r in items})==len(items)
        top=max(items)
        for item in items:
            score,b,v,rec=item
            for j,row in enumerate(rec):
                witness(books,replay,d,h,b,v,j,row,item==top)
                checked+=1
        print(d,h,top[:3],flush=True)
        summaries.append(dict(delta=d,band=h,trials=len(items),worst=top,
                             individual=max(z[0] for _,_,_,r in items for z in r),
                             sums=[[b,v,gap] for gap,b,v,_ in items]))
    write(OUT/'margins.json',dict(cpu=cpu,audit_cpu=time.process_time()-start,
                                  comparisons=total,witnesses=checked,data=summaries))


if __name__=='__main__':main()
