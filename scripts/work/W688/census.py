"""Whole-state enumeration of dated PM bin laws and a conditional fast recurrence."""
import random
import time
from itertools import chain
from functools import lru_cache
import independent as ii
from replay import A,P,S,eyes,pick,checked,fast,save,RULES


def forced(tail):
    active=list(range(83))
    need=[]
    for label in reversed(tail):
        j=active.index(label)
        need.append(j)
        active[j]=active[-1]
        active.pop()
    return need


def positions(tail):
    # Independent inverse: carry only original-label positions.
    pos=list(range(83))
    result=[]
    for k,target in enumerate(reversed(tail)):
        j=pos[target]
        i=82-k
        assert j<=i
        result.append(j)
        pos=[j if old==i else i if old==j else old for old in pos]
    return result


@lru_cache(None)
def cut(i,j,rule):
    a,b=1,P
    while a<b:
        mid=(a+b)//2
        if pick(mid,i,rule)<j:
            a=mid+1
        else:
            b=mid
    return a


@lru_cache(None)
def other_cut(i,j,rule):
    # Analytic exact cut then locate either side under integer-emulated IEEE rounding.
    if rule in ('T','floor','MathFloor'):
        x=(j*P+i)//(i+1)
    else:
        x=((2*j-1)*P+2*i-1)//(2*i) if i else (P if j else 1)
    x=max(1,min(P,x))
    while x>1 and ii.pick(x-1,i,rule)>=j:
        x-=1
    while x<P and ii.pick(x,i,rule)<j:
        x+=1
    return x


def head(tail,rule):
    js=forced(tail)
    bounds=[(cut(i,j,rule),cut(i,j+1,rule)) for i,j in zip(range(82,73,-1),js)]
    (a,b),(c,d)=bounds[:2]
    # For q=floor(A*s1/P), A*s1-q*P in [c,d). All inequalities here half-open.
    def intervals():
        for q in range(A*a//P,A*(b-1)//P+1):
            lo=max(a,(P*q+c+A-1)//A)
            hi=min(b,(P*q+d+A-1)//A)
            if lo<hi:
                yield lo,hi
    counts=[b-a]+[0]*8
    hits=[]
    back=pow(A,-1,P)
    for lo,hi in intervals():
        counts[1]+=hi-lo
        l,r=bounds[2]
        x=lo*A*A%P
        step=A*A
        for s1 in range(lo,hi):
            if l<=x<r:
                counts[2]+=1
                y=x
                for m in range(3,9):
                    y=A*y%P
                    if not bounds[m][0]<=y<bounds[m][1]:
                        break
                    counts[m]+=1
                else:
                    hits.append(s1*back%P)
            x+=step
            if x>=P:
                x-=P
    return counts,sorted(hits)


def back(tail,rule):
    js=positions(tail)
    bins=[(other_cut(i,j,rule),other_cut(i,j+1,rule)-1) for i,j in zip(range(82,73,-1),js)]
    (a,b),(c,d)=bins[-2:]
    found=[]
    # Enumerate post-draw 9 residues. s9 + k*p must be a multiple of A and
    # yield s8 in the penultimate closed bin. Test preceding bins from s7 down.
    inv=ii.reverse(1)
    for k in range(16807):
        start=max(c,a*16807-k*P)
        end=min(d,b*16807-k*P)
        if start>end:
            continue
        start+=(-(start+k*P))%16807
        for s9 in range(start,end+1,16807):
            v=(s9+k*P)//16807
            for m in range(6,-1,-1):
                v=(v*inv)%P
                if v<bins[m][0] or v>bins[m][1]:
                    break
            else:
                found.append(ii.reverse(v))
    return sorted(found)


def fast_heads(js):
    # State 1 = (h<<16) + x. State 2 has quotient a*h + floor((a*x+b)/2^16)
    # modulo 32768. Invert this last floor exactly for each allowed pair h,g.
    a,b,m=214013,2531011,1<<31
    counts=[len(range(js[0],32768,83))*65536]+[0]*8
    hits=[]
    for h in range(js[0],32768,83):
        for g in range(js[1],32768,82):
            for carry in range((g-a*h)%32768,(a*65535+b)//65536+1,32768):
                x=((carry<<16)-b+a-1)//a
                if x<0 or x>65535 or (a*x+b)>>16!=carry:
                    continue
                counts[1]+=1
                s=(h<<16)+x
                y=(s*a+b)%m
                for k in range(2,9):
                    y=(a*y+b)%m
                    if (y>>16)%(83-k)!=js[k]:
                        break
                    counts[k]+=1
                else:
                    hits.append((s-b)*pow(a,-1,m)%m)
    return counts,sorted(hits)


def fast_back(js):
    # Independent brute force of all possible s9 in its allowed output bucket.
    m=1<<31
    inv=pow(214013,-1,m)
    bias=(-2531011*inv)%m
    out=[]
    for high in range(js[-1],32768,75):
        v=(inv*(high<<16)+bias)%m
        for _ in range(65536):
            if (v>>16)%76==js[-2]:
                s=v
                for k in range(6,-1,-1):
                    s=(inv*s+bias)%m
                    if (s>>16)%(83-k)!=js[k]:
                        break
                else:
                    out.append((inv*s+bias)%m)
            v=(v+inv)&0x7fffffff
    return sorted(out)


def pm(rng):
    eye=eyes()
    shuffled=[rng.sample(range(83),9) for _ in range(32)]
    seeds=[1,P-1]
    for law in RULES:
        for j in (1,41,82):
            t=cut(82,j,law)
            for x in (t-1,t):
                s=x*pow(A,-1,P)%P
                if s not in seeds:
                    seeds.append(s)
    while len(seeds)<32:
        seeds.append(rng.randrange(1,P))
    assert len(set(seeds))==32
    results={}
    for rule in RULES:
        rows=[]
        for cat,t,se in chain([('eye',eye,None)],(('shuffled',x,None) for x in shuffled),
                        (('plant',ii.pop(s,83,9,rule)[1][74:],s) for s in seeds)):
            counts,hits=head(t,rule)
            assert forced(t)==positions(t)
            assert hits==back(t,rule)
            if se is not None:
                assert se in hits
            for s in hits:
                assert checked(s,83,83,rule)['deck'][74:]==t
            rows.append(dict(group=cat,target=t,seed=se,counts=counts,hits=hits))
        results[rule]=rows
        print(rule,rows[0], 'shuffled max',max(sum(a>0 for a in r['counts']) for r in rows[1:33]),
            'plants',sum(len(r['hits']) for r in rows[33:]),flush=True)
    return results


def fast_census():
    packets=[(eyes(),None),(random.Random(688).sample(eyes(),9),None)]
    for s in (1,S,P-1):
        packets.append((ii.fast_by_pop(s,83,9,0)[0][74:],s))
    out=[]
    for t,se in packets:
        counts,hits=fast_heads(forced(t))
        assert hits==fast_back(positions(t))
        assert se is None or se in hits
        for x in hits:
            assert fast(x,0)['tail']==fast(x^12,12)['tail']==t
        row=dict(seed=se,target=t,counts=counts,hits=hits)
        out.append(row)
        print('fast',row,flush=True)
    return out


if __name__=='__main__':
    a=time.monotonic()
    runs=pm(random.Random(688))
    b=time.monotonic()
    fast_results=fast_census()
    save('census.json',dict(pm=runs,fast=fast_results,pm_s=b-a,fast_s=time.monotonic()-b))
