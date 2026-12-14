"""Verify the sealed tie via binary insertion and placement into physical rows."""
from fractions import Fraction
import time
from run import gate,OUT,read,write,pin,utc,corpus,preflight
from physical import reconstruct
import certificate as cert


def layout(row,lengths):
    digits = [(x//25,x//5%5,x%5) for x in row]
    result = []
    used = 0
    for i in range(0,len(lengths),2):
        u,v = [],[]
        while len(u)<lengths[i]:
            a,b,c = digits[used]
            u.extend([a,b])
            v.append(c)
            used+=1
            if len(u)<lengths[i]:
                a,b,c = digits[used]
                u.append(c)
                v.extend([b,a])
                used+=1
        result.extend((u,v))
    assert list(map(len,result))==lengths and used==len(row)
    return bytes(x for line in result for x in line)


def checks():
    start = time.process_time()
    preflight()
    assert pin(OUT/'sealed.json')==read(OUT/'seal.json')['sealed']
    out = read(OUT/'sealed.json')
    wire = reconstruct()
    docs = corpus.load()
    tables = list(cert.arguments(gate.samples.audit_books()))
    tests=0
    for p in range(83):
        pool = [v for v in range(83) if v!=p]
        for j,y in enumerate(pool):
            for t in range(1,83):
                z=(y-(y>p)-17*t)%82
                assert (j-17*t)%82==z and pool[(z+17*t)%82]==y
                tests+=1
    for table in tables:
        n = table[1]
        for h in range(n):
            for x in range(82):
                f = Fraction(*cert.likelihood([bytes([h,x,0,0])],table))
                assert (f==Fraction(1,10**9))==(x>=n)
    expected = None
    faults = 0
    total = 0
    for idx,(a,b,h) in enumerate(out['winners']):
        text = []
        for name,r in zip(corpus.NAMES,wire):
            q = bytes([h])+cert.convert(cert.unclock(r),(a,b,True))
            text.append(q)
            emitted = cert.encode(q,(a,b,False))
            assert emitted==bytes(r)
            m = docs[name]
            sizes = list(map(len,m['rows']))
            wanted = bytes(g['orientation'] for g in sorted(m['glyphs'],key=lambda g:(g['row'],g['col'])))
            full = [m['values'][0],*emitted]
            assert layout(full,sizes)==wanted
            total+=len(wanted)-3
            if idx==0:
                for t in range(1,len(full)):
                    for scale in [25,5,1]:
                        changed = full.copy()
                        x = full[t]//scale%5
                        changed[t]+=scale*(1 if x<4 else -4)
                        bad = layout(changed,sizes)
                        diffs = [(j,k) for j,k in zip(wanted,bad) if j!=k]
                        assert diffs==[(x,(x+1)%5)]
                        faults+=1
        values = {tab[0]:Fraction(*cert.likelihood(text,tab)) for tab in tables}
        if expected is None:
            expected=values
        assert values==expected
    assert total==29*3081 and faults==3081 and expected['FI']>expected['EN']
    report = dict(physical=total,corruptions=faults,clock=tests,head_controls=82*(26+29),
        fractions_equal=len(out['winners']),FI_greater=True,utc=utc(),cpu=time.process_time()-start)
    write(OUT/'geometry.json',report)
    print(report)


if __name__=='__main__':
    checks()
