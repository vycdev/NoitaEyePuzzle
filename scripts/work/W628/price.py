from core import *
import subprocess
from bisect import bisect_left

def problem(x,arm):
    g,p=events(x)
    k=max(p)[0]
    classes=sorted({c for s in maximal(g) for n in range(len(s)+1) for c in itertools.combinations(s,n)})
    _,core,allowed=eligible(g)
    if arm=='equal':classes=[list(bits(c)) for c in allowed]
    inp=f'{k} {len(classes)}\n'
    rows=[]
    for i,s in enumerate(x):
        h,_=events([s])
        order=sorted((v for v in h if arm in ('full','strong') or core>>v&1 or (arm=='repeat' and s.count(v)>1)),key=lambda v:-s[::-1].index(v))
        ends=[len(s)-1-s[::-1].index(v) for v in order]
        rows.append(order)
        inp+=str(len(order))+'\n'
        for v in order:
            inp+=f'{v} {bisect_left(ends,s.index(v))} {size(h[v])} '+ ' '.join(map(str,bits(h[v])))+'\n'
    inp+=" ".join(str(1 if arm!='equal' or core>>v&1 else 2) for v in range(83))+"\n"
    for c in classes:inp+=str(len(c))+' '+' '.join(map(str,c))+'\n'
    return rows,inp

if __name__=='__main__':
    for frame,t in [('body',0),('payload',1)]:
        x=[s[t:] for s in inputs()]
        arm=sys.argv[1]
        rows,inp=problem(x,arm)
        print(frame,flush=True)
        with (TMP/(frame+'_'+arm+'.txt')).open('w') as f:subprocess.run([TMP/'strong'],input=inp,text=True,stdout=f,check=True)
