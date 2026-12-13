"""W619. Run from repository root after sh scripts/work/W619/build.sh."""
import ctypes as C
import hashlib, itertools, json, random, struct, sys, time
from pathlib import Path
from statistics import mean
from collections import Counter
sys.path.insert(0,'scripts/work/W589')
import verse
from test_flanks import draw

OUT=Path('results/work/W619')
K=range(83)
PAIRS=list(itertools.combinations(K,2))
D=len(PAIRS)
L=[98,102,117,101,136,123,118,119,113]
# Complement of W589 opening and unioned ATLAS legs, half-open body coordinates.
SPANS=[[(24,52),(77,98)],[(24,28),(56,59),(86,102)],[(24,33),(61,64),(96,117)],
       [(24,101)],[(24,62),(90,136)],[(24,123)],[(24,56),(107,118)],
       [(24,33),(66,67),(110,119)],[(24,32),(100,113)]]
# Construct independently from the published intervals (only coordinates used).
def masks():
    rows=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
    assert len(rows)==18
    f=[]
    for name,n in zip('E1 W1 E2 W2 E3 W3 E4 W4 E5'.split(),L):
        holes=set(range(24))
        for row in rows:
            for tag,(a,b) in zip(row['bodies'],row['coordinates']):
                if tag==name: holes.update(range(a,b))
        f.append(sorted(set(range(n))-holes))
    assert f==[[j for a,b in spans for j in range(a,b)] for spans in SPANS],f
    assert sum(map(len,f))==448 and sum(b-a-1 for s in SPANS for a,b in s)==429
    return f
F=masks()
LIB=C.CDLL('generated/work_W619/pairs.so')
LIB.scores.argtypes=[C.c_int,C.POINTER(C.c_int),C.c_char_p,C.c_char_p,
                     C.POINTER(C.c_uint32),C.c_int,C.c_void_p,C.c_int]
LIB.scores.restype=None

def digest(tag,i):
    return hashlib.sha256(f'W619|{tag}|{i}'.encode()).digest()

def rng(tag,i):
    return random.Random(int.from_bytes(digest(tag,i),'big'))

def table(y,tag,i,B=199,f=F,audit=True):
    assert len(y)==len(f)
    lengths=(C.c_int*len(y))(*map(len,y))
    mask=bytearray(sum(lengths))
    start=0
    for m,free in zip(y,f):
        for j in free: mask[start+j]=1
        start+=len(m)
    buf=C.create_string_buffer((B+1)*D)
    seed=(C.c_uint32*8)(*struct.unpack('>8I',digest(tag,i)))
    LIB.scores(len(y),lengths,bytes(mask),b''.join(map(bytes,y)),seed,B,buf,audit)
    raw=buf.raw
    return [raw[k:k+D] for k in range(0,len(raw),D)]

def residual(t):
    return [(len(t)-1)*row[0]-sum(row[1:]) for row in zip(*t)]

def select(r,k=34):
    return sorted(range(D),key=r.__getitem__,reverse=True)[:k]

def direct(y,spans=SPANS):
    joins=Counter()
    for rev in (False,True):
        nbr=[set() for a in K]
        for m,intervals in zip(y,spans):
            for a,b in intervals:
                piece=m[a:b]
                if rev: piece=piece[::-1]
                for x,z in zip(piece,piece[1:]): nbr[x].add(z)
        for g in nbr: joins.update(itertools.combinations(sorted(g),2))
    return bytes(joins[p] for p in PAIRS)

def perm_check(y,key,t,r,idx,tag,i):
    h=rng(tag+'-rename',i).sample([a for a in K if a!=66],82)
    h.insert(66,66)
    mapped={h[a]:key[a] for a in K}
    j=direct([[h[v] for v in m] for m in y])
    rename=[tuple(sorted((h[a],h[b]))) for a,b in PAIRS]
    assert dict(zip(PAIRS,j))==dict(zip(rename,t[0]))
    assert all((mapped[a]==mapped[b])==v for (a,b),v in zip(rename,aliases(key)))
    # Recompute residuals and resolve ties in original coordinates.
    vals=dict(zip(PAIRS,j))
    null=dict(zip(rename,map(sum,zip(*t[1:]))))
    order=sorted(range(D),key=lambda q:(null[rename[q]]-199*vals[rename[q]],PAIRS[q]))
    assert idx==order[:34] and all(199*vals[p]-null[p]==v for p,v in zip(rename,r))

