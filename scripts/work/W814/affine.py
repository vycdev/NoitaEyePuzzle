"""Both endpoint indices affine. All formulas common across panels."""
from setup814 import K,A,TMP,rng,deals,eyes,packets,save
from time import process_time as cpu
from math import comb
import ctypes as ct
import itertools as it
P,I=ct.c_char_p,ct.c_int
lib=ct.CDLL(str(TMP/'affine.dylib'))
lib.affine.argtypes=[I]*3+[P]*4+[ct.POINTER(I)]*2+[I,P,I,I]
lib.affine.restype=I

def ends(q,r,codes):
    n=len(q)
    return [q[(v//n*r+v%n)%n] for v in codes]

def checks(recheck=None):
    # Exhaust n=3 with every affine pair and mask. Any actually legal
    # path must be in the set that survived both necessary screens.
    tiny=legal=0
    n=3
    b=bytes(range(n))
    table=list(it.combinations(range(9),2))+[(0,0)]
    for s,q in it.product(map(bytes,it.permutations(b)),repeat=2):
        for w in map(bytes,it.product(b,repeat=3)):
            z=(I*3)()
            residual=(I*74)()
            count=lib.affine(n,1,3,b,s,q,w,z,residual,37,None,0,0)
            valid=set(zip(residual[:2*count:2],residual[1:2*count:2]))
            assert sum(z)+len(valid)==len(table)
            for pair in table:
                for mask in range(8):
                    deck=b
                    R=set()
                    land=set()
                    for i,g in enumerate(w):
                        r=deck.index(g)
                        R.add(r)
                        deck=[deck[j] for j in s]
                        if mask>>i&1:
                            x,y=ends(q,r,pair)
                            deck[x],deck[y]=deck[y],deck[x]
                        land.add(deck.index(g))
                    if R.isdisjoint(land):
                        if recheck is not None: assert recheck(n,1,3,b,s,q,w,None,*pair)
                        legal+=1
                        assert pair in valid
                    tiny+=1
    for i in range(48):
        b,s,q=deals()[i%6]
        rand=rng('affine/'+str(i))
        codes=rand.sample(range(83*83),2)
        if i%4==0: codes[0]%=83
        if i%8==0: codes[1]%=83
        alpha=K.ALPHA[(i//6)%2]
        book=A.books()[len(alpha)][0]
        bank=A.banks(s,len(alpha)).draw(rand)
        path=bytearray()
        w=bytearray()
        for h in range(9):
            deck=b
            j=rand.randrange(len(book)-16)
            for t in book[j:j+16]:
                r=bank[t]
                w.append(deck[r])
                path.append(r)
                deck=[deck[k] for k in s]
                x,y=ends(q,r,codes)
                if rand.randrange(2):
                    deck[x],deck[y]=deck[y],deck[x]
                    if deck.index(w[-1]) in bank:
                        deck[x],deck[y]=deck[y],deck[x]
        if recheck is not None:
            assert recheck(83,9,16,b,s,q,bytes(w),None,*codes)
        else:
            assert lib.affine(83,9,16,b,s,q,bytes(w),None,None,0,bytes(path),*codes)
    return tiny,legal

def run(name,models,obs,end):
    st=cpu()
    cells=[]
    cases=[]
    for m,(b,s,q) in enumerate(models):
        for f in (1,3):
            w=b''.join(r[f:f+16] for r in obs)
            z=(I*3)()
            buf=(I*20000)()
            n=lib.affine(83,9,16,b,s,q,w,z,buf,10000,None,0,0)
            assert sum(z)+n==comb(6889,2)+1
            cells.append([m,f,*z,n])
            if n: cases.extend([m,f,*buf[2*i:2*i+2]] for i in range(min(n,10000)))
            if cpu()>end: return None
    return dict(cpu=cpu()-st,cells=cells,remaining=cases)

if __name__=='__main__':
    st=cpu()
    summary=dict(tiny=checks(),practice=48,checks_cpu=cpu()-st)
    print(summary,flush=True)
    stats=summary['packets']={}
    rows,_=eyes()
    for name,laws,obs in packets(rows):
        result=run(name,laws,obs,st+340 if name!='eye' else cpu()+500)
        if result is None: break
        stats[name]=result
        print(name,result['cpu'],list(map(sum,zip(*result['cells'])))[2:],flush=True)
        save('affine',summary)
        if name=='label0' and result['cpu']*18+summary['checks_cpu']>350: break
