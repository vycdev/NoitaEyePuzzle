"""Sharp bounds for unrestricted plaintext partitions under the required ties."""
from replay import *
from itertools import combinations, product, chain

def partition(x):
    if not x:
        yield []
        return
    for blocks in partition(x[1:]):
        yield [[x[0]]]+blocks
        for i,b in enumerate(blocks):
            yield blocks[:i]+[[x[0]]+b]+blocks[i+1:]

def components(g,ties):
    nodes=[[i,i+28] for i in ties]+[[j] for j in range(len(g)) if j not in ties and j-28 not in ties]
    remaining=list(nodes)
    while remaining:
        group=[remaining.pop()]
        for a in group:
            for b in remaining.copy():
                if any(g[x]==g[y] for x,y in product(a,b)):
                    group.append(b)
                    remaining.remove(b)
        yield group

def bound(g,ties):
    comps=list(components(g,ties))
    best=lower=0
    example=[None]*len(g)
    for nodes in comps:
        cells=list(chain(*nodes))
        lower+=sum(g[i]!=g[j] for a in nodes for i,j in combinations(a,2))
        for a,b in combinations(nodes,2):
            n=sum(g[i]==g[j] for i,j in product(a,b))
            lower+=min(n,len(a)*len(b)-n)
        choices=[]
        for blocks in partition(nodes):
            tab={i:k for k,block in enumerate(blocks) for node in block for i in node}
            d=sum((tab[i]==tab[j])!=(g[i]==g[j]) for i,j in combinations(cells,2))
            choices.append((d,tab))
        loss,tab=min(choices,key=lambda pair:pair[0])
        best+=loss
        for i in cells: example[i]=min(j for j in cells if tab[j]==tab[i])
    assert best==lower
    assert best==sum((example[i]==example[j])!=(g[i]==g[j]) for i,j in combinations(range(len(g)),2))
    assert all(example[i]==example[i+28] for i in ties)
    classes=[sorted(chain(*nodes)) for nodes in comps]
    # Independent closure by repeated propagation of the smallest class ID.
    labels=list(range(len(g)))
    for _ in g:
        for i,j in combinations(range(len(g)),2):
            if g[i]==g[j] or i in ties and j==i+28:
                labels[i]=labels[j]=min(labels[i],labels[j])
    assert all(labels[i]==min(group) for group in classes for i in group)
    return dict(minimum=best,example=example,classes=len(classes),nontrivial=sorted(x for x in classes if len(x)>1))

def edits(s,info):
    dist=0
    for group in info['nontrivial']:
        n=len(group)
        majority=max(Counter(s[i] for i in group).values())
        assert majority==max(k for k in range(1,n+1) if any(
                    len({s[i] for i in sub})==1 for sub in combinations(group,k)))
        dist+=n-majority
    return dist

if __name__=='__main__':
    start=time.monotonic()
    g=eye()
    out={name:bound(g,ties) for name,ties in [('six',T),('nine',range(9))]}
    for lang in BOOKS:
        groups=independent(lang)
        for mode in range(2):
            d=[]
            recount(groups,mode,g,d)
            for record in d:
                r=record['runo']
                p=record['start']
                s=tape(groups[r-1],mode)[0][p:p+37]
                out[f'{lang}-{mode}-{r}']=[edits(s,out[k]) for k in ('six','nine')]
    print(out)
    save('bounds.json',dict(out,seconds=time.monotonic()-start))
