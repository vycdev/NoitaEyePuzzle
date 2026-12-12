"""Book positions, including fork corrections, for non-planted textual ties."""
from twins import cohort_books
from common import *

def trace(master,corpus,projected):
    base,offsets=s.tree_source(corpus,s.derive(master,'source'),'P')
    rand=Random(s.derive(master,'source'))
    assert offsets[0]==rand.randrange(len(corpus)-max(s.L))
    source=[list(range(offsets[0],offsets[0]+n)) for n in s.L]
    last=[[(0,offsets[0],None)] for i in s.L]
    arms=iter(offsets[1:])
    for d,groups in s.NODES:
        used=set()
        for ids in groups:
            off=next(arms)
            assert off==rand.randrange(len(corpus)-max(s.L))
            val=corpus[off+d]
            replacement=None
            if val in used:
                replacement=rand.choice(sorted(set(range(27))-used))
                val=replacement
            used.add(val)
            for i in ids:
                last[i].append((d,off,replacement))
                source[i][d:]=list(range(off+d,off+s.L[i]))
                if replacement!=None: source[i][d]=-1-replacement
    assert next(arms,None)==None
    # Invert the last refresh affecting each position, then compare to forward updates.
    for i,seq in enumerate(base):
        for x,v in enumerate(seq):
            d,off,z=next(r for r in reversed(last[i]) if r[0]<=x)
            expected=-1-z if z!=None and x==d else off+x
            assert expected==source[i][x] and v==(corpus[expected] if expected>=0 else -1-expected)
    if projected:
        source=s.graph_copy(source,s.FULL)
        base=s.project(base,s.FULL)
        assert all(v==(corpus[p] if p>=0 else -1-p)
                   for seq,orig in zip(base,source) for v,p in zip(seq,orig))
    return source,classify(base,s.FULL if projected else [])

def count(rec,book_i,projected,t):
    source,kind=trace(rec['master'],book_i,projected)
    for st,i,x,j,y,v,*rest in rec['rows']:
        a,b=source[i][x],source[j][y]
        label=kind((i,x,j,y))
        if label=='chance':
            label='correction' if min(a,b)<0 else 'same_position' if a==b else 'different'
        if a==b and a>=0: assert label!='false'
        t[label]+=1
        if v: t['vote/'+label]+=1

def main():
    start=time.monotonic()
    out=defaultdict(Counter)
    halves=[book(l) for l in ('EN','FI')]
    for rec in read(WORK/'rank.json'):
        lang=(rec['master']-BASE)%2
        count(rec,halves[lang],rec['arm']=='plant',out[rec['arm']+str(lang)])
    stats=read(OUT/'twins.json')['stats']
    for lang in range(2):
        books=cohort_books(lang)
        for name,data in read(WORK/f'twins{lang}.json').items():
            key=name+str(lang)
            for rec in data['hits']:
                count(rec,books[name][((rec['master']-BASE)//2)%2],False,out[key])
            t=out[key]
            assert t['false']==stats[key]['summary']['counts']['false']
            assert sum(t[x] for x in ('same_position','different','correction'))==stats[key]['summary']['counts']['chance']
    save(OUT/'origins.json',dict(stats=out,seconds=time.monotonic()-start))
    print(out)
if __name__=='__main__': main()
