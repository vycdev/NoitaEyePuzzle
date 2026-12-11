"""One saturated two-body positive. Uses the identical primary statistic."""
from random import Random
from time import perf_counter
from screen import load,trie,atlas,clean,score,control,adjust,dump

def main():
    start=perf_counter()
    b=load()
    mask=atlas(b)
    heads=trie(b)
    words=sorted({w for s in heads for w in (s,s[:-1])},key=len)
    rng=Random(45706)
    deep=list(heads)[-2:]
    for k,(left,right) in zip(['W2','W3'],[deep,deep[::-1]]):
        t=bytearray(b[k][:25])
        while t[-1]==left[0]:
            t.append(rng.choice([x for x in range(83) if x!=t[-1]]))
        t.extend(left)
        while len(t)<len(b[k])-len(right):
            last=len(t)+len(right)+1==len(b[k])
            t.append(rng.choice([x for x in range(83) if x!=t[-1] and not (last and x==right[0])]))
        t.extend(right)
        assert clean(t) and len(t)==len(b[k])
        b[k]=bytes(t)
    assert trie(b)==heads
    obs,reports=score(b,words,mask,True)
    rng=Random(45707)
    rows=[obs]+[score(control(b,rng),words,mask)[0] for _ in range(999)]
    ranks=adjust(rows)
    # Independent by sorting with ties and summing per-row flags.
    from bisect import bisect_left
    minima=[1000]*1000
    for col in zip(*rows):
        order=sorted(col)
        minima=[min(m,1000-bisect_left(order,v)) for m,v in zip(minima,col)]
    for i,w in enumerate(words):
        t=4*i+1
        raw=sum(r[t]>=obs[t] for r in rows)
        assert ranks[t]==[raw,sum(m<=raw for m in minima)]
        for k in ('W2','W3'):
            sites=[j for j in range(24,len(b[k])) if b[k].startswith(w,j)]
            assert sites==[j for name,j,m in reports[i]['hits'] if name==k]
        if len(w)>=5:assert obs[t]==2
        if w in deep:assert ranks[t][1]<=50
    dump('spike.json',dict(packets={k:list(b[k]) for k in ('W2','W3')},reports=reports,ranks=ranks))
    print(ranks[1::4],perf_counter()-start)
if __name__=='__main__':main()
