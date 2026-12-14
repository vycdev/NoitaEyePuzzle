"""Enumerate the complete fixed-span cross-binding error orbit."""
from source import *
from replay import read,pairs,flag,check

def run():
    t0=time.perf_counter()
    rec=read()
    arms=pairs(rec)
    index=defaultdict(list)
    seq={i:flag(a)+flag(b) for i,(_,_,a,b) in rec.items()}
    for arm,ps in arms.items():
        for i,j in ps:
            a,b=seq[i],seq[j]
            index[len(a),code(a+b)].append((i,j))
    summary={}
    for arm,ps in arms.items():
        h=Counter();examples={};sizes=Counter()
        for i,j in ps:
            a,b=seq[i],seq[j]
            if any(x==y for t in (a,b) for x,y in zip(t,t[1:])):continue
            true=index[len(a),code(a+b)]
            assert (i,j) in true
            for z,k in true:assert check(seq[z]+seq[k],a+b)==len(a+b)
            sizes[len(true)]+=1
            h['sources']+=1
            h['ambiguous']+=len(true)>1
            h['extra']+=len(true)-1
            h['otherText']+=any((a,b)!=(seq[z],seq[k]) for z,k in true)
            for t in sorted(set(a)&set(b)):
                for rank in ['#']+sorted(set(a)-set(b)):
                    mutant=b.replace(t,rank)
                    assert code(mutant)==code(b) and code(a+mutant)!=code(a+b)
                    key='unused' if rank=='#' else 'Aonly'
                    h[key]+=1
                    found=index.get((len(a),code(a+mutant)),[])
                    if found:
                        examples.setdefault(key,[i,j,t,rank,found])
                    for l,m in found:
                        assert (l,m)!=(i,j)
                        assert check(seq[l]+seq[m],a+mutant)==len(a+b)
                    h[key+'Hits']+=len(found)
        print(arm,h,sizes)
        summary[arm]=dict(counts=h,sizes=sizes,examples=examples)
    summary['seconds']=time.perf_counter()-t0
    save('aliases',summary)
if __name__=='__main__':run()
