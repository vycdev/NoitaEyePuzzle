"""Exact shared trigger-table decisions for W707's named cursor stops."""
from random import Random
from itertools import product
from common import P,G,run,save,wires,zpair,decks,FB


def packet(p,g,s,f,pre,left,right,tail):
    return [p,g,s,len(pre),len(left),len(tail),f]+pre+left+right+tail


def exhaustive(p,g,s,f,pre,left,right,tail):
    relevant=sorted(set(pre+left+right+tail[:-1]))
    out=[0]*(1+len(relevant))
    for bits in product([0,1],repeat=len(relevant)):
        trigger=dict(zip(relevant,bits))
        def walk(z):
            x=s
            trace=[]
            for a in z:
                x=(g*x+g**f*a)%p
                if x==0: return None
                if trigger.get(a,0): x=g*x%p
                trace.append(x)
            return trace
        x=walk(pre+left+tail)
        y=walk(pre+right+tail)
        if x and y and x[-1-len(tail):]==y[-1-len(tail):]: out[sum(bits)]+=1
    return out


def controls():
    rng=Random(707)
    jobs=[]
    truth=[]
    for p,f,j in product((89,167,251,409),(0,1),range(20)):
        g,s=rng.randrange(1,p),rng.randrange(1,p)
        def block(n): return [rng.randint(1,9) for _ in range(n)]
        pre,a,b,post=block(6),block(6),block(6),block(4)
        if j%5==1: b=a[:]
        if j%5==2: post[-1]=10
        jobs.append(packet(p,g,s,f,pre,a,b,post))
        truth.append(exhaustive(p,g,s,f,pre,a,b,post))
    got,_=run('triggers',jobs)
    assert [row[5:] for row in got]==truth
    return dict(cases=len(jobs),tables=sum(2**(len(v)-1) for v in truth),
                positive_cases=sum(bool(sum(v)) for v in truth))


def main():
    ctrl=controls()
    print(ctrl,flush=True)
    data,_=wires()
    bank=decks()
    jobs={}
    for (name,(B,s)),fs,code,f in product(bank.items(),(1,3),('label','slot'),(0,1)):
        pre,q=zpair(data,B,code,fs,25)
        left,right=zpair(data,B,code,25,38)
        post,r=zpair(data,B,code,38,50)
        assert q==pre and r==post
        jobs[f'{name}/c{fs}/{code}/{FB[f]}']=packet(P,G,s,f,pre,left,right,post)
    raw,t=run('triggers',jobs.values())
    results={}
    for k,row in zip(jobs,raw):
        n,j,count,faults,coincident,*hist=row
        assert n==(38 if '/c1/' in k else 37) and j==3 and count==2**19
        assert len(hist)==n+1
        results[k]=dict(bits=n,shared=j,fork_tables=count,bad_prefix=faults,
                        identical_maps=coincident,hits=sum(hist),by_weight=hist)
        print(k,n,sum(hist),next((i for i,v in enumerate(hist) if v),None),faults,coincident)
    print(t)
    save('triggers',dict(controls=ctrl,seconds=t,settings=results))


if __name__=='__main__': main()
