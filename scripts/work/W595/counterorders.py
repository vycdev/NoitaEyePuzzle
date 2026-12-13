from verify import *
from random import Random

def common(a,b):
    return next((j for j,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def cutoffs(b):
    return [max(24,max(common(w,v)+1 for i,v in enumerate(b) if i!=j)) for j,w in enumerate(b)]

def fill(front,left,priority):
    word=list(front)
    for n in range(sum(left.values())-1,-1,-1):
        for x in priority:
            if x==word[-1] or left[x]==0:continue
            if left[x]-1>n//2:continue
            if any(a!=x and v>(n+1)//2 for a,v in left.items()):continue
            left[x]-=1
            word.append(x)
            break
        else:return None
    return word

def check(b,altered):
    assert len(altered)==len(b)
    for a,w in zip(b,altered):
        assert Counter(a)==Counter(w) and list(a[:24])==list(w[:24])
        assert all(x!=y for x,y in zip(w,w[1:]))
    for i,j in combinations(range(9),2):assert common(b[i],b[j])==common(altered[i],altered[j])
    verify(altered,load('counts')['universal1']['cover'],True,target=24)

def isolated(b):
    for i,(w,k) in enumerate(zip(b,cutoffs(b))):
        left=Counter(w[k:])
        others=[v for j,v in enumerate(b) if j!=i]
        for x in sorted(left):
            if left[x]<5:continue
            safe=[y for y in sorted(left) if y!=x and not all(pads(v,[x,y],True) for v in others)]
            front=list(w[:k])
            if front[-1]==x:
                y=next((s for s in left if s!=x),None)
                if y is None:continue
                front.append(y)
            stock=Counter(w)-Counter(front)
            if sum(stock[y] for y in safe)<4:continue
            gap=[y for y in safe for _ in range(stock[y])][:4]
            front.extend([z for y in gap for z in [x,y]]+[x])
            altered=list(map(list,b))
            altered[i]=fill(front,Counter(w)-Counter(front),range(83))
            if not altered[i]:continue
            check(b,altered)
            assert all(any(not pads(v,[x,y],True) for v in altered) for y in range(83) if x!=y)
            return dict(sign=x,panel=i,fillers=gap,bodies=altered)
    return None

def obstruction(b):
    for trial in range(65):
        rng=Random(595810+trial)
        altered=[]
        for w,k in zip(b,cutoffs(b)):
            left=Counter(w[k:])
            order=sorted(left)
            if trial:rng.shuffle(order)
            altered.append(fill(w[:k],left,order))
        if not all(altered):continue
        check(b,altered)
        g=[set() for _ in range(83)]
        for code in menu(altered,1,cap=2,tickets=1):
            if code<128:continue
            a,c=labels(code)
            g[a].add(c)
            g[c].add(a)
        for t in range(100):
            clique=[]
            for x in sorted(range(83),key=lambda j:len(g[j])+rng.random()*(t%15)):
                if g[x].isdisjoint(clique):clique.append(x)
            if len(clique)>=40:
                cert=sorted(clique)
                assert all(any(not pads(v,[x,y],1,1) for v in altered) for x,y in combinations(cert,2))
                return dict(trial=trial,clique=cert,bodies=altered)
    return None

def audit(d,b):
    for name in ('isolated','sparse'):
        r=d[name]
        if r is None:continue
        w=r['bodies']
        check(b,w)
        t=1 if name=='sparse' else 2
        pairs=combinations(r['clique'],2) if t==1 else [(r['sign'],a) for a in range(83) if a!=r['sign']]
        for x,y in pairs:
            def obstruct(v):
                seq=[a for a in v if a in (x,y)]
                valid=set(range(2*t))
                for letter in (x,y):
                    idx=[i for i,a in enumerate(seq) if a==letter]
                    for i,j in zip(idx,idx[t:]):
                        valid={c for c in valid if (i+c)//(2*t)!=(j+c)//(2*t)}
                return not valid
            assert any(obstruct(v) for v in w)

if __name__=='__main__':
    t=time.monotonic()
    b=physical_bodies()
    d=dict(isolated=isolated(b),sparse=obstruction(b),cutoffs=cutoffs(b))
    audit(d,csv_bodies())
    print({k:({i:x for i,x in v.items() if i!='bodies'} if isinstance(v,dict) else v) for k,v in d.items()})
    save('counterorders',dict(**d,seconds=time.monotonic()-t))
