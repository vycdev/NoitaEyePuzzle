"""Combine independently enumerated local periods. No residue or witness saved."""
from collections import Counter, defaultdict
import csv
import itertools as it
import math
import random
import subprocess
import time
import common as c
import prefix
import trial as t
import scatter

BIN=t.ROOT/'generated/work_W693/local'
PAIR=20_000_000
JOIN=5_000_000


def setup(k,data,other,rows,dest,limit):
    required=set()
    jobs=[]
    for (deck,wire),(pos,v) in zip(data,other):
        assert v==wire
        repeated=[i for i,g in enumerate(wire) if g in wire[:i]]
        first=repeated[0] if repeated else len(wire)-1
        left,ranks=c.interval(deck,wire[:first+1],set(),k.move,rows,False,82)
        right,again=c.interval(pos,v[:first+1],set(),k.move,dest,True,82)
        assert left==scatter.inverse(right) and again==ranks
        required.update(ranks)
        end=len(wire)-1
        order=1
        for depth,at in enumerate(repeated):
            if at==len(wire)-1:
                break
            larger=math.lcm(order,c.order(rows[wire[at]]))
            if depth==6 or larger>1000000:
                end=at
                break
            order=larger
        events=[]
        for i in range(first,end):
            g=wire[i]
            visits=wire[:i].count(g)
            n=c.order(rows[g]) if visits else 1
            events.extend((g,visits,n,*rows[g],*dest[v[i]]))
        jobs.append((order,end-first,[*left,*right,*events,wire[end]]))
    assert len(required)<=limit
    return required,jobs


def local(proc,k,data,other,rows,dest,limit=37):
    required,jobs=setup(k,data,other,rows,dest,limit)
    work=0
    groups=[]
    for order,count,payload in jobs:
        good=[]
        if count:
            proc.stdin.write(' '.join(map(str,[order,count,c.p.MOVES.index(k.move),
                                                len(required),limit,*sorted(required),*payload]))+'\n')
            proc.stdin.flush()
            while True:
                e,lo,hi=map(int,proc.stdout.readline().split())
                if e<0:
                    work+=lo
                    break
                good.append((e,lo+(hi<<64)))
        else:
            assert order==1
            good=[(0,0)]
        groups.append((order,good))
    return limit-len(required),groups,work


def fits(mask,budget):
    return bin(mask).count('1')<=budget


def partition(options,div):
    buckets=defaultdict(list)
    for x,m in options:
        buckets[x%div].append((x,m))
    return buckets


