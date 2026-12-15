"""Rebase Q by every affine permutation, including reverse traversals."""
from setup814 import K,A,TMP,deals,rng,eyes,packets,save
from time import process_time as cpu
from math import comb
import ctypes as ct
import itertools as it
P,I=ct.c_char_p,ct.c_int
lib=ct.CDLL(str(TMP/'stride.dylib'))
lib.stride.argtypes=[I]*3+[P]*4+[ct.POINTER(I)]*2+[I,P]+[I]*3
lib.stride.restype=I

def sample(b,s,q,a,u,v,paths,bits):
    bank=set(it.chain.from_iterable(paths))
    n=len(s)
    w=bytearray()
    for path,marks in zip(paths,bits):
        deck=b
        for r,k in zip(path,marks):
            w.append(deck[r])
            deck=[deck[j] for j in s]
            if k:
                i,j=q[a*(r+u)%n],q[a*(r+v)%n]
                deck[i],deck[j]=deck[j],deck[i]
            if deck.index(w[-1]) in bank: return 0
    z=(I*3)()
    assert lib.stride(n,len(paths),len(paths[0]),b,s,q,bytes(w),z,None,0,b''.join(paths),a,u,v)==1
    return 1

def checks():
    b=bytes(range(3))
    total=0
    for s,q in it.product(map(bytes,it.permutations(b)),repeat=2):
        for a,(u,v) in it.product((1,2),it.combinations(b,2)):
            for w in it.product(b,repeat=3):
                for bits in it.product((0,1),repeat=3):
                    total+=sample(b,s,q,a,u,v,[bytes(w)],[bits])
    for i in range(48):
        b,s,q=deals()[i%6]
        rand=rng('stride'+str(i))
        a=rand.randrange(1,83)
        u,v=sorted(rand.sample(range(83),2))
        alpha=K.ALPHA[(i//6)%2]
        book=A.books()[len(alpha)][0]
        bank=A.banks(s,len(alpha)).draw(rand)
        paths=[];marks=[]
        for _ in range(9):
            j=rand.randrange(len(book)-16)
            path=bytes(bank[x] for x in book[j:j+16])
            paths.append(path)
            use=[]
            for r in path:
                y,z=q[a*(r+u)%83],q[a*(r+v)%83]
                dest=s.index(r)
                if dest in (y,z): dest^=y^z
                use.append(rand.randrange(2) and dest not in bank)
            marks.append(use)
        assert sample(b,s,q,a,u,v,paths,marks)
    return total

def run(name,models,obs,end):
    st=cpu()
    cells=[]
    cases=[]
    for m,(b,s,q) in enumerate(models):
        for f in (1,3):
            w=b''.join(r[f:f+16] for r in obs)
            z=(I*3)()
            buf=(I*3000)()
            n=lib.stride(83,9,16,b,s,q,w,z,buf,1000,None,0,0,0)
            assert sum(z)+n==82*comb(83,2)
            cells.append([m,f,*z,n])
            if n: cases.extend([m,f,*buf[3*i:3*i+3]] for i in range(min(n,1000)))
            if cpu()>end: return None
    return dict(cpu=cpu()-st,cells=cells,remaining=cases)

if __name__=='__main__':
    st=cpu()
    summary=dict(tiny=checks(),practice=48,checks_cpu=cpu()-st)
    print(summary,flush=True)
    stats=summary['packets']={}
    rows,_=eyes()
    for name,laws,obs in packets(rows):
        result=run(name,laws,obs,st+26 if name!='eye' else cpu()+300)
        if result is None: break
        stats[name]=result
        print(name,result['cpu'],list(map(sum,zip(*result['cells'])))[2:],flush=True)
        save('stride',summary)
        if name=='label0' and result['cpu']*18+summary['checks_cpu']>27: break
