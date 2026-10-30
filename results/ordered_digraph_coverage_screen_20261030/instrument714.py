#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 714 directed edge instrument; synthetic inputs only."""
from collections import Counter

def dense(bodies):
    total=[0]*6889; per=[]
    for b in bodies:
        d=[0]*6889
        for u,v in zip(b,b[1:]):
            assert 0<=u<83 and 0<=v<83
            d[u*83+v]+=1
        for i,n in enumerate(d): total[i]+=n
        t=sum(d); unique=sum(n>0 for n in d); collision=sum(n*(n-1)//2 for n in d)
        per.append(dict(T=t,D=unique,C=collision,X=t-unique))
    T=sum(total); D=sum(n>0 for n in total); C=sum(n*(n-1)//2 for n in total)
    return dict(T=T,D=D,C=C,X=T-D,per=per,within=sum(x['C'] for x in per),cross=C-sum(x['C'] for x in per),repeated=sum(n>=2 for n in total),maximum=max(total,default=0),diagonal=sum(total[i*84] for i in range(83)))

def literal(bodies):
    per=[]; all_edges=[]
    for b in bodies:
        edges=[(b[i],b[i+1]) for i in range(len(b)-1)]; all_edges.extend(edges); c=Counter(edges)
        per.append(dict(T=len(edges),D=len(c),C=sum(n*(n-1)//2 for n in c.values()),X=len(edges)-len(c)))
    c=Counter(all_edges); within=sum(x['C'] for x in per); C=sum(n*(n-1)//2 for n in c.values())
    return dict(T=len(all_edges),D=len(c),C=C,X=len(all_edges)-len(c),per=per,within=within,cross=C-within,repeated=sum(n>=2 for n in c.values()),maximum=max(c.values(),default=0),diagonal=sum(n for (u,v),n in c.items() if u==v))

def control():
    bodies=[[0,1,0,1],[0,1]]; a=dense(bodies)
    assert (a['T'],a['D'],a['C'],a['X'],a['repeated'],a['within'],a['cross'])==(4,2,3,2,1,1,2)
    examples=[bodies,[[],[5],[1,1,1],[2,3,2]],[[0,1],[1,0]],[[0,1],[2,3]],[[0,1],[0,1]],[[0,1,2,3,4]],[[0,0,0,0,0]]]
    for x in examples:
        y=dense(x); assert y==literal(x)
        assert y['X']==y['T']-y['D'] and y['C']==y['within']+y['cross']
        for xx in ([[82-z for z in b] for b in x],[b[::-1] for b in x],x[::-1]):
            yy=dense(xx)
            assert all(y[k]==yy[k] for k in ('T','D','C','X','within','cross','repeated','maximum','diagonal'))
    # Explicit witnesses distinguish a boundary edge, direction, union and C from X.
    assert dense([[0,1],[2,3]])['T']==2
    assert dense([[0,1],[1,0]])['D']==2
    assert dense([[0,1],[0,1]])['D']==1 and dense([[0,1],[0,1]])['cross']==1
    assert dense([[0,0,0,0,0]])['C']==6 and dense([[0,0,0,0,0]])['X']==3
    return {'status':'PASS','fixture_count':len(examples),'hand':a,'scope':'counter and metamorphic controls only; not report consumer or pilot'}
if __name__=='__main__':
    import json;print(json.dumps(control(),sort_keys=True,indent=2))
