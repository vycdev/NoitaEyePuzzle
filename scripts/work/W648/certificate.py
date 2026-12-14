"""Direct witnesses using equal-position tuples. All saved offsets are body indices."""
from itertools import combinations
from collections import defaultdict
import json,time
from order import forward
from screen import OUT
from replay import load


def tuples(row,k):
    by=defaultdict(list)
    for i,r in enumerate(row,1):
        by[r].append(i)
    return [t for group in by.values() for t in combinations(group,k)]


def lm(row,w):
    words=[0,3,4,5,6,7,9,10]
    def fits(pos,slots):
        return pos[0]>=1+w*slots[0] and pos[-1]+w*(11-slots[-1])<=len(row)+1 and all(
            b-a>=w*(j-i) for a,b,i,j in zip(pos,pos[1:],slots,slots[1:]))
    m=[p for p in tuples(row,5) if fits(p,[3,6,7,9,10])]
    hits=[]
    for a,b,c in tuples(row,3):
        for d,e,f,g,h in m:
            p=[a,d,b,c,e,f,g,h]
            if fits(p,words):
                hits.append(p)
    pattern=''.join(c+'.'*(w-1) for c in 'L..MLLMM.MM')
    assert bool(hits)==(forward(pattern,row) is not None)
    return dict(possible_M=m,LM=hits)


def prefix(row):
    # Directly solve for only the marked endpoints. Wildcard endpoints
    # can always be adjacent to their assigned partner.
    pairs=tuples(row,2)
    triples=tuples(row,3)
    four=tuples(row,4)
    si=[]
    sil=[]
    for a,b,c,d in four:
        if c+2>d or d+9>len(row):
            continue
        for e,f in pairs:
            if a<e<=a+2 and e+3<=b and b+3<=f<c:
                si.append([a,b,c,d,e,f])
                for i,j,k in triples:
                    if b+2<=i<f<=i+3 and d+4<=j and j+2<=k and k+3<=len(row):
                        sil.append([a,b,c,d,e,f,i,j,k])
    all_hits=[]
    for t in sil:
        d,j,k=t[3],t[7],t[8]
        for m,q in pairs:
            if d+2<=m<j-1 and k+2<=q<len(row):
                for n,r in pairs:
                    if m<n<=m+5 and n<j and q<r<=q+5:
                        all_hits.append(t+[m,q,n,r])
    return dict(S=len(four),SI=len(si),SIL=len(sil),complete=len(all_hits))


def main():
    start=time.perf_counter()
    for w in [1,2]:
        y=list(range(11*w))
        for i in [0,4,5]:
            y[w*i]=66
        for i in [3,6,7,9,10]:
            y[w*i]=70
        assert lm(y,w)['LM']
        y[-w]=80
        assert not lm(y,w)['LM']
    x='SI..S.LIS.S.MNL.L.MN'
    y=[x.index(c) if c!='.' else i for i,c in enumerate(x)]
    assert prefix(y)['complete']
    y[0]=80
    assert not prefix(y)['complete']
    out={}
    for name,row in load().items():
        out[name]=dict(fives=tuples(row,5),single=lm(row,1),double=lm(row,2),prefix=prefix(row))
        assert not out[name]['double']['LM'] and not out[name]['prefix']['complete']
        t=out[name]
        print(name,len(t['fives']),len(t['single']['LM']),t['double'],t['prefix'])
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (OUT/'certificate.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
