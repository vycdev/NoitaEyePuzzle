from check import *
import subprocess
start=time.monotonic()
rows=json.loads((OUT/'free.json').read_text())['rows']
lines=[]
for w,(a,b,z,f,x,y) in zip(labels(),rows):
    assert f==sum(not any(A[(c-l)%83].isalpha() or A[(c-l)%83]==' ' for l in L) for c in w)
    assert [x,y]==[len(RUN.sub('',render(other(w,(mode,1,0))))) for mode in ('len','sum')]
    lines.append(' '.join(map(str,[len(w),*w,a,b,z])))
subprocess.run([BULK/'split'],input='\n'.join(lines)+'\n',text=True,check=True)
print([sum(c) for c in zip(*rows)],time.monotonic()-start)
