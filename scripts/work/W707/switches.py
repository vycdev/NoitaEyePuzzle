"""Exact schedule counts. Do not retain any placement or seed."""
from collections import Counter
import itertools
from random import Random
from common import P,G,run,save,wires,decks
from ranks import paths


def count(table,p,g,mul):
    w=len(table[0])
    size=len(table)
    width=w if mul else 2*w
    # Forward and reverse histories to the same intermediate clock.
    first=1 if mul else 0
    choices=[]
    for row in table:
        if mul:
            vals=[y*pow(x,-1,p)%p for x,y in row]
        else:
            vals=[(y-x)*m%p for x,y in row for m in (1,g)]
        choices.append(Counter(vals))

    def half(seq,forward):
        states=Counter({first:1})
        for hist in seq:
            out=Counter()
            for v,num in hist.items():
                a=pow(v,-1,p) if mul and not forward else v
                for u,freq in states.items():
                    if mul: x=a*u%p
                    elif forward: x=g*(u+v)%p
                    else: x=(u*pow(g,-1,p)-v)%p
                    out[x]+=freq*num
            states=out
        return states

    i=size//2
    left=half(choices[:i],True)
    right=half(choices[i:][::-1],False)
    assert sum(left.values())==width**i and sum(right.values())==width**(size-i)
    primary=sum(freq*right[x] for x,freq in left.items())
    # Independent alternating factorization. For mul a switch contributes
    # the cross-product quotient in the opposite direction. For add use
    # the direct polynomial sum, weighted by position.
    parts=[Counter({first:1}),Counter({first:1})]
    for j,row in enumerate(table):
        if mul: terms=[x*pow(y,-1,p)%p for x,y in row]
        else: terms=[(x-y)*pow(g,size-j+int(f),p)%p for x,y in row for f in (False,True)]
        k=j%2
        out=Counter()
        for v,freq in parts[k].items():
            for t in terms: out[(v*t if mul else v+t)%p]+=freq
        parts[k]=out
    replay=sum(num*parts[1][pow(x,-1,p) if mul else -x%p] for x,num in parts[0].items())
    assert primary==replay
    return dict(schedules=width**size,merged=primary)


def tiny():
    rng=Random(707)
    jobs=[]
    control=[]
    total=0
    for p,k in itertools.product((89,127,251,409),range(12)):
        g=rng.randint(1,p-1)
        w=2 if k%2 else 4
        a=[[(rng.randint(1,83),rng.randint(1,83)) for _ in range(w)] for j in range(4)]
        if k==0: a=[[(x,x) for x,y in r] for r in a]
        for mul in (True,False):
            ref=0
            for schedule in itertools.product(range(w if mul else 2*w),repeat=4):
                x=y=1
                for row,i in zip(a,schedule):
                    l,r=row[i%w]
                    x,y=g*x%p,g*y%p
                    if mul: x,y=x*l%p,y*r%p
                    else: x,y=(x+l*g**(i//w))%p,(y+r*g**(i//w))%p
                total+=1
                ref+=x==y
            assert count(a,p,g,mul)['merged']==ref
        c=[[x for x,y in r] for r in a[:3]]
        if k%3==0: c=[[pow(g,-1,p)]*w]*3
        jobs.append([p,g,3,w]+sum(c,[]))
        out=[]
        for b in ((p-1)//81,(p-2)//82):
            raw=0
            for schedule in itertools.product(*c):
                for x in range(1,p):
                    if min(x,p-x)>b: continue
                    for y in schedule:
                        x=x*y*g%p
                        if min(x,p-x)>b: break
                    else: raw+=1
            out.append(raw)
        control.append(out)
    got,_=run('switches',jobs)
    assert got==control
    return dict(tiny_schedules=total,tiny_paths=len(jobs))


def main():
    ctrl=tiny()
    bank=decks()
    data,_=wires()
    jobs={}
    merger={}
    for name in ('D9','D'):
        B=bank[name][0]
        codes=[paths(data,list(range(83)),'slot')]+[paths(data,B,c) for c in ('slot','lin','cyc')]
        for width in (2,4):
            group=name+'/'+str(width)
            pre=[[(a[t],b[t]) for a,b in codes[:width]] for t in range(13)]
            merger[group]={mode:count(pre,P,G,mode=='mul') for mode in ('additive','mul')}
            after=[a[t] for t in range(13,24) for a,b in codes[:width]]
            jobs[group]=[P,G,11,width]+after
    print(ctrl,merger,flush=True)
    got,dt=run('switches',jobs.values())
    paths_out=dict(zip(jobs,got))
    print(paths_out,dt)
    save('switches',dict(controls=ctrl,mergers=merger,suffix_signed_R_mod=paths_out,seconds=dt))


if __name__=='__main__': main()
