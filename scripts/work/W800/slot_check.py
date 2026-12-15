"""Cross-check previously capped null classifications by two graph traversals."""
from orbits import *

def checker(labels,dll):
    verts=sorted(set(labels)|{i+1 for i in labels})
    pos={x:i for i,x in enumerate(verts)}
    m=len(verts)
    actions=(C.c_int*m)(*(pos[labels[i]] if i in labels else -1 for i in verts))
    assert all(verts[pos[i]+1]==i+1 for i in labels)
    def score(z):
        prior=bytes(z.get(i-1,255) for i in verts)
        now=bytes(z.get(i,255) for i in verts)
        result=dll.audit(m,actions,prior,now)
        # Elsewhere there are only immediate neighbour obligations.
        if result==2 and any(z.get(i+1)==x for i,x in z.items()):result=1
        return ('joint conflict','universal conflict','compatible')[result]
    return score

def controls(dll):
    r=rng('slot-audit')
    hist=Counter()
    for edges in [[(0,160),(1,161),(160,320),(161,321),(2,322)],EDGES]:
        groups=components(edges)
        pairs=set(close(groups))
        runs=implied(edges)
        score=checker(groups,dll)
        for t in range(24):
            if edges==EDGES:
                texts,_=w.packet('EN',1,list(map(len,w.inputs())),r)
                rows,_,_=w.internal(texts,'EN',w.DECKS[82],1,r)
                z={p*160+j:x for p,row in enumerate(rows) for j,x in enumerate(row,1)}
                if t%2:z[64+160]=z[65+160]
            elif t==0:z={i:0 for i in groups}
            else:z={i:r.randrange(3) for i in groups}
            s=outcome(z,edges,groups,pairs,runs)
            assert score(z)==('joint conflict' if s=='run conflict' else s)
            hist[score(z)]+=1
    assert len(hist)==3
    return hist

def main():
    dll=C.CDLL(str(TMP/'slots.dylib'))
    dll.audit.argtypes=[C.c_int,C.POINTER(C.c_int),C.c_char_p,C.c_char_p]
    data={name:(r,d) for name,r,d in packets()}
    work=[p for p in profiles() if p[0]!='eyes']
    hist=controls(dll)
    print(hist,flush=True)
    info=json.loads((OUT/'after_break.json').read_text())[1]['records']
    old=json.loads((OUT/'orbits.json').read_text())['runs'][1]['records']
    aliases=json.loads((OUT/'breaks_events.json').read_text())['index']
    signal.signal(signal.SIGPROF,halt)
    tic=time.process_time()
    out=[]
    for profile,ref in list(zip(work,info))[len(old)-1:]:
        left=140-(time.process_time()-tic)
        if left<.2:break
        signal.setitimer(signal.ITIMER_PROF,left)
        try:
            groups=components(profile[-1])
            fast=checker(groups,dll)
            def classify(z,edges,labels,pairs,spans):
                assert labels==groups
                return fast(z)
            # Same signature and multiplicity check, but independent closures.
            rec=calc(profile,ref,data,aliases,classify)
            if not out:
                assert rec==old[-1]
            out.append(rec)
        except Expired:break
        finally:signal.setitimer(signal.ITIMER_PROF,0)
        print(rec['tag'],rec['group'],rec['states'],round(time.process_time()-tic,3),flush=True)
    dump('slot_check.json',dict(cpu=time.process_time()-tic,checks=hist,records=out))

if __name__=='__main__':main()
