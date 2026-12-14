"""Both W751 traversals. No matrix search or extraction."""
import ctypes as ct
from collections import Counter, defaultdict
from functools import lru_cache

from common import *
from algebra import *


def encode(text,alphabet,route):
    if route=='a':
        return T3[np.fromiter(map(alphabet.index,text),np.int8)].reshape(-1)
    trans = {ord(c):chr(i) for i,c in enumerate(alphabet)}
    lut = np.array([ind.split(i,3,3,False) for i in range(27)],dtype=np.uint8)
    return lut[np.frombuffer(text.translate(trans).encode('ascii'),np.uint8)].flatten()


def sorted_index(t,ix,n,cap):
    key = np.zeros(len(ix),np.uint64)
    for relation in n:
        acc = np.zeros((len(ix),12),np.uint8)
        windows = np.lib.stride_tricks.sliding_window_view(t,12)
        for j in np.flatnonzero(relation):
            block = windows[3*ix+12*j]
            acc += block if relation[j]==1 else block+block
        key = key*(3**12) + (acc%3) @ (3**np.arange(12,dtype=np.uint64))
    order = np.argsort(key,kind='stable')
    ids = key[order]
    equal = np.flatnonzero(ids[1:]==ids[:-1])
    out = []
    for k in equal:
        j = k
        while j>=0 and ids[j]==ids[k+1]:
            if len(out)==cap:
                raise OverflowError('A joins')
            out.append((order[j],order[k+1]))
            j-=1
    return np.array(out,dtype=np.int32).reshape(-1,2)


@lru_cache(None)
def lib():
    f = ct.CDLL(str((TMP/'index.dylib').resolve())).pairs
    f.restype = ct.c_int
    f.argtypes = [ct.c_void_p,ct.c_int]*2+[ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_int]
    return f


def hash_index(t,ix,n,cap):
    t = np.ascontiguousarray(t,np.uint8)
    ix = np.ascontiguousarray(ix,np.int32)
    n = np.ascontiguousarray(n,np.uint8)
    assert len(n)<=2 and ix.min()>=0 and 3*(ix.max()+4*n.shape[1])<=len(t)
    out = np.empty((cap,2),np.int32)
    count = lib()(t.ctypes.data,len(t),ix.ctypes.data,len(ix),n.ctypes.data,*n.shape,out.ctypes.data,cap)
    if count<0:
        raise OverflowError('B joins')
    return out[:count].copy()


