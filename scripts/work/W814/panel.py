"""One panel at a time, no common bank or size condition, marks per visit."""
from time import process_time as cpu
from setup814 import TMP, K, A, C, deals, rng, eyes, packets, save, physical
from literal814 import pack
import itertools as it
import ctypes as ct
from collections import Counter

lib=ct.CDLL(str(TMP/'panel.dylib'))
P,I=ct.c_char_p,ct.c_int
lib.panels.argtypes=[I]*3+[P]*4+[I]*2+[ct.POINTER(I)]
lib.panels.restype=None

def grid(n,b,s,q,obs,f,variant=2,cap=500000):
    h=len(obs)
    size=3*h*(n-1 if not variant else n*n-(n-1 if variant==1 else 0))
    blob=b''.join(bytes([len(w)])+bytes(w).ljust(142,b'\0') for w in obs)
    z=(I*size)()
    lib.panels(n,h,f,b,s,q,blob,variant,cap,z)
    return z

def tiny():
    n=3
    b=bytes(range(n))
    count=0
    marks=list(it.product(range(2),repeat=4))
    plain=list(it.product(b,repeat=4))
    arms=0
    for s,q in it.product(map(bytes,it.permutations(b)),repeat=2):
        for a,c in it.product(b,repeat=2):
            valid=set([b''])
            for reads in plain:
                for bits in marks:
                    deck=b
                    labels=b''
                    for t,(r,v) in enumerate(zip(reads,bits)):
                        labels+=bytes([deck[r]])
                        deck=[deck[j] for j in s]
                        if v:
                            x,y=q[r],q[(a*r+c)%n]
                            deck[x],deck[y]=deck[y],deck[x]
                        if deck.index(labels[-1]) in reads: break
                    else:
                        valid.add(labels)
            # Replacing the tail by the last reader need not be safe
            # unless the tail repeats the last safe action as well.
            prefixes={x[:k] for x in valid for k in range(5)}
            if a==0 and c==0:
                table=grid(n,b,s,q,plain,0)
                arms+=int(-1 in grid(n,b,s,q,plain,0,cap=0)[::3])
            for i,w in enumerate(plain):
                expect=max(k for k in range(5) if bytes(w[:k]) in prefixes)
                assert table[((a*n+c)*len(plain)+i)*3]==expect
                count+=1
    assert arms
    return count

def plants():
    total=0
    for i in range(48):
        b,s,q=deals()[i%6]
        rand=rng('single/'+str(i))
        alpha=K.ALPHA[(i//6)%2]
        book=A.books()[len(alpha)][0]
        bank=A.banks(s,len(alpha)).draw(rand)
        d=rand.randrange(1,83)
        f=1+2*((i//12)%2)
        obs=[];paths=[]
        variable={}
        for h,L in enumerate(C.LENS):
            j=rand.randrange(len(book)-L)
            deck=b
            path=[];row=bytearray([K.C0[h],66,5][:f])
            for ch in book[j:j+L+1-f]:
                x=bank[ch]
                row.append(deck[x])
                deck=[deck[u] for u in s]
                a,c=q[x],q[(x+d)%83]
                on=rand.randrange(2)
                if on:
                    deck[a],deck[c]=deck[c],deck[a]
                    if deck.index(row[-1]) in bank:
                        on=0
                        deck[c],deck[a]=deck[a],deck[c]
                variable.setdefault(x,set()).add(on)
                path.append((x,on))
            obs.append(bytes(row));paths.append(path)
        assert any(len(t)>1 for t in variable.values())
        physical([r[f:] for r in obs],b,s,q,d,paths,True,83)
        # Query only the chosen law by restricting the second list
        # through a direct one-law binding.
        buf=(I*27)()
        guide=b''.join(bytes(v for _,v in p).ljust(143,b'\0') for p in paths)
        lib.single(83,9,f,b,s,q,pack([w[:f+20] for w in obs]),1,d,500000,buf,None)
        assert all(t==20 for t in buf[::3])
        lib.single(83,9,f,b,s,q,pack(obs),1,d,500000,buf,guide)
        for h,row in enumerate(obs):
            assert buf[h*3]==len(row)-f
            total+=1
    return total

def run(name,models,obs,variant):
    begin=cpu()
    peaks=[0]*9
    hist=Counter()
    maxima=[0,0]
    cost=[0,0]
    passes=0
    all_depths=[]
    by_law=[]
    for m,(b,s,q) in enumerate(models):
        for f in (1,3):
            values=grid(83,b,s,q,obs,f,variant)
            lengths=values[::3]
            for i in (0,1):
                u=values[1+i::3]
                maxima[i]=max(maxima[i],max(u))
                cost[i]+=sum(u)
            hist.update(lengths)
            by_law.append([m,f,max(lengths),lengths.count(-1)])
            if name=='eye' and not variant: all_depths.extend(lengths)
            for h in range(9):
                parts=lengths[h::9]
                peaks[h]=max(peaks[h],max(parts))
                passes+=parts.count(len(obs[h])-f)
    if all_depths: save('single_depths',all_depths)
    return dict(cpu=cpu()-begin,cells=sum(hist.values()),full=passes,caps=hist[-1],
                longest=peaks,hist=hist,splits=cost,maxsplit=maxima,by_law=by_law)

if __name__=='__main__':
    lib.single.argtypes=[I]*3+[P]*4+[I]*3+[ct.POINTER(I),P]
    lib.single.restype=None
    start=cpu()
    info=dict(tiny=tiny(),practice=plants(),cpu=cpu()-start)
    print(info,flush=True)
    obs,_=eyes()
    for variant,arm in enumerate(['offset','additional']):
        info[arm]={}
        for name,models,rows in packets(obs):
            u=run(name,models,rows,variant)
            print(arm,name,round(u['cpu'],3),u['longest'],u['full'],u['caps'],u['maxsplit'],flush=True)
            info[arm][name]=u
            save('single',info)
            if variant and name=='label0' and u['cpu']*19>150: break
            if name!='eye' and cpu()-start>175: raise RuntimeError('comparison limit')
