"""Small direct exhaustive oracle for the paired template test."""
from shapes import *

def tiny(cell,shape,identity,r):
    h=cell.h
    x=[r.choice((1,5,21)) for _ in range(80)]
    key='\0' if identity else r.choice(KEYS)
    table=dict(zip('ABC',(1,5,21)))
    raw,item=prepare('EN',shape,cell,key,'J','A'*80)
    B=cell.deck
    field=[B[74],66,5][:h]
    def emit(xs):
        return wire(cell,B,forward(xs,*matrices(key)),field)
    z=forward(x,*matrices(key))
    gs=emit(x)
    rec=list(raw)
    rec[3]=3
    rec[89:89+66*3]=gs[h:h+66]+z[:66]+x[:66]
    rec[287:290]=[1,5,21]
    a,b,end=(21,27,31) if shape else (25,33,49)
    dif=list(range(a,a+4))+([28] if shape else list(range(b,b+4)))
    hits=first=0
    for changed in product(*[[v for v in table.values() if v!=x[i-h]] for i in dif]):
        xs=x[:]
        for j,c in zip(dif,changed): xs[j-h]=c
        g=emit(xs)
        where=[j for j in range(h,end+1) if g[j]!=gs[j]]
        if [j for j in where if j<b]==dif[:4]: first+=1
        hits+=int(where==dif)
    return (bytes(rec),(cell,key,x,gs[h:],shape)),[first//(2**(len(dif)-4)),hits]

if __name__=='__main__':
    r=rng('shapes/control')
    header=bytes(np.array([clocks(stop)[flip][:66] for stop in STOP for flip in range(2)],'u1'))
    tests=[tiny(cell,shape,identity,r) for cell in CELLS[::2] for shape in (0,1) for identity in (0,1)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        out,t=compare(pool,header,[data for data,_ in tests])
    for c,(_,expected) in zip(out,tests):
        assert [sum(c[:4]),sum(c[4:])]==expected
    save('shape_check.json',dict(cases=len(tests),counts=[v for _,v in tests],cpu_s=time.process_time()))
