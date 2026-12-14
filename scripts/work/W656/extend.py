import json
from time import process_time as cpu
from pack import OUT, rows, save, verify, rng
from minimum import strict, fill

start = cpu()
p = json.loads((OUT/'minimum.json').read_text())['strict']
groups = [[(i,j,r[j]) for i,j in enumerate(r) if i<min(j,r[j])] for r in p]
assert rows(groups,83,False)==p
for i in range(256):
    ext = groups+[[] for _ in range(11)]
    if fill(ext,rng('extend',i)):
        q = rows(ext,83,False)
        strict(q)
        verify(q,[],83,41,True)
        assert q[:30]==p
        save('extend',dict(extra=q[30:],attempt=i,cpu=cpu()-start))
        print(i,cpu()-start)
        break
else:
    raise RuntimeError('unresolved')
