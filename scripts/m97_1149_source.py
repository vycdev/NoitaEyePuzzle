"""Finite verbatim-window source with no recovery or detector conditioning."""
from m97_1149_models import *
def source(model,key,corpus_text,seed):
    text=tokenize(model,corpus_text) if model.startswith('N_') else [ABC.index(c) for c in corpus_text]
    offsets=[sum(L[:b]) for b in range(9)];parent=list(range(sum(L)))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):parent[root(y)]=root(x)
    for i,j,f in TREE:
        for t in range(f):join(offsets[i]+t,offsets[j]+t)
    for i,s,j,t,n in COPIES:
        for k in range(n):join(offsets[i]+s+k,offsets[j]+t+k)
    for t,e in enumerate(MASK):
        if e:join(t,offsets[1]+t)
    loc=collections.defaultdict(list)
    for b,n in enumerate(L):
        for t in range(n):loc[root(offsets[b]+t)].append((b,t))
    neq=collections.defaultdict(set)
    for i,j,f in TREE:
        a,b=root(offsets[i]+f),root(offsets[j]+f);assert a!=b;neq[a].add(b);neq[b].add(a)
    for t,e in enumerate(MASK):
        if not e:
            a,b=root(t),root(offsets[1]+t);assert a!=b;neq[a].add(b);neq[b].add(a)
    values={};windows=[];draws=0;rng=random.Random(seed)
    def valid(proposal,seq):
        if any(proposal[r]==proposal[q] for r in seq for q in neq[r] if q in proposal):return False
        pp=[]
        for b,n in enumerate(L):
            row=[]
            for t in range(n):
                r=root(offsets[b]+t)
                if r not in proposal:break
                row.append(proposal[r])
            pp.append(row)
        if model.startswith('N_'):
            lex=lexicon(model)
            if any(tokenize(model,''.join(lex[a] for a in row))!=row for row in pp):return False
        ct=encode(model,key,pp,partial=True)
        if any(a==b for row in ct for a,b in zip(row,row[1:])):return False
        for i,j,f in TREE:
            h=min(len(ct[i]),len(ct[j]),f)
            if ct[i][:h]!=ct[j][:h]:return False
            if len(ct[i])>f and len(ct[j])>f and ct[i][f]==ct[j][f]:return False
        for t,e in enumerate(MASK):
            if len(ct[0])>t and len(ct[1])>t and (ct[0][t]==ct[1][t])!=e:return False
        return True
    for b,n in enumerate(L):
        t=0
        while t<n:
            r=root(offsets[b]+t)
            if r in values:t+=1;continue
            seq=[r]
            while t+len(seq)<n:
                k=len(seq);q=root(offsets[b]+t+k)
                if q in values or q in seq or loc[q]!=[(j,s+k) for j,s in loc[r]]:break
                seq.append(q)
            count=len(text)-len(seq)+1;start=rng.randrange(count);stride=rng.randrange(1,count+1)
            while math.gcd(stride,count)!=1:stride=stride%count+1
            found=False
            for trial in range(count):
                pos=(start+trial*stride)%count;letters=text[pos:pos+len(seq)];proposal=values|dict(zip(seq,letters));draws+=1
                if valid(proposal,seq):found=True;break
            if not found:return None,dict(status='FINITE_GREEDY_WINDOW_DOMAIN_EMPTY',body=b,clock=t,length=len(seq),domain=count,seed=seed,windows=windows,draws=draws,qualification='No completing offset at this fixed greedy prefix. This is not whole-source-domain or whole-cipher UNSAT.')
            values.update(zip(seq,letters))
            for bb,tt in loc[r]:windows.append(dict(body=bb,start=tt,length=len(seq),offset=pos,trials=trial+1))
            t+=len(seq)
    pt=[[values[root(offsets[b]+t)] for t in range(n)] for b,n in enumerate(L)];ct=encode(model,key,pt)
    assert inverse(model,key,ct)==pt
    if model.startswith('N_'):
        lex=lexicon(model);assert all(tokenize(model,''.join(lex[a] for a in row))==row for row in pt)
    assert not any(a==b for row in ct for a,b in zip(row,row[1:]))
    assert all(next((k for k,(x,y) in enumerate(zip(ct[i],ct[j])) if x!=y),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE)
    assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
    return pt,dict(status='WITNESS',seed=seed,windows=windows,draws=draws,units='tokens' if model.startswith('N_') else 'A27characters',law='One key and book; exact seeded traversal of finite verbatim windows, shared opening/copy source joins, ciphertext fork/mask/no-double checks only. No detector, flatness, recovery or domain-size redraw.')
