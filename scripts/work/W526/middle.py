"""Sharp bounds for damaged middle cells with both anchor words intact."""
from itertools import combinations
import json,time
import screen,replay,reorder

def contexts(w):
    rows={}
    for path in reorder.forward(w):
        a,b=path[-1][0]+1,path[0][1]
        stem=tuple(w[i] for i,j in path)
        for v in set(w[a:b-13])-set(stem):
            u=w.index(v,a)
            # Later T of the same rank gives a subset of the options.
            key=(stem+(v,),tuple(w[u+1:b]))
            rows[key]=(path,u)
    return rows

def upper(x,w):
    # Longest chain of true heading predictions with nondecreasing slack.
    # Free slots S,U,Y all get credit here.
    import bisect
    ends=[]
    for i,c in enumerate(screen.MID):
        if c in screen.HEAD:
            v=x[screen.HEAD.index(c)]
            for j in range(len(w)-13+i,i-1,-1):
                if w[j]==v:
                    k=bisect.bisect_right(ends,j-i)
                    if k==len(ends):
                        ends.append(j-i)
                    else:
                        ends[k]=j-i
    return 5+len(ends)

def find(x,w,t,target):
    # Forward branch on retained cells, skipping a damaged slot at its
    # earliest position. A later choice of the same rank cannot help.
    bind=dict(zip(t,x))
    def visit(i,start,need):
        if need>13-i:
            return None
        if not need:
            return [(start+j,False) for j in range(13-i)]
        c=t[8+i]
        if c in bind:
            v=bind[c]
            if v in w[start:len(w)-12+i]:
                j=w.index(v,start)
                res=visit(i+1,j+1,need-1)
                if res is not None:
                    return [(j,True)]+res
        else:
            tried=set(bind.values())
            for j in range(start,len(w)-12+i):
                v=w[j]
                if v in tried:
                    continue
                tried.add(v)
                bind[c]=v
                res=visit(i+1,j+1,need-1)
                del bind[c]
                if res is not None:
                    return [(j,True)]+res
        res=visit(i+1,start+1,need)
        if res is not None:
            return [(start,False)]+res
    return visit(0,0,target)

def replay_bound(x,w,t,goal):
    # Independent impossibility check for retaining goal cells. Enumerate
    # subsets of heading-bound predictions by every admissible occurrence.
    known={i:x[t[:8].index(c)] for i,c in enumerate(t[8:21]) if c in t[:8]}
    free=sorted(set(range(13))-set(known))
    assert len(free)==5
    def allowed(indices):
        deadline=len(w)-13
        for i in reversed(indices):
            try:
                j=next(
                    j for j in range(deadline+i,i-1,-1) if w[j]==known[i])
            except StopIteration:
                return False
            deadline=j-i
        return True
    candidates=[i for i in known if known[i] in w[i:i+len(w)-12]]
    for n in range(max(0,goal-5),min(goal,len(candidates))+1):
        for fixed in combinations(candidates,n):
            if not allowed(fixed):
                continue
            for extra in combinations(free,goal-n):
                # Search retained positions right to left by their pairwise
                # equalities against all already occupied slots.
                seq=sorted(fixed+extra)
                def rec(h,delay,done):
                    if h<0:
                        return True
                    i=seq[h]
                    for j in range(delay+i,i-1,-1):
                        if i in known:
                            if w[j]!=known[i]:
                                continue
                        elif w[j] in x:
                            continue
                        if all((t[8+i]==t[8+k])==(w[j]==w[p]) for k,p in done):
                            if rec(h-1,j-i,done+[(i,j)]):
                                return True
                    return False
                if rec(len(seq)-1,len(w)-13,[]):
                    return True
    return False

def solve(w,mode):
    t=screen.tokens(mode)
    pat=replay.phrases(screen.MID)[screen.MODES.index(mode)]
    rows=contexts(w)
    items=sorted(((upper(x,y),x,y) for x,y in rows),reverse=True)
    if not items:
        return None
    for goal in range(items[0][0],-1,-1):
        for bound,x,y in items:
            if bound<goal:
                break
            ans=find(x,y,t,goal)
            if ans is not None:
                path,u=rows[x,y]
                ix=[i for i,j in path]+[u]+[u+1+j for j,keep in ans]+[j for i,j in path]
                mask=[True]*8+[keep for j,keep in ans]+[True]*7
                assert len(ix)==28 and ix==sorted(set(ix)) and sum(mask)==goal+15
                assert replay.sig([w[i] for i,b in zip(ix,mask) if b])==replay.sig([c for b,c in zip(mask,pat) if b])
                assert replay_bound(x,y,pat,goal)
                assert not any(replay_bound(h,g,pat,goal+1) for h,g in rows)
                return dict(upper=items[0][0],contexts=len(rows),kept=goal,
                            body=[i+1 for i in ix],retain=[i for i in range(13) if mask[8+i]])
    raise AssertionError

def main():
    start=time.monotonic()
    report={}
    for mode,t in zip(screen.MODES,replay.phrases(screen.MID)):
        w=replay.sig(t)
        assert solve(w,mode)['kept']==13
        w[9]=82
        assert solve(w,mode)['kept']==12
        for k,b in replay.read().items():
            d=solve(b[1:],mode)
            report[k+mode]=d
            print(k,mode,d and (d['contexts'],d['upper'],d['kept']),flush=True)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (screen.OUT/'middle.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()
