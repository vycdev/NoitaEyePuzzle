from check import *
import subprocess

start=time.monotonic()
rows=json.loads((OUT/'bounds.json').read_text())['rows']
blob=''.join(' '.join(map(str,[len(w),*w,*(x[0] for x in row)]))+'\n'
             for row,w in zip(rows,labels()))
r=subprocess.run([BULK/'reverse'],input=blob,text=True,capture_output=True,check=True)
bits=[int(s,2) for s in r.stdout.splitlines()]
assert bits==[v for row in rows for k,s in row for v in (int(s,16),0)]
print([[x[0] for x in row] for row in rows])
print('All',len(bits),'sets checked',time.monotonic()-start)
