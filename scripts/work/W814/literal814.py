"""Enumerate complete literal settings and verify every panel that reaches its end."""
import ctypes as ct
import itertools as it
import time
from setup814 import (K, A, TMP, save, load, deals, eyes, packets, order, greedy, physical)

lib=ct.CDLL(str(TMP/'literal.dylib'))
P,I=ct.c_char_p,ct.c_int
lib.law.argtypes=[P,P,P,I,P,P,P]+[ct.POINTER(I)]*3+[I]*4
lib.law.restype=None
lib.unmarked.argtypes=[P,I,ct.POINTER(ct.c_uint64)]
lib.unmarked.restype=None
keys,marks=(b''.join(r.ljust(30,b'\0') for r in col)
            for col in zip(*(order(*t) for t in it.product(range(2),range(8),range(2)))))
assert all(any(marks[i:i+30]) for i in range(0,len(marks),30))
# Up to 32 x 83 x 2 x 9 panels per law. Reuse this buffer for all.
size=32*83*2*9
hits=(I*(146*size))()

def baseline():
    out=[]
    for b,s,q in deals():
        for a in [27,30]:
            z=(ct.c_uint64*2)()
            lib.unmarked(s,a,z)
            assert z[0]+(z[1]<<64)==A.banks(s,a).total
            out.append(A.banks(s,a).total)
    return out

def pack(obs):
    assert len(obs)==9 and all(3<len(row)<=142 for row in obs)
    return b''.join(bytes([len(row)])+row.ljust(142,b'\0') for row in obs)

def check(b,s,q,obs,blob,d,stats,key=-1,start=-1,frame=0):
    n=(I*2)()
    lib.law(b,s,q,d,keys,marks,blob,stats,n,hits,size,key,start,frame)
    complete=[]
    for i in range(n[1]):
        k,z,f,h=hits[146*i:146*i+4]
        text=bytes(hits[146*i+4:146*i+4+len(obs[h])-f])
        slots,on=greedy(s,q,d,k//16,k//2%8,k%2,z)
        path=[(slots[x],on[x]) for x in text]
        physical([obs[h][f:]],b,s,q,d,[path],False,len(slots))
        # Replay against the entire bank including never-read letters.
        out=obs[h][:f]
        deck=b
        for r,v in path:
            out+=bytes([deck[r]])
            deck=[deck[j] for j in s]
            if v:
                x,y=q[r],q[(r+d)%83]
                deck[x],deck[y]=deck[y],deck[x]
            assert out[-1] not in {deck[j] for j in slots}
        assert out==obs[h]
        complete.append([k,z,f,h,''.join(K.ALPHA[k//16][j] for j in text)])
    return n[0],complete

def stats_array():
    return (I*(202*8))()

def group(v,n):
    total,joint=v[:2]
    fill=v[2:33]
    stopped=v[33:175]
    outside,best,whole=[v[i:i+9] for i in range(175,202,9)]
    assert sum(fill)==total==82*83*8 and sum(fill[n+1:])==0
    assert sum(stopped)+sum(whole)==9*fill[n] and stopped[0]==sum(outside)
    return dict(total=total,all=joint,full=fill[n],fill=fill[:n+1],outside=outside,
                stop={i:x for i,x in enumerate(stopped) if x},best=best,whole=whole)

def main():
    assert load('practice')['packets']==48
    obs,_=eyes()
    out={}
    base=baseline()
    # Different common shuffles cannot yield identical moves even if
    # a post-exchange is applied in both. Within one common shuffle, at
    # least one marked reader identifies the offset uniquely.
    dist=min(sum(x!=y for x,y in zip(s,t)) for (_,s,_),(_,t,_) in it.combinations(deals(),2))
    assert dist>4
    budget=599.
    for name,models,rows in packets(obs):
        if name=='eye': budget=1499.
        blob=pack(rows)
        st=time.process_time()
        parts=[]
        unique=0
        complete=[]
        for mi,(b,s,q) in enumerate(models):
            data=stats_array()
            for d in range(1,83):
                assert time.process_time()-st<budget
                a,hits1=check(b,s,q,rows,blob,d,data)
                unique+=2*a
                complete.extend([[mi,d]+hit for hit in hits1])
            parts.extend(group(data[j*202:j*202+202],30 if j%4>=2 else 27) for j in range(8))
        sec=time.process_time()-st
        assert sec<budget
        budget-=sec
        sample=dict(total=sum(g['total'] for g in parts),full=sum(g['full'] for g in parts),
                    first=sum(sum(g['outside']) for g in parts),max=max(max(g['best']) for g in parts),
                    cpu=sec,unique=unique,hits=complete)
        assert len(complete)==sum(sum(g['whole']) for g in parts)
        print(name,sample,flush=True)
        if name=='eye': save('literal_cells',parts)
        out[name]=sample
        save('literal',dict(unmarked=base,min_distance=dist,packets=out))

if __name__=='__main__': main()
