"""Known-setting distinguishability and detection without known text."""
import ctypes as ct
import time,json
from trial import OUT,BULK,MENU,setup,run,books,A,LENGTHS,legal

I = ct.c_int
L = ct.c_int64
detect = ct.CDLL(str(BULK/'detect.dylib')).detect
detect.argtypes = [I,ct.POINTER(I),ct.POINTER(I),ct.POINTER(I),I,I,I,
                   ct.POINTER(L),ct.POINTER(L),ct.POINTER(L),ct.POINTER(I)]
detect.restype = None


def distinguish():
    first = []
    for k in MENU[::2]:
        (a,b,c,d),s = setup(k)
        first.append((s*(a+b*c))%83)
    assert len(set(first))==4
    for i in range(83):
        for j in range(83):
            outputs = [run((i,j,0),k,False)[0] for k in MENU]
            assert len(set(outputs))==8
            for k,x,y in zip(MENU[::2],outputs[::2],outputs[1::2]):
                (a,b,c,d),s = setup(k)
                assert x[:2]==y[:2] and (y[2]-x[2])%83==d*(a+b*c)%83
    return first


def count(rows,k,fixed,reference):
    (seed,s) = setup(k)
    total,lag,survive = (L*3)(),(L*135)(),(L*135)()
    example = None
    for p,x in enumerate(rows):
        n = len(x)
        y = run(x,k,False,fixed)[0]
        best = (I*2)()
        detect(n,(I*4)(*seed),(I*n)(*y),(I*n)(*x),s,k[2]=='x',fixed,total,lag,survive,best)
        if best[0] and (example is None or best[0]-1>example[0]):
            i = n-best[0]
            edited = y[:i]+(best[1],)+y[i+1:]
            u = run(edited,k,True,fixed)[0]
            assert legal((66,)+edited) and legal((66,)+y)
            assert max(u)<30 and x[i]!=u[i] and run(u,k,False,fixed)[0]==edited
            example = [best[0]-1,p//9+1,p%9,i,best[1]]
    if not fixed:
        assert lag[1:]==reference['changed']
    assert total[2]==sum(survive)
    return dict(counts=total[:],suffix=survive[:],best=example)


if __name__=='__main__':
    start = time.perf_counter()
    report = dict(first=distinguish())
    ref = json.loads((OUT/'spread.json').read_text())['arms']
    for lang in ['EN','FI']:
        rows = [tuple(map(A.index,s[j*len(s)//9:j*len(s)//9+n-1]))
                for s in books(lang) for j,n in enumerate(LENGTHS)]
        for k in MENU:
            name = lang+'_'+k
            r = [count(rows,k,f,ref[name+'_wire']) for f in [False,True]]
            report[name] = r
            print(name,[(a['counts'],a['best']) for a in r],flush=True)
    report['seconds'] = time.perf_counter()-start
    print(report['first'],report['seconds'])
    (OUT/'detect.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
