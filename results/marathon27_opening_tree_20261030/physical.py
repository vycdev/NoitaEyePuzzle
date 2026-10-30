"""Independent inverse-location machine including public indicator releases."""
from physical_base import inverse

def codec(k,seq,events,decode=False):
    n=len(k['deck']);read=k['read'];spare=min(set(range(n))-set(read))
    pos=inverse(k['deck']);invU=[inverse(u) for u in k['actions']]
    last=None;out=[];guards=0
    for t,v in enumerate(seq):
        for e in events:
            if e['at']==t:
                p=e['P'];assert sorted(p)==list(range(n))
                updated=[None]*n
                for c,site in enumerate(pos):updated[p[c]]=site
                pos=updated
        effective=pos[:]
        if last is not None and pos[last] in read:
            other=pos.index(spare);effective[last],effective[other]=effective[other],effective[last];guards+=1
        if decode:
            assert effective[v] in read
            a=read.index(effective[v]);c=v;out.append(a)
        else:
            a=v;c=effective.index(read[a]);out.append(c)
        assert c!=last
        pos=[invU[a][site] for site in pos];last=c
    return dict(out=out,guards=guards)

def verify(q):
    k=q['key'];n=len(k['deck']);assert sorted(k['deck'])==list(range(n))
    assert k['id']=='K0' and len(set(k['read']))==len(k['read'])<n
    for a,tape in enumerate(k['tapes']):
        labels=list(range(n))
        for x,y in tape:labels[x],labels[y]=labels[y],labels[x]
        assert k['actions'][a]==[k['S'][site] for site in labels]
        assert sorted(k['actions'][a])==list(range(n))
    chars=0
    for p,c,e,tr in zip(q['pt'],q['S'],q['events'],q['trace']):
        d=codec(k,c,e,True);z=codec(k,p,e)
        assert d['out']==p and z['out']==c and d['guards']==z['guards']==tr['guards']
        chars+=len(p)
    return chars
