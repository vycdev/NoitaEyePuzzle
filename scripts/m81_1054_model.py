"""Finite arithmetic puzzle models and natural-window synthetic framing."""
import sys;sys.dont_write_bytecode=True
from m81_1054_common import *
MODELS=['QROW','TRIROW','LAG2','WORDAGE','RANKHIST','VOICE2','GAPLEASE','LOCALRANK']
COPIES=[(i,[54,57,60][i],j,[54,57,60][j],34) for i,j in itertools.combinations(range(3),2)]
COPIES += [(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def target_lcp(i,j):
    if i in [0,1,2] and j in [0,1,2]:return 24
    if i in [6,7,8] and j in [6,7,8]:return 20
    if i in [4,6,7,8] and j in [4,6,7,8]:return 9
    if i>=3 and j>=3:return 5
    return 2
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(x):
    seen={};return [seen.setdefault(a,len(seen)) for a in x]
def initial(key):
    k,u,v,q=key
    return dict(z=q,b=0,c=0,w=0,n=[0]*27,last=[-27]*27,t=0,order=list(range(27)),voices=[q,q],j=0,previous=None)
def emit(model,key,s,a):
    k,u,v,q=key;b=s['b']
    if model=='QROW':h=u*b+v*b*b
    elif model=='TRIROW':h=u*b*(b+1)//2+v*(b%3)
    elif model=='LAG2':h=u*b+v*s['c']**2
    elif model=='WORDAGE':h=u*s['w']+v*s['w']**2
    elif model=='RANKHIST':h=u*s['n'][a]+v*s['t']
    elif model=='GAPLEASE':h=u*min(26,s['t']-s['last'][a])+v*(b%3)
    elif model=='LOCALRANK':h=u*s['order'].index(a)+v*b*b
    elif model=='VOICE2':
        raw=(s['voices'][s['j']]+k*(a+1)+u+s['j']*v)%83
        rank=raw%82;previous=s['previous']
        return rank+(previous is not None and rank>=previous)
    else:raise ValueError(model)
    return (s['z']+k*(1+(a+h)%82))%83
def advance(model,key,s,a,out):
    if model=='VOICE2':
        k,u,v,q=key;j=s['j'];s['voices'][j]=(s['voices'][j]+k*(a+1)+u+j*v)%83
        if a==26:s['j']^=1
    s['z']=out;s['c']=s['b'];s['b']=a
    s['w']=0 if a==26 else (s['w']+1)%27
    s['n'][a]+=1;s['last'][a]=s['t'];s['t']+=1
    s['order'].remove(a);s['order'].insert(0,a);s['previous']=out
def encode(model,key,text,check_inverse=False):
    out=[];collisions=0
    for row in text:
        s=initial(key);r=[]
        for a in row:
            if check_inverse:collisions+=len({emit(model,key,s,b) for b in range(27)})!=27
            z=emit(model,key,s,a);r.append(z);advance(model,key,s,a,z)
        out.append(r)
    return out,collisions
def plant(book,model,key,seed):
    corpus=(G/f'books/A27_{book}.txt').read_text();rng=random.Random(seed)
    off=[sum(L[:i]) for i in range(9)];parent=list(range(sum(L)))
    def root(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    def union(a,b):parent[root(b)]=root(a)
    forks=[];boundary=set()
    for i,j in itertools.combinations(range(9),2):
        f=target_lcp(i,j)
        for t in range(f):union(off[i]+t,off[j]+t)
        forks.append((off[i]+f,off[j]+f));boundary.update([off[i]+f,off[j]+f])
    for i,s,j,t,n in COPIES:
        for d in range(n):union(off[i]+s+d,off[j]+t+d)
    for p in [*range(28,32),*range(36,49)]:union(p,off[1]+p)
    occ=collections.defaultdict(list)
    for j,n in enumerate(L):
        for p in range(n):occ[root(off[j]+p)].append((j,p))
    unequal=collections.defaultdict(set)
    for a,b in forks:
        a,b=root(a),root(b);assert a!=b;unequal[a].add(b);unequal[b].add(a)
    special={root(off[1]+p) for p in [*range(24,28),*range(32,36)]}
    assert len(special)==8 and all(len(occ[r])==1 for r in special)
    values={};windows=[];draws=0
    for j,n in enumerate(L):
        p=0
        while p<n:
            r=root(off[j]+p)
            if r in values or r in special:p+=1;continue
            seq=[r];locations=occ[r]
            while p+len(seq)<n:
                d=len(seq);nr=root(off[j]+p+d)
                if nr in values or nr in seq or nr in special:break
                if occ[nr]!=[(b,s+d) for b,s in locations]:break
                if any(off[b]+s+d in boundary for b,s in locations):break
                seq.append(nr)
            for attempt in range(10000):
                start=rng.randrange(len(corpus)-len(seq)+1);chars=corpus[start:start+len(seq)];draws+=1
                local=dict(zip(seq,map(ALPH.index,chars)));combined=values|local
                if all(combined[r]!=combined[q] for r in seq for q in unequal[r] if q in combined):break
            else:raise RuntimeError('NATURAL_FORK_WINDOW_CONSTRUCTION_CAP')
            values.update(local)
            for b,s in locations:windows.append(dict(body=b,start=s,length=len(seq),offset=start,book=book))
            p+=len(seq)
    cond=[];success=True
    for start,end in [(24,32),(32,49)]:
        found=False
        for attempt in range(10000):
            pos=rng.randrange(len(corpus)-4+1);chars=list(map(ALPH.index,corpus[pos:pos+4]));local={root(off[1]+start+d):a for d,a in enumerate(chars)}
            combined=values|local
            if not all(combined[r]!=combined[q] for r in local for q in unequal[r] if q in combined):continue
            values.update(local)
            pair=[[values.get(root(off[j]+p),0) for p in range(end)] for j in [0,1]]
            cipher,_=encode(model,key,pair)
            if [a==b for a,b in zip(*cipher)]==MASK[:end]:found=True;break
        cond.append(dict(start=start,end=end,draws=attempt+1,found=found,last_offset=pos))
        for d,a in enumerate(chars):values[root(off[1]+start+d)]=a
        windows.append(dict(body=1,start=start,length=4,offset=pos,book=book,conditioned=True))
        if not found:success=False
    text=[[values[root(off[j]+p)] for p in range(n)] for j,n in enumerate(L)]
    assert all(text[w['body']][w['start']:w['start']+w['length']]==list(map(ALPH.index,corpus[w['offset']:w['offset']+w['length']])) for w in windows)
    return text,dict(book=book,seed=seed,windows=windows,ordinary_window_draws=draws,conditioned=cond,mask_source_status='PASS' if success else 'BOUNDED_SOURCE_CONSTRUCTION_FAIL',source='Verbatim normalized prose windows; artificial joins and model-conditioned four-character windows disclosed.')
def facts(cipher,collisions):
    flat=sum(cipher,[]);ct=collections.Counter(flat);n=len(flat)
    chi=sum((ct[i]-n/83)**2/(n/83) for i in range(83)) if n else 1e9
    copies=[pattern(cipher[i][s:s+k])==pattern(cipher[j][t:t+k]) for i,s,j,t,k in COPIES]
    mask=[a==b for a,b in zip(cipher[0][:49],cipher[1][:49])]
    f=dict(labels=len(ct),doubles=sum(a==b for row in cipher for a,b in zip(row,row[1:])),pearson=chi,max_count=max(ct.values()),copies=sum(copies),opening_forks=sum(lcp(cipher[i],cipher[j])==target_lcp(i,j) for i,j in itertools.combinations(range(9),2)),mask=mask,inverse_collisions=collisions)
    f['checks']=dict(lengths=list(map(len,cipher))==L,all83=f['labels']==83,no_doubles=f['doubles']==0,flat=chi<=180,max_count=f['max_count']<=35,copies=f['copies']==18,forks=f['opening_forks']==36,mask=mask==MASK,inverse=collisions==0)
    f['pass']=all(f['checks'].values());return f
