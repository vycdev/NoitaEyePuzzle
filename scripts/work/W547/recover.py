"""Refine skip witnesses by all-pairs arc consistency with exact branching."""
from base import *
from free import joined
from time import perf_counter
import subprocess

def find(x,y,b,exact,reverse):
    # Domains are absolute source positions. Eliminate values without
    # pairwise support, then branch if the componentwise minima disagree.
    n=len(y)
    if b<0:return None
    d=[set(range(i,i+b+1)) for i in range(n)]
    d[0]={0}
    groups=defaultdict(list)
    for i,c in enumerate(y):groups[c].append(i)
    def search(d):
        while True:
            changed=False
            for i in range(1,n):
                if min(d[i])<=min(d[i-1]):
                    d[i]={v for v in d[i] if v>min(d[i-1])}
                    if not d[i]:return None
                    changed=True
            for i in range(n-2,-1,-1):
                if max(d[i])>=max(d[i+1]):
                    d[i]={v for v in d[i] if v<max(d[i+1])}
                    if not d[i]:return None
                    changed=True
            reserved={}
            for c,group in groups.items():
                values=set.intersection(*[{x[v] for v in d[i]} for i in group])
                if not values:return None
                if exact and len(values)==1:
                    w=next(iter(values))
                    if w in reserved:return None
                    reserved[w]=c
                for i in group:
                    new={v for v in d[i] if x[v] in values}
                    if new!=d[i]:d[i]=new;changed=True
            if exact:
                for i in range(n):
                    new={v for v in d[i] if reserved.get(x[v],y[i])==y[i]}
                    if not new:return None
                    if new!=d[i]:d[i]=new;changed=True
            if not changed:break
        path=list(map(max if reverse else min,d))
        words=[x[t] for t in path]
        if (canon(words)==canon(y) if exact else ties(y)<=ties(words)):return path
        i=min((i for i in range(n) if len(d[i])>1),key=lambda i:(-len(groups[y[i]]),len(d[i])))
        for t in sorted(d[i],reverse=reverse):
            child=d.copy();child[i]={t}
            ans=search(child)
            if ans is not None:return ans
        return None
    return search(d)

def main():
    start=perf_counter()
    _,panels,wins=inputs()
    rows=json.loads((O/'omit.json').read_text())['stats']
    targets=[n for row in rows for n in row['hits']]
    data=(D/'free.in').read_text().splitlines()
    data.insert(36,' '.join(map(str,targets)))
    lines=subprocess.check_output([D/'recover'],input='\n'.join(data)+'\n',text=True).splitlines()
    hitlist=[tuple(map(int,line.split())) for line in lines]
    assert Counter((z,w) for z,w,*_ in hitlist)==Counter({(d['index'],w):n for d in rows for w,n in enumerate(d['hits']) if n})
    sources=[books(),joined()]
    resolved=[]
    for z,w,r,a,b in hitlist:
        run=sources[z//4%2][LANG[z//8]][r-1]
        p,j,lo,shape,scopes=wins[w]
        y=panels[p][lo:lo+sum(shape)]
        words=[word for line in run for word in line[::1-2*(z//2%2)]][a:a+len(y)+26]
        B=len(words)-len(y)
        one,two=codes(words,1),codes(words,2)
        assert find(one,y,b-1,False,True) is None
        seq=find(one,y,b,False,False)
        assert seq and seq[-1]==len(y)-1+b and seq[0]==0
        assert all(i<j for i,j in zip(seq,seq[1:]))
        matches=[find(tape,y,B,True,False) for tape in (one,two)]
        print(z,w,r,a,b,[bool(m) for m in matches],flush=True)
        resolved.append(dict(z=z,w=w,r=r,a=a,b=b,path=seq,exact=matches))
    save('recover.json',dict(rows=resolved,seconds=perf_counter()-start))
if __name__=='__main__':main()
