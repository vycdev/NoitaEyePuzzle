"""Rebuild implementation: reverse cell lineage, independently coded draws.

Does not import the sealed membership implementation, its writer map, completion
or literal checker. Parameters below are separately expressed from the sealed law.
"""
from itertools import product

def parameters(n,a):
    original_lengths=(98,102,117,101,136,123,118,119,113)
    original_prefix=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
    groups=(((0,1,2),(3,4,5,6,7,8)),((3,),(4,6,7,8),(5,)),((4,),(6,7,8)),((6,),(7,),(8,)),((0,),(1,),(2,)))
    scaled={};prev=0
    for t in (2,5,9,20,24):
        prev=max(prev+1,round(n*t/83));scaled[t]=prev
    return {'n':n,'a':a,'f':n//2,'m':max(1,round(n*16/83)),'c':0.015673386,
        'lengths':[max(scaled[24]+8,round(n*x/83)) for x in original_lengths],
        'prefix':[scaled[t] for t in original_prefix],
        'forks':[(scaled[t],sorted(sum(g,())),[list(h) for h in g]) for t,g in zip((2,5,9,20,24),groups)],
        'block_length':max(1,round(n*3/83)),'motif_min':max(2,round(n*24/83)),
        'motif_max':max(2,round(n*30/83)),'motif_offsets':[max(1,round(n*30/83)),max(1,round(n*35/83))]}

def openings(p):
    pairs=list((i,j) for i in range(9) for j in range(i+1,9))
    return [max(t for (i,j),t in zip(pairs,p['prefix']) if b in (i,j)) for b in range(9)]

def accepted(p,x):
    if len(x)!=9 or [len(r) for r in x]!=p['lengths']:return False
    if any(type(v) is not int or v not in range(p['a']) for row in x for v in row):return False
    pairs=((i,j) for i in range(9) for j in range(i+1,9))
    for (i,j),want in zip(pairs,p['prefix']):
        got=min(len(x[i]),len(x[j]))
        for t,(u,v) in enumerate(zip(x[i],x[j])):
            if u!=v:got=t;break
        if got!=want:return False
    return True

def lineage(p,b,t,m,at,choices,op):
    for j in range(4,-1,-1):
        clock,_,children=p['forks'][j]
        if b in children[choices[j]] and clock<t<=clock+p['block_length']:
            return ('edit',j,t-clock-1)
    if b in (1,2):
        start=at[b-1];off=p['motif_offsets'][b-1]
        if start+off<=t<start+off+m:return ('motif',t-start-off)
        if start<=t<start+m:return ('motif',t-start)
    if t>op[b]:return None
    for j,(clock,group,children) in enumerate(p['forks']):
        if t==clock:
            for h,child in enumerate(children):
                if b in child:return ('fork',j,h)
    return ('base',t)

def recover(p,x,minimum_only=False):
    if not accepted(p,x):
        pairs=((i,j) for i in range(9) for j in range(i+1,9))
        for (i,j),want in zip(pairs,p['prefix']):
            for k in range(want):
                if x[i][k]!=x[j][k]:return {'member':False,'tested':0,'reason':{'kind':'prefix_equality','pair':[i,j],'coordinate':k,'required_lcp':want}}
            if x[i][want]==x[j][want]:return {'member':False,'tested':0,'reason':{'kind':'fork_inequality','pair':[i,j],'coordinate':want}}
        raise AssertionError('unsupported malformed rebuild fixture')
    op=openings(p);tested=0
    lengths=[p['motif_min']] if minimum_only else list(range(p['motif_min'],p['motif_max']+1))
    for m in lengths:
        ranges=[range(op[b]+1,p['lengths'][b]-m-p['motif_offsets'][b-1]+1) for b in (1,2)]
        for at in product(*ranges):
            for choices in product(*(range(len(g)) for _,_,g in p['forks'])):
                tested+=1;groups={}
                for b,row in enumerate(x):
                    for t,value in enumerate(row):
                        token=lineage(p,b,t,m,at,choices,op)
                        if token is not None:groups.setdefault(token,set()).add(value)
                if any(len(v)!=1 for v in groups.values()):continue
                values={k:next(iter(v)) for k,v in groups.items()}
                legal=True
                for j,(_,_,children) in enumerate(p['forks']):
                    visible=[values[('fork',j,h)] for h in range(len(children)) if ('fork',j,h) in values]
                    if len(set(visible))!=len(visible) or len(children)>p['a']:legal=False;break
                if not legal:continue
                w=finish(p,x,m,at,choices,values)
                assert literal(p,x,w)
                return {'member':True,'tested':tested,'witness':w}
    return {'member':False,'tested':tested,'reason':{'kind':'exhausted_latent_geometry','candidate_count':tested}}

