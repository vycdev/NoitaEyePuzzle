from draws import *
from trails import KEYS

logs={n:(BULK/('shared_'+n)).read_text().splitlines() for n in ('direct','corrected')}
for a,b in zip(*logs.values()):
    if 'cap' in a or 'cap' in b:break
    assert a==b
verified={}
for line in dict.fromkeys(logs['direct']+logs['corrected']):
    fields=line.split()
    if fields[0]=='cap' or (fields[0]!='greedy' and fields[2]=='0'):continue
    word=fields[-1]
    row=[0]+[ord(c)-65 for c in word]
    assert max(row)<26
    law=[]
    for p in KEYS:
        w=emit([row],(*p,0))
        assert w==audit.forward([row],(*p,0))
        ok=[]
        for q in running.PAIRS:
            y=audit.invert(w,(*q,0))[0]
            assert emit([y],(*q,0))==w
            if max(y)<29:
                ok.append(q)
                assert y==row
        assert ok==[q for q in running.PAIRS if q[1]==p[1] and (q[0]-p[0])%(p[1]+1)==0]
        law.append(ok)
    verified[word]=len(law)
write(OUT/'shared.json',dict(logs=logs,verified=verified))
print(logs,verified)
