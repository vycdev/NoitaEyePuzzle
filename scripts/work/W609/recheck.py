"""Supply the independent native audit with the JSON-derived packet and receipts."""
import json
import time
import subprocess
import screen as sc

start=time.perf_counter()
p=sc.eyes()[2]
r=json.loads((sc.OUT/'filler.json').read_text())
lines=[' '.join(map(str,[len(y)]+y)) for y in p]
lines.extend(' '.join(map(str,c)) for c in r['pieces'])
for perm,s,bounds,vec in r['records']:
    lines.append(f'{perm} {s}')
    lines.extend(' '.join(map(str,c)) for c in vec)
    assert bounds==[max((sum(v[:26])+4)//5,(sum(v[26:])+4)//5) for v in zip(*vec)]
subprocess.run(['generated/work_W609/recheck'],input=('\n'.join(lines)+'\n').encode(),check=True)
print('seconds',time.perf_counter()-start)
