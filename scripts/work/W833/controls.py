"""Practice controls, including batch 47's fork measurements."""
from collections import Counter
import statistics
import decision as D
from tiny import tiny
from model import *

def draw(M,r):
    while True:
        t=tuple(r.randrange(82) for _ in range(M))
        if M!=4 or math.gcd(det(t),82)==1: return t

def trial(i,sources):
    # Cycle the 36 cells so both languages occur with both orientations.
    r=rng(f'practice/{i}')
    cell=CELLS[i%36]
    lang=LANGS[(i//2+i)%2]
    law=lang+('JS'[i//4%2])
    text,alpha,starts=sources[lang]
    key=KEYS[(i//3+i)%8]
    lengths=(101,100,119,122,135,125,108,109,98)
    offsets=r.sample([a for a in starts.tolist() if a+max(lengths)<=len(text)],9)
    rows=[text[a:a+n] for a,n in zip(offsets,lengths)]
    for p,q,n in [(0,1,24),(0,2,24),(6,7,20),(6,8,20)]:
        rows[q]=rows[p][:n]+rows[q][n:]
    literal=chart(law,key)
    scattered=dict(zip(alpha,r.sample(range(82),len(alpha)),strict=True))
    M=draw(4,r)
    if i%3==0:
        M=(r.randrange(2,82,2),41,41,r.randrange(2,82,2))
    N=tuple(r.randrange(82) for _ in range(4))
    delta=draw(2,r)
    results=dict(index=i,cell=cell.tag,lang=lang,law=law,key=key,M=M,N=N,b=delta)
    for book,params in ((literal,matrices(key)),(scattered,(M,N,delta))):
        xs=[[book[c] for c in row] for row in rows]
        zs=[forward(x,*params) for x in xs]
        B=cell.deck
        msgs=[wire(cell,B,z,[B[p+74],66,5][:cell.h]) for p,z in enumerate(zs)]
        assert trace(cell,B,msgs)==(zs,[])
        for x,z in zip(xs,zs):
            assert decode(z,*params)==x
            if len(z)%2: assert x[-1]==z[-1]
            if book is literal:
                assert x==literal_values(z,key)
        if book is literal: continue
        h,hits,dur=D.both(zs)
        for start in [0,2]:
            index=D.row_index(h,M[start:start+2],N[start:start+2])
            assert hits[index,0 if lang=='EN' else 1]==0
            assert hits[index].tolist()==D.direct(zs,M[start:start+2],N[start:start+2])
        for _ in range(32):
            a,c=r.choice(D.representatives(h)[0]),draw(2,r)
            assert hits[D.row_index(h,a,c)].tolist()==D.direct(zs,a,c)
        summary=D.summary(zs,h,hits)
        assert summary[len(alpha)]['feasible'] and summary[37]['feasible']
        results.update(trial=summary,native_cpu_s=dur)
    return results

literal_values=literal

def fork(a,b):
    f=next(i for i,(p,q) in enumerate(zip(a,b)) if p!=q)
    assert f in (20,21)
    k=next((k for k in range(1,41) if a[f+k:f+k+4]==b[f+k:f+k+4]),41)
    # Independent ending index, run length updated one glyph at a time.
    streak=0
    check=41
    for i in range(f+1,f+44):
        streak=streak+1 if a[i]==b[i] else 0
        if streak==4:
            check=i-f-3
            break
    assert check==k
    return k

def stat(xs):
    return dict(n=len(xs),median=statistics.median(xs),le4=sum(v<=4 for v in xs),
                censored=xs.count(41),hist=dict(sorted(Counter(xs).items())))

def edits(src,lang,k):
    text,alpha,_=src
    r=rng(f'edits/{lang}/{k}')
    sets=list(product(CELLS,KEYS,'JS'))
    r.shuffle(sets)
    out={}
    for i in range(2000):
        cell,key,mode=sets[i%len(sets)]
        book=chart(lang+mode,key)
        params=matrices(key)
        j=r.randrange(len(text)-79)
        a=text[j:j+80]
        b=a[:20]+''.join(r.choice(alpha.replace(c,'')) for c in a[20:20+k])+a[20+k:]
        field=[cell.deck[74],66,5][:cell.h]
        za,zb=[forward([book[c] for c in row],*params) for row in (a,b)]
        ma,mb=[wire(cell,cell.deck,z,field)[cell.h:] for z in (za,zb)]
        x=fork(ma,mb)
        divisor=math.gcd(det(params[1]),82)
        if divisor==1 and k==1:
            assert all(za[t:t+2]!=zb[t:t+2] for t in range(20,80,2))
        reader='SD' if cell.rule[0]=='SD' else cell.rule[1][-2:]
        for tag in ('all',reader,'gcd'+str(divisor),key):
            out.setdefault(tag,[]).append(x)
    return {tag:stat(xs) for tag,xs in out.items()}

if __name__=='__main__':
    start=time.perf_counter()
    sources=S.sources()
    finite=[tiny(m) for m in (6,10)]
    for bad in ((2,0,0,1),(41,0,0,1),(2,41,4,41),(1,0,1,0)):
        try: invert(bad)
        except ValueError: pass
        else: raise AssertionError
    practice=[trial(i,sources) for i in range(48)]
    assert Counter(row['lang'] for row in practice)=={'EN':24,'FI':24}
    assert len({tuple(row['N']) for row in practice})==48
    assert len({row['cell'] for row in practice})==36
    edits_by_size={lang:{k:edits(sources[lang],lang,k) for k in range(1,5)} for lang in LANGS}
    print([[a['all'] for a in ds.values()] for ds in edits_by_size.values()])
    save('controls.json',dict(tiny=finite,practice=practice,edits=edits_by_size,
                              child_s=D.child(),**timed(start)))
