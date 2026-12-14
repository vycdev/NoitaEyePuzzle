"""Sufficient certificates for short hits on every possible deck."""
from collections import defaultdict
from functools import lru_cache
from itertools import permutations
from common import C,GEN,OUT,P,S,I,bind,BOOKS,book,panels,time,write,decks,json
import short_verify as reset
import inside_verify as free
from private import options,branch,inject,emissions

def direct(visits,g,h):
    head=0
    pair=(g,h)
    for p,x in visits:
        if head==2: return False
        head+=int(pair[head]==p)
        if head==2 or pair[head]!=x: return False
        head+=1
    return True

@lru_cache(None)
def starts(a,b):
    if not a: a,b=b,a
    # Compare both consumed prefixes to an independent two-card read.
    possible=set()
    for x in options(a):
        if len(x)>2: continue
        for y in options(b):
            if len(y)<=2 and x[:len(y)]==y[:len(x)]: possible.add(x[0])
    other={g for g,h in permutations(range(83),2) if direct(a,g,h) and direct(b,g,h)}
    assert possible==other
    return possible

def two_cards(text,i,j,w,z,p):
    a=emissions(text[i:i+16],w,p)
    b=emissions(text[j:j+16],z,p)
    groups=[starts(a.get(c,()),b.get(c,())) for c in a.keys()|b.keys()]
    ok=inject(groups)
    assert ok==branch(groups)
    return ok

def phase_free(text,i,j,w,z):
    pairs=defaultdict(list)
    equations=defaultdict(list)
    for (a,start),wire in [(i,w),(j,z)]:
        src=text[a:a+26]
        for c in set(src):
            at=[wire[start+t] for t,v in enumerate(src) if v==c]
            if len(at)>2: return False
            if len(at)==2:
                pairs[c].append(tuple(at))
                eq=[0]*83
                eq[at[0]]-=1
                eq[at[1]]+=1
                equations[c].append(tuple(eq))
    ok=all(len(set(values))==1 and values[0][0]!=values[0][1] for values in pairs.values())
    assert ok==all(len(set(v))==1 and any(v[0]) for v in equations.values())
    return ok

def main():
    start=time.monotonic()
    short=json.loads((OUT/'short.json').read_text())
    inside=json.loads((OUT/'inside.json').read_text())
    ws,_=panels()
    mark=bind(C.CDLL(str(GEN/'local_marks.dylib')),'mark',[S,S,I,S,I,P])
    rows={}
    for lang in BOOKS:
        text,_=book(lang)
        for f,(w,z) in ws.items():
            same=None
            for name,d in decks().items():
                tag=f'{lang}-{name}-c{f}'
                p=-1 if f==1 else 5
                first=short['eye'][tag]
                second=inside['eye'][tag]
                a,b=set(),set()
                if first['depth']==16:
                    def side(y):
                        buf=(C.c_ubyte*(len(text)-63))()
                        mark(d,y,p,text,len(buf),buf)
                        return [i for i,t in enumerate(bytes(buf)) if t>=16]
                    def visit(i,j):
                        if two_cards(text,i,j,w,z,p): a.add((i,j))
                    result=reset.verify(text,16,side(w),side(z),reset.project(d,p,w),reset.project(d,p,z),visit)
                    assert result['count']==first['count']
                else: assert first['depth']<16
                if second['max_joint']==26:
                    u,v=[free.physical(d,y,p,text,26)[0][26] for y in (w,z)]
                    def inspect(i,j):
                        if phase_free(text,i,j,w,z): b.add((i,j))
                    n,tried=free.join(u,v,inspect)
                    assert n==second['pairs'] and tried<=2000000
                else: assert second['max_joint']<26
                if same is not None: assert same==(a,b)
                same=(a,b)
                print(tag,len(a),len(b),flush=True)
            rows[f'{lang}-c{f}']=dict(reset=len(a),interior=len(b))
    write('universal.json',dict(eye=rows,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
