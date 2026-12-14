"""Reproduce the two independent probe censuses' examples and development residuals."""
from draws import *
import certificate
from collections import Counter

raw=(BULK/'probe_direct').read_bytes()
assert raw==(BULK/'probe_corrected').read_bytes()
probes=[]
for line in raw.decode().splitlines():
    n,length,best,count,word,nodes=line.split()
    x=[ord(c)-65 for c in word]
    assert len(x)==int(length) and max(x)<int(n)
    codes=set()
    for a,b in running.PAIRS:
        key=(a,b,0)
        wire=emit([[0]+x],key)
        assert audit.forward([[0]+x],key)==wire
        assert list(certificate.encode([0]+x,(a,b,False)))==wire[0]
        assert audit.invert(wire,key)==[[0]+x]
        codes.add(bytes(wire[0]))
    assert len(codes)==int(best)
    probes.append(line)

dev=read(OUT/'development.json')
books,counts,replay=sources()
cases=generate(books,'development',False)
report=[]
for data,c in zip(dev['cases'],cases):
    for mode in data['aliases'].values():
        assert all(groups==dev['checks']['classes'] for groups in mode.values())
    out=data['results'][0]
    offer=out['offer']
    key=offer['key']
    assert emit(offer['text'],key)==audit.forward(offer['text'],key)==c['wire']
    assert emit(c['plain'],c['key'])==audit.forward(c['plain'],c['key'])==c['wire']
    assert all(x[1:]==y[1:] for x,y in zip(c['plain'],offer['text']))
    report.append(dict(correct=1027-hamming(c['plain'],offer['text']),planted=c['key'],
                       chosen=key,winners=out['winners'],language=offer['language']))
result=dict(probes=probes,verified=report,alias_sizes=Counter(map(len,dev['checks']['classes'])))
write(OUT/'checks.json',result)
print(result)
