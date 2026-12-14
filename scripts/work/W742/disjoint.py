"""Simultaneous assignment by conflicting proposals, for excerpts with absent names."""
from common import check,domains
from assign import solve,pop
from branch import fill


def decide(p,s,lim):
    code,opts=domains(p,s)
    assert (code,opts)==domains(p,s,True)
    if code<3:return code,None
    n,A=p.n,p.A
    unseen=sorted(set(range(A))-set(s))
    if not unseen:return solve(p,s,lim)
    own=[0]*A
    req=[[] for _ in own];arcs=[[] for _ in own]
    for x,a,b,q in p.events(s):
        own[x]|=1<<b
        req[x].append((a,b,q))
        z=sum(1<<((a+j)%n) for j in range((b-a)%n))
        arcs[x].append((z,q))
    free=((1<<n)-1)^sum(own)
    max_extra=pop(free)-len(unseen)
    active=sorted(set(s))
    available=[free]*A
    def propose(i):
        return fill(n,req[i],arcs[i],own[i],available[i],opts[i])
    initial=[0]*A
    for i in active:
        initial[i]=propose(i)
        if initial[i] is None:raise AssertionError
    def dfs(proposals):
        lim.visit()
        if sum(map(pop,proposals))>max_extra:return None
        # Branch only on contested free entries. A feasible assignment
        # excludes each such entry from at least one of its claimants.
        seen=0;bad=0
        for i in active:
            bad|=seen&proposals[i]
            seen|=proposals[i]
        if not bad:return proposals
        branch=None
        while bad:
            z=bad&-bad;bad-=z
            claims=[i for i in active if z&proposals[i]]
            trials=[]
            for i in claims:
                before=available[i]
                available[i]^=z
                alt=propose(i)
                available[i]=before
                if alt is None:continue
                trials.append((pop(alt)-pop(proposals[i]),pop(alt&seen),i,alt))
            if len(trials)+1<len(claims):return None
            if len(trials)<len(claims):
                branch=z,[trials[0]];break
            trials.sort()
            if branch is None:branch=z,trials[:2]
        z,trials=branch
        for _,_,i,alt in trials:
            new=proposals.copy();new[i]=alt
            available[i]^=z
            res=dfs(new)
            available[i]^=z
            if res is not None:return res
        return None
    outcome=dfs(initial)
    if outcome is None:return 3,None
    book=[None]*n
    for i in active:
        for j in range(n):
            if (own[i]|outcome[i])>>j&1:book[j]=i
    for k,j in enumerate(j for j,x in enumerate(book) if x is None):
        book[j]=unseen[k%len(unseen)]
    check(p,s,book)
    return 4,book
