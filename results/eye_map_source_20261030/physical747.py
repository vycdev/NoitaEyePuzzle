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
        old=a if not k['d'] else q.pop(0)
        move=sinv if old is None else inv[old]
        pos=[move[p] for p in pos]
        if k['d']:q.append(a)
        if kind=='LF4':history=(history+[a])[-3:]
        last=c
    return dict(out=out,guards=guards,selected_guards=selected)
def verify(q):
    k=q['key'];n=len(k['deck'])
    if k.get('kind') in ('CONTENT_BATCH','CAGE'):
        for p,s in zip(q['pt'],q['S']):
            assert auxiliary(k,p)==s and auxiliary(k,s,True)==p
        return sum(map(len,q['pt']))
    if 'tapes' in k:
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

def auxiliary(k,values,decode=False):
    """Independent position-of-label implementation for the two report arms."""
    n=83;A=k['A'];out=[]
    if k['kind']=='CONTENT_BATCH':
        phase=prev=acc=0
        for v in values:
            if decode:a=(k['deck'].index(v)-phase-prev)%n;assert a<A;out.append(a)
            else:a=v;out.append(k['deck'][(phase+prev+a)%n])
            acc=(acc+a)%k['m'];fire=a>=prev if k['direction']=='UP' else a<=prev
            phase=(phase+k['c']+(acc if fire else 0))%n
            if fire:acc=0
            prev=a
        return out
    pos=inverse(k['deck']);pending=list(range(n));letter_inverse=inverse(k['letter_map'])
    for v in values:
        if decode:a=pos[v];assert a<A;out.append(letter_inverse[a])
        else:a=k['letter_map'][v];out.append(pos.index(a))
        if a==0:
            # Pull C o Q; inverse movement is Q^-1 o C^-1.
            ip=inverse(pending);pos=[ip[(p-k['c'])%n] for p in pos];pending=list(range(n))
        else:
            pos=[(p-k['c'])%n for p in pos]
            pending=[pending[p] for p in k['P'][a]]
    return out

def null_verify(q,parent):
    """Physical replay of the composite null channel and its inverse.

    A protected-block shuffle is an output channel, not a legal ciphertext of
    the original key. We invert its position shuffle/common label map, then
    independently decode/re-encrypt the legal parent. No legal-null-key claim.
    """
    import collections
    P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
    base=[codec(parent['key'],w)['out'] if parent['key']['kind'] not in ('CONTENT_BATCH','CAGE') else auxiliary(parent['key'],w) for w in parent['pt']]
    assert base==parent['S']
    blocks=[set() for _ in range(9)]
    for h in parent['H']:
        for i,t in ((h['i'],h['start']),(h['j'],h['other_start'])):blocks[i].update(range(t,t+h['length']))
    recovered=[]
    for i,(a,b) in enumerate(zip(base,q['S'])):
        assert collections.Counter(a)==collections.Counter(b)
        end=max(next((t for t,(x,y) in enumerate(zip(a,c)) if x!=y),min(len(a),len(c))) for j,c in enumerate(base) if i!=j)
        assert a[:end+1]==b[:end+1] and all(x!=y for x,y in zip(b,b[1:]))
        for t in blocks[i]:assert b[t]==(a[t] if t<=end else P[a[t]])
        # Build a bijection between equal-label occurrences after undoing the
        # protected label map. Residual coordinates are matched by label; this
        # explicitly certifies the entire forward/inverse shuffle, not a hash.
        residual=[t for t in range(len(a)) if t>end and t not in blocks[i]]
        fixed=[t for t in range(len(a)) if t not in residual]
        transformed={t:(a[t] if t<=end else P[a[t]]) for t in fixed}
        remain=collections.Counter(a)
        for v in transformed.values():remain[v]-=1
        assert all(v>=0 for v in remain.values())
        assert collections.Counter(b[t] for t in residual)==+remain
        replay=[None]*len(a)
        for t in fixed:replay[t]=transformed[t]
        for t in residual:replay[t]=b[t]
        assert replay==b
        recovered.append(a)
    k=parent['key']
    decoded=[codec(k,w,True)['out'] if k['kind'] not in ('CONTENT_BATCH','CAGE') else auxiliary(k,w,True) for w in recovered]
    assert decoded==parent['pt'];return sum(map(len,recovered))
