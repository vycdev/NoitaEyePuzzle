"""Separately written forward-position and source-recoding checker."""
from m78_1038_common import *
@functools.lru_cache(maxsize=256)
def geometry(model,n,a,x,k):
    rs=[2*((j+k)%a)for j in range(a)]
    chart=[-1]*n
    for j,v in enumerate(rs):chart[3*j]=v
    unused=iter(v for v in range(n)if v not in rs)
    for p in range(n):
        if chart[p]<0:chart[p]=next(unused)
    groups=[[2*j for j in range(a)],[p for p in range(n)if not(p<2*a and p%2==0)]]
    moves=[]
    for letter in range(a):
        b=(letter+k)%a;forward=list(range(n))
        if b:
            for gi,group in enumerate(groups):
                route=group[:]
                if model=='GUSSET':
                    cut=(b+x)%(len(group)-1)+1
                    route=[group[j]if j<cut else group[len(group)-1-(j-cut)]for j in range(len(group))]
                shift=(b if gi==0 else 3*b)+x
                for rank,p in enumerate(route):forward[p]=route[(rank-shift)%len(route)]
        # First move cards through the two class permutations, then through
        # inverse transport. E is its own inverse; +1 pull means -1 forward.
        if model=='PAIREJECT':
            step=[p+1 if p<2*a and p%2==0 else p-1 if p<2*a else p for p in range(n)]
        else:step=[(p+n-1)%n for p in range(n)]
        moves.append(tuple(step[p]for p in forward))
    return rs,chart,moves
def recode_physical(model,text,a):
    if model=='PAIRDIFF':return [[(v-(row[t-1]if t else 0))%a for t,v in enumerate(row)]for row in text]
    if model=='RUNSUM':
        out=[]
        for row in text:
            values=[];total=0
            for v in row:total+=v;values.append(total%a)
            out.append(values)
        return out
    return [r[:]for r in text]
def uncode_physical(model,text,a):
    if model=='RUNSUM':return [[(v-(row[t-1]if t else 0))%a for t,v in enumerate(row)]for row in text]
    if model=='PAIRDIFF':
        out=[]
        for row in text:
            values=[];total=0
            for v in row:total+=v;values.append(total%a)
            out.append(values)
        return out
    return [r[:]for r in text]
def physical(model,n,a,w,q,text=None,ct=None,raw=False):
    assert len(w)==4 and w[2:]==[0,0]and all(0<=v<a for v in w[:2])and sorted(q)==list(range(n))
    assert(text is None)!=(ct is None)
    rs,chart,moves=geometry(model,n,a,*w[:2]);out=[];decoded=[]
    source=(text if raw else recode_physical(model,text,a))if text is not None else ct
    for body in source:
        pos=[chart[v]for v in q];plain=[];enc=[]
        for v in body:
            if text is None:
                if pos[v]not in rs:raise ValueError('card outside reader bank')
                z=rs.index(pos[v])
            else:z=v
            enc.append(pos.index(rs[z]));plain.append(z);pos=[moves[z][p]for p in pos]
        decoded.append(plain);out.append(enc)
    return decoded if raw else uncode_physical(model,decoded,a),out
def physical_table(model,n=83,a=27):
    data=bytearray()
    for x,k in itertools.product(range(a),repeat=2):
        rs,chart,moves=geometry(model,n,a,x,k);ci=[chart.index(v)for v in range(n)]
        for move in moves:
            back=[move.index(p)for p in range(n)]
            data.extend(ci[back[chart[p]]]for p in range(n))
    p=G/f'tables/PHYSICAL_{model}_N{n}_A{a}.actions';p.write_bytes(data);return p
def grade(model,p,w,q,answer):
    try:
        text,enc=physical(model,p['n'],p['a'],w,q,ct=p['ct'])
        original=physical(model,p['n'],p['a'],answer['w'],answer['q'],text=answer['text'])[1]
        selected=physical(model,p['n'],p['a'],w,q,text=text)[1]
        diffs=[[j,i]for j,row in enumerate(text)for i,v in enumerate(row)if v!=answer['text'][j][i]]
        total=sum(map(len,text));cert=enc==original==selected==p['ct']
        return dict(correct=total-len(diffs),total=total,residual=diffs,certified=cert,reencrypts=selected==p['ct'],owner_pass=cert and 100*(total-len(diffs))>=98*total,certificate='EXACT'if not diffs else'TWO_COMPLETE_LEGAL_KEYS',text_sha256=digest(text))
    except(ValueError,AssertionError):return dict(correct=0,total=sum(map(len,p['ct'])),owner_pass=False,certified=False)
