"""Minimum number of positions away from a constant correction."""
import json
from itertools import product,combinations
from time import process_time,monotonic
from collections import Counter,defaultdict
from model834 import Packet, P, cell, prepare, OUT, save, rng
from graph import shift,bits,Limit
from periods import shrink,check_direct,extend,bad_sets,clock_lists


def cost(m,n,a,b,needs):
    A,B=shrink(m,a,b)
    # Search on a failed pair, paying one changed position at a time.
    steps=[0,0]
    def debit(j):
        steps[j]+=1
        if steps[j]>1800000:
            raise Limit
    def repair(d,k):
        issue=None
        for line in A.values():
            common=-1
            for i,z in line.items():
                common &= shift(z,d.get(i,0),m)
            if not common:
                if not k:
                    return None
                left=line.keys()-d.keys()
                if not left:
                    return None
                if issue is None or len(left)<len(issue):
                    issue=left
        if issue is None:
            return d
        debit(0)
        for i in sorted(issue):
            for x in range(1,m):
                found=repair(d|{i:x},k-1)
                if found is not None:
                    return found
    # Second route: enumerate possible supports, and on each support
    # accumulate the complete pair choices compatible with previous digits.
    def supports(k):
        sets={frozenset()}
        for must in needs:
            sets={s|{i} for s in sets for i in must if len(s|{i})<=k}
        seen=set()
        for s in sorted(sets,key=lambda q:(len(q),sorted(q))):
            for more in combinations(sorted(set(range(n))-s),k-len(s)):
                z=s|set(more)
                if z not in seen:
                    seen.add(z)
                    yield z

    def prove(chosen):
        affected=defaultdict(list)
        remaining={}
        for p,row in B.items():
            kept=set(range(m))
            for i,s in row:
                if i in chosen:
                    affected[i].append((p,s))
                else:
                    kept &= s
            if not kept:
                return None
            remaining[p]=kept
        order=sorted(chosen,key=lambda j:-len(affected[j]))
        def test(pos,keep,d):
            if pos==len(order):
                return d
            i=order[pos]
            debit(1)
            for x in range(m-1,0,-1):
                change={}
                for p,s in affected[i]:
                    good={h for h in keep[p] if (x+h)%m in s}
                    if not good:
                        break
                    change[p]=good
                else:
                    answer=test(pos+1,keep|change,d|{i:x})
                    if answer is not None:
                        return answer
        return test(0,remaining,{})

    try:
        for k in range(5):
            first=repair({},k)
            second=None
            for selected in supports(k):
                second=prove(selected)
                if second is not None:
                    break
            assert (first is None)==(second is None)
            if first is not None:
                assert len(first)==len(second)==k and check_direct(m,B,first) and check_direct(m,B,second)
                return k,steps,first
    except Limit:
        return 'cap',steps,None
    return '>4',steps,None


def tiny():
    r=rng('changes')
    counts=Counter()
    for _ in range(300):
        m=r.choice((4,6))
        n=r.randint(2,5)
        b={(p,i):set(r.sample(range(m),r.randint(1,m))) for p in range(4)
           for i in range(n) if r.random()<.7}
        a={e:bits(s) for e,s in b.items()}
        failed,_=bad_sets(clock_lists(a),n)
        k,_,_=cost(m,n,a,b,[set(row) for p,row,g in failed])
        low=None
        for v in product(range(m),repeat=n):
            possible=defaultdict(lambda:set(range(m)))
            for (p,i),s in b.items():
                possible[p]&={(x-v[i])%m for x in s}
                if not possible[p]:
                    break
            else:
                q=sum(x!=0 for x in v)
                low=q if low is None else min(low,q)
        assert k==('>4' if low is None else low)
        counts[str(k)]+=1
    return counts


def main():
    start=process_time()
    toy=tiny()
    print(toy,flush=True)
    w,_=prepare(True)
    prev=json.loads((OUT/'periods.json').read_text())['eyes']
    rows={}
    for cid in P.IDS:
        d=Packet(cell(cid),w)
        r=prev[str(cid)]
        rows[cid]=line={}
        for n in range(13,r['T']+1):
            if n in r['bad']:
                continue
            if process_time()-start>129:
                line[n]=['skipped',[]]
                continue
            a,b=d.graph(n)
            needs=[{t%n for t in clocks} for _,clocks,_ in r['failures']]
            k,steps,digits=cost(30,n,a,b,needs)
            if digits is not None:
                extend(d,n,[digits.get(j,0) for j in range(n)])
            if r['decisions'][str(n)][1] is not None:
                assert k==r['decisions'][str(n)][1]
            line[n]=[k,steps]
        print(cid,Counter(z[0] for z in line.values()),round(process_time()-start,2),flush=True)
    return dict(toy=toy,eyes=rows,cpu=process_time()-start)


if __name__=='__main__':
    wall=monotonic()
    out=main()
    save('departures',dict(wall=monotonic()-wall,**out))
