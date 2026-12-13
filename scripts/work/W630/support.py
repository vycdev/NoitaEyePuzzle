"""Cardinality-only test on selected shift sets, with arbitrary rank numbering."""
import time, json, random
from trial import OUT, inputs, MENU, path, reference, encode, SIZE
ALL=(1<<83)-1

def sets(rows,k):
    shifts=[set() for _ in range(83)]
    check=[set() for _ in range(83)]
    for row in rows:
        for glyph,(_,delta) in zip(row,path(len(row),k)):
            shifts[glyph].add(delta%83)
        for t,h in reference(len(row),k):
            check[row[t]].add(h%83)
    assert shifts==check
    return sorted(shifts,key=len,reverse=True)[:6]

def bounded(groups,slow):
    if slow:
        options=[[frozenset((i+x)%83 for i in g) for x in range(83)] for g in groups]
        size=len
    else:
        bits=[sum(1<<j for j in g) for g in groups]
        options=[[((z<<i)&ALL)|(z>>(83-i)) for i in range(83)] for z in bits]
        size=lambda x:bin(x).count('1')
    counts=[0]*6
    def visit(union,i):
        counts[i-1]+=1
        if sum(counts)>5000000:
            raise TimeoutError
        if size(union)>30:
            return False
        return i==6 or any(visit(union|g,i+1) for g in options[i])
    try:
        can_fit=visit(options[0][0],1)
    except TimeoutError:
        can_fit=None
    return can_fit,counts

def main():
    start=time.monotonic()
    rng=random.Random(630)
    positives=0
    for k in MENU:
        # Seed sparse supplied palettes and a random wire numbering.
        A=rng.sample(range(83),30)
        chart=rng.sample(range(83),83)
        p=[bytes(rng.choice(A) for _ in range(n)) for n in SIZE]
        rows=[bytes(chart[x] for x in encode(row,k)) for row in p]
        for j,g in enumerate(chart):
            assert all((j-d)%83 in A for row in rows for y,(_,d) in zip(row,path(len(row),k)) if y==g)
        if k[3]:
            # For positive tests translate each group by its supplied negative rank.
            gs=[set() for _ in chart]
            inv={x:j for j,x in enumerate(chart)}
            for row in rows:
                for y,(_,d) in zip(row,path(len(row),k)):
                    gs[y].add((d-inv[y])%83)
            test=sorted(gs,key=len,reverse=True)[:6]
            assert list(map(len,test))==list(map(len,sets(rows,k)))
            assert bounded(test,False)[0] and bounded(test,True)[0]
        positives+=1
    rows=inputs()[1]
    single=[len(set(x)) for x in rows]
    print('one panel',single,flush=True)
    bywidth={}
    C={}
    for i,k in enumerate(MENU):
        if not k[3]:
            w=k[0]
            qset=sorted({n//w for n in SIZE})
            bywidth[w]=[len(set(b''.join(x for x in rows if len(x)//w==q))) for q in qset]
            continue
        groups=sets(rows,k)
        ok,counts=bounded(groups,False)
        if ok is not None:
            assert (ok,counts)==bounded(groups,True)
        C[i]=[list(map(len,groups)),ok,counts]
        print(i,C[i],flush=True)
    print(bywidth)
    (OUT/'support.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,positives=positives,
        single=single,H=bywidth,C=C)))
if __name__=='__main__':
    main()
