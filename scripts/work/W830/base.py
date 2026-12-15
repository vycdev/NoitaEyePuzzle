"""Shared input checks and paired search. Use python3 -B from repository root."""
import ctypes as C
import functools
import itertools
import json
from pathlib import Path
import random
import time
import types
from collections import Counter, defaultdict
from typing import NamedTuple

BASE = Path(__file__).resolve().parents[3]
TMP = BASE/'generated/work_W830'
OUT = BASE/'results/work/W830'
# Reuse W817's pure input, powering, and equation helpers, omitting native
# initialization. These load W714 inputs and W798's pure Python checks.
file = BASE/'scripts/work/W817/core.py'
src = file.read_text()
old = types.ModuleType('old')
old.__file__ = str(file)
exec(compile(src[:src.index('def lib()')],str(file),'exec'),vars(old))
I, books, inv, sha = old.I, old.books, old.I.inv, old.I.sha
ROOT = random.Random(830).getrandbits(128)
def rng(tag):
    return random.Random(f'W830/{ROOT}/{tag}')

def save(name,data):
    raw = json.dumps(data,separators=(',',':'),ensure_ascii=False).encode()+b'\n'
    assert len(raw)<1<<20
    (OUT/(name+'.json')).write_bytes(raw)

class Model(NamedTuple):
    name: str
    b: bytes
    s: bytes
    q: bytes
    steps: tuple

    def moves(self):
        return tuple(old.power(self.s,d) if d>=0 else old.power(inv(self.s),-d)
                     for d in self.steps)+(self.q,)

def menu():
    # W714/verify.py's jump-ahead schedule and W675's reverse deal.
    s0,g,p=234899046,16807,2147483647
    states=[s0*pow(g,k,p)%p for k in range(248)]
    all_m=[]
    info={}
    for name,b,s in old.menu():
        start=I.STOPS[name]
        def shuffle(at,count=82):
            deck=list(range(83))
            for k in range(1,count+1):
                i=83-k
                j=round(i*states[at+k]/p)
                deck[i],deck[j]=deck[j],deck[i]
            return bytes(deck)
        q,t=I.screen.fy(states[start+82])
        assert t==states[start+164]
        assert shuffle(0,start)==b and shuffle(start)==s
        assert shuffle(start+82)==q==bytes(I.replay.shuffled(states[start+82]))
        for steps,label in [((1,2),'12'),((-1,1),'pm')]:
            for sign,row in [('+',q),('-',inv(q))]:
                m=Model(name+'.'+label+sign,b,s,row,steps)
                all_m.append(m)
                x,y,z=m.moves()
                diff=[sum(z[w[j]]!=w[z[j]] for j in range(83)) for w in (x,y)]
                assert min(diff)>0
                info[m.name]=dict(hashes=list(map(sha,(b,s,row))),cycle_lengths=[
                    list(map(len,old.cycles(w))) for w in (s,row)],noncommuting=diff,
                    stops=[states[start+i] for i in (0,82,164)])
    unique={(m.b,tuple(sorted(m.moves()[:2])),m.q) for m in all_m}
    assert len(unique)==len(all_m)==12
    return all_m,info

def inputs():
    rows,meta=old.common.messages()
    assert [r[0] for r in rows]==list(I.decks()['D9'][74:])
    models,settings=menu()
    data=dict(glyphs=meta,deck=sha((BASE/'results/work/W671/deck.json').read_bytes()),
              menu=settings,books={})
    for a,(book,starts,m) in books().items():
        # Independent tokenizer from W714/verify.py, including front and back matter.
        alpha=old.K.ALPHA[a==30]
        raw=(BASE/'data/reference_texts'/('kalevala_'+I.BOOKS['EN' if a==27 else 'FI']+'.txt')).read_text()
        text=I.unicodedata.normalize('NFC',raw.upper())
        words=''.join(c if c in alpha else ' ' for c in text).split()
        assert ' '.join(words)==''.join(alpha[x] for x in book)
        assert starts==[i for i in itertools.accumulate([0]+[len(w)+1 for w in words[:-1]]) if i+64<=len(book)]
        data['books'][a]=dict(m,distinct=len({book[i:i+64] for i in starts}))
    save('inputs',data)
    return rows,models

def packets(rows):
    for arm,n in [('labels',83),('head',74)]:
        for i in range(8):
            tag=arm+str(i)
            order=bytes(rng(tag).sample(range(n),n))
            head=None
            rr=rows
            if arm=='labels':
                rr=[r[:1]+bytes(order[v] for v in r[1:]) for r in rows]
            else:
                head=order
            assert all(x[0]==y[0] for x,y in zip(rr,rows))
            assert all(old.common.common(r[1:],s[1:])==old.common.common(x[1:],y[1:])
                       for (r,x),(s,y) in itertools.combinations(zip(rr,rows),2))
            yield tag,rr,head
    yield 'matched',rows,None
    yield 'full',rows,None

def encode(m,text,key):
    # Literal gather, including the last update, in Python.
    deck=m.b
    moves=[v.ljust(256,b'\0') for v in m.moves()]
    w=bytearray()
    for x in text:
        assert key[x]
        r,k=divmod(key[x]-1,2)
        w.append(deck[r])
        deck=moves[2 if x==len(key)-1 else k].translate(deck.ljust(256,b'\0'))
    return bytes(w)

