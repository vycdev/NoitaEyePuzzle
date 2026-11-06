"""Independent forward-deck certification and seed law; no production checker."""
from lb1097_common import *
def classes(p,context=0):
    lengths=list(map(len,p['cipher']));off=[sum(lengths[:i]) for i in range(len(lengths))]
    par=list(range(sum(lengths)))
    def root(x):
        while par[x]!=x:x=par[x]
        return x
    def join(x,y):
        x,y=root(x),root(y);par[max(x,y)]=min(x,y)
    for i,j,n in p.get('tree',[]):
        for t in range(n):join(off[i]+t,off[j]+t)
    for h in p.get('passages',[]):
        for d in range(-context,h['length']):join(off[h['i']]+h['start']+d,off[h['j']]+h['other_start']+d)
    groups={}
    for q in range(len(par)):groups.setdefault(root(q),[]).append(q)
    return list(groups.values())
def encode(k,pt,K=3):
    """Forward decks, independently of the inverse-position production checker."""
    n=len(k['D']);a=len(k['read']);r=k['read']
    assert sorted(k['D'])==list(range(n)) and len(set(r))==a
    assert all(0<=q<n and (q+1)%n not in r for q in r)
    assert sum((r[(j+1)%a]-r[j])%n for j in range(a))==n
    X=set(sorted(r)[:min(14,a)]);Y=set(sorted(set(range(n))-set(r))[:min(13,n-a)])
    assert len(k['swaps'])==a
    for row in k['swaps']:
        assert len(row)==2*K and len(set(sum(row,[])))==4*K
        assert all(x!=y and x in X and y in X for x,y in row[:K])
        assert all(x!=y and x in Y and y in Y for x,y in row[K:])
    cipher=[]
    for text in pt:
        deck=k['D'][:];out=[]
        for t,ch in enumerate(text):
            assert 0<=ch<a
            index=ch
            for j in range(max(0,t-3),t):index+=text[j]+1
            out.append(deck[r[index%a]])
            deck=[deck[(q+1)%n] for q in range(n)]
            if t>=3:
                before=deck[:]
                for x,y in k['swaps'][text[t-3]]:deck[x]=before[y];deck[y]=before[x]
        cipher.append(out)
    return cipher
def verify(p,z):
    k=z['key'];pt=z['plaintext'];assert encode(k,pt,p.get('K',3))==p['cipher']
    assert list(map(len,pt))==list(map(len,p['cipher']))
    assert all(x<0 or x==pt[b][t] for b,row in enumerate(p['crib']) for t,x in enumerate(row))
    flat=sum(pt,[]);assert all(len({flat[q] for q in g})==1 for g in classes(p))
    assert digest(classes(p))==p['class_digest']
    for i,j,f in p.get('tree',[]):assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
    assert k['read'][0]==p['cube']['origin'] and p['cube']['path']==[]
    fixed=p.get('fixed',{})
    for field in ('read','D','swaps'):
        if field in fixed:
            if field=='swaps':
                def action(row):
                    mm=list(range(len(k['D'])))
                    for x,y in row:mm[x]=y;mm[y]=x
                    return mm
                assert list(map(action,k[field]))==list(map(action,fixed[field]))
            else:assert k[field]==fixed[field]
    if p.get('affine_prior'):
        d=k['D'];slope=(d[1]-d[0])%len(d);assert slope
        assert all(v==(slope*q+d[0])%len(d) for q,v in enumerate(d))
    return sum(map(len,pt))
def keyseed(seed):
    rng=random.Random(seed);cuts=[0]+sorted(rng.sample(range(1,56),26))+[56]
    rr=[rng.randrange(83)]
    for lo,hi in zip(cuts[:-2],cuts[1:-1]):rr.append((rr[-1]+hi-lo+1)%83)
    X=sorted(rr)[:14];Y=sorted(set(range(83))-set(rr))[:13]
    D=list(range(83));rng.shuffle(D);sw=[]
    for a in range(27):
        row=[]
        for side in (X,Y):
            picked=rng.sample(side,6);row.extend([[picked[i],picked[i+1]] for i in (0,2,4)])
        sw.append(row)
    actions=[]
    for row in sw:
        perm=list(range(83))
        for x,y in row:perm[x]=y;perm[y]=x
        actions.append([(perm[p]+1)%83 for p in range(83)])
    return dict(N=83,A=27,S=[(p+1)%83 for p in range(83)],read=rr,D=D,X=X,Y=Y,swaps=sw,U=actions,delay=3)
def reduced_census(p):
    n=5;a=2;result=set();key_count=0
    for r in itertools.permutations(range(n),a):
        if any((q+1)%n in r for q in r):continue
        X=sorted(r);Y=sorted(set(range(n))-set(r))
        for yp in itertools.product(list(itertools.combinations(Y,2)),repeat=a):
            swaps=[[[X[0],X[1]],list(pair)] for pair in yp]
            for deck0 in itertools.permutations(range(n)):
                decoded=[];valid=True
                for tape in p['cipher']:
                    deck=list(deck0);text=[]
                    for t,face in enumerate(tape):
                        position=deck.index(face)
                        if position not in r:valid=False;break
                        text.append((r.index(position)-sum(text[max(0,t-3):t])-min(t,3))%a)
                        deck=deck[1:]+deck[:1]
                        if t>=3:
                            for x,y in swaps[text[t-3]]:deck[x],deck[y]=deck[y],deck[x]
                    if not valid:break
                    decoded.append(text)
                if not valid:continue
                if any(v>=0 and v!=decoded[b][t] for b,row in enumerate(p['crib']) for t,v in enumerate(row)):continue
                flat=sum(decoded,[])
                if any(len({flat[q] for q in g})!=1 for g in classes(p)):continue
                key_count+=1;result.add(tuple(flat))
    return result,key_count
