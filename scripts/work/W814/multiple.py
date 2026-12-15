"""Hit the necessary sets first, then propagate surviving distance sets."""
from setup814 import K, A, TMP, deals, rng, eyes, packets, save
from time import process_time as cpu
from math import comb
import ctypes as ct
import itertools as it
P,I=ct.c_char_p,ct.c_int
lib=ct.CDLL(str(TMP/'multiple.dylib'))
lib.multi.argtypes=[I]*3+[P]*4+[I,ct.POINTER(I),ct.POINTER(I),I,P,P]
lib.multi.restype=I

def supplied(b,s,q,ds,paths,marks):
    n=len(b)
    rows=[]
    bank=set(it.chain.from_iterable(paths))
    for slots,bits in zip(paths,marks):
        deck=b
        w=bytearray()
        for r,d in zip(slots,bits):
            w.append(deck[r])
            deck=[deck[i] for i in s]
            x,y=q[r],q[(r+d)%n]
            deck[x],deck[y]=deck[y],deck[x]
            if deck.index(w[-1]) in bank: return 0
        rows.append(w)
    tr=b''.join(map(bytes,paths))
    assert lib.multi(n,len(rows),len(rows[0]),b,s,q,b''.join(rows),len(ds),
                     None,None,0,tr,bytes(ds))
    return 1

def checks():
    b=bytes(range(4))
    tiny=0
    rand=rng('multiple')
    for s,q in it.product(map(bytes,it.permutations(b)),repeat=2):
        for i in range(24):
            bank=rand.sample(range(4),2)
            paths=[rand.choices(bank,k=4) for _ in range(2)]
            marks=[rand.choices(b,k=4) for _ in range(2)]
            tiny+=supplied(b,s,q,[1,2,3],paths,marks)
    assert tiny>100
    for i in range(48):
        b,s,q=deals()[i%6]
        alpha=K.ALPHA[(i//6)%2]
        book=A.books()[len(alpha)][0]
        bank=A.banks(s,len(alpha)).draw(rand)
        ds=rand.sample(range(1,83),3+i%2)
        paths=[];marks=[]
        for _ in range(9):
            j=rand.randrange(len(book)-16)
            path=[bank[v] for v in book[j:j+16]]
            choices=[]
            for r in path:
                legal=[0]
                for d in ds:
                    x,y=q[r],q[(r+d)%83]
                    z=s.index(r)
                    if z in (x,y): z^=x^y
                    if z not in bank: legal.append(d)
                choices.append(rand.choice(legal))
            paths.append(path);marks.append(choices)
        assert supplied(b,s,q,ds,paths,marks)
    return tiny

def run(name,models,rows,k,deadline,pilot=False):
    start=cpu()
    cells=[]
    unresolved=[]
    cap=5000
    for m,(b,s,q) in enumerate(models):
        for f in [1,3]:
            buf=(I*14)()
            left=(I*(cap*k))()
            w=b''.join(r[f:f+16] for r in rows)
            count=lib.multi(83,9,16,b,s,q,w,k,buf,None if pilot else left,cap,None,None)
            if pilot: assert not count
            assert sum(buf)+count==comb(82,k)
            cells.append([m,f,count,list(buf)[:13 if pilot else 14]])
            unresolved.extend([m,f]+left[i*k:i*k+k] for i in range(min(count,cap)))
            if cpu()>deadline: return None
    if name=='eye' and len(unresolved)<25000:save('multi_open'+str(k),unresolved)
    return dict(cpu=cpu()-start,cells=cells,open=sum(x[2] for x in cells),
                direct=sum(x[3][0] for x in cells))

if __name__=='__main__':
    start=cpu()
    info=dict(tiny=checks(),practice=48,checks_cpu=cpu()-start)
    print(info,flush=True)
    rows,_=eyes()
    name,models,obs=next(packets(rows))
    pilot=run(name,models,obs,3,start+91,pilot=True)
    assert pilot is not None
    save('multi_pilot',dict(info,**{'3':{name:pilot}}))
    for k in (3,4):
        info[k]={}
        for name,models,obs in packets(rows):
            result=run(name,models,obs,k,start+91 if name!='eye' else cpu()+500)
            if result is None: raise RuntimeError('time limit')
            print(k,name,result['cpu'],result['direct'],result['open'],flush=True)
            info[k][name]=result
            save('multi',info)
            if name=='label0' and result['cpu']*19>91-(cpu()-start): break
        if 'eye' not in info[k] or any(z['open'] for z in info[k].values()): break
