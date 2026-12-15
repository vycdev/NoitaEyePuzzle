"""Which E4 positions suffice when both W4/E5 stretches are trusted?"""
from common import *
from exception import closure
from late import replay
from robust import rows_of,direct

LINKS={}
for p,a,q,b,n in f.SPANS[8:13]:
    assert p==6
    for i in range(n):
        LINKS.setdefault(a+i,(p,a+i,q,b+i,1))
CLOCKS=sorted(LINKS)
assert CLOCKS==list(range(61,90))+list(range(91,102))
WHOLE=sum(1<<j for j in CLOCKS)
FULL=closure(f.SPANS[8:])['runs']
RUNS=[r for r in FULL if r[0]==6]
assert set(FULL)-set(RUNS)==set(f.SPANS[13:])

def bitset(mask):
    return [j for j in range(mask.bit_length()) if mask>>j&1]

def minimal(masks):
    out=[]
    for x in sorted(set(masks),key=lambda v:(bin(v).count('1'),v)):
        if all(y&x!=y for y in out):out.append(x)
    return out

def problems(raw):
    conflict=[]
    for row in rows_of(raw,RUNS):
        for (u,_,x,y),(v,_,a,b) in it.combinations(row,2):
            if (x==a)!=(y==b):
                conflict.append((2<<(v%160))-(1<<(u%160)))
    return minimal(conflict)

def unions(conditions):
    # Meet the most restrictive conditions first.
    sets=[0]
    for options in sorted(conditions,key=lambda q:(len(q),-min(bin(m).count('1') for m in q))):
        sets=minimal(x|r for x in sets for r in options)
    return sorted(sets)

def survivors(conditions,chosen):
    return [i for i,options in enumerate(conditions) if not any(mask&chosen==mask for mask in options)]

def branch(conditions,all_bits):
    # Descend by deleting single clocks. If even the maximal remaining
    # set fails, so do all subsets. Forced clocks need never branch.
    calls=0
    mandatory={j:survivors(conditions,all_bits^(1<<j)) for j in bitset(all_bits)}
    must=sum(1<<j for j,p in mandatory.items() if p)
    def search(yes,maybe,outputs):
        nonlocal calls
        calls+=1
        if survivors(conditions,yes|maybe):return
        if not survivors(conditions,yes):
            outputs.add(yes)
            return
        assert maybe
        bit=maybe&-maybe
        search(yes,maybe^bit,outputs)
        search(yes|bit,maybe^bit,outputs)
    out=set()
    search(must,all_bits^must,out)
    return sorted(m for m in out if not any(t!=m and t&m==t for t in out)),mandatory,calls

def tiny():
    r=rng('columns')
    for _ in range(100):
        a=[]
        for i in range(r.randrange(1,12)):
            options=[]
            for j in range(r.randrange(1,6)):
                x,y=sorted(r.sample(range(9),2))
                options.append((1<<y)-(1<<x))
            a.append(options)
        base=[m for m in range(256) if not survivors(a,m) and
              all(survivors(a,m^(1<<j)) for j in bitset(m))]
        assert base==unions(a)==branch(a,255)[0]
    return 100*256

def run():
    t0=time.monotonic()
    nt=tiny()
    wire=f.inputs()
    evidence=[]
    for cell,key in enumerate(CELLS):
        for h,_ in read('literal'+str(cell))['exact']:
            raw=next(replay(cell,h,wire))[0]
            options=problems(raw)
            assert options and all(m&WHOLE==m for m in options)
            evidence.append(([key,h],raw,options))
    conditions=[o for k,z,o in evidence]
    assert len(conditions)==735
    first=unions(conditions)
    second,mandatory,calls=branch(conditions,WHOLE)
    assert first==second
    # Rebuild closure on individual supplied edges and run literal maps.
    def literal(m):
        spans=closure(f.SPANS[13:]+[LINKS[j] for j in bitset(m)])['runs']
        hits=[i for i,(_,z,_) in enumerate(evidence) if all(direct(r) for r in rows_of(z,spans))]
        assert hits==survivors(conditions,m)
        return hits
    for m in first:
        assert not literal(m)
        for j in bitset(m):
            assert survivors(conditions,m^(1<<j))
    counts={}
    for j in CLOCKS:
        passes=literal(WHOLE^(1<<j))
        assert passes==mandatory[j]
        counts[j]=[len(passes),evidence[passes[0]][0] if passes else None]
    report=dict(tiny=nt,candidates=len(evidence),runs=RUNS,columns=CLOCKS,
                minimal=[bitset(m) for m in first],required=[j for j,s in mandatory.items() if s],
                remove=counts,calls=calls,seconds=time.monotonic()-t0)
    dump('columns',report)
    print(len(first),min(len(bitset(m)) for m in first),report['required'],calls,report['seconds'])
if __name__=='__main__':
    run()
