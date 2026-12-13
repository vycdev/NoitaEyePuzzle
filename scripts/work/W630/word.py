from trial import OUT,inputs
from affine import G
import os,json,time,subprocess
start=time.monotonic()
os.environ['TMPDIR']=str(G)
subprocess.run(['clang++','-std=c++17','-O3','scripts/work/W630/word.cpp','-o',G/'word'],check=True)
rows=inputs()[1]
data=''.join(' '.join(map(str,[len(row),*row]))+'\n' for row in rows)
raw=subprocess.run([G/'word'],input=data,text=True,capture_output=True,check=True)
result=[list(map(int,line.split())) for line in raw.stdout.splitlines()]
print(result)
(OUT/'word.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,counts=result)))
