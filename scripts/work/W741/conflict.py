"""Bilingual full-size controls which fail only when the bank must be shared."""
from check import *


def gaps(S):
    return {min(abs(a-b),83-abs(a-b)) for a,b in combinations(S,2)}


def reset_overlap():
    data=eyes()
    out=[]
    for f in (1,3):
        meet={w[f] for w in data}&{w[f+1] for w in data}
        for B in DECKS.values():
            a={B.index(w[f]) for w in data}
            b={B.index(w[f+1]) for w in data}
            assert len(meet)==len(a&b)
        out.append(len(meet))
    print(out)
    (OUT/"overlap.json").write_text(json.dumps(out)+"\n")

def main():
    S=[2,5]
    while len(S)<9:
        S.append(max((x for x in range(1,83) if x not in S),key=lambda x:len(gaps(S+[x]))))
    rng=random.Random(741)
    books=texts()
    lines=[];tags=[]
    for (name,B),f,A in product(DECKS.items(),(1,3),(27,30,37)):
        bundle=[]
        for i,n in enumerate(plants.LENS['c'+str(f)]):
            lang=int(A>=30 and i%2==1)
            alpha=ALPH[lang]
            while True:
                p=excerpt(books[lang],n,rng)
                if p[1]!=' ' and p[0]!=p[1]:break
            factor=S[i]*42%83
            slots=[2*factor*j%83 for j in range(A)]
            ds=[factor*x%83 for x in (1,-1,3,-3,5,-5,7,-7)]
            assert all((x-d)%83 not in slots for x in slots for d in ds)
            tail=slots[3:];rng.shuffle(tail)
            assign={' ':0,p[0]:slots[1],p[1]:slots[2]}
            assign.update(zip([x for x in alpha if x not in assign],tail))
            live=B[:];c=[];j=0;u=0
            for x in p:
                r=assign[x]
                c.append(live[r])
                assert (B.index(c[-1])-u)%83==r
                if x==' ':j+=1
                d=ds[j%8]
                live=live[d:]+live[:d]
                u=(u+d)%83
            bundle.append(c)
            assert j>=8
        assert [B.index(c[0]) for c in bundle]==S
        assert bundle[0][1]==bundle[1][0]
        for d in range(1,83):
            forced=set(S)|{(B.index(bundle[0][1])-d)%83}
            assert forced & {(x+d)%83 for x in forced}
        lines.append(query(B,A,bundle))
        tags.append([name,f,A])
    a,b,t=compare(lines)
    print(S,len(gaps(S)),t)
    for r in a+b:
        if isinstance(r,dict):continue
        assert r[-3]>0 and r[-2]==0 and all(y[0]>0 for y in r[:-4])
    (OUT/'conflict.json').write_text(json.dumps(dict(S=S,differences=len(gaps(S)),tags=tags,event=a,words=b,times=t))+'\n')


if __name__=='__main__':
    main()
    reset_overlap()
