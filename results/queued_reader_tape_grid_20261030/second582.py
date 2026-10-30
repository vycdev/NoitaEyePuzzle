"""Independent inverse-location encoder. No first-encoder calls."""
def inverse(p):
    assert sorted(p)==list(range(len(p)))
    q=[0]*len(p)
    for i,v in enumerate(p):q[v]=i
    return q
def codec(k,seq,decode=False,start=None):
    n=len(k['deck']);A=len(k['read']);inv=[inverse(u) for u in k['actions']];sinv=inverse(k['S'])
    pos=inverse(k['deck'] if start is None else start['D'])
    q=[None]*k['d'] if start is None else [None if x<0 else x for x in start['q']]
    history=[] if start is None else start.get('h',[])[:]
    last=None if start is None or start['last']<0 else start['last'];out=[];guards=selected=0
    for value in seq:
        kind=k['kind']
        shift=0 if kind=='K0' else sum(history) if kind=='LF4' else sum(x+1 for x in q if x is not None)
        mapping=[]
        for a in range(A):
            site=2*((a+shift)%(n//2)) if kind=='RAIL' else k['read'][(shift-a if kind=='LF4' else a+shift)%A]
            if k['guard'] and last is not None and pos[last]==site:
                site=k['spare'];guards+=1
            mapping.append(site)
        if decode:a=mapping.index(pos[value]);c=value;out.append(a)
        else:a=value;c=pos.index(mapping[a]);out.append(c)
        selected+=int(k['guard'] and mapping[a]==k['spare'])
        old=a if kind in ('K0','LF4') else q.pop(0)
        move=sinv if old is None else inv[old]
        pos=[move[p] for p in pos]
        if k['d']:q.append(a)
        if kind=='LF4':history=(history+[a])[-3:]
        last=c
    return dict(out=out,guards=guards,selected_guards=selected)
def verify(q):
    k=q['key'];n=len(k['deck'])
    if k['kind']!='RAIL':
        for tape,action in zip(k['tapes'],k['actions']):
            p=list(range(n))
            for x,y in tape:p[x],p[y]=p[y],p[x]
            assert action==[k['S'][i] for i in p]
    guards=selected=0
    for p,s in zip(q['pt'],q['S']):
        z=codec(k,p);assert z['out']==s and codec(k,s,True)['out']==p
        guards+=z['guards'];selected+=z['selected_guards']
    assert guards==q['guards'] and selected==q['selected_guards']
    return sum(map(len,q['pt']))
