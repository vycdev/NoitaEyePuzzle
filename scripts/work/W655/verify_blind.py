from draws import *
from trails import KEYS
from collections import Counter

logs={name:(BULK/('blind_'+name)).read_text().splitlines() for name in ('direct','corrected')}
def single(lines):
    return [l for l in lines if l.startswith('one ')]
assert single(logs['direct'])==single(logs['corrected'])
for a,b in zip(*logs.values()):
    if any(w in a or w in b for w in ('time','nodes')):break
    assert a==b
examples=[]
lengths=Counter()
for line in dict.fromkeys(logs['direct']+logs['corrected']):
    a=line.split()
    if a[0]=='greedy':
        if a[-1]=='unknown':continue
        pairs=KEYS
    else:
        if len(a)==5:continue
        assert int(a[-2])>0 and len(a[-1])==int(a[2])
        pairs=KEYS if a[0]=='all' else [KEYS[int(a[1])]]
        if a[0]=='one':lengths[int(a[2])]+=1
    x=[0]+[ord(c)-65 for c in a[-1]]
    assert max(x)<26
    for p in pairs:
        w=emit([x],(*p,0))
        assert w==audit.forward([x],(*p,0))
        valid=[]
        for q in running.PAIRS:
            y=audit.invert(w,(*q,0))[0]
            assert emit([y],(*q,0))==w
            if max(y)<29:
                valid.append(q)
                assert y==x
        assert valid==[q for q in running.PAIRS if q[1]==p[1] and (q[0]-p[0])%(p[1]+1)==0]
    examples.append(line)
write(OUT/'blind.json',dict(logs=logs,lengths=lengths,verified=examples))
print(lengths,examples[-1])
