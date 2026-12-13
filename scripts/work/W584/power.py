"""Soft-plant sensitivity of the two dual-null tests."""
from screen import *
from long import extend
from itertools import permutations
from math import sqrt

def weight(x,l,h,a,b,pattern,q):
    if (l and x[l-1]==x[l]) or (h<len(x) and x[h-1]==x[h]):
        return 0,1
    if any(x[i]==x[i+1] for i in range(l,h-1)):
        return 0,1
    misses=0
    for j,e in zip(range(max(a,l-2),min(b-2,h)),pattern):
        u,v,w=x[j:j+3]
        if (u!=w)!=e:
            return 0,1
        if e and (u<v<w or w<v<u):
            misses+=1
    return q.denominator**misses,q.numerator**misses

def soft(packet,q,g):
    for x,segs in zip(packet,segments):
        for a,b in segs:
            for l in range(a,b,9):
                h=min(l+7,b)
                pattern=[x[j]!=x[j+2] for j in range(max(a,l-2),min(b-2,h))]
                seq=x[l:h]
                while True:
                    g.shuffle(seq)
                    x[l:h]=seq
                    num,den=weight(x,l,h,a,b,pattern,q)
                    if num and g.randrange(den)<num:
                        break

def audit_weights(q):
    x=[0,2,1,4,0,1,3,5,2,3]
    for a,b in [(0,10),(1,9),(2,8)]:
        def eligible(y):
            return [i for i in range(a,b-2) if len(set(y[i:i+3]))==3]
        ids=eligible(x)
        for p in permutations(x[2:8]):
            y=x[:2]+list(p)+x[8:]
            prob=Fraction(*weight(y,2,8,a,b,[i in ids for i in range(a,b-2)],q))
            if eligible(y)!=ids or any(i==j for i,j in zip(y,y[1:])):
                assert prob==0
            else:
                t=sum(y[i+1]!=sorted(y[i:i+3])[1] for i in ids)
                assert prob==q**(t-len(ids))

def both(packet):
    t=n=s=0
    for x,segs in zip(packet,segments):
        for a,b in segs:
            run=0
            for i in range(a+2,b):
                u,v,w=x[i-2],x[i-1],x[i]
                n+=u!=w
                if u!=w and (u-v)*(w-v)>0:
                    t+=1
                    if run>1:
                        s+=run-1
                    run+=1
                else:
                    run=0
    return t,n,s

def verify(y):
    u,v,w=both(y)
    assert (u,v)==ratio(replay(y)) and w==sum(extend(y).values())

def one(q,k):
    key='power-'+format(float(q)*10,'g')
    packet=shuffle(rng(key,k))
    orig=[[x[j]!=x[j+2] for j,_ in ws] for x,ws in zip(packet,windows)]
    soft(packet,q,rng(key+'-edit',k))
    assert orig==[[x[j]!=x[j+2] for j,_ in ws] for x,ws in zip(packet,windows)]
    validate(packet)
    verify(packet)
    t,n,s=both(packet)
    p=[]
    for arm in ['N','R']:
        a=b=1
        for i in range(199):
            g=rng(f'{key}-case{k}-{arm}',i)
            if arm=='N':
                y=shuffle(g)
            else:
                r=order(g)
                y=[[r[v] for v in x] for x in packet]
            if not i:
                verify(y)
            u,v,w=both(y)
            a+=u*n>=t*v
            b+=w>=s
        p.extend((a,b))
    return [t,n,s,*p,int(min(p[::2])<=5 and max(p[::2])<=10),int(max(p[1::2])<=2)]

def interval(h,n):
    z=1.959963984540054
    c=(h+z*z/2)/(n+z*z)
    d=z*sqrt(h*(1-h/n)+z*z/4)/(n+z*z)
    return dict(hits=h,rate=h/n,ci=[max(0,c-d),min(1,c+d)])

if __name__=='__main__':
    start=time.monotonic()
    report={}
    for q in map(Fraction,['1','1.1','1.25','1.5','2']):
        audit_weights(q)
        cases=[one(q,k) for k in range(128)]
        result=dict(primary=interval(sum(c[-2] for c in cases),len(cases)),
                    sustained=interval(sum(c[-1] for c in cases),len(cases)),
                    fraction=mean(c[0]/c[1] for c in cases))
        print(q,result,flush=True)
        report[str(q)]=dict(result,cases=cases)
        report['seconds']=time.monotonic()-start
        (OUT/'power.json').write_text(json.dumps(report)+'\n')
