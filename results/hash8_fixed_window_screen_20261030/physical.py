"""Independent supplied-key arithmetic and inverse-location replay."""
def inverse(p):
    assert sorted(p)==list(range(len(p)))
    z=[0]*len(p)
    for i,v in enumerate(p):z[v]=i
    return z

def codec(k,seq,decode=False):
    if k['id']=='K0':
        pos=inverse(k['deck']); inv=[inverse(p) for p in k['actions']];out=[];last=None
        spare=min(set(range(83))-set(k['read']))
        for v in seq:
            effective=pos[:]
            if last is not None and pos[last] in k['read']:
                other=pos.index(spare);effective[last],effective[other]=effective[other],effective[last]
            if decode:a=k['read'].index(effective[v]);c=v;out.append(a)
            else:a=v;c=effective.index(k['read'][a]);out.append(c)
            assert c!=last
            pos=[inv[a][x] for x in pos];last=c
        return out
    id=k['id'];A=k['A'];D=k['D'];inv=inverse(D);x=k['x'];u=k['u'];v=k['v'];state=k['x32'];last=-1;history=[];out=[]
    for value in seq:
        if id=='SUM83':bank=[(x+d)%83 for d in k['step']]
        elif id=='AFF83':bank=[(u*a+v)%83 for a in range(A)]
        elif id=='TAB83':bank=k['T'][x][:]
        elif id=='HASH8':
            h=0
            for a in history:h=(31*h+a+1)%83
            bank=[(h+2*a)%83 for a in range(A)]
            if last in bank:bank[bank.index(last)]=next(z for z in range(83) if z not in bank)
        elif id=='LCG82':
            raw=[(a+state//65536)%82 for a in range(A)]
            bank=[j+int(last>=0 and j>=last) for j in raw]
        else:raise AssertionError(id)
        assert len(set(bank))==A and last not in bank
        if decode:c=inv[value];a=bank.index(c);out.append(a)
        else:a=value;c=bank[a];out.append(D[c])
        if id in ('SUM83','TAB83'):x=c
        if id=='AFF83':v=(v+u*k['beta'][a])%83;u=u*k['alpha'][a]%83
        if id=='HASH8':history=(history+[a])[-k.get('window',8):]
        if id=='LCG82':state=(1664525*state+1013904223+a)%2**32
        last=c
    return out

def verify(q):
    k=q['key'];chars=0
    if k['id']=='K0':
        for a,tape in enumerate(k['tapes']):
            p=list(range(83))
            for x,y in tape:p[x],p[y]=p[y],p[x]
            assert k['actions'][a]==[k['S'][z] for z in p]
    for p,s in zip(q['pt'],q['S']):
        assert codec(k,p)==s and codec(k,s,True)==p
        chars+=len(p)
    return chars

def survival(a,b):
    """Independent equality-kernel oracle: pairwise prior-position comparisons."""
    for j in range(min(len(a),len(b))):
        if any((a[i]==a[j])!=(b[i]==b[j]) for i in range(j)):return j
    return min(len(a),len(b))
