"""Exact partner obstruction for any discovered alias type."""
from common import OUT,eyes
from free import check
from collections import Counter
from itertools import product
import json

def contexts(rows,p,roots):
    a,b=p
    eq=[]
    for r in rows:
        stack=[]
        if roots:
            # One content bag per node, bypass children but keep the node.
            node=[[]]
            for x in r:
                if x in a:node.append([])
                elif x in b:eq.append(Counter(node.pop()))
                else:node[-1].append(x)
            assert len(node)==1
            eq.append(Counter(node[0]))
        else:
            # Separate interval route, by first return to depth zero.
            eq.append(Counter(r))
            for i,x in enumerate(r):
                if x not in a:continue
                level=1
                for j in range(i+1,len(r)):
                    level+=(r[j] in a)-(r[j] in b)
                    if level==0:
                        assert j>i+1
                        eq.append(Counter(r[i+1:j]))
                        break
                assert not level
    return eq

def reduce_mod(mat,prime):
    a=[r[:] for r in mat]
    pivots=[]
    for j in range(len(a[0])):
        k=len(pivots)
        q=next((i for i in range(k,len(a)) if a[i][j]%prime),None)
        if q is None:continue
        pivots.append(j)
        a[k],a[q]=a[q],a[k]
        inv=pow(a[k][j],-1,prime)
        r=a[k]=[v*inv%prime for v in a[k]]
        for i,s in enumerate(a):
            if i!=k and s[j]:
                a[i]=[(x-s[j]*y)%prime for x,y in zip(s,r)]
    return pivots,a[:len(pivots)]

def candidates(rows,p,alphabet):
    left=sorted(set(alphabet)-set(p[0])-set(p[1]))
    def mat(root):
        return [[eq[x] for x in left] for eq in contexts(rows,p,root)]
    m=mat(False)
    other=mat(True)
    assert len(m)==len(other)
    prime=1009
    pivots,rref=reduce_mod(m,prime)
    assert (pivots,rref)==reduce_mod(other,prime)
    missing=sorted(set(range(len(left)))-set(pivots))
    assert len(missing)<=12
    count=0
    hits=[]
    for free in product((-1,0,1),repeat=len(missing)):
        if not any(free):continue
        y=[0]*len(left)
        for j,v in zip(missing,free):y[j]=v
        for j,r in zip(pivots,rref):
            s=-sum(r[i]*y[i] for i in missing)%prime
            if s not in (0,1,prime-1):break
            y[j]=-1 if s==prime-1 else s
        else:
            if any(sum(u*v for u,v in zip(y,r)) for r in m):continue
            count+=1
            q=tuple(tuple(x for x,v in zip(left,y) if v==sign) for sign in (1,-1))
            if check(rows,q) and check(rows,p,q):hits.append(q)
    return dict(type=p,eq=len(m),columns=len(left),rank=len(pivots),ternary=count,hits=hits)

if __name__=='__main__':
    a=((0,),(1,))
    b=((2,),(3,))
    assert b in candidates([[0,2,4,3,1]]*9,a,range(5))['hits']
    assert b not in candidates([[0,2,4,1,3]]*9,a,range(5))['hits']
    rows,_=eyes()
    types=set()
    for i in (0,1):
        data=json.loads((OUT/f'asym{i}.json').read_text())
        for d in ('0','1'):
            for p in data.get(d,{}).get('types',[]):
                types.add(tuple(map(tuple,p)))
    out=[]
    for p in sorted(types):
        assert check(rows,p)
        item=candidates(rows,p,range(83))
        print(item)
        out.append(item)
    (OUT/'extensions.json').write_text(json.dumps(out)+'\n')
