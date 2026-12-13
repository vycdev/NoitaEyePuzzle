from trial import OUT,inputs
from affine import G
import os,json,time,subprocess
start=time.monotonic()
os.environ['TMPDIR']=str(G)
subprocess.run(['clang++','-std=c++17','-O3','scripts/work/W630/reach.cpp','-o',G/'reach'],check=True)
rows=inputs()[1]
data=''.join(' '.join(map(str,[len(row),*row]))+'\n' for row in rows)
raw=subprocess.run([G/'reach'],input=data,text=True,capture_output=True,check=True)
result=[list(map(int,line.split())) for line in raw.stdout.splitlines()]
base=json.loads((OUT/'domains.json').read_text())['counts']
for w,size,excluded,fixed,caps,worst in result:
    print(w,size,excluded,fixed,caps,worst)
    assert excluded+fixed+caps==6889 and fixed<=base[w-1][4 if size==30 else 8]
(OUT/'reach.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,counts=result)))
