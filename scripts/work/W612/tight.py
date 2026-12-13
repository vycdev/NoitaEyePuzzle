"""Look for integer witnesses among columns tight at a dual optimum."""
from collections import Counter
import time,os
def pace():
    if os.getenv('W612_PACE'):
        time.sleep(float(os.getenv('W612_PACE')))

def find(d,y,scale,ub,lp):
    rows=list(d)
    worth=list(d.values())
    rows.extend((i,) for i in range(83))
    worth.extend([0]*83)
    slack=[sum(y[i] for i in r)-w*scale for r,w in zip(rows,worth)]
    assert min(slack)>=0
    lp=list(lp)+[0]*83
    inds=sorted(range(len(rows)),key=lambda i:(slack[i],-lp[i],-worth[i],i))
    goal=sum(y)-scale*ub
    inds=[i for i in inds if slack[i]<=goal]
    inc=[0]*83
    for j,i in enumerate(inds):
        for x in rows[i]:inc[x]|=1<<j
    if len(d)>100:
        print('eligible',len(inds),sorted(map(int.bit_count,inc))[:25],flush=True)
    stats=Counter()
    def dfs(left,avail,budget):
        stats['nodes']+=1
        if stats['nodes']%2000==0:pace()
        if stats['nodes']>200000:raise TimeoutError
        if not left:return []
        x=min(left,key=lambda x:(inc[x]&avail).bit_count())
        choices=inc[x]&avail
        while choices:
            bit=choices&-choices
            choices-=bit
            i=inds[bit.bit_length()-1]
            if slack[i]>budget:break
            new=avail
            for z in rows[i]:new&=~inc[z]
            tail=dfs(left.difference(rows[i]),new,budget-slack[i])
            if tail is not None:return [rows[i]]+tail
    chosen=dfs(set(range(83)),(1<<len(inds))-1,goal)
    print('branch',stats,flush=True)
    if chosen is None:return None
    return [r for r in chosen if len(r)>1]
