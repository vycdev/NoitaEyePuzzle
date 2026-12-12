from certificate import core,monotonic,OUT,eyes,json
from screen import books,code
from itertools import product,groupby


def encoded(s,w,flag):
    p=[min(s[i:i+w],s[i:i+w][::-1]) for i in range(len(s)-w+1)]
    return code([(x,i%2 if flag else 0) for x,g in groupby(p) for i,_ in enumerate(g)])


if __name__=='__main__':
    start=monotonic()
    report={'signed':[]}
    for t in eyes():
        links=core(t,'signed')
        print(len(links) if links else None,flush=True)
        report['signed'].append(links)
    report['search_seconds']=monotonic()-start
    (OUT/'signed.json').write_text(json.dumps(report)+'\n')
    seen=set()
    for w in (3,4):
        for s in product('ABC',repeat=w+4):
            for flag in (0,1):
                seen.add(tuple(encoded(s,w,flag)))
    for t in sorted(seen):
        assert core(t,'signed') is None
    report['tiny']=len(seen)
    report['natural']=0
    for b in books().values():
        for i,r in enumerate(b[:12]):
            w=3+i%4
            s=''.join(r)[:w+96]
            assert core(encoded(s,w,(i//4)%2),'signed') is None
            report['natural']+=1
    report['seconds']=monotonic()-start
    (OUT/'signed.json').write_text(json.dumps(report)+'\n')
