"""Run 'first' then 'second'. Each half saves its own receipt."""
import math,sys,json
from collections import defaultdict
from main import build,execute,ordered,X,COL,shuffle,relations,P,S,save,OUT
HALF=(P-1)//2
panels={k:[x[k] for x in X] for j in range(1,len(COL)) for k in (j,-j) if len({x[k] for x in X})==9}
assert len(panels)==88 and len({tuple(sorted(v)) for v in panels.values()})==88
def scan(a,b,targets):
    raw,tm=execute('windows',ordered(targets),str(a),str(b))
    nw,audits,collisions=map(int,raw[-1].split()[1:])
    assert nw==(b-a+1)*75
    matches=[]
    for line in raw[:-1]:
        seed,pos,k,*v=map(int,line.split()[1:])
        assert shuffle(seed)[pos:pos+9]==v
        order=[targets[k].index(x) for x in v]
        assert sorted(order)==list(range(9))
        matches.append(dict(seed=seed,pos=pos,k=k,order=order,natural=order==list(range(9)),relations=relations(abs(k),seed)))
    return dict(first=a,last=b,windows=nw,audit=audits,false_hash=collisions,hits=matches,seconds=tm)
def combine():
    left,right=[json.loads((OUT/('windows_'+name+'.json')).read_text()) for name in ('first','second')]
    assert left['last']+1==right['first'] and left['first']==1 and right['last']==P-1
    matches=left['hits']+right['hits']
    assert any(h['natural'] and h['k']==0 and h['pos']==74 and h['seed']==S for h in matches)
    events=defaultdict(set)
    per_order=set()
    natural=[]
    for h in matches:
        order=tuple(h['order'])
        events[h['k']].add(order)
        if h['k']:
            per_order.add(order)
            if h['natural']:natural.append(h)
    summary=dict(orders=math.factorial(9),new_orders=len(per_order),per_column_orders={k:len(events[k]) for k in [0,*panels]},
                 matches=len(matches),natural=natural,windows=left['windows']+right['windows'],
                 audit=left['audit']+right['audit'],collisions=left['false_hash']+right['false_hash'],
                 seconds=left['seconds']+right['seconds'])
    print(summary)
    save('windows.json',summary)
def run(part):
    if part=='first':
        build('windows')
        seed=2035667312
        plant=shuffle(seed)
        control=scan(seed,seed,{i:plant[i:i+9] for i in range(75)})
        assert len(control['hits'])==75 and all(h['pos']==h['k'] and h['natural'] for h in control['hits'])
        a,b=1,HALF
    else:
        assert part=='second'
        a,b=HALF+1,P-1
    targets={0:list(COL[0]),**panels}
    res=scan(a,b,targets)
    if part=='first':res['plants']=75
    print(part,len(res['hits']),res['seconds'])
    save('windows_'+part+'.json',res)
    if all((OUT/('windows_'+k+'.json')).exists() for k in ('first','second')):combine()
if __name__=='__main__':run(sys.argv[1])
