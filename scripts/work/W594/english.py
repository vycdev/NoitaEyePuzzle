from classify import positives,reduce_pair,reverse
from prune import reduce_graph
from draws import *
from rejoin import check
from collections import Counter
import subprocess
import time

def main():
    start=time.process_time()
    shapes={}
    rows=[]
    data=[]
    for i,j,x,y in positives():
        if max(x+y)<26:
            rows.append([i,j,'retained',len(x)])
            continue
        f,g,l=reduce_pair(i,j,26)
        a,b,z,_=reduce_graph(*[[(s*x+t)%82 for x in range(26)]
                                 for s,t in (running.PAIRS[i],running.PAIRS[j])],82)
        assert (set(f),set(g),l)==(a,b,z)
        if not any(f[u]!=g[u] for u in a&b&l):
            rows.append([i,j,'no_start',0])
            continue
        shapes[i,j]=f,g
        data.append(' '.join(map(str,[i,j,2000000]+[r.get(x,-1) for r in (f,g) for x in range(29)])))
    print('search',len(data),flush=True)
    raw=subprocess.check_output([BULK/'opposite'],input='\n'.join(data),text=True)
    for line in raw.splitlines():
        i,j,l,r,done,*x=map(int,line.split())
        if x:
            a,b=running.PAIRS[i],running.PAIRS[j]
            y=check(a,b,x)
            assert max(x+y)<26 and check(b,a,y)==x
            rows.append([i,j,'yes',l,r,x,y])
        elif done:
            v=reverse(*shapes[i,j],limit=500000)
            rows.append([i,j,'exhausted',l,r,v])
        else:
            rows.append([i,j,'unknown',l,r])
    assert len(rows)==len(set(tuple(r[:2]) for r in rows))==881
    print(Counter(r[2] for r in rows),[r for r in rows if r[2]=='unknown'],time.process_time()-start)
    write(OUT/'english.json',dict(cpu=time.process_time()-start,rows=sorted(rows)))

if __name__=='__main__':
    main()