def crt(groups,budget):
    # Independent generalized CRT over the unpruned local predicates.
    stages=[]
    m=1
    for n,opts in sorted(groups,key=lambda pair:len(pair[1])):
        g=math.gcd(m,n)
        factor=n//g
        inv=pow(m//g,-1,factor) if factor>1 else 0
        stages.append((m,n,g,inv,partition(opts,g)))
        m*=factor
    count=0
    def visit(i,r,mask):
        nonlocal count
        if i==len(stages):
            return 'open'
        m,n,g,inv,buckets=stages[i]
        for x,y in buckets.get(r%g,()):
            if count==JOIN:
                return 'cap'
            count+=1
            if fits(mask|y,budget):
                z=r+m*((x-r)//g*inv%(n//g))
                assert z%n==x and z%m==r
                answer=visit(i+1,z,mask|y)
                if answer!='reject':
                    return answer
        return 'reject'
    return visit(0,0,0),count


def filter_pairs(groups,budget):
    # Delete a residue only in the absence of a possible partner.
    # GCD buckets make non-congruent pairs impossible without a comparison.
    a=sorted(groups,key=lambda pair:len(pair[1]))
    checks=0
    if not a[0][1]:
        return 'empty',a,checks
    for i,j in it.combinations(range(len(a)),2):
        for left,right in ((i,j),(j,i)):
            n,group=a[left]
            m,other=a[right]
            g=math.gcd(m,n)
            by=partition(other,g)
            kept=[]
            for x,u in group:
                for _,v in by.get(x%g,()):
                    if checks==PAIR:
                        return 'cap',a,checks
                    checks+=1
                    if fits(u|v,budget):
                        kept.append((x,u))
                        break
            a[left]=(n,kept)
            if not kept:
                return 'empty',a,checks
    return 'continue',a,checks


def join(groups,budget):
    # Direct pairwise congruences, no progressively combined residues.
    a=sorted(groups,key=lambda pair:len(pair[1]))
    count=0
    def visit(i,used,chosen):
        nonlocal count
        if i==len(a):
            return 'open'
        n,opts=a[i]
        for x,y in opts:
            if count==JOIN:
                return 'cap'
            count+=1
            if fits(used|y,budget) and all((x-v)%math.gcd(m,n)==0 for m,v in chosen):
                ans=visit(i+1,used|y,chosen+[(n,x)])
                if ans!='reject':
                    return ans
        return 'reject'
    return visit(0,0,[]),count


def test(groups,budget):
    state,filtered,n=filter_pairs(groups,budget)
    if state=='continue':
        a,m=join(filtered,budget)
    else:
        a,m=('reject' if state=='empty' else 'cap'),0
    b,p=crt(groups,budget)
    assert a==b or 'cap' in (a,b)
    return ('cap' if 'cap' in (a,b) else a),state,n,m,p


def controls(proc,rng):
    totals=Counter()
    for _ in range(300):
        groups=[]
        for _ in range(rng.randrange(2,6)):
            n=rng.randrange(1,11)
            groups.append((n,[(i,rng.randrange(32)) for i in range(n) if rng.random()<0.8]))
        period=math.lcm(*(n for n,_ in groups))
        limit=rng.randint(1,5)
        ok=False
        for e in range(period):
            extras=set()
            for n,row in groups:
                value=dict(row).get(e%n)
                if value is None:
                    break
                extras.update(i for i in range(5) if value>>i&1)
            else:
                if len(extras)<=limit:
                    ok=True
                    break
        status=test(groups,limit)[0]
        assert status==('open' if ok else 'reject')
        totals['toy_'+status]+=1
    for move in c.p.MOVES:
        for exponent in (-2,-1,0,1,2,3):
            k=prefix.keys()[0]._replace(move=move)
            # Known low-period permutations permit the independent small
            # period check to reach all six repeated actions per panel.
            rows=[]
            for _ in t.I:
                row=list(t.I)
                a,b,h=rng.sample(range(1,83),3)
                row[a],row[b],row[h]=b,h,a
                rows.append(bytes(row))
            dest=list(map(scatter.inverse,rows))
            sites=rng.sample(range(1,83),37)
            d=bytes(rng.sample(range(83),83))
            data=[]
            for length in t.w675.LENS:
                pt=bytes(sites+rng.choices(sites,k=length-1-len(sites)))
                wire=c.literal(pt,d,move,rows,exponent,True)
                assert c.literal(wire,d,move,rows,exponent,False)==pt
                data.append((d,wire))
            other=[(scatter.inverse(deck),w) for deck,w in data]
            budget,groups,_=local(proc,k,data,other,rows,dest)
            assert all(exponent%n in dict(g) for n,g in groups)
            assert test(groups,budget)[0]=='open'
            assert c.exercise(data,move,rows,37)[0]=='open'
            totals['full_packet']+=1
    return totals


def run(proc):
    before=time.monotonic()
    checks=controls(proc,random.Random(693))
    print(checks,flush=True)
    mid=time.monotonic()
    with (t.OUT/'common.csv').open() as f:
        pick={r['program'] for r in csv.DictReader(f) if r['status']!='reject'}
    packet,other,_=t.packet()
    totals=Counter()
    results=[]
    for k in prefix.keys():
        if k.tag() not in pick:
            continue
        (d,rows),(pos,inv)=prefix.preallocated(k)
        inputs=[(t.init_deck(d,k.init,w[:k.start]),w[k.start:]) for w in packet]
        alt=[]
        for w in other:
            initial=pos
            if k.init=='frame':
                initial=c.compose(c.shift(83,'swap',pos[w[k.start-1]]),pos)
            alt.append((initial,w[k.start:]))
        dest=[scatter.powered(q,0,k.direction=='inverse') for q in inv]
        budget,groups,work=local(proc,k,inputs,alt,rows,dest)
        result=test(groups,budget)
        totals[result[0]]+=1
        totals['events']+=work
        totals['local_residues']+=sum(n for n,opts in groups)
        results.append([k.tag(),budget,*result,' '.join(str(n) for n,g in groups),
                        ' '.join(str(len(g)) for n,g in groups)])
        print(k.tag(),result,flush=True)
    assert len(results)==len(pick)
    with (t.OUT/'local.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['program','slack','status','pairs','comparisons','join','crt','periods','sizes'])
        writer.writerows(results)
    result=dict(checks=checks,counts=totals,seconds=dict(checks=mid-before,eyes=time.monotonic()-mid))
    t.save('local.json',result)
    print(result)


if __name__=='__main__':
    with subprocess.Popen([str(BIN)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        try:
            run(proc)
        finally:
            proc.stdin.close()
    assert proc.returncode==0
