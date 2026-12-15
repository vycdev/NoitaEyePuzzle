"""Follow-up 6. Arbitrary space insertion into contiguous book letters."""
from common import (TMP,Model,menu,books,messages,packets,rng,remap,
                    ptr,integer,Cap,save,banks)
from contextlib import contextmanager
import ctypes as C
from itertools import product, permutations
import sys
import time

lib=C.CDLL(str(TMP/'spaces.dylib'))
lib.sp_index.argtypes=[ptr,integer,integer,integer]
lib.sp_index.restype=C.c_void_p
lib.sp_free.argtypes=[C.c_void_p]
lib.sp_free.restype=None
lib.space_compare.argtypes=[C.c_void_p,ptr,ptr,C.POINTER(C.c_longlong),C.POINTER(C.c_double)]
lib.space_compare.restype=integer

@contextmanager
def index(text,starts,n):
    t=lib.sp_index(text,len(text),starts,n)
    try: yield t
    finally: lib.sp_free(t)

def trial(idx,m,w,budget):
    out=(C.c_longlong*5)()
    if not lib.space_compare(idx,m.pack((b'',b'')),w,out,budget): raise Cap('CPU')
    return list(out)

def emit(m,word,r,bits):
    d=m.b
    w=bytearray()
    for c,on in zip(word,bits):
        w.append(d[r[c]])
        d=[d[j] for j in m.s]
        if on:
            i,j=m.x[c],m.y[c]
            d[i],d[j]=d[j],d[i]
    return bytes(w)

def controls():
    rand=rng('spacing')
    budget=(C.c_double*2)(15,15)
    text=b'\0\1\1\0\1'
    n=4
    tested=yes=0
    with index(text,len(text),n) as trie:
        for iteration in range(10):
            perm=lambda:bytes(rand.sample(range(6),6))
            q=perm()
            m=Model(perm(),perm(),q[:3],q[3:6])
            expected={}
            for mask in product((False,True),repeat=n):
                need=n-sum(mask)
                for i in range(len(text)-need+1 if need else 1):
                    letters=iter(text[i:i+need])
                    x=bytes(2 if z else next(letters) for z in mask)
                    unique=sorted(set(x))
                    for slots in permutations(range(6),len(unique)):
                        if any(m.s[u] in slots for u in slots):continue
                        for bits in product([0,1],repeat=n-1):
                            w=emit(m,x,dict(zip(unique,slots)),bits+(0,))
                            expected.setdefault(w,set()).add((i,mask))
            for w in product(range(6),repeat=n):
                w=bytes(w)
                b=trial(trie,m,w,budget)
                assert b[2]==len(expected.get(w,()))
                tested+=1
                yes+=int(b[2]>0)
    plants=0
    for a,(book,_,_) in books().items():
        text=book.replace(bytes([a-1]),b'')[:128]
        with index(text,len(text),24) as t:
            for j,m in enumerate(menu(a).values()):
                slots=banks(m.s,a).draw(rand)
                spaces=[True,True]+[rand.getrandbits(1) for _ in range(21)]+[True]
                if j==0: spaces=[True]*24
                it=iter(text[len(text)-(24-sum(spaces)):])
                word=bytes(a-1 if z else next(it) for z in spaces)
                w=emit(m,word,slots,rand.choices([0,1],k=24))
                assert trial(t,m,w,budget)[2]>0
                plants+=1
    return tested,yes,plants

def run(full,limits):
    info=dict(completed=False,packets={})
    if not full:
        info['tests']=controls()
        print('controls',info['tests'],flush=True)
    rows,_=messages()
    budget=(C.c_double*2)(*limits)
    build=0
    for a,(book,_,_) in books().items():
        text=book.replace(bytes([a-1]),b'')
        total=len(text) if full else 1000
        start=time.process_time()
        with index(text,total,24) as t:
            build+=time.process_time()-start
            for tag,rr,head in packets(rows):
                if (tag=='full')!=full:continue
                result=info['packets'].setdefault(tag,[])
                for name,m in menu(a).items():
                    for f in (1,3):
                        res=trial(t,remap(m,head),rr[0][f:f+24],budget)
                        result.append([a,name,f,total,*res])
        info['cpu']=[x-y for x,y in zip(limits,budget)]
        print(a,info['cpu'],max(r[4] for r in result),sum(r[6] for r in result),flush=True)
    info.update(completed=True,build=build)
    save('spaces_'+('full' if full else 'pilot')+'.json',info)

if __name__=='__main__': run(sys.argv[1]=='full',list(map(float,sys.argv[2:4])))
