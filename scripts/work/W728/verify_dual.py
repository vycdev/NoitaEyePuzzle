"""Independent integer-only verifier for the aggregate frequency bounds.
Usage from repo root: python -B scripts/work/W728/verify_dual.py
"""
from collections import Counter
import itertools
import json
from pathlib import Path
import independent as v

ROOT=Path('results/work/W728')


def audit(rows,rank,clean,certificate,scale):
    a,b,c=map(int,rank)
    sizes=Counter()
    for u,w,x,z in itertools.product(range(3),repeat=4):
        kind=(u==a and w==b and x==c)+2*(w==a and x==b and z==c)
        kind+=4*(z==a)+8*(u==b and w==c)+16*(x==a and z==b)+32*(u==c)
        sizes[kind]+=1
    # Subtract each weighted inequality from the objective. Tags 3 through 12
    # are valid locally even on unused pairs, except those using no-doubles.
    residual=Counter()
    allowed=set()
    def apply(s,test,quantity):
        assert 0<=s<82
        for kind in sizes:
            if test(kind):
                residual[s,kind]+=quantity
    def middle(j,x,y):
        return ('pair',j,x,y)
    for r in rows:
        for i in range(0,len(r),3):
            x=r[i]
            apply(x,lambda k:k&1,scale)
            if i+1<len(r):
                y=r[i+1]
                allowed.add((1,x,y))
                residual[middle(1,x,y)]+=scale
                if clean: allowed.add((10,x,y))
            if i+2<len(r):
                z=r[i+2]
                allowed.add((2,y,z))
                residual[middle(2,y,z)]+=scale
                apply(z,lambda k:k&2,scale)
                if clean:
                    allowed.update([(9,x,y,z),(11,y,z)])
                    if i+3<len(r):allowed.add((12,z,r[i+3]))
    rhs=0
    for tag,*args,k in certificate:
        assert type(k) is int and k>=0 and 0<=tag<=12
        if tag>=8: assert clean
        if tag in (0,1):
            s,=args
            delta=k if tag==0 else -k
            rhs+=delta
            apply(s,lambda _:True,-delta)
        elif tag==2:
            t,=args
            assert t in sizes
            rhs-=sizes[t]*k
            for y in range(82): residual[y,t]+=k
        elif tag<=8:
            h,x,y=args
            assert tuple(args) in allowed
            u,w=(4,8) if h==1 else (16,32)
            item=middle(h,x,y)
            if tag==3 or tag==4:
                residual[item]-=k
                if tag==3:apply(x,lambda t:t&u,k)
                else:apply(y,lambda t:t&w,k)
            if tag==5:
                rhs+=k
                residual[item]+=k
                apply(x,lambda t:t&u,-k)
                apply(y,lambda t:t&w,-k)
            if tag in (6,7):
                assert x==y
                weight=k if tag==6 else -k
                residual[item]-=weight
                apply(x,lambda t:t&u and t&w,weight)
            if tag==8:
                residual[item]-=k
                if h==1:apply(x,lambda t:t&4 and not t&1,k)
                else:apply(y,lambda t:t&32 and not t&2,k)
        else:
            assert (tag,*args) in allowed
            if tag==9:
                x,y,z=args
                residual[middle(1,x,y)]-=k
                residual[middle(2,y,z)]-=k
                apply(y,lambda t:t&24,k)
            else:
                x,y=args
                rhs+=k
                if tag==10:
                    apply(x,lambda t:t&1,-k)
                    residual[middle(1,x,y)]-=k
                if tag==11:
                    apply(y,lambda t:t&2,-k)
                    residual[middle(2,x,y)]-=k
                if tag==12:
                    apply(x,lambda t:t&2,-k)
                    apply(y,lambda t:t&1,-k)
    return rhs+sum(n for n in residual.values() if n>0)


def verify():
    messages=json.loads(Path('data/derived/messages.json').read_text())['messages']
    order='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    results=json.loads((ROOT/'dual.json').read_text())
    tested=0
    for n,start in itertools.product([9,82],[1,3]):
        deck=v.shuffle(83,234899046,n)[0]
        rows=[v.read_slots(deck,start,messages[k]['values']) for k in order]
        k=('D9' if n==9 else 'D')+'c'+str(start)
        receipt=json.loads((ROOT/('proof_'+k+'.json')).read_text())
        for tag in ('all','spaced'):
            bounds=[]
            for rank in ('000','001','010','011','012'):
                w=results[k][tag]['cells'][rank]
                duals=receipt[tag][rank]
                score=audit(rows,rank,tag=='spaced',duals,1000000)
                assert score==w['scaled'] and w['bound']==score//1000000
                bounds.append(score//1000000)
                tested+=1
            assert max(bounds)==results[k][tag]['bound']
    return tested


if __name__=='__main__':
    print(verify(),'certificates checked')
