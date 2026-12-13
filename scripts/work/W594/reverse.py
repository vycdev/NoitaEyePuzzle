from cycle import capped
from draws import *
import subprocess
i,j,e=next(t for t in capped() if t[:2]==(2,39))
data=' '.join(str(d.get(x,-1)) for d in e for x in range(29))
out=subprocess.check_output([BULK/'reverse'],input=data,text=True)
n,cpu=out.split()
print(n,cpu)
write(OUT/'reverse.json',dict(visited=int(n),cpu=float(cpu)))
