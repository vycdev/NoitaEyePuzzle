from prepare557 import O,read,eyes,tags,V
from itertools import product
from time import perf_counter
def parts(n,u=()):
    if len(u)==n:
        yield u
    else:
        for i in range(min(3,max(u,default=-1)+2)):
            yield from parts(n,u+(i,))
def canon(q):
    return [q.index(t) for t in q]
def test(ws,a,q):
    # Rewind to cover every earlier adjacent copy of the first letter.
    z=''.join(ws)
    ix=[i for i,w in enumerate(ws) for _ in w]
    b=a
    while b and z[b-1]==z[b]:b-=1
    i,j=ix[b],ix[a+len(q)-1]+1
    sub=ws[i:j]
    off=a-ix.index(i)
    print(sub,off,z[a:a+len(q)],q)
    target=canon(q)
    def works(classes):
        return canon(list(tags(sub,classes))[off:off+len(q)])==target
    good=sum(works(u) for u in parts(len(sub)))
    votes=0;alt=0
    for tup in product(range(3),repeat=len(sub)):
        seq=[];prev=None;run=0
        for c,w in zip(tup,sub):
            for x in w:
                token=x if x in V else (x,c)
                run=run+1 if token==prev else 0
                prev=token
                seq.append((token,run%2))
        seq=seq[off:off+len(q)]
        if all((q[k]==q[h])==(seq[k]==seq[h]) for k in range(len(q)) for h in range(k)):
            votes+=1
            alt+=6 if len(set(tup))==1 else 3
    assert alt==18*good
    def policy(w,m,n):
        b=any(x in 'AOU' for x in w)
        f=any(x in 'ÄÖY' for x in w)
        return (m if b else n) if b==f else (1 if b else 2)
    fixed=sum(works([policy(w,m,n) for w in sub]) for m,n in product(range(3),repeat=2))
    return len(sub),sum(1 for _ in parts(len(sub))),good,votes,fixed

def main():
    start=perf_counter()
    runs=read();_,ys=eyes()
    hits=set()
    for line in (O/'free.tsv').read_text().splitlines()[1:]:
        leg,p,i,l,total,count,*_=map(int,line.split())
        if leg!=-1 or not count:continue
        q=ys[p][i:i+l]
        eq=[(j,k) for k in range(l) for j in range(k) if q[j]==q[k]]
        n=0
        for r,ws in enumerate(runs):
            s=''.join(ws)
            v=[(x,m if x in V else 0) for (x,c),m in tags(ws)]
            for a in range(len(s)-l+1):
                if any(v[a+j]!=v[a+k] for j,k in eq):continue
                if any(v[a+j]==v[a+k] and q[j]!=q[k] for k in range(l) if s[a+k] in V for j in range(k)):continue
                hits.add((p,i,r,a));n+=1
        assert n==count
    with (O/'resolve.tsv').open('w') as f:
        print('panel start runo offset length words partitions compatible ternary fixed9',file=f)
        for p,i,r,a in sorted(hits):
            l=25
            while True:
                print(p,i,r+1,a,l,*test(runs[r],a,ys[p][i:i+l]),file=f)
                l+=1
                if (p,i+l-25,r,a+l-25) not in hits:break
    print(perf_counter()-start)
if __name__=='__main__':main()
