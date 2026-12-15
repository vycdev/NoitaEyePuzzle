"""Both exact searches. Reuse D across its two identical decision stops."""
from model import *
import time
from itertools import product

def main():
    before=time.monotonic()
    A,B=Route('turns'),Route('clocks')
    menu=books()
    canonical={}
    for label,b in menu.items():
        key=min(form(b[j:]+b[:j]) for j in range(len(b)))
        canonical.setdefault(key,[]).append(label)
    print('forms',len(set(map(form,menu.values()))),'cyclic',len(canonical),flush=True)
    rows=[]
    for name,ws,D in packets():
        hist=Counter()
        for d,f in product(('D9','D'),(1,3)):
            ev,full=ranks(ws,D[d],f)
            if ev is None:
                rows.append([name,d,f,0,'deleted'])
                continue
            other=sorted(set(e for seq in full for e in seq),reverse=True)
            data=[]
            for s in 'RF':
                for label,b in menu.items():
                    x=A.trial(ev,b,s,limit=.25)
                    y=B.trial(other,b,s,limit=.25)
                    if 'cap' in (x[0],y[0]):
                        print('initial cap',name,d,f,s,label,x,y,flush=True)
                        if x[0]=='cap' and A.cpu<1420:x=A.trial(ev,b,s,limit=5)
                        if y[0]=='cap' and B.cpu<1420:y=B.trial(other,b,s,limit=5)
                    if 'cap' not in (x[0],y[0]):assert (x[0]=='yes')==(y[0]=='yes')
                    if 'yes' in (x[0],y[0]):print('survivor',name,d,f,s,label,flush=True)
                    hist[(x[0],y[0])]+=1
                    data.append([x,y])
            rows.append([name,d,f,len(ev),data])
        print(name,hist,A.cpu,B.cpu,flush=True)
    A.close();B.close()
    save('decisions.json',dict(fields='packet deck frame events [[turns,clocks] for sampler in RF for book in menu]',
       route=Route.fields,menu=list(menu),cyclic=list(canonical.values()),rows=rows,cpu=[A.cpu,B.cpu],elapsed=time.monotonic()-before))
if __name__=='__main__':main()
