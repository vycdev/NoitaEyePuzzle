"""Follow-up 3. Integer certificates independent of the two permutations."""
import time
from collections import Counter
from core import *
from screen817 import packets

api=C.CDLL(str(TMP/'orbit.dylib'))
p,i,z=C.c_char_p,C.c_int,C.c_int64
api.orbit.argtypes=[p,C.POINTER(i),i,i,p,i,i,i,C.POINTER(i),C.POINTER(z)]
api.orbit.restype=z


def screen(a,book,offsets,wires,proofs=False):
    g=b''.join(wires)
    k=len(offsets)
    flat=list(itertools.chain(*offsets)) if len(wires)==2 else offsets
    idx=(i*len(flat))(*flat)
    out=(i*k)()
    weights=(z*(len(g)*k))() if proofs else None
    peak=api.orbit(book,idx,len(wires),a,g,len(g),len(wires[0]),k,out,weights)
    if proofs:
        for j,r in enumerate(out):
            if r>0:
                sites=offsets[j] if len(wires)==2 else [offsets[j]]
                texts=[book[o:o+len(w)] for o,w in zip(sites,wires)]
                check_equalities(texts,wires,weights[j*len(g):(j+1)*len(g)],r)
    return out[:],peak


def check_equalities(texts,wires,w,kind):
    # Direct forward equation sums with unrestricted integers, plus
    # connected components by set merging on letter and glyph vertices.
    blocks=[]
    step,reader,card=Counter(),Counter(),Counter()
    vertices=set()
    k=0
    for t,u in zip(texts,wires):
        freq=Counter()
        for x,g in zip(t,u):
            v={x,100+g}
            for c in blocks.copy():
                if c&v:
                    v|=c
                    blocks.remove(c)
            blocks.append(v)
            if w[k]:
                vertices.add(x)
                for j,q in freq.items():
                    step[j]+=q*w[k]
                reader[x]+=w[k]
                card[g]-=w[k]
            freq[x]+=1
            k+=1
    assert any(vertices<=c for c in blocks) and not any(step.values())
    a,b=(card,reader) if kind==1 else (reader,card)
    assert sorted(x for x in a.values() if x)==[-1,1] and not any(b.values())


def plants():
    count=0
    for a,(book,starts,_) in books().items():
        rand=rng(('unknown',a))
        for j in range(48):
            if j<24:
                name,b,s=list(menu())[j%3]
            else:
                b,s=[bytes(rand.sample(range(83),83)) for _ in range(2)]
            m=Rings(b,s)
            R,D=m.draw(rand,a)
            o=rand.sample(starts[:-60],2)
            ts=[book[idx:idx+n] for idx,n in zip(o,[98,118])]
            ws=tuple(physical(m,t,(R,D)) for t in ts)
            assert screen(a,book,[o],ws)[0][0]<=0
            for idx,w in zip(o,ws):
                assert screen(a,book,[idx],[w])[0][0]<=0
            count+=1
    # Repeating the same glyph two steps in a row forces a zero advance
    # on this letter's cycle, contrary to a different third card.
    assert screen(1,bytes([0]*3),[0],[bytes([0,0,1])],True)[0]==[1]
    return count


def invariance(rows):
    for tag,rr,head in packets(rows):
        if tag=='eyes':
            break
        for f in (1,3):
            assert pattern(rr[0][f:]+rr[6][f:])==pattern(rows[0][f:]+rows[6][f:])


def run():
    t=time.process_time()
    count=plants()
    rows,_=common.messages()
    invariance(rows)
    data={'plants':count,'setup_cpu':time.process_time()-t,'cells':[]}
    print('plants',count,flush=True)
    t=time.process_time()
    for a,(book,starts,_) in books().items():
        for f in (1,3):
            for scope in ['64','full']:
                wires=[r[f:f+64] if scope=='64' else r[f:] for r in (rows[0],rows[6])]
                rec=dict(a=a,frame=f,scope=scope,local=[])
                lists=[]
                for w in wires:
                    offsets=[k for k in starts if k+len(w)<=len(book)]
                    status,peak=screen(a,book,offsets,[w])
                    # Independent Python replay of each sampled certificate.
                    assert screen(a,book,offsets[:256],[w],True)[0]==status[:256]
                    lists.append([k for k,y in zip(offsets,status) if y<=0])
                    rec['local'].append(dict(n=len(w),total=len(offsets),out=len(lists[-1]),
                                             codes=Counter(status),peak=peak))
                    assert time.process_time()-t<360
                pre=math.prod(map(len,lists))
                rec['bound']=pre
                rec['joint']=None
                if pre<=2_000_000:
                    codes=Counter()
                    it=itertools.product(*lists)
                    while True:
                        pairs=list(itertools.islice(it,8192))
                        if not pairs:
                            break
                        codes.update(screen(a,book,pairs,wires)[0])
                    rec['joint']=codes
                data['cells'].append(rec)
                data['cpu']=time.process_time()-t
                print(a,f,scope,[q['codes'] for q in rec['local']],pre,rec['joint'],round(data['cpu'],2),flush=True)
                save('orbit.json',data)


if __name__=='__main__':
    run()
