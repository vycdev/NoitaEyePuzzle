"""Separate slow recipe definitions and physical card oracle for tiny sets."""
from m79_1044_common import *
def reference_order(model,s,d,n=83):
    if model=='RINGHEAP':
        priorities={i:(L[(i+s)%9]+((i+s)//9)*(1+s%5),(i*(2*s+1))%n,i) for i in range(n)}
        def tree(values):
            if not values:return None
            v=min(values,key=priorities.get);at=values.index(v)
            return (v,tree(values[:at]),tree(values[at+1:]))
        levels=[tree(list(range(n)))];out=[]
        while levels:
            following=[]
            for node in levels:
                out.append(node[0]);children=[node[1],node[2]][::(-1 if d else 1)]
                following.extend(v for v in children if v is not None)
            levels=following
        return out
    if model in ('FERRERS','ENDWEAVE'):
        coordinates={};p=0;r=0
        while p<n:
            w=3+(L[(r+s)%9]+s)%7 if model=='FERRERS' else 1+L[(r+s)%9]%13
            last=min(p+w,n)
            for j in range(p,last):coordinates[j]=(r,j-p,last-p)
            p=last;r+=1
        if model=='FERRERS':
            return sorted(range(n),key=lambda v:(coordinates[v][1],(-1 if (coordinates[v][1]+d)%2 else 1)*coordinates[v][0]))
        return sorted(range(n),key=lambda v:((coordinates[v][2]-1-coordinates[v][1] if (coordinates[v][0]+s)%2 else coordinates[v][1]),(-1 if d else 1)*coordinates[v][0]))
    if model=='TIDALPRUFER':
        word=[(abs(L[(i+s)%9]-L[(i+s+1)%9])+(s+1)*i+s)%n for i in range(n-2)]
        edges=[];alive=set(range(n))
        while word:
            leaf=min(alive-set(word));v=word.pop(0);edges.append((leaf,v));alive.remove(leaf)
        edges.append(tuple(sorted(alive)))
        distances={s%n:0};levels=[[s%n]];out=[]
        while levels[-1]:
            nxt=[]
            for v in levels[-1]:
                out.append(v)
                neighbors=sorted([b if a==v else a for a,b in edges if a==v or b==v],reverse=bool(d))
                for u in neighbors:
                    if u not in distances:distances[u]=distances[v]+1;nxt.append(u)
            levels.append(nxt)
        return out
    raise ValueError(model)
def reference_naming(model,s,d,n=83):
    o=reference_order(model,s,d,n)
    return [o.index(v) for v in range(n)]

# Independent physical geometry from1033; functions only, no historical I/O.
definitions(ROOT/'scripts/cr1033_physical.py',['geometry','physical','forced_root','grade'],globals())
