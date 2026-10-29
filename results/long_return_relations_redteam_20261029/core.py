"""Independent pre-emission permutation algebra and run scanner, step 230."""
def comp(p,q):
    return tuple(p[q[i]] for i in range(len(p)))
def inv(p):
    x=[0]*len(p)
    for i,v in enumerate(p): x[v]=i
    return tuple(x)
def tick(deck,reader,action):
    return deck[reader],comp(deck,action)
def relative(left,right): return comp(inv(left),right)
def trace(actions, readers, left, right, dl, dr):
    n=len(dl); ident=tuple(range(n)); A=B=ident; delta0=relative(dl,dr); out=[]
    for a,b in zip(left,right):
        delta=relative(dl,dr); x=A[readers[a]]; y=B[readers[b]]
        l,dl2=tick(dl,readers[a],actions[a]); r,dr2=tick(dr,readers[b],actions[b])
        assert delta==comp(comp(inv(A),delta0),B)
        assert (l==r)==(delta[readers[b]]==readers[a])==(delta0[y]==x)
        assert relative(dl2,dr2)==comp(comp(inv(actions[a]),delta),actions[b])
        out.append((l,r,delta,x,y))
        A=comp(A,actions[a]); B=comp(B,actions[b]); dl,dr=dl2,dr2
    return out
def runs(a,b,lo,hi):
    """Maximal equality intervals in [lo,hi), clipped to that interval."""
    answer=[]; i=lo
    while i<hi:
        if a[i]!=b[i]: i+=1; continue
        j=i+1
        while j<hi and a[j]==b[j]: j+=1
        if j-i>=8: answer.append((i,j,i==lo,j==hi))
        i=j
    return answer
def classify(delta, plain_l, plain_r):
    same=plain_l==plain_r
    identity=all(i==v for i,v in enumerate(delta))
    # R4 takes priority if there is any differing plaintext, including mixed
    # merger/compensation. R2 denotes deck identity with a wholly shared run.
    return ('R4' if not same else 'R2' if identity else 'R3')
def physical(deck, reader, shuffle, swap):
    """Emit at reader, then apply site shuffle and post-shuffle site swap."""
    emitted=deck[reader]; d=[deck[shuffle[i]] for i in range(len(deck))]
    i,j=swap; d[i],d[j]=d[j],d[i]
    return emitted,tuple(d)
def action(shuffle,swap):
    n=len(shuffle); t=list(range(n)); i,j=swap; t[i],t[j]=t[j],t[i]
    return comp(shuffle,t)
