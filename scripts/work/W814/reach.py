"""Both computations are checked at every event. Store counts only."""
import ctypes as ct
from time import process_time as cpu
from collections import Counter
from setup814 import TMP, K, C, A, deals, rng, eyes, packets, save
from literal814 import pack
lib=ct.CDLL(str(TMP/'reach.dylib'))
P,I=ct.c_char_p,ct.c_int
lib.grid.argtypes=[I]*3+[P]*4+[I]*2+[ct.POINTER(I),P]
lib.grid.restype=None

def checks():
    n=lib.tiny_reach()
    assert n==36*9*81*16
    unsafe=0
    for i in range(48):
        b,s,q=deals()[i%6]
        rand=rng('reach/'+str(i))
        a,c=i*7%83,rand.randrange(83)
        f=[1,3][i//6%2]
        alpha=K.ALPHA[i//12%2]
        book=A.books()[len(alpha)][0]
        slots=rand.sample(range(83),len(alpha))
        rows=[]
        readers=b''
        doubles=0
        for h,l in enumerate(C.LENS):
            j=rand.randrange(len(book)-l)
            deck=b
            path=bytearray()
            row=bytes([K.C0[h],66,5])[:f]
            for t in book[j:j+l+1-f]:
                r=slots[t]
                path.append(r)
                row+=bytes([deck[r]])
                deck=[deck[x] for x in s]
                if rand.randrange(2):
                    x,y=q[r],q[(a*r+c)%83]
                    deck[x],deck[y]=deck[y],deck[x]
                doubles+=deck.index(row[-1]) in slots
            readers+=bytes(path).ljust(143,b'\0')
            rows.append(row)
        z=(I*6)()
        lib.grid(83,9,f,b,s,q,pack(rows),a,c,z,readers)
        assert z[3]<=len(alpha) and z[5]==sum(C.LENS)-9*(f-1)
        unsafe+=bool(doubles)
    return dict(tiny=n,plants=48,unsafe=unsafe)

def stats(rows):
    return dict(cells=len(rows),open=sum(r[2]<0 for r in rows),
                clocks=[Counter(r[j] for r in rows) for j in range(3)],
                minimum=min(r[3] for r in rows),events=sum(r[5] for r in rows))

def run():
    start=cpu()
    summary=checks()
    print(summary,flush=True)
    summary['checks_cpu']=cpu()-start
    obs,_=eyes()
    packets_out=summary['packets']={}
    for name,laws,rows in packets(obs):
        st=cpu()
        body=pack(rows)
        full=[]
        by_base=[]
        core=[]
        for m,(b,s,q) in enumerate(laws):
            for f in [1,3]:
                grid=(I*(6*83*83))()
                lib.grid(83,9,f,b,s,q,body,-1,-1,grid,None)
                local=[grid[i:i+6] for i in range(0,len(grid),6)]
                by_base.append([m,f,sum(x[2]<0 for x in local),min(r[3] for r in local)])
                core.extend(local[84:166])
                full.extend(local)
                if name!='eye' and cpu()-start>210: raise RuntimeError('comparison limit')
                if name=='eye' and cpu()-st>1450: raise RuntimeError('eye limit')
        info=packets_out[name]=dict(all=stats(full),primary=stats(core),by_base=by_base,cpu=cpu()-st)
        print(name,info['cpu'],info['all']['open'],info['all']['minimum'],info['primary'],flush=True)
        if name=='eye':
            save('reach_core',core)
        save('reach',summary)

if __name__=='__main__': run()
