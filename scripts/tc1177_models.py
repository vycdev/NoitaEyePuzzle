"""Four finite puzzle alphabets with complete exact key-class intersection.

Numeric glyph coordinates and A27 naming are fixed parts of these models.
There is no fitted arbitrary S83 naming; that enlarged family is not claimed.
"""
from tc1177_common import *
from tc1177_reference import public_charts
from functools import lru_cache
def chart(b):return tuple(public_charts()[b])
import numpy as np
from functools import lru_cache
B=tuple(pow(a+1,5,83) for a in range(27))
DESIGNS={'TRIADIC17':17,'TOFFOLI19':19,'CUTEX13':13,'POLEFIX17':17}
PERMS=tuple(itertools.permutations(range(3)))

def phase(name,b,t):return (t if t<49 else t-ALIGN[b])%DESIGNS[name]
def options(name):
    if name=='TRIADIC17':return itertools.product(range(6),range(6),range(6),range(6),range(83))
    if name=='TOFFOLI19':return itertools.product(range(64),range(83))
    if name=='CUTEX13':return ((i,j,w) for j in range(2,83) for i in range(1,j) for w in range(83))
    return itertools.product(range(83),range(83))
def value(name,key,x):
    if name=='TRIADIC17':
        y=x if x>=81 else sum(PERMS[key[j]][x//(3**j)%3]*3**j for j in range(4))
        return (y+key[4])%83
    if name=='TOFFOLI19':
        k,w=key;y=x
        if x<64:
            for j in range(6):
                if (k>>j&1) and (x&((1<<j)-1))==(1<<j)-1:y^=1<<j
        return (y+w)%83
    if name=='CUTEX13':
        i,j,w=key;return ((x+j-i if x<i else x-i if x<j else x)+w)%83
    p,w=map(int,key);z=(x-p)%83;return ((pow(z,81,83) if z else 0)+w)%83

def key_draw(name,seed):
    r=random.Random(seed);out=[]
    for _ in range(DESIGNS[name]):
        if name=='TRIADIC17':k=[r.randrange(6) for _ in range(4)]+[r.randrange(83)]
        elif name=='TOFFOLI19':k=[r.randrange(64),r.randrange(83)]
        elif name=='CUTEX13':
            pairs=[(i,j) for j in range(2,83) for i in range(1,j)];k=[*r.choice(pairs),r.randrange(83)]
        else:k=[r.randrange(83),r.randrange(83)]
        out.append(k)
    return out

def encode(name,key,pt,copy_mode='positive'):
    out=[]
    for b,row in enumerate(pt):
        seq=[]
        for t,a in enumerate(row):
            raw=value(name,key[phase(name,b,t)],B[a])
            g=raw if t<49 else chart(b)[raw]
            if copy_mode=='commuting' and t>=49:g=(raw+7*b)%83
            if copy_mode=='copy_free' and t>=49:
                # Public fixed clock-specific bijections break aligned source transport.
                q=random.Random(1169690000+1000*b+t);perm=list(range(83));q.shuffle(perm);g=perm[raw]
            seq.append(g)
        out.append(seq)
    return out

def independent_encode(name,key,pt):
    out=[]
    for b,row in enumerate(pt):
        cy=[]
        for t,a in enumerate(row):
            k=key[(t if t<49 else t-ALIGN[b])%DESIGNS[name]];x=pow(a+1,5,83)
            if name=='TRIADIC17':
                digits=[];xx=x
                for _ in range(4):digits.append(xx%3);xx//=3
                y=x if x>=81 else sum(tuple(itertools.permutations((0,1,2)))[k[j]][digits[j]]*3**j for j in range(4));z=(y+k[-1])%83
            elif name=='TOFFOLI19':
                if x<64:
                    bits=[x>>j&1 for j in range(6)];z=sum((bits[j]^((k[0]>>j&1)*int(all(bits[:j]))))<<j for j in range(6))
                else:z=x
                z=(z+k[1])%83
            elif name=='CUTEX13':
                i,j,w=k;order=list(range(i,j))+list(range(i))+list(range(j,83));z=(order.index(x)+w)%83
            else:
                p,w=k;table=[0]+[next(v for v in range(1,83) if u*v%83==1) for u in range(1,83)];z=(table[(x-p)%83]+w)%83
            if t>=49:z=chart(b)[z]
            cy.append(z)
        out.append(cy)
    return out

@lru_cache(None)
def catalog(name):
    stem=G/f'catalog_{name}'
    if not all(stem.with_suffix(s).exists() for s in ('.inverse.npy','.forward.npy','.masks.json','.census.json')):
        opts=list(options(name));nominal=len(opts)
        # Build only 27-point all-text maps; equal maps are genuine complete source aliases.
        vals=np.empty((nominal,27),dtype=np.uint8)
        for i,k in enumerate(opts):vals[i]=[value(name,k,x) for x in B]
        assert np.all(np.diff(np.sort(vals,axis=1).astype(np.int16),axis=1)>0)
        unique,indices,counts=np.unique(vals,axis=0,return_index=True,return_counts=True)
        # Lexicographic image order, not answer-dependent choice.
        kk=np.array([opts[int(i)] for i in indices],dtype=np.int16);K=len(kk)
        iv=np.full((K,83),255,dtype=np.uint8)
        for a in range(27):iv[np.arange(K),unique[:,a]]=a
        np.save(stem.with_suffix('.keys.npy'),kk);np.save(stem.with_suffix('.forward.npy'),unique);np.save(stem.with_suffix('.inverse.npy'),iv)
        write(stem.with_suffix('.masks.json'),[str(int.from_bytes(np.packbits(iv[:,g]!=255,bitorder='little').tobytes(),'little')) for g in range(83)])
        write(stem.with_suffix('.census.json'),dict(nominal_per_phase=nominal,all_text_classes_per_phase=K,alias_size_histogram=dict(collections.Counter(map(int,counts))),proof='Complete 27-letter image census; each phase occurs before clock49. Distinct 27-tuples are distinguished by one plaintext letter at that phase.'))
    return np.load(stem.with_suffix('.keys.npy'),mmap_mode='r'),np.load(stem.with_suffix('.inverse.npy'),mmap_mode='r'),[int(v) for v in read(stem.with_suffix('.masks.json'))]
def key_count(name):
    catalog(name);return read((G/f'catalog_{name}').with_suffix('.census.json'))['all_text_classes_per_phase']**DESIGNS[name]
def paid_count(name):
    catalog(name);return read((G/f'catalog_{name}').with_suffix('.census.json'))['nominal_per_phase']**DESIGNS[name]

def class_id(name,k):
    import bisect
    kk,_,_=catalog(name);f=np.load((G/f'catalog_{name}').with_suffix('.forward.npy'),mmap_mode='r');target=bytes(value(name,k,x) for x in B)
    i=bisect.bisect_left(range(len(kk)),target,key=lambda j:f[j].tobytes())
    assert i<len(kk) and f[i].tobytes()==target
    return i

def consume(name,ct,crib=None,supplied=None,all_domains=False,restricted=None):
    tick=time.monotonic();kk,iv,masks=catalog(name);P=DESIGNS[name];dom=[(1<<len(kk))-1]*P;count=0;trace=[]
    if supplied is not None:
        dom=[1<<class_id(name,k) for k in supplied]
    if restricted is not None:
        for j,keys in enumerate(restricted):dom[j]&=sum(1<<i for i in set(class_id(name,k) for k in keys))
    for b,row in enumerate(ct):
        inv={g:x for x,g in enumerate(chart(b))}
        for t,g in enumerate(row):
            count+=1;z=g if t<49 else inv[g];j=phase(name,b,t);allow=masks[z]
            if crib is not None and t<len(crib[b]) and crib[b][t] is not None:
                allow=int.from_bytes(np.packbits(iv[:,z]==crib[b][t],bitorder='little').tobytes(),'little')
            dom[j]&=allow
            if not dom[j]:return dict(status='UNSAT',first_death=count,empty_phase=j,complete=True,solved_horizon=count-1,seconds=time.monotonic()-tick)
    ids=[(d&-d).bit_length()-1 for d in dom];key=[list(map(int,kk[i])) for i in ids]
    pt=[]
    for b,row in enumerate(ct):
        inv={g:x for x,g in enumerate(chart(b))};pt.append([int(iv[ids[phase(name,b,t)],g if t<49 else inv[g]]) for t,g in enumerate(row)])
    assert encode(name,key,pt)==ct==independent_encode(name,key,pt)
    out=dict(status='SAT',complete=True,solved_horizon=count,first_death=None,key=key,plaintext=pt,phase_counts=[d.bit_count() for d in dom],key_class_count=math.prod(d.bit_count() for d in dom),seconds=time.monotonic()-tick,exact_reencryption=True,selection='Lexicographically first surviving 27-point map per phase, no language or source hints')
    if all_domains:out['domains']=[str(d) for d in dom]
    return out

def random_packet(seed,conditioned):
    r=random.Random(seed)
    if not conditioned:return [[r.randrange(83) for _ in range(n)] for n in L]
    cc,neq=union_geometry(copies=[]);nb=collections.defaultdict(set)
    for x,y in neq:nb[x].add(y);nb[y].add(x)
    for row in cc:
        for x,y in zip(row,row[1:]):nb[x].add(y);nb[y].add(x)
    vals={}
    for row in cc:
        for x in row:
            if x not in vals:
                banned={vals[y] for y in nb[x] if y in vals};vals[x]=r.choice([g for g in range(83) if g not in banned])
    return [[vals[x] for x in row] for row in cc]

if __name__=='__main__':
    spec=read(sys.argv[1]);write(sys.argv[2],consume(**spec))