def finish(p,x,m,at,choices,v):
    a=p['a'];base=[v.get(('base',t),0) for t in range(max(p['lengths']))];forks=[]
    for j,(_,_,children) in enumerate(p['forks']):
        selected=[v.get(('fork',j,h)) for h in range(len(children))]
        for h,value in enumerate(selected):
            if value is None:selected[h]=next(z for z in range(a) if z not in selected)
        forks.append(selected)
    noise=[];op=openings(p)
    for b in range(9):
        events=[]
        for t in range(op[b]+1,p['lengths'][b]):
            old=base[t]
            for j,(clock,_,children) in enumerate(p['forks']):
                if clock==t:
                    for h,child in enumerate(children):
                        if b in child:old=forks[j][h]
            new=x[b][t]
            events.append([t,old!=new,(new if new<old else new-1) if old!=new else None])
        noise.append(events)
    return {'base':base,'forks':forks,'noise':noise,'M':m,'starts':list(at),'motif':[v.get(('motif',k),0) for k in range(m)],'children':list(choices),'edit_tokens':[[v.get(('edit',j,k),0) for k in range(p['block_length'])] for j in range(5)],'with_blocks':True}

def literal(p,x,w,require_tree=True):
    try:
        a=p['a'];op=openings(p);alphabet=set(range(a))
        assert len(w['base'])==max(p['lengths']) and set(w['base'])<=alphabet
        assert len(w['forks'])==5 and len(w['noise'])==9
        for (_,_,children),injection in zip(p['forks'],w['forks']):
            assert len(injection)==len(children) and len(set(injection))==len(injection) and set(injection)<=alphabet
        out=[]
        for b,size in enumerate(p['lengths']):
            row=[]
            for t in range(size):
                token=w['base'][t]
                for j,(clock,_,children) in enumerate(p['forks']):
                    if t==clock:
                        for h,child in enumerate(children):
                            if b in child:token=w['forks'][j][h]
                row.append(token)
            assert [entry[0] for entry in w['noise'][b]]==list(range(op[b]+1,size))
            for t,on,draw in w['noise'][b]:
                assert type(on) is bool
                if on:
                    assert type(draw) is int and 0<=draw<a-1
                    row[t]=draw if draw<row[t] else draw+1
                else:assert draw is None
            out.append(row)
        m=w['M'];assert p['motif_min']<=m<=p['motif_max'] and len(w['motif'])==m and set(w['motif'])<=alphabet
        assert len(w['starts'])==2
        for b in (1,2):
            s=w['starts'][b-1];off=p['motif_offsets'][b-1]
            assert op[b]<s<=p['lengths'][b]-m-off
            for t in range(s,s+m):out[b][t]=w['motif'][t-s]
            for t in range(s+off,s+off+m):out[b][t]=w['motif'][t-s-off]
        assert w['with_blocks'] and len(w['children'])==len(w['edit_tokens'])==5
        for j,(clock,_,children) in enumerate(p['forks']):
            choice=w['children'][j];tokens=w['edit_tokens'][j]
            assert 0<=choice<len(children) and len(tokens)==p['block_length'] and set(tokens)<=alphabet
            for b in children[choice]:
                for k,token in enumerate(tokens):out[b][clock+1+k]=token
        return out==x and (not require_tree or accepted(p,x))
    except (AssertionError,KeyError,IndexError,TypeError):return False

def local_validate(rows):
    """Separate closed-form projection check and exact input-domain coverage."""
    actual=set();counts={'injection':0,'motif':0,'edits':0}
    for row in rows:
        kind=row[0];counts[kind]+=1
        if kind=='injection':
            _,a,r,mask,seen,expected=row
            assert len(mask)==r and len(seen)==sum(mask)
            possible= len(seen)==len(set(seen)) and a>=r
            key=(kind,a,r,tuple(mask),tuple(seen))
        elif kind=='motif':
            _,m,off,edit,text,expected=row;parts={}
            for t,value in enumerate(text):
                if t==edit:continue
                if off<=t<off+m:parts.setdefault(t-off,set()).add(value)
                elif t<m:parts.setdefault(t,set()).add(value)
            possible=all(len(values)==1 for values in parts.values())
            key=(kind,m,off,edit,tuple(text))
        else:
            _,s0,s1,g0,g1,text,expected=row;parts={}
            for b in (0,1):
                for t in range(3):
                    if b in g1 and s1<=t<s1+2:token=(1,t-s1)
                    elif b in g0 and s0<=t<s0+2:token=(0,t-s0)
                    else:token=(2,t)
                    parts.setdefault(token,set()).add(text[b*3+t])
            possible=all(len(values)==1 for values in parts.values())
            key=(kind,s0,s1,tuple(g0),tuple(g1),tuple(text))
        assert possible==expected and key not in actual;actual.add(key)
    wanted=set()
    for a in (2,3,4):
        for r in range(1,5):
            for mask in product((0,1),repeat=r):
                for seen in product(range(a),repeat=sum(mask)):wanted.add(('injection',a,r,mask,seen))
    for m,off in product((1,2,3),repeat=2):
        for edit in range(-1,m+off):
            for text in product((0,1),repeat=m+off):wanted.add(('motif',m,off,edit,text))
    for s0,s1,g0,g1 in product((0,1),(0,1),((0,),(1,),(0,1)),((0,),(1,),(0,1))):
        for text in product((0,1),repeat=6):wanted.add(('edits',s0,s1,g0,g1,text))
    assert actual==wanted and counts=={'injection':1240,'motif':1148,'edits':2304}
    return counts
