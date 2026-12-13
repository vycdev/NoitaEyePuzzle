from trial import OUT,inputs
from affine import G
import os,json,time,subprocess
start=time.monotonic()
os.environ['TMPDIR']=str(G)
subprocess.run(['clang++','-std=c++17','-O3','scripts/work/W630/domains.cpp','-o',G/'domains'],check=True)
rows=inputs()[1]
data=''.join(' '.join(map(str,[len(row),*row]))+'\n' for row in rows)
raw=subprocess.run([G/'domains'],input=data,text=True,capture_output=True,check=True)
result=[list(map(int,line.split())) for line in raw.stdout.splitlines()]
assert all(sum(row[1:5])==sum(row[5:])==6889 for row in result)
print(len(result),list(map(sum,zip(*result))))
print([x for x in result if x[0] in (5,6,11,15,22,33)])
(OUT/'domains.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,counts=result)))
