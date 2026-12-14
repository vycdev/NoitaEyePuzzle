"""Minimum span of a gapped repetition pattern. Two independent algorithms."""
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from time import monotonic
from subprocess import check_output
import json
from weave import OUT, ARMS, WORDS, panels, rng, templates, pattern, edges, route, separate, check_hit


def shortest(q,v,exact):
    n,m=len(q),len(v)
    # Choose one ordered tuple per repeated token. A tuple is legal
    # precisely when its offsets p-i form a nondecreasing subsequence.
    index=defaultdict(list)
    for i,x in enumerate(v,1):
        index[x].append(i)
    slots={x:[i for i,y in enumerate(q) if y==x] for x,c in Counter(q).items() if c>1}
    options={}
    for x,ii in slots.items():
        opts=[]
        for r,js in index.items():
            for jj in combinations(js,len(ii)):
                d=tuple(j-i for i,j in zip(ii,jj))
                if d[0]>=1 and d[-1]<=m-n+1 and tuple(sorted(d))==d:
                    opts.append((r,d))
        if not opts:
            return []
        options[x]=opts
    order=sorted(slots,key=lambda x:len(options[x]))
    links={}
    for a,x in enumerate(order):
        for y in order[a+1:]:
            flags=[]
            combined=sorted([(j,0,k) for k,j in enumerate(slots[x])]+[(j,1,k) for k,j in enumerate(slots[y])])
            for r,d in options[x]:
                mask=0
                for b,(s,e) in enumerate(options[y]):
                    if exact and r==s:
                        continue
                    u=[(d,e)[l][k] for j,l,k in combined]
                    if u==sorted(u):
                        mask|=1<<b
                flags.append(mask)
            links[x,y]=flags
    anchors=sorted(i for ii in slots.values() for i in ii)
    assert anchors[-1]==n-1
    best=[]
    pos=[None]*n
    def length():
        return best[-1]-best[0]+1 if best else m+1

    def complete():
        nonlocal best
        if pos[-1]-pos[anchors[0]]+1+anchors[0]>=length():
            return
        forbidden={v[pos[i]-1] for i in anchors}
        # For a fixed left bound, each singleton group can be filled
        # by any set of distinct available signs in its interval.
        for start in range(pos[anchors[0]]-anchors[0],max(0,pos[-1]-length()+1),-1):
            groups=[]
            for a,b in zip([-1]+anchors,anchors):
                if b-a>1:
                    groups.append((a+1,b,start if a==-1 else pos[a]+1,pos[b]))
            result=pos[:]
            if not exact:
                for a,b,lo,hi in groups:
                    result[a:b]=range(lo,lo+b-a)
                best=result
                return
            choices={}
            owner={}
            for a,b,lo,hi in groups:
                avail={v[i-1]:i for i in range(lo,hi) if v[i-1] not in forbidden}
                for j in range(a,b):
                    choices[j]=avail
            def take(j,seen):
                for r in choices[j]:
                    if r not in seen:
                        seen.add(r)
                        if r not in owner or take(owner[r],seen):
                            owner[r]=j
                            return True
                return False
            if all(take(j,set()) for j in sorted(choices,key=lambda j:len(choices[j]))):
                for r,j in owner.items():
                    result[j]=choices[j][r]
                for a,b,lo,hi in groups:
                    result[a:b]=sorted(result[a:b])
                best=result
                return
            if anchors[0]==0:
                return

    def visit(a,allowed,low,high):
        if a==len(order):
            complete()
            return
        x=order[a]
        mask=allowed[x]
        while mask:
            z=mask&-mask
            mask-=z
            k=z.bit_length()-1
            r,d=options[x][k]
            lo,hi=min(low,d[0]),max(high,d[-1])
            if n+hi-lo>=length():
                continue
            more={y:allowed[y]&links[x,y][k] for y in order[a+1:]}
            if all(more.values()):
                for j,f in zip(slots[x],d):
                    pos[j]=f+j
                visit(a+1,more,lo,hi)
    visit(0,{x:(1<<len(opts))-1 for x,opts in options.items()},m+1,0)
    return best


def check(jobs):
    cmd=''.join(' '.join(map(str,(len(v),len(q),int(exact),*q,*v)))+'\n' for q,v,exact in jobs)
    lines=check_output(['generated/work_W664/interruptions'],input=cmd,text=True).splitlines()
    assert len(lines)==len(jobs)
    for (q,v,exact),line in zip(jobs,lines):
        trials,*other=map(int,line.split())
        sol=shortest(q,v,exact)
        def span(s):
            if s:
                assert len(s)==len(q) and s==sorted(set(s)) and min(s)>=1 and max(s)<=len(v)
                e=edges([v[i-1] for i in s])
                assert edges(q)<=e and (not exact or edges(q)==e)
                return s[-1]-s[0]+1
        assert span(sol)==span(other),(q,v,exact,sol,other)
        yield sol,span(sol)


def controls():
    jobs=[]
    truth=[]
    for i in range(96):
        r=rng('interrupt',i)
        n=r.randrange(4,9)
        q=[r.randrange(5) for j in range(n-1)]
        q.append(r.choice(q))
        v=[r.randrange(7) for j in range(n+4)]
        exact=i%2
        if i%3==0:
            for j,x in zip(sorted(r.sample(range(n+4),n)),q):
                v[j]=x
        jobs.append((q,v,exact))
        def valid(idx):
            f=edges([v[j] for j in idx])
            return edges(q)==f if exact else edges(q)<=f
        truth.append(min((idx[-1]-idx[0]+1 for idx in combinations(range(n+4),n) if valid(idx)),default=None))
    for t,q,f in templates(WORDS):
        i,j=max(f)
        bad=list(q)
        bad[i]=40
        jobs.extend([(q,q,True),(q,bad,True),(q,(*q[:12],60,*q[12:]),True)])
        truth.extend([31,None,31 if pattern(jobs[-1][1][:-1])==q or pattern(jobs[-1][1][1:])==q else 32])
    assert [s for x,s in check(jobs)]==truth
    return len(jobs)


def main():
    start=monotonic()
    out=dict(controls=controls(),arms=[])
    print(out['controls'],flush=True)
    p=panels()
    for arm,(t,q,f) in zip(ARMS,templates(WORDS)):
        jobs=[(q,v[1:],exact) for v in p.values() for exact in (0,1)]
        results=[]
        for j,(idx,length) in enumerate(check(jobs)):
            n=list(p)[j//2]
            if idx:
                y=tuple(p[n][i] for i in idx)
                path=route(*arm[:2])
                a,b=separate(y,path)
                u,z=separate(t,path)
                assert edges(u+z)<=edges(a+b)
                if j%2:
                    check_hit(y,t,path,WORDS)
            results.append((n,j%2,length,idx))
        print(arm,[s for n,e,s,idx in results],monotonic()-start,flush=True)
        out['arms'].append(dict(arm=arm,solutions=results))
    out['menu']=sum(comb(len(v)-1,31) for v in p.values())
    out['seconds']=monotonic()-start
    (OUT/'interruptions.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
