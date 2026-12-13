"""Read only final integer certificates. No C++ or optimization needed."""
from bound import exact_bound
from main import *

def replay_tables(x,answer):
    g,p=events(x)
    k=max(p)[0]+answer.get('extra',0)
    fixed={int(v):c for v,c in answer['fixed'].items()}
    assert set(fixed)<=set(g) and len(answer['tables'])==len(x)
    copies={v:set() for v in g}
    for s,row in zip(x,answer['tables']):
        local={int(v):c for v,c in row.items()}
        assert set(local)==set(s)-set(fixed)
        slots={**fixed,**local}
        assert all(isinstance(z,int) and 0<=z<k for z in slots.values())
        events([s],slots)
        for v in s:copies[v].add(slots[v])
        # Each active rank has been seen already and will occur again,
        # counting the current occurrence on both sides.
        for t in range(len(s)):
            active=set(s[:t+1])&set(s[t:])
            assert len({slots[v] for v in active})==len(active)
    assert set(fixed)=={v for v in copies if len(copies[v])==1}
    r=len(g)-len(fixed)
    assert r==answer['r']
    return r

if __name__=='__main__':
    for frame,t in [('body',0),('payload',1)]:
        x=[s[t:] for s in inputs()]
        r=replay_tables(x,json.loads((OUT/(frame+'_flex.json')).read_text()))
        d=json.loads((OUT/(frame+'_'+sys.argv[1]+'.json')).read_text())
        a,b,c=exact_bound(x,d)
        lower=-(-a//b)
        print(frame,'weight',a,b,'slot cap',c,'interval',lower,r)
        assert lower<=r
