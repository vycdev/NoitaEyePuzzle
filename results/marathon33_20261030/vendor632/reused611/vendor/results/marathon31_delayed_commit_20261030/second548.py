"""Independent inverse-location encoder: move label positions, not deck values."""
def inv(p):
    q=[0]*len(p)
    for i,v in enumerate(p):q[v]=i
    return q
def codec(k,seq,decode=False,start=None):
    N=k['N'];m=N//2;state=start or dict(D=k['D'],q=[-1]*k['d'])
    positions=inv(state['D']);history=state['q'][:];out=[]
    inverse_actions=[inv(p) for p in k['actions']];blank=inv(k['S'])
    for value in seq:
        offset=sum(x+1 for x in history if x>=0)%m if k['pipeline'] else 0
        if decode:
            site=positions[value];assert site%2==0
            a=(site//2-offset)%m;assert a<k['A'];out.append(a)
        else:
            a=value;site=2*((a+offset)%m);out.append(positions.index(site))
        oldest=history.pop(0);history.append(a)
        move=blank if oldest<0 else inverse_actions[oldest]
        positions=[move[p] for p in positions]
    return out
def verify(q):
    if q['id']=='K0':
        from physical import verify as inherited
        return inherited(q)
    k=q['key'];chars=0
    for p,s in zip(q['pt'],q['S']):
        assert codec(k,p)==s and codec(k,s,True)==p
        chars+=len(p)
    return chars
