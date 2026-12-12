"""Sharp orientation-only upper bounds for two W508 experimental designs."""
from conditional import (profiles, scores, inputs, support, probabilities, math, save,
                         boundary, time, bitcount)
from screen import OUT, json, EPS


def spend(values,size=.05):
    # All states have the same fair-flip probability.
    v=sorted(values,reverse=True)
    cap=len(v)*size
    k=int(cap)
    return math.fsum(v[:k])+(cap-k)*v[k]


def peak(probs,ideals):
    return [max(probs[i^m] for m in ideals)/4 for i in range(len(probs))]


def optimum(qs,nt,ideals):
    head=peak(probabilities(qs[:nt]),[m%(1<<nt) for m in ideals])
    train=math.fsum(head)
    split=train*spend(probabilities(qs[nt:]))
    pooled=spend(peak(probabilities(qs),ideals))
    assert split<=pooled+EPS
    return train,split,pooled


def sign_check(q,rows,nt):
    def margins(keys):
        even=sum(j%2==0 for p,j in keys)
        odd=len(keys)-even
        hist=[0]*(len(keys)+1)
        for a in range(even+1):
            for b in range(odd+1):
                k=min(a,even-a)+min(b,odd-b)
                hist[k]+=math.comb(even,a)*math.comb(odd,b)
        return hist
    def top(hist,cap):
        n=len(hist)-1
        z=0.
        for k,c in enumerate(hist):
            take=min(c,cap)
            z+=take*q**(n-k)*(1-q)**k
            cap-=take
        return z
    train=top(margins(list(rows)[:nt]),1<<nt)/4
    nh=len(rows)-nt
    held=top([math.comb(nh,k) for k in range(nh+1)],(1<<nh)/20)
    pooled=top(margins(rows),(1<<len(rows))/20)/4
    return train,train*held,pooled


if __name__=='__main__':
    start=time.perf_counter()
    x,rows,_=inputs()
    nt=sum(p<5 for p,j in rows)
    ideals,mags=support(rows,profiles(rows,scores(x)))
    prior=json.loads((OUT/'conditional.json').read_text())
    report={}
    for tag in ['q','log2_r']:
        def calc(v):
            qs=[v]*len(rows) if tag=='q' else [1/(1+2**(-v*z)) for z in mags]
            return optimum(qs,nt,ideals)
        grid={}
        for key,(direction,exact,mc) in prior[tag].items():
            v=float(key)
            bound=calc(v)
            if tag=='q':
                assert all(abs(a-b)<EPS for a,b in zip(bound,sign_check(v,rows,nt)))
            assert direction<=bound[0]+EPS and max(exact,mc)<=bound[1]+EPS
            grid[key]=bound
        report[tag]=grid
        report[tag+'_75']=[boundary(lambda v:calc(v)[i],.5 if tag=='q' else 0,
                                    1 if tag=='q' else 1024,.75) for i in (1,2)]
    save('bounds',report)
    print(report,time.perf_counter()-start)
