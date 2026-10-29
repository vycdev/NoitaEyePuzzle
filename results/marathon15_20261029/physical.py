"""Independent label-location scatter simulator; no encoder imports."""
def physical(k,seq,decode=True,trace=False):
    pos=[0]*83
    for site,label in enumerate(k['deck']):pos[label]=site
    inverses=[]
    for U in k['actions']:
        inv=[0]*83
        for destination,origin in enumerate(U):inv[origin]=destination
        inverses.append(inv)
    out=[];states=[]
    for t,v in enumerate(seq):
        a=k['read'].index(pos[v]) if decode else v
        c=pos.index(k['read'][a]);out.append(a if decode else c)
        if trace:states.append(dict(t=t,a=a,c=c,deck=[pos.index(p) for p in range(83)]))
        pos=[inverses[a][p] for p in pos]
    return out,states
def legal(k):
    assert sorted(k['deck'])==list(range(83));assert len(set(k['read']))==len(k['read'])
    for a,U in enumerate(k['actions']):
        assert sorted(U)==list(range(83));assert k['read'][a] not in [U[p] for p in k['read']]
    return True
def block_witnesses(q):
    # Every maximal exact shared source span of length >=8, every body/offset.
    count=chars=0
    for i,a in enumerate(q['pt']):
        for j in range(i+1,len(q['pt'])):
            b=q['pt'][j];starts={}
            for v in range(len(b)-7):starts.setdefault(tuple(b[v:v+8]),[]).append(v)
            for u in range(len(a)-7):
                for v in starts.get(tuple(a[u:u+8]),[]):
                    if u and v and a[u-1]==b[v-1]:continue
                    size=8
                    while u+size<len(a) and v+size<len(b) and a[u+size]==b[v+size]:size+=1
                    f={};g={}
                    for x,y in zip(q['S'][i][u:u+size],q['S'][j][v:v+size]):
                        assert x not in f or f[x]==y;assert y not in g or g[y]==x;f[x]=y;g[y]=x
                    count+=1;chars+=size
    return dict(spans=count,characters=chars)
