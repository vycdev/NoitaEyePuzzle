"""One damaged interval, with the two following slots also excused."""
from robust import *

def starts(rows,width,lengths):
    # A conflict at columns i,j can be severed on either panel by a
    # contiguous gap starting no earlier than i-width+1 and no later than j.
    possible=None
    for row in rows:
        obs=[(i,x,y) for i,(_,_,x,y) in enumerate(row) if 255 not in (x,y)]
        for (i,x,y),(j,u,v) in it.combinations(obs,2):
            if (x==u)==(y==v):continue
            now=set()
            for side in (0,1):
                p,c=divmod(row[i][side],160)
                now.update((p,t) for t in range(max(0,c-width+1),min(lengths[p]-width,c+j-i)+1))
            possible=now if possible is None else possible & now
            if not possible:
                return set()
    return possible

def brute(rows,width,lengths):
    # Independent literal deletions; include clipped ends by extending inward.
    panels=[{r[0][0]//160,r[0][1]//160} for r in rows if not direct(r)]
    if not panels:return None
    found=set()
    for p in set.intersection(*panels):
        for c in range(lengths[p]-width+1):
            t=160*p+c
            for row in rows:
                a,b=[],[]
                for u,v,x,y in row:
                    if t<=u<t+width or t<=v<t+width:
                        if not allowed(a,b):break
                        a.clear()
                        b.clear()
                    elif x!=255 and y!=255:
                        a.append(x)
                        b.append(y)
                else:
                    if allowed(a,b):continue
                break
            else:
                found.add((p,c))
    return found

def micro():
    count=0
    for vals in it.product((0,1,255),repeat=9):
        spans=[(0,0,1,0,3),(1,0,2,0,3),(0,0,2,0,3)]
        slots=b''.join(bytes(vals[i:i+3]).ljust(160,b'\xff') for i in range(0,9,3))
        rows=rows_of(slots,spans)
        for width in (1,2,3):
            assert starts(rows,width,[3]*3)==brute(rows,width,[3]*3)
            count+=1
    return count

def controls(eyes):
    # Fresh legal NC100 prints with seven consecutive changes inside 14 or 15.
    lengths=list(map(len,eyes))
    result=[]
    for i,(lang,cell,k,side) in enumerate(it.product(('EN','FI'),range(4),range(2),range(2))):
        r=rng('damaged',i)
        stop=9 if cell<2 else 82+i%2
        B=f.DECKS[stop]
        start=(1,3)[k]
        h=r.randrange(L,N)
        delay=(h-stop-(32-start)*81)%N
        text,_=f.packet(lang,start,lengths,r)
        z,_,_=f.internal(text,lang,B,start,r)
        m=list(f.mask_rows(stop,delay,82,cell%2,max(lengths)-start))
        g=f.print_cards(B,start,z,82,m)
        rows=[p[:start]+body for p,body in zip(eyes,g)]
        lit=Literal(B,rows)
        a=lit.read(h,cell%2)
        assert all(direct(row) for row in rows_of(a))
        p,c=SEQ[k][2*side:2*side+2]
        c+=r.randrange(1,SEQ[k][-1]-9)
        for j in range(c,c+7):
            rows[p][j]=r.choice([x for x in B if x not in rows[p][j-1:j+2]])
        b=Literal(B,rows).read(h,cell%2)
        assert all(x==y for i,(x,y) in enumerate(zip(a,b)) if not p*160+c<=i<p*160+c+9)
        pairs=rows_of(b)
        possible=starts(pairs,9,lengths)
        assert possible==brute(pairs,9,lengths)
        assert possible is None or (p,c) in possible
        result.append([lang,cell,k,side,h,p,c,None if possible is None else len(possible)])
    return result

def run():
    t0=time.monotonic()
    nt=micro()
    eyes=f.inputs()
    lens=list(map(len,eyes))
    tests=controls(eyes)
    # Verify the maximum width from physical support, independently of labels.
    spans=[set(range(160*p+a,160*p+a+n))|set(range(160*q+b,160*q+b+n))
            for p,a,q,b,n in SEQ[:3]]
    distance=min(abs(x-y) for A,B in it.combinations(spans,2)
                 for x in A for y in B if x//160==y//160)
    assert distance==9
    for p,n in enumerate(lens):
        for c in range(n-8):
            window=set(range(160*p+c,160*p+c+9))
            assert sum(bool(window & r) for r in spans)<=1
    observations=[]
    words=selected()
    for cell,key in enumerate(CELLS):
        lit=Literal(f.DECKS[9 if cell<2 else 82],eyes)
        masks=Counter()
        possible=[]
        same_panel=0
        omit=[0]*7
        for word in words:
            if word>>3&3!=cell:continue
            h=word>>5
            rows=rows_of(lit.read(h,cell%2))
            flags=[direct(r) for r in rows]
            assert flags_word(h,cell,flags)==word
            masks[sum(int(g)<<i for i,g in enumerate(flags))]+=1
            panels=[{p,q} for (p,a,q,b,n),g in zip(SEQ,flags) if not g]
            eligible=set.intersection(*panels) if panels else set(range(9))
            for p in eligible:
                if p<7:omit[p]+=1
            # This is also a complete fast rejection for the split test:
            # no split on a panel outside a failed stretch can change it.
            if not eligible:continue
            same_panel+=1
            hits=starts(rows,9,lens)
            assert hits==brute(rows,9,lens)
            if hits is None or hits:
                possible.append([h,None if hits is None else sorted(hits)])
        assert dict(masks)=={int(k):v for k,v in read('patterns'+str(cell))['masks'].items()}
        record=dict(cell=key,eligible=same_panel,possible=possible,omit=omit)
        print(record,flush=True)
        observations.append(record)
    dump('damage',dict(distance=distance,tiny=nt,tests=tests,records=observations,
                       seconds=time.monotonic()-t0))
if __name__=='__main__':
    run()
