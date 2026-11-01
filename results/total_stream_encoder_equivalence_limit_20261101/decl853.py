"""Frozen effective tables, source inventories and exact route units; no simulation."""
from itertools import product

def tables():
    out=[]
    for i,b in enumerate(product(range(2),repeat=6)):
        w,d,h,v,e,j=b
        out.append(dict(id=f'T{i:02}',table=[[[w,(-1,1)[d],(-1 if h else 0)],[v,(-1,1)[e],(-1 if j else 0)]]],start=0))
    out += [dict(id='H2',table=[[[0,1,1],[0,1,1]],[[0,1,-1],[0,1,-1]]],start=0),
            dict(id='H4',table=[[[0,1,1],[0,1,1]],[[0,1,2],[0,1,2]],[[0,1,3],[0,1,3]],[[0,1,-1],[0,1,-1]]],start=0),
            dict(id='PERIOD2',table=[[[0,1,1],[0,1,1]],[[0,-1,0],[0,-1,0]]],start=0),
            dict(id='DRIFT2',table=[[[1,1,1],[1,1,1]],[[1,1,0],[1,1,0]]],start=0)]
    return out

def words():
    return [list(x) for n in range(4) for x in product(range(2),repeat=n)]

def native(): return [[],[0],[1],[2],[1,0,0],[0,1,2,2,1,0]]

def models():
    ts=tables()
    return [dict(id=t['id']+'-tiny',machine=t,A=2,N=3,name='id') for t in ts]+[dict(id=t['id']+f'-{a}',machine=t,A=a,N=83,name='id') for a in (27,30) for t in ts[-4:]]

def recipe(ms=None):
    ms=models() if ms is None else ms
    ww,nn=words(),native()
    return [dict(model=m,source=x,id=m['id']+':'+''.join(map(str,x))) for m in ms for x in (ww if m['A']==2 else nn)]

def control_recipe():
    t={x['id']:x for x in tables()}
    initial=dict(t['H2'],id='INITIAL',start=-1)
    ms=[dict(id=k,machine=v,A=2,N=3,name='id') for k,v in [('H2-control',t['H2']),('H4-control',t['H4']),('period-control',t['PERIOD2']),('drift-control',t['DRIFT2']),('initial-control',initial)]]
    out=[]
    for m in ms:
        for x in ([],[0],[0,0,0],[0,0,0,0]):
            out.append(dict(model=m,source=x,id=m['id']+':'+''.join(map(str,x))))
    m=dict(ms[1],id='transport-control',name='reverse')
    out += [dict(model=m,source=x,id=m['id']+':'+''.join(map(str,x))) for x in ([],[0],[0,0,0,0],[1,0,1,0])]
    return out

# Inputs are canonical and supplied; reversal is a conjugated interface.
def named_source(x,m): return [m['A']-1-a for a in x] if m['name']=='reverse' else list(x)
def named_wire(x,m): return [m['N']-1-c for c in x] if m['name']=='reverse' else list(x)
def named_state(s,m):
    if m['name']=='id': return s
    return dict(q=('HALTED' if s['q']==-1 else 'K'+str(len(m['machine']['table'])-1-s['q'])),h=-s['h'],l=s['l'],p=m['N']-1-s['p'],t=sorted([[-h,0] for h,v in s['t']]),blank=1)

# All costs are integer conservative accounting units, not time estimates.
ROUTE=dict(constructions=9000,transitions=100000,cells=500000,pairs=10000,graphs=0,records=25000,nodes=600000,labels=700000,bytes=25000000)
CONTROL=dict(constructions=8000,transitions=300000,cells=500000,pairs=30000,graphs=0,records=50000,nodes=500000,labels=1000000,bytes=50000000)
ADMIN=dict(constructions=4000,transitions=100000,cells=100000,pairs=10000,graphs=0,records=20000,nodes=300000,labels=500000,bytes=100000000)
CAP=dict(constructions=150000,transitions=2000000,cells=8000000,pairs=200000,graphs=0,records=500000,nodes=10000000,labels=12000000,bytes=600000000)