def probe(route,t,ix,rel,cap=CAP):
    assert len(rel)>=2 and len(ix)<=cap
    fn = sorted_index if route=='a' else hash_index
    pair = fn(t,ix,rel[:2],(cap-len(ix))//2)
    return ix[pair]


def suffix_test(t,pair,test):
    # Every remaining common pivot dependency is also necessary for every v.
    # Work in small batches to bound the temporary gather on repetitive books.
    keep = []
    for i in range(0,len(pair),4096):
        part = pair[i:i+4096]
        w = np.lib.stride_tricks.sliding_window_view(t,12*test.shape[1])
        left,right = w[3*part.T]
        d = (left.astype(np.int16)-right).reshape(len(part),-1,12)
        ok = ~np.any((test[2:].astype(np.int16) @ d)%3,axis=(1,2))
        keep.append(part[ok])
    return np.concatenate(keep) if keep else pair


def test_pairs(route,t,ix,pair,short,long,cut=20):
    # Both orientations have identical flags under negation. Equal excerpts
    # (including the diagonal) are in every projection, and have rank zero.
    depth = len(short) if route=='a' else len(dependencies(short))
    positive = depth < cut
    extended = long.shape[1]
    result = [0,0,0,0]
    accepted = []
    if positive:
        result[0] += len(ix)
    else:
        zero = len(long)==extended if route=='a' else not np.any(long)
        result = [len(ix),len(ix),len(ix),len(ix)*int(zero)]
    fn = flag_a if route=='a' else flag_b
    for i,j in pair:
        i,j = int(i),int(j)
        u,v = t[3*i:3*i+12*extended], t[3*j:3*j+12*extended]
        if positive and u[:12*cut].tobytes()==v[:12*cut].tobytes():
            result[0] += 2
            continue
        if route=='a':
            diff = ((u+3-v)%3).reshape(-1,12).T
        else:
            diff = ((v.reshape(-1,12).T.astype(int)-u.reshape(-1,12).T)%3).astype(np.uint8)
        f = fn(diff[:,:cut],short)
        if f:
            result[0] += 2
        if f==2:
            result[1] += 2
            g = fn(diff,long)
            result[2] += 2*int(g>0)
            result[3] += 2*int(g==2)
            accepted.append((i,j,g))
    return result, sorted(accepted)


def grid(route,codes,cut=20,values=range(81)):
    build = difference if route=='a' else diff_b
    affected = set(np.flatnonzero((codes[:,:3*cut]==81).any(axis=0))//3)
    sample = build(codes,0)[:,:cut]
    if route=='a':
        test = kernel(np.vstack([sample,np.eye(cut,dtype=np.uint8)[sorted(affected)]]))
    else:
        test = dependencies(sample,affected)
    assert len(test)>=2 and len(reduce_a(test)[1])==len(test)
    groups = {}
    for v in values:
        y = build(codes,v)
        assert not np.any((y[:,:cut].astype(int) @ test.T)%3)
        if route=='a':
            a,b = kernel(y[:,:cut]),kernel(y)
            key = a.tobytes(),b.tobytes()
        else:
            a,b = y[:,:cut],y
            key = row_b(a),row_b(b)
        groups.setdefault(key,(a,b,[]))[2].append(v)
    return test, list(groups.values())


def sweep(route):
    cpu,wall=time.process_time(),time.monotonic()
    books = p.books() if route=='a' else books_b()
    eyes = eye_a() if route=='a' else eye_b()
    data = [grid(route,observed(pkt)) for pkt in eyes]
    rows = []
    prefix_cache = set()
    for lang,book in enumerate(books):
        ix = indices(book,route)
        for k,alpha in enumerate(keywords(lang,route)):
            t = encode(book,alpha,route)
            cache = {}
            for m,(test,groups) in enumerate(data):
                if time.process_time()-cpu>1799:
                    raise TimeoutError('traversal')
                key = test[:2].tobytes()
                if key not in cache:
                    cache[key] = probe(route,t,ix,test)
                pair = cache[key]
                pref = len(ix)+2*len(pair)
                assert pref<=CAP
                if route=='b':
                    pair=suffix_test(t,pair,test)
                results = defaultdict(list)
                for a,b,vs in groups:
                    # Reuse the short answer if identical and no extension needed.
                    h = (a.tobytes(),a.shape)
                    prefix_cache.add(h)
                    if h not in cache:
                        counts,hits = test_pairs(route,t,ix,pair,a,b)
                        if not counts[1]:
                            cache[h] = counts,hits
                    else:
                        counts,hits = cache[h]
                    signature = hashlib.sha256(repr(hits).encode()).hexdigest() if hits else ''
                    results[(*counts,signature)].extend(vs)
                for outcome,vs in results.items():
                    rows.append([lang,k,m,pref,sorted(vs) if len(vs)!=81 else '*',*outcome])
        print(route,lang,time.process_time()-cpu,flush=True)
    save('primary_'+route,dict(rows=rows,groups=[len(g) for _,g in data],
        kernels20=len(prefix_cache),fields='language keyword mechanical prefilter v XN20 rank20 XN30 rank30 hit_digest',
        cpu=time.process_time()-cpu,wall=time.monotonic()-wall))


def compare():
    a,b=[json.loads((OUT/('primary_'+r+'.json')).read_text()) for r in 'ab']
    def expand(data):
        d={}
        for lang,k,m,pref,vs,*rest in data['rows']:
            for v in range(81) if vs=='*' else vs:
                assert (lang,k,m,v) not in d
                d[lang,k,m,v]=rest
        return d
    x = expand(a)
    assert len(x)==15552 and x==expand(b)
    print('matched',len(x),'cells')
    for lang in range(2):
        print(lang,np.array([v[:4] for k,v in x.items() if k[0]==lang]).sum(axis=0))
    for r in (a,b):
        print('time, groups, prefilter max',r['cpu'],r['wall'],r['groups'],r['kernels20'],max(j[3] for j in r['rows']))


if __name__=='__main__':
    if sys.argv[1]=='compare':
        compare()
    else:
        assert sys.argv[1] in ('a','b')
        sweep(sys.argv[1])
