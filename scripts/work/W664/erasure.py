"""Minimum erased cells via cover and class matching. Run after build.sh cover bound."""
import json
import math
import subprocess
from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import monotonic
from weave import OUT, TEXT, ARMS, WORDS, panels, windows, rng, edges, pattern, templates
from routes import bitpath, encode


def matching(t,w):
    # Shortest augmenting path assignment, unit zero-weight dummy edges.
    a,b=list(dict.fromkeys(t)),list(dict.fromkeys(w))
    size=max(len(a),len(b))
    cost=[[0]*(size+1) for _ in range(size+1)]
    for x,y in zip(t,w):
        cost[1+a.index(x)][1+b.index(y)]-=1
    u,v,m,prev=([0]*(size+1) for _ in range(4))
    for i in range(1,size+1):
        m[0]=i
        j=0
        unused=set(range(1,size+1))
        slack=[100]*(size+1)
        while m[j]:
            for k in unused:
                delta=cost[m[j]][k]-u[m[j]]-v[k]
                if delta<slack[k]:
                    slack[k],prev[k]=delta,j
            k=min(unused,key=slack.__getitem__)
            val=slack[k]
            for h in range(size+1):
                if h in unused:
                    slack[h]-=val
                else:
                    u[m[h]]+=val
                    v[h]-=val
            unused.remove(k)
            j=k
        while j:
            m[j]=m[prev[j]]
            j=prev[j]
    return [i for i,(x,y) in enumerate(zip(t,w)) if m[1+b.index(y)]!=1+a.index(x)]


def cover(t,w):
    g=[0]*len(t)
    for i,j in edges(t)^edges(w):
        g[i]|=1<<j
        g[j]|=1<<i

    @lru_cache(None)
    def visit(mask):
        best=-1
        highest=0
        for i,v in enumerate(g):
            if (mask>>i)&1:
                deg=bin(v&mask).count('1')
                if deg==1:
                    return 1+visit(mask&~v)
                if deg>highest:
                    highest,best=deg,i
        return 0 if best<0 else min(1+visit(mask^(1<<best)),highest+visit(mask&~g[best]))
    return visit((1<<len(t))-1)


def verify(t,w):
    lost=matching(t,w)
    assert len(lost)==cover(t,w)
    good=lambda seq:pattern(x for i,x in enumerate(seq) if i not in lost)
    assert good(t)==good(w)
    return lost


def fixed(rows):
    out=[]
    for arm,(t,_,_) in zip(ARMS,templates(WORDS)):
        sols=[(n,s,verify(t,w)) for n,s,w in rows]
        hist=Counter(len(sol) for n,s,sol in sols)
        out.append(dict(arm=arm,histogram=hist,closest=[row for row in sols if len(row[-1])==min(hist)]))
        for i in range(31):
            w=list(pattern(t))
            w[i]=31 if t.count(t[i])>1 else (w[0] if i else w[1])
            assert len(verify(t,w))==1
    return out


def run(tracks,m,ws,program='cover',threshold=None):
    cmd=f'{len(ws)} {m} {tracks[0]} {tracks[1]} '
    if threshold is not None:
        cmd+=str(threshold)+' '
    cmd+=' '.join(' '.join(map(str,w)) for w in ws)+'\n'
    result=subprocess.check_output(['generated/work_W664/'+program],input=cmd,text=True)
    stats=list(map(int,result.split()))
    if program=='cover':
        d,z,p,r,checks,skips=stats
        assert r==math.comb(sum(map(len,tracks)),len(tracks[0]))
        path=bitpath(p,len(ws[z]))
        lost=verify(encode(tracks,path,m),ws[z])
        assert len(lost)==d
        return dict(minimum=d,index=z,path=''.join(map(str,path)),erased=lost,
                    routes=r,covers=checks,skipped_paths=skips)
    return stats


def tiny(check_bound=False):
    for i in range(48):
        r=rng('damage',i)
        tracks=tuple(''.join(r.choices('ABC',k=r.randrange(2,6))) for _ in range(2))
        n=sum(map(len,tracks))
        m=i%3
        ws=[tuple(r.randrange(6) for _ in range(n)) for _ in range(4)]
        best=n
        for idx in combinations(range(n),len(tracks[0])):
            path=tuple(int(j not in idx) for j in range(n))
            t=encode(tracks,path,m)
            for w in ws:
                for k in range(best):
                    if any(pattern(t[j] for j in keep)==pattern(w[j] for j in keep)
                           for keep in combinations(range(n),n-k)):
                        best=k
                        break
        assert run(tracks,m,ws)['minimum']==best
        if check_bound:
            assert run(tracks,m,ws,'bound',best)[0]==0
            assert run(tracks,m,ws,'bound',best+1)[0]>0
    return 48


def main():
    start=monotonic()
    rows=list(windows(panels()))
    out=dict(controls=tiny(),fixed=fixed(rows),free=[])
    print([(min(x['histogram']),len(x['closest'])) for x in out['fixed']],monotonic()-start,flush=True)
    for m in range(3):
        ans=run(TEXT,m,[w for n,s,w in rows])
        ans['site']=rows[ans['index']][:2]
        print(m,ans,monotonic()-start,flush=True)
        out['free'].append(ans)
    out['seconds']=monotonic()-start
    (OUT/'damage.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
