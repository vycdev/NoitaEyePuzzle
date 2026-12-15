"""Arbitrary partner at each of at most k marked readers. No output assignments."""
from setup814 import K,A,C,TMP,deals,rng,eyes,packets,save
from time import process_time as cpu
from collections import Counter
import ctypes as ct
import itertools as it
P,I=ct.c_char_p,ct.c_int
lib=ct.CDLL(str(TMP/'sparse.dylib'))
lib.sparse.argtypes=[I]*3+[P]*4+[I]*3+[P,ct.POINTER(ct.c_longlong)]
lib.sparse.restype=I

def solve(b,s,q,obs,f,k,limit=37,cap=500000,guide=None):
    raw=b''.join(bytes([len(w)])+bytes(w).ljust(142,b'\0') for w in obs)
    z=(ct.c_longlong*7)()
    code=lib.sparse(len(b),len(obs),f,b,s,q,raw,k,limit,cap,guide,z)
    return [code,*z]

def tiny():
    n=3
    b=bytes(range(n))
    count=good=0
    limited=False
    for s,q in it.product(map(bytes,it.permutations(b)),repeat=2):
        pairs=list(it.product(map(bytes,it.product(b,repeat=3)),repeat=2))
        cost={}
        for y in it.product(b,repeat=n):
            active=sum(i!=j for i,j in zip(q,y))
            for path in pairs:
                R=set(b''.join(path))
                if len(R)>2: continue
                out=[]
                lands=set()
                for w in path:
                    deck=b
                    labels=bytearray()
                    for r in w:
                        labels.append(deck[r])
                        deck=[deck[j] for j in s]
                        deck[y[r]],deck[q[r]]=deck[q[r]],deck[y[r]]
                        lands.add(deck.index(labels[-1]))
                    out.append(bytes(labels))
                if not lands&R: cost[tuple(out)]=min(active,cost.get(tuple(out),4))
        for obs in pairs:
            for k in range(3):
                z=solve(b,s,q,obs,0,k,2)
                assert z[0]==int(cost.get(obs,4)<=k)
                if z[1] and not limited:
                    assert solve(b,s,q,obs,0,k,2,cap=0)[0]==-1
                    limited=True
                count+=1;good+=z[0]
    assert limited
    return count,good

def plants():
    for i in range(48):
        b,s,q=deals()[i%6]
        rand=rng('sparse/'+str(i))
        f=1 if i//6%2 else 3
        alpha=K.ALPHA[(i//12)%2]
        book=A.books()[len(alpha)][0]
        bank=A.banks(s,len(alpha)).draw(rand)
        y=list(q)
        k=4+i%2
        for r in rand.sample(bank,k):
            for a in rand.sample(range(83),83):
                if a==q[r]: continue
                z=s.index(r)
                if z in (a,q[r]): z^=a^q[r]
                if z not in bank:
                    y[r]=a
                    break
            else: raise AssertionError('no partner')
        obs=[]
        for h,L in enumerate(C.LENS):
            j=rand.randrange(len(book)-L)
            w=bytearray([K.C0[h],66,5][:f])
            deck=b
            for t in book[j:j+L+1-f]:
                r=bank[t]
                w.append(deck[r])
                deck=[deck[x] for x in s]
                deck[q[r]],deck[y[r]]=deck[y[r]],deck[q[r]]
                assert deck.index(w[-1]) not in bank
            obs.append(bytes(w))
        assert solve(b,s,q,obs,f,k,guide=bytes(y))[0]==1
        assert solve(b,s,q,[w[:f+8] for w in obs],f,k)[0]==1
    return 48

if __name__=='__main__':
    st=cpu()
    summary=dict(tiny=tiny(),supplied=plants(),checks_cpu=cpu()-st)
    print(summary,flush=True)
    stats=summary['packets']={}
    rows,_=eyes()
    for name,laws,obs in packets(rows):
        start=cpu()
        results=[]
        deadline=st+570 if name!='eye' else start+1400
        for m,(b,s,q) in enumerate(laws):
            for f in [1,3]:
                for k in [5,4]:
                    assert cpu()<deadline
                    z=solve(b,s,q,obs,f,k)
                    results.append([m,f,k,*z])
                    if not z[0]: break
        stats[name]=dict(cpu=cpu()-start,cells=results)
        print(name,round(cpu()-start,3),Counter((r[2],r[3]) for r in results),flush=True)
        save('sparse',summary)
