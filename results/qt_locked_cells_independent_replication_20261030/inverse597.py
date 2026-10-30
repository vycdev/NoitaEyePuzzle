"""Independent inverse-location state and exact decode; no producer codec import."""
def inv(p):
    out=[0]*len(p)
    for i,x in enumerate(p):out[x]=i
    assert sorted(p)==list(range(len(p)))
    return out

def codec(k, seq, decode=False, capture=False):
    pos=inv(k['deck']); actions=[inv(a) for a in k['actions']]; blank=inv(k['S'])
    queue=[None]*k['d']; history=[]; last=None; output=[]; trace=[]
    for v in seq:
        A=len(k['read']);kind=k['kind']
        shift=0 if kind=='K0' else sum(history) if kind=='LF4' else sum(x+1 for x in queue if x is not None)
        sites=[k['read'][(shift-a if kind=='LF4' else shift+a)%A] for a in range(A)]
        guard=last is not None and k['guard'] and pos[last] in sites
        index=sites.index(pos[last]) if guard else -1
        if guard:sites[index]=k['spare']
        a=sites.index(pos[v]) if decode else v
        c=v if decode else pos.index(sites[a]); output.append(a if decode else c)
        old=queue.pop(0) if kind=='QT' else a
        action=blank if old is None else actions[old];pos=[action[p] for p in pos]
        if kind=='QT':queue.append(a)
        if kind=='LF4':history=(history+[a])[-3:]
        last=c
        if capture:trace.append((c,a,guard,index==a,inv(pos),queue[:],history[:]))
    return output,trace
