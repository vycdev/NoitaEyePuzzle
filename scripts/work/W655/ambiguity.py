from collections import Counter
import itertools
import subprocess
import time
from draws import *
from trails import KEYS

start=time.process_time()
seeds=''.join(f'{i} {j} {int(digest(f"W655|ambiguity|{i}-{j}".encode()),16)%(2**64)}\n'
              for i,j in itertools.combinations(range(43),2))
proc=subprocess.run([BULK/'ambiguity'],input=seeds,text=True,capture_output=True,check=True)
info=dict(seed_sha=digest(seeds.encode()),output_sha=digest(proc.stdout.encode()),
          caps=[],impossible=[],verified=0,attempts=0)
assert len(proc.stdout.splitlines())==903
for line,expected in zip(proc.stdout.splitlines(),seeds.splitlines()):
    i,j,n,status,*data=line.split()
    assert [i,j]==expected.split()[:2]
    p,q=KEYS[int(i)],KEYS[int(j)]
    info['attempts']+=int(n)
    if status!='1':
        info['caps' if status=='cap' else 'impossible'].append((p,q))
        continue
    it=map(int,data)
    w=[list(itertools.islice(it,m)) for m in LENGTHS]
    assert not list(it)
    packet_shape(w)
    texts=[]
    for pair in (p,q):
        key=(*pair,0)
        x=audit.invert(w,key)
        assert max(map(max,x))<26
        assert emit(x,key)==audit.forward(x,key)==w
        assert x==[[0]+running.restore(b,pair) for b in running.ranks(w)]
        texts.append(x)
    assert hamming(*texts)==1009
    info['verified']+=1
    if 'example' not in info:
        info['example']=[p,q,w,texts]
info['cpu']=time.process_time()-start
write(OUT/'ambiguity.json',info)
print(info['verified'],len(info['caps']),len(info['impossible']),info['attempts'])
