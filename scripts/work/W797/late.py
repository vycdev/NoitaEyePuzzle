"""Last three panels only. Test every subset with both long links retained."""
from common import *
from exception import closure,move
from witness import witness
from robust import rows_of,direct

def aligned(spans):
    # At common t: E4[t], W4[t+3], E5[t+1]. The other W4/E5
    # run has a different offset and no shared vertices.
    shift={6:0,7:3,8:1}
    cols={}
    short=f.SPANS[14]
    for p,a,q,b,n in spans:
        if (p,a,q,b,n)==short:continue
        assert a-shift[p]==b-shift[q]
        for c in range(a-shift[p],a-shift[p]+n):
            cols.setdefault(c,set()).add((p,q))
    runs=[short]
    for p,q in it.combinations((6,7,8),2):
        seq=[c for c,s in sorted(cols.items()) if (p,q) in s or len(s)>=2]
        for _,r in it.groupby(enumerate(seq),lambda v:v[1]-v[0]):
            ts=[c for _,c in r]
            runs.append((p,ts[0]+shift[p],q,ts[0]+shift[q],len(ts)))
    return sorted(runs)

def prepare():
    all_sets=[]
    for mask in range(32):
        selected=[9+i for i in range(5) if mask>>i&1]+[14,15]
        spans=[f.SPANS[j-1] for j in selected]
        closed=closure(spans)['runs']
        assert aligned(spans)==closed
        all_sets.append(dict(selected=selected,raw=spans,closed=closed))
    return all_sets

def evaluate(raw,spans):
    groups=rows_of(raw,spans)
    a=all(direct(g) for g in groups)
    b=all(witness(g,0,len(g)) is None for g in groups)
    assert a==b
    return a

def minimal(counts,items):
    return [items[i]['selected'] for i,x in enumerate(counts)
            if x==0 and all(counts[i^(1<<j)]>0 for j in range(5) if i>>j&1)]

def replay(cell,h,wire):
    B=f.DECKS[9 if cell<2 else 82]
    for stop,start,d in aliases(cell,h):
        z=move(wire,B,h,cell%2,start)
        raw=b''.join((bytes([255])*start+bytes(row)).ljust(160,b'\xff') for row in z)
        yield raw,stop,start,d

def controls(items,lens):
    cases=[]
    for i,(lang,cell,start) in enumerate(it.product(('EN','FI'),range(4),(1,3))):
        r=rng('late',i)
        stop=9 if cell<2 else (82+i%2)
        B=f.DECKS[stop]
        texts,_=f.packet(lang,start,lens,r)
        z,_,_=f.internal(texts,lang,B,start,r)
        h=r.randrange(L,N)
        m=list(f.mask_rows(stop,(h-stop-(32-start)*81)%N,82,cell%2,max(lens)-start))
        g=f.print_cards(B,start,z,82,m)
        rows=[[0,66,5][:start]+body for body in g]
        assert move(rows,B,h,cell%2,start)==physical(B,start,rows,m)==z
        raw=b''.join((bytes([255])*start+bytes(row)).ljust(160,b'\xff') for row in z)
        assert all(evaluate(raw,r['closed']) for r in items)
        cases.append([lang,cell,start,h])
    return cases

def run():
    t0=time.monotonic()
    wire=f.inputs()
    items=prepare()
    plants=controls(items,list(map(len,wire)))
    spans=sorted({s for t in items for k in ('raw','closed') for s in t[k]})
    results=[]
    example=[]
    for cell,key in enumerate(CELLS):
        x=read('literal'+str(cell))['exact']
        plain=[0]*32
        joined=[0]*32
        checked=0
        for h,masks in x:
            assert len(masks)==1
            base=None
            for raw,stop,start,d in replay(cell,h,wire):
                checked+=1
                checks={s:evaluate(raw,[s]) for s in spans}
                expected=sum(1<<j for j,s in enumerate(SEQ) if s in checks and checks[s])
                for i in range(9,16):
                    assert (expected^masks[0])&(1<<ORDER.index(i))==0
                if base is None:base=checks
                assert checks==base
                if key=='D9.I' and h==1210675041:
                    for s in items[-1]['closed']:
                        if not checks[s]:
                            g=rows_of(raw,[s])[0]
                            example.append([stop,start,s,witness(g,0,len(g))])
            for i,t in enumerate(items):
                plain[i]+=all(base[r] for r in t['raw'])
                joined[i]+=all(base[r] for r in t['closed'])
        assert all(i>=j for i,j in zip(plain,joined))
        results.append(dict(cell=key,checked=checked,plain=plain,joined=joined))
    total={k:[sum(q) for q in zip(*(z[k] for z in results))] for k in ('plain','joined')}
    smallest={k:minimal(v,items) for k,v in total.items()}
    dump('late',dict(items=items,results=results,total=total,minimal=smallest,
                     example=example,practice=plants,seconds=time.monotonic()-t0))
    print(total,smallest,example,time.monotonic()-t0)
if __name__=='__main__':
    run()
