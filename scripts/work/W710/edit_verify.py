"""Independent low-cost anchors and full 64-character cross-boundary checks."""
from collections import Counter
import itertools
from common import C,GEN,OUT,P,S,I,bind,BOOKS,book,panels,time,write,decks,digest,json
from masks_verify import physical
from masks import Set

lib=C.CDLL(str(GEN/'edit_verify.dylib'))
audit=bind(lib,'inverse_audit',[P,I,S,I,P],I)
extend=bind(lib,'extend_audit',[P,I,S,I,P,P])

def bank(d,w,p,rev=False):
    v=(Set*100000)()
    m=physical(d,w,len(w),p,len(v),v)
    assert 0<m<=len(v)
    vals=v[:m]
    if rev: vals=[int(format(x,'032b')[::-1],2) for x in vals]
    return (Set*m)(*vals)

def subsets(v):
    ok={0}
    for x in v:
        t=x
        while t:
            ok.add(t)
            t=(t-1)&x
    return ok

def accepted(source,v,rem):
    # All possible supplied match sets with explicit errors. No replacement letters.
    legal=subsets(v)
    masks=[0]*30
    def rec(t,i,available):
        if t==32:
            yield tuple(masks)
            return
        if i<len(source):
            a=source[i]
            b=1<<t
            if (masks[a]|b) in legal:
                masks[a]|=b
                yield from rec(t+1,i+1,available)
                masks[a]^=b
        if available:
            yield from rec(t+1,i,available-1)
            if i<len(source):
                yield from rec(t,i+1,available-1)
                yield from rec(t+1,i+1,available-1)
    return set(rec(0,0,rem))

def full_join(left,right,u,v,w,i,j):
    a=accepted(left,u,i)
    b=accepted(right,v,j)
    assert a and b and len(a)*len(b)<=2000000
    legal=subsets(w)
    def compatible(x,y):
        return all((int(format(l,'032b')[::-1],2)|(r<<32)) in legal for l,r in zip(x,y))
    return dict(sizes=[len(a),len(b)],costs=[i,j],
                kept=sum(compatible(x,y) for x in a for y in b))

def run(text,d,w,p,expected):
    start=time.monotonic()
    n=len(text)
    rev=text[::-1]
    u,v=bank(d,w[:32],p,True),bank(d,w[32:],w[31])
    a,b=((C.c_ubyte*(n+1))() for _ in range(2))
    n1=audit(u,len(u),rev,n,a)
    n2=audit(v,len(v),text,n,b)
    assert n1==n2
    assert [digest(bytes(a)[::-1]),digest(bytes(b))]==expected['sha']
    extend(u,len(u),rev,n,b,a)
    extend(v,len(v),text,n,a,b)
    full=None
    cases=[]
    which=[]
    for mid,(i,j) in enumerate(zip(bytes(a)[::-1],bytes(b))):
        if i+j<=5:
            assert i+j==5
            if full is None: full=bank(d,w,p)
            cases.append(full_join(rev[n-mid:],text[mid:],u,v,full,i,j))
            which.append((mid,i,j))
    assert Counter(str(sum(r['costs'])) for r in cases)==expected['admitted']
    return dict(alignments=n1,full=cases,seconds=time.monotonic()-start),which

def main():
    start=time.monotonic()
    orig=json.loads((OUT/'edit.json').read_text())
    rows={}
    ws,_=panels()
    data={lang:book(lang)[0] for lang in BOOKS}
    for name,d in decks().items():
        for f,both in ws.items():
            for side,w in zip(('E1','E4'),both):
                for lang,text in data.items():
                    tag=f'{lang}-{name}-c{f}-{side}'
                    r,_=run(text,d,w,-1 if f==1 else 5,orig['eye'][tag])
                    rows[tag]=r
                    print(tag,r,flush=True)
    write('edit_verify.json',dict(eye=rows,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