def scatter(m,text,key):
    # Follow the required card back to reset without composing whole decks.
    moves=m.moves()
    w=[]
    path=[]
    for x in text:
        r,k=divmod(key[x]-1,2)
        path.append(moves[2 if x==len(key)-1 else k])
        for z in reversed(path[:-1]):
            r=z[r]
        w.append(m.b[r])
    return bytes(w)

dll=C.CDLL(str(TMP/'screen.dylib'))
ptr,ip,vp=C.c_char_p,C.c_int,C.c_void_p
callback=C.CFUNCTYPE(None,ip,ip,vp)
dll.make_index.argtypes=[ptr,vp,ip,ip,ip,ip]
dll.make_index.restype=vp
dll.drop.argtypes=[vp]
dll.drop.restype=None
dll.run.argtypes=[vp,ptr,ptr,ptr,ip,ip,ip,ptr,ip,vp,callback,C.c_double,vp]
dll.run.restype=ip
dll.safe.argtypes=[ptr,ip,ptr,ip]
dll.safe.restype=ip

class Index:
    def __init__(self,book,starts,a,route,depth=64):
        self.book,self.starts,self.a,self.route,self.depth=book,starts,a,route,depth
        assert 1<=depth<=64 and min(starts)>=0 and max(starts)+depth<=len(book)
        self.ptr=dll.make_index(book,(ip*len(starts))(*starts),len(starts),a,route,depth)
    def __del__(self):
        if getattr(self,'ptr',None):
            dll.drop(self.ptr)

    def local(self,m,w,first,remain=1800):
        best=C.create_string_buffer(len(self.starts))
        result=defaultdict(list)
        stats=(C.c_uint64*4)()
        @callback
        def emit(length,index,table):
            result[length].append((index,C.string_at(table,self.a)))
        assert len(w)==self.depth and max(w)<len(m.b) and first<=len(w)
        if remain<=0 or dll.run(self.ptr,m.b,m.s,m.q,len(m.b),*m.steps,w,first,best,emit,remain,stats):
            raise TimeoutError
        return best.raw,{t:sorted(h) for t,h in result.items()},list(stats)

def combine(x,y,route):
    # W714's code per letter, shifted by one so that slot zero is legal.
    if not route:
        seen=set()
        z=bytearray()
        for v,w in zip(x,y):
            if v and w and v!=w:
                return None
            b=max(v,w)
            if b:
                r=(b-1)//2
                if r in seen:
                    return None
                seen.add(r)
            z.append(b)
        return bytes(z)
    named={}
    owner={}
    for row in (y,x):
        for c,h in enumerate(row):
            if h:
                r=(h-1)>>1
                if owner.setdefault(r,c)!=c or named.setdefault(c,h)!=h:
                    return None
    return bytes(named.get(c,0) for c in range(len(x)))

def safe(m,key,route):
    moves=m.moves()
    if not route:
        return bool(dll.safe(key,len(key),b''.join(moves),len(m.b)))
    slots=[(h-1)//2 for h in key if h]
    for c,h in enumerate(key):
        if h:
            r,k=divmod(h-1,2)
            move=moves[2 if c==len(key)-1 else k]
            if any(move[j]==r for j in slots):
                return False
    return True

def join(m,sides,local,tiers,route,deadline,limit=2_000_000):
    ans=[]
    visited=set()
    for lengths in tiers:
        left,right=[hits.get(t,[]) for hits,t in zip(local,lengths)]
        matches=set()
        safe_pairs=set()
        passed=[]
        for (i,key1),(j,key2) in itertools.product(left,right):
            if (i,j) not in visited:
                if len(visited)>=limit:
                    raise old.Cap('joins')
                visited.add((i,j))
            if time.process_time()>=deadline:
                raise TimeoutError
            key=combine(key1,key2,route)
            if key is None:
                continue
            for (ix,w),h,t in zip(sides,(i,j),lengths):
                off=ix.starts[h]
                check=scatter if route else encode
                assert check(m,ix.book[off:off+t],key)==w[:t]
            ok=safe(m,key,route)
            matches.add((i,j))
            passed.append((i,j,key,ok))
            if ok:
                safe_pairs.add((i,j))
        n1,n2=(len({h for h,_ in arr}) for arr in (left,right))
        sz1,sz2=(len(v[0].starts) for v in sides)
        split=[(sz1-n1)*sz2,n1*(sz2-n2),n1*n2-len(matches),len(matches)]
        assert sum(split)==sz1*sz2
        ans.append((split,len(safe_pairs),len(left)*len(right),sorted(passed)))
    return ans,len(visited)

TIERS=((24,20),(40,40),(64,64))
def paired(m,indices,ws,remaining,tiers=TIERS,limit=2_000_000):
    results=[]
    stats=[]
    for route in (0,1):
        tic=time.process_time()
        deadline=tic+remaining[route]
        sides=list(zip(indices[route],ws))
        a,b=[ix.local(m,w,t,deadline-time.process_time()) for (ix,w),t in zip(sides,tiers[0])]
        joins,count=join(m,sides,(a[1],b[1]),tiers,route,deadline,limit)
        dt=time.process_time()-tic
        remaining[route]-=dt
        if remaining[route]<0:
            raise TimeoutError
        results.append((a[:2],b[:2],joins,count))
        stats.append([a[2],b[2]])
    assert results[0]==results[1]
    return results[0],stats
