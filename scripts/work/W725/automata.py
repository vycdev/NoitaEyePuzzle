"""Compile conditional rank queries into layered binary transition tables."""
import itertools as it
from collections import Counter
from model import COPY, Cell, cells, physical, slots, tables
from independent import Reference


def reduce_layers(layers,start):
    """Retain a transition iff its suffix is feasible disregarding repeat constraints.
    State numbers refer to the NEXT layer. Merge equal triples, never across times.
    """
    machines=[]
    useful={child:0 for row in layers[-1].values() for child in row[1:] if child is not None}
    for layer in reversed(layers):
        indices={}
        keep={}
        for state,(r,lo,hi) in layer.items():
            rule=(r,useful.get(lo,-1),useful.get(hi,-1))
            if rule[1:]!=(-1,-1):
                keep[state]=indices.setdefault(rule,len(indices))
        machines.append(list(indices))
        useful=keep
    if start not in useful:return []
    assert useful[start]==0
    return machines[::-1]


def pack(c,wires,split=25,gap=4,length=4,end=50):
    """First panel retained. Build reachable transitions using packed forward histories."""
    x,y=[slots(c,w) for w in wires]
    inv=tables(c)
    n=1<<c.width
    def push(h,b):
        return 2*h+b if h<n else n+(2*h+b)%n
    states={(1,1)}
    layers=[]
    for j in range(len(x)):
        k=j+c.start
        fork=split<=k<split+gap or split+gap+length<=k<split+gap*2+length
        part={}
        for a,b in sorted(states):
            r=inv[a][x[j]]
            if fork:
                part[a,b]=(r,(push(a,0),b),(push(a,1),b))
            elif k>=end or inv[b][y[j]]==r:
                part[a,b]=(r,(push(a,0),push(b,0)),(push(a,1),push(b,1)))
        states={s for v in part.values() for s in v[1:]}
        layers.append(part)
        if fork:
            nextpart={(a,b):(inv[b][y[j]],(a,push(b,0)),(a,push(b,1))) for a,b in sorted(states)}
            layers.append(nextpart)
            states={s for v in nextpart.values() for s in v[1:]}
    return reduce_layers(layers,(1,1))


def alternate(c,wires,split=25,gap=4,length=4,end=50):
    """Independent literal tuple transition graph. Input panel order determines retained tail."""
    ref=Reference(c,len(c.B)!=83)
    a,b=[list(ref.y(w)) for w in wires]
    schedule=[]
    change=set(range(split,split+gap))|set(range(split+gap+length,split+gap*2+length))
    for j,v in enumerate(a):
        if j+c.start in change:
            schedule.extend([(v,None),(None,b[j])])
        else:
            schedule.append((v,b[j] if j+c.start<end else None))
    # Work backwards from every pair of suffixes of the right lengths.
    clocks=[(0,0)]
    for u,v in schedule:
        i,j=clocks[-1]
        clocks.append((min(c.width,i+(u is not None)),min(c.width,j+(v is not None))))
    levels=[]
    valid=None
    for (u,v),(nu,nv) in zip(reversed(schedule),reversed(clocks[:-1])):
        layer={}
        for h,g in it.product(it.product((0,1),repeat=nu),it.product((0,1),repeat=nv)):
            rs=set()
            if u is not None:rs.add(ref.rank(u,h))
            if v is not None:rs.add(ref.rank(v,g))
            if len(rs)!=1:continue
            children=[]
            for b0 in (0,1):
                a1=(h+(b0,))[-c.width:] if u is not None else h
                b1=(g+(b0,))[-c.width:] if v is not None else g
                child=(a1,b1)
                children.append(child if valid is None or child in valid else None)
            if any(children):
                layer[h,g]=(rs.pop(),*children)
        valid=layer
        levels.append(layer)
    # Independent state numbering on reachable tuples only. Keep suffix-identical
    # states separate until the backwards pass has classified them.
    if ((),()) not in valid:return []
    current=[((),())]
    forward=[]
    for layer in reversed(levels):
        arriving={}
        rows=[]
        for h in current:
            r,s,t=layer[h]
            def child(x):return -1 if x is None else arriving.setdefault(x,len(arriving))
            rows.append((r,child(s),child(t)))
        forward.append(rows)
        current=list(arriving)
    remap={i:0 for i in range(len(current))}
    remap[-1]=-1
    for k in range(len(forward)-1,-1,-1):
        next_rows=[(r,remap[i],remap[j]) for r,i,j in forward[k]]
        unique=list(dict.fromkeys(next_rows))
        forward[k]=unique
        remap={j:unique.index(t) for j,t in enumerate(next_rows)}
        remap[-1]=-1
    return forward


def equivalent(a,b):
    if len(a)!=len(b):return False
    pairs={(0,0)}
    for left,right in zip(a,b):
        pending=set()
        for i,j in pairs:
            if left[i][0]!=right[j][0]:return False
            for x,y in zip(left[i][1:],right[j][1:]):
                if (x<0)!=(y<0):return False
                if x>=0:pending.add((x,y))
        pairs=pending
    return True


def compile_rows(c,wires,other=False,**kw):
    ws=wires[::-1] if other else wires
    a=pack(c,ws,**kw)
    b=alternate(c,ws,**kw)
    assert equivalent(a,b)
    return b if other else a


def job(machine,limit,depth,base,cap=2000000):
    data=[len(machine),limit,depth,base,cap]
    for layer in machine:
        data.append(len(layer))
        for row in layer:data.extend(row)
    return ' '.join(map(str,data))+'\n'
