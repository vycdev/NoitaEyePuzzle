"""Finite classification for unrestricted ordered pairs.
One bad set of clock readings forbids every divisor of the differences.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import gcd
from time import process_time, monotonic
import json
from model834 import Packet, cell, compare, prepare, save, OUT, P, rng
from graph import values, bits, shift, checked, projected
from widths import simplify
from slots import solve, process


def clock_lists(a):
    rows = defaultdict(dict)
    for (p,t),mask in a.items():
        rows[p][t] = mask
    return rows


def bad_sets(rows,T):
    """Minimal by inclusion, not cardinality. A singleton has gcd 0."""
    failures = []
    forbid = set()
    for key,line in rows.items():
        prev = []
        for k in range(1,len(line)+1):
            for subset in combinations(sorted(line),k):
                if any(old.issubset(subset) for old in prev):
                    continue
                mask = -1
                for t in subset:
                    mask &= line[t]
                if not mask:
                    prev.append(set(subset))
                    g = gcd(*(j-subset[0] for j in subset))
                    failures.append([key,subset,g])
                    forbid.update(v for v in range(1,T+1) if g%v==0)
    return failures,forbid


def shrink(m,a,b):
    # All one-phase rows can be restored. Keep every other row, even if universal.
    lines = clock_lists(a)
    A = {p:line for p,line in lines.items() if len(line)>1}
    B = defaultdict(list)
    for (k,i),s in b.items():
        if k in A:
            B[k].append((i,s))
    return A,B


def check_direct(m,B,d):
    for line in B.values():
        it = iter(line)
        i,s = next(it)
        common = {(u-d.get(i,0)) % m for u in s}
        for j,t in it:
            common &= {(v-d.get(j,0)) % m for v in t}
            if not common:
                return False
    return True


def check_fast(m,A,d):
    for line in A.values():
        ok = -1
        for i,s in line.items():
            ok &= shift(s,d.get(i,0),m)
        if not ok:
            return False
    return True


def changes(m,a,b,n,exact=True):
    A,B = shrink(m,a,b)
    # First derive possible supports from failed pairs.
    must = []
    for line in A.values():
        z = -1
        for mask in line.values():
            z &= mask
        if not z:
            must.append(set(line))
    def candidate(k,alphabet):
        for chosen in combinations(range(n),k):
            if any(s.isdisjoint(chosen) for s in must):
                continue
            for point in product(alphabet,repeat=k):
                d = dict(zip(chosen,point))
                if check_fast(m,A,d):
                    assert check_direct(m,B,d)
                    return d
    # Second route orders the direct sets with a failing pair first.
    B = dict(sorted(B.items(),key=lambda z:check_direct(m,{z[0]:z[1]},{})))
    def direct(k,alphabet):
        for chosen in combinations(reversed(range(n)),k):
            for point in product(alphabet,repeat=k):
                d = dict(zip(chosen,point))
                if check_direct(m,B,d):
                    return d
    if not must:
        assert check_direct(m,B,{})
        return 0,0,{}
    single = candidate(1,range(1,m))
    assert bool(single)==bool(direct(1,range(1,m)))
    unit = candidate(1,[1,m-1])
    if not unit:
        assert not direct(1,[m-1,1])
        unit = candidate(2,[1,m-1])
    if not unit:
        # Filter direct two-position choices via a necessary hit on every failed row.
        needs = [{i for i,_ in row} for p,row in B.items() if not check_direct(m,{p:row},{})]
        for x,y in product([1,m-1],repeat=2):
            for i,j in combinations(range(n),2):
                if all(i in s or j in s for s in needs):
                    assert not check_direct(m,B,{i:x,j:y})
    if single:
        return 1,len(unit) if unit else None,single
    if unit:
        return 2,len(unit),unit
    if not exact:
        return None,None,None
    for k in range(2,n+1):
        answer = candidate(k,range(1,m))
        if answer:
            return k,None,answer
        assert not direct(k,range(1,m))
    return None,None,None


def tiny():
    r = rng('period')
    count = Counter()
    for it in range(300):
        m = 4 if it%2 else 6
        T = r.randint(2,5)
        times = {(k,t):r.randrange(1<<m) for k in range(r.randint(1,4))
                 for t in range(1,T+1) if r.random()<0.7}
        _,forbid = bad_sets(clock_lists(times),T)
        for n in range(1,T+1):
            a,b = {},{}
            for (p,t),s in times.items():
                key=p,t%n
                a[key] = a.get(key,(1<<m)-1)&s
                b.setdefault(key,set(range(m))).intersection_update(values(s))
            assert (n in forbid) == (not all(b.values()))
            if n in forbid:
                count['local']+=1
                continue
            least,unit,_=changes(m,a,b,n)
            scores,units=set(),set()
            for point in product(range(m),repeat=n):
                line = defaultdict(lambda:set(range(m)))
                valid = True
                for (p,t),mask in times.items():
                    line[p]&={(v-point[t%n])%m for v in values(mask)}
                    if not line[p]:
                        valid=False
                        break
                if valid:
                    nchange=sum(bool(x) for x in point)
                    scores.add(nchange)
                    if nchange<=2 and set(point)<={0,1,m-1}:
                        units.add(nchange)
            assert least==min(scores,default=None) and unit==min(units,default=None)
            count['compatible' if scores else 'cycle']+=1
    return count


def extend(d,n,digits):
    a,b = d.graph(n)
    H = defaultdict(lambda:set(range(d.c.A)))
    for (key,i),s in b.items():
        H[key]&={(x-digits[i])%d.c.A for x in s}
    assert all(H.values())
    d.physical(min(d.reset),digits,{k:min(s) for k,s in H.items()},n)


def joined(processor,jobs,n):
    m=30
    left,right={},{}
    for cid,d in jobs.items():
        a,b = d.graph(n)
        if not all(b.values()):
            return dict(status='edge',cid=cid)
        multi,_ = simplify(m,a)
        # Reconstruct each dropped universal relation from direct sets.
        for key,line in clock_lists(a).items():
            if len(line)==1:
                continue
            if len(line)==2:
                i,j=line
                if len({(x-y)%m for x in b[key,i] for y in b[key,j]})==m:
                    continue
            for i,z in line.items():
                left[(cid,key),i]=z
                right[(cid,key),i]=b[key,i]
        assert sum(len(u) for u,ms in multi)==sum(c==cid for (c,k),i in left)
    ids={k:j for j,k in enumerate(sorted(set(k for k,i in left)))}
    assert len(ids)+n<=512
    a,steps,wa = projected(m,left,cap=30000)
    z,sol = solve(processor,m,(len(ids),n,0),
                  {(ids[k],i):s for (k,i),s in left.items()},
                  {(ids[k],i):s for (k,i),s in right.items()},2)
    if a is not None and z['status']!='cap':
        assert a==(sol is not None)
    if wa:
        for d in jobs.values():
            extend(d,n,[wa[0].get(i,0) for i in range(n)])
    if sol:
        _,y,_=sol
        for d in jobs.values():
            extend(d,n,[(-v)%m for v in y])
    z.update(phase=a,steps=steps)
    if a is None:
        z['status']='cap'
    return z


def main():
    start=process_time()
    toy=tiny()
    print(toy,flush=True)
    old=json.loads((OUT/'main.json').read_text())
    w,_=prepare(True)
    totals=Counter()
    for tag,v,perm in compare(w):
        if tag=='eyes':
            break
        for name,cid,results in old['comparisons']:
            if name!=tag:
                continue
            d=Packet(cell(cid,perm),v,perm)
            T=max(map(len,d.ys))-1
            _,bad=bad_sets(clock_lists(d.graph(None)[0]),T)
            for k,verdict in zip(old['order'],results):
                if k.isdigit() or k=='clock':
                    assert ((int(k) if k.isdigit() else T) in bad)==(verdict=='edge')
                    totals[verdict]+=1
    jobs={cid:Packet(cell(cid),w) for cid in P.IDS}
    table={}
    for cid,d in jobs.items():
        T=max(map(len,d.ys))-1
        raw=d.graph(None)[0]
        failures,bad=bad_sets(clock_lists(raw),T)
        table[cid]=row=dict(T=T,bad=sorted(bad),failures=failures,decisions={})
        for n in range(1,T+1):
            a,b=d.graph(n)
            assert all(a.values())==all(b.values())==(n not in bad)
            if n in bad:
                continue
            least,unit,digits=changes(30,a,b,n,exact=n<=12)
            if digits is not None:
                extend(d,n,[digits.get(j,0) for j in range(n)])
                status='yes'
            else:
                status=d.solve(n)['status']
            row['decisions'][n]=[status,least,unit]
        print(cid,sorted(bad),Counter(tuple(z) for z in row['decisions'].values()),round(process_time()-start,2),flush=True)
    extra={}
    with process() as proc:
        for n in range(2,13):
            extra[n]=joined(proc,jobs,n)
            print(n,extra[n],flush=True)
    cpu=process_time()-start+sum(z.get('cpu',0) for z in extra.values())
    return dict(toy=toy,comparisons=totals,eyes=table,common=extra,cpu=cpu)


if __name__=='__main__':
    wall=monotonic()
    out=main()
    save('periods',dict(wall=monotonic()-wall,**out))
