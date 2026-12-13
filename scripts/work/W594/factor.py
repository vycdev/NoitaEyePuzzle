from cycle import capped
from rejoin import check
from draws import *
import subprocess

i,j,e=next(t for t in capped() if t[:2]==(2,39))
data=' '.join(str(d.get(x,-1)) for d in e for x in range(29))
out=subprocess.check_output([BULK/'factor'],input=data,text=True)
status,n,cpu,*path=out.split()
x=list(map(int,path))
y=[]
if x:
    a,b=running.PAIRS[i],running.PAIRS[j]
    y=check(a,b,x)
    assert check(b,a,y)==x
print(status,n,cpu,x,y)
write(OUT/'factor.json',dict(status=status,visited=int(n),cpu=float(cpu),left=x,right=y))