def aliases(key):
    return [key[a]==key[b] for a,b in PAIRS]

def pools(seats,tag,i):
    ranks=rng(tag,i).sample(K,83)
    g={c:[ranks.pop() for _ in range(n)] for c,n in seats.items()}
    key={a:c for c,group in g.items() for a in group}
    assert sorted(key)==list(K)
    return g,key

def source(poems,tag,i):
    r=rng(tag,i)
    pieces=[]
    for k,n in zip(r.sample(range(16,50),9),L):
        pos=r.randrange(len(poems[k])-n+2)
        pieces.append(poems[k][pos:pos+n-1])
    return pieces

def packets(lang,book,i,namespace='main'):
    poems,seats=book
    tag=namespace+'-'+lang
    g,key=pools(seats,tag+'-key',i)
    h,other=pools(seats,tag+'-other',i)
    first,second=[source(poems,tag+'-'+z,i) for z in ('A','B')]
    for mode in ('cycle','iid'):
        name=tag+'-'+mode
        a,b,c=[verse.encode(src,group,k,rng(name+'-'+j,i),mode=='cycle')
               for src,group,k,j in [(first,g,key,'A'),(second,g,key,'B'),(second,h,other,'C')]]
        assert list(map(len,a))==list(map(len,b))==list(map(len,c))==L
        yield name,key,other,a,b,c

def choose(y,key,tag,i):
    t=table(y,tag+'-base',i)
    assert direct(y)==t[0]
    r=residual(t)
    idx=select(r)
    perm_check(y,key,t,r,idx,tag,i)
    return idx,[sum(aliases(key)[q] for q in idx),sum(r[q] for q in idx),
                r[idx[-1]],r.count(r[idx[-1]])]

def assess(y,key,idx,tag,i):
    base=table(y,tag+'-base',i)
    test=table(y,tag+'-test',i)
    assert base[0]==test[0]==direct(y)
    r=residual(base)
    perm_check(y,key,base,r,select(r),tag,i)
    flags=aliases(key)
    obs=sum(test[0][q] for q in idx)
    ge=sum(sum(row[q] for q in idx)>=obs for row in test[1:])
    total=sum(r[q] for q in idx)
    offset=199*obs-total
    # Alternative route using selected columns and centered integer totals.
    cols=[list(map(row.__getitem__,idx)) for row in test]
    centered=[199*sum(z)-offset for z in cols]
    assert centered[0]==total and ge==sum(v>=total for v in centered[1:])
    return [ge,obs,total,sum(flags[q] for q in idx),sum(r[q] for q in idx if flags[q]),
            len(set(idx)&set(select(r)))]

def run(lang):
    start=time.monotonic()
    book=verse.book(lang)
    rows=[]
    for i in range(64):
        for tag,key,other,a,b,c in packets(lang,book,i):
            assert sum(aliases(key))=={'EN':114,'FI':195}[lang]
            u,v=[draw(y,F,rng(tag+'-twin'+j,i)) for y,j in [(a,'A'),(b,'B')]]
            idx,first=choose(a,key,tag+'-A',i)
            twin,shuffled=choose(u,key,tag+'-U',i)
            row=dict(i=i,mode=tag.split('-')[-1],first=first,shuffled=shuffled,
                     lists=[idx,twin],shared=assess(b,key,idx,tag+'-B',i),
                     changed=assess(c,other,idx,tag+'-C',i),twin=assess(v,key,twin,tag+'-V',i))
            rows.append(row)
        if i%16==15: print(lang,i+1,round(time.monotonic()-start,2),flush=True)
    data=dict(seconds=time.monotonic()-start,language=lang,seats=book[1],rows=rows)
    (OUT/(lang+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')
    for mode in ('cycle','iid'):
        for arm in ('shared','changed','twin'):
            group=[r[arm] for r in rows if r['mode']==mode]
            print(lang,mode,arm,sum(row[0]<10 for row in group),
                  [round(mean(z),4) for z in zip(*group)])

if __name__=='__main__':
    for lang in sys.argv[1:]: run(lang)
