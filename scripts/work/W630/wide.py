from trial import OUT,inputs,WIDTHS
from affine import G
import os,json,time,subprocess
from collections import defaultdict
start=time.monotonic()
os.environ['TMPDIR']=str(G)
subprocess.run(['clang++','-std=c++17','-O3','scripts/work/W630/wide.cpp','-o',G/'wide'],check=True)
rows=inputs()[1]
profiles=defaultdict(list)
for row in json.loads((OUT/'domains.json').read_text())['counts']:
    if row[8] and row[0] not in WIDTHS:
        profiles[tuple(max(1,len(x)//row[0]) for x in rows)].append(row[0])
data=''.join(' '.join(map(str,[len(row),*row]))+'\n' for row in rows)
data+=' '.join(str(w) for ws in profiles.values() for w in ws)+'\n'
raw=subprocess.run([G/'wide'],input=data,text=True,capture_output=True,check=True)
result=[list(map(int,line.split())) for line in raw.stdout.splitlines()]
print(len(profiles),raw.stdout)
(OUT/'wide.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,profiles=list(profiles.values()),counts=result)))
