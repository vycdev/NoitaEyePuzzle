"""Independently expressed positive-support elimination and literal replay.

No historical imports. p is the original generator's parameter record.
"""
from itertools import product

def opening(p):
    out = [0] * 9
    for (i,j), t in zip(((i,j) for i in range(9) for j in range(i+1,9)), p['prefix']):
        out[i] = max(out[i], t)
        out[j] = max(out[j], t)
    return out

def geometry(p):
    if not isinstance(p['n'], int) or p['n'] < 1 or not isinstance(p['a'], int) or p['a'] < 3:
        return False
    if len(p['lengths']) != 9 or len(p['prefix']) != 36 or len(p['forks']) != 5:
        return False
    op = opening(p)
    if p['block_length'] < 1 or not 2 <= p['motif_min'] <= p['motif_max']:
        return False
    if any(p['lengths'][i] <= op[i] for i in range(9)):
        return False
    if any(len(ch) > p['a'] or t < 0 or any(t + 1 + p['block_length'] > p['lengths'][i] for h in ch for i in h) for t,g,ch in p['forks']):
        return False
    return all(off >= 1 and p['lengths'][i] - p['motif_max'] - off >= op[i]+1 for i,off in zip((1,2), p['motif_offsets']))

def tree_reason(p, text):
    if len(text) != 9 or any(len(row) != size for row,size in zip(text,p['lengths'])):
        return {'kind':'shape'}
    if any(type(x) is not int or not 0 <= x < p['a'] for row in text for x in row):
        return {'kind':'alphabet'}
    index = 0
    for i in range(9):
        for j in range(i+1,9):
            t = p['prefix'][index]
            for k in range(t):
                if text[i][k] != text[j][k]:
                    return {'kind':'prefix_equality', 'pair':[i,j], 'coordinate':k, 'required_lcp':t}
            if text[i][t] == text[j][t]:
                return {'kind':'fork_inequality', 'pair':[i,j], 'coordinate':t}
            index += 1
    return None

def writer_map(p, M, starts, children, with_blocks=True):
    op = opening(p)
    writers = [[('base', t) for t in range(n)] for n in p['lengths']]
    for j,(t,g,ch) in enumerate(p['forks']):
        for h,rows in enumerate(ch):
            for i in rows:
                writers[i][t] = ('fork',j,h)
    for i,row in enumerate(writers):
        for t in range(op[i]+1,len(row)):
            row[t] = None  # independent positive transition from any old value
    for i,at,off in zip((1,2), starts, p['motif_offsets']):
        for start in (at, at+off):
            for k in range(M):
                writers[i][start+k] = ('motif', k)
    if with_blocks:
        for j,((t,g,ch), selected) in enumerate(zip(p['forks'],children)):
            for i in ch[selected]:
                for k in range(p['block_length']):
                    writers[i][t+1+k] = ('edit',j,k)
    return writers

def visible_values(p, text, writers):
    values = {}
    for row, terms in zip(text, writers):
        for x,term in zip(row,terms):
            if term is None:
                continue
            if term in values and values[term] != x:
                return None
            values[term] = x
    for j,(_,_,ch) in enumerate(p['forks']):
        visible = [values[('fork',j,h)] for h in range(len(ch)) if ('fork',j,h) in values]
        if len(visible) != len(set(visible)) or p['a'] < len(ch):
            return None
    return values

def complete(p, text, M, starts, children, values, with_blocks=True):
    a=p['a']; op=opening(p)
    base=[values.get(('base',t),0) for t in range(max(p['lengths']))]
    forks=[]
    for j,(_,_,ch) in enumerate(p['forks']):
        used={values[('fork',j,h)] for h in range(len(ch)) if ('fork',j,h) in values}
        spare=iter(x for x in range(a) if x not in used)
        forks.append([values[('fork',j,h)] if ('fork',j,h) in values else next(spare) for h in range(len(ch))])
    q=[base[:n] for n in p['lengths']]
    for (t,g,ch),letters in zip(p['forks'],forks):
        for rows,x in zip(ch,letters):
            for i in rows:q[i][t]=x
    noise=[]
    for i,row in enumerate(q):
        entries=[]
        for t in range(op[i]+1,len(row)):
            desired=text[i][t]
            entries.append([t, desired != row[t], desired-(desired>row[t]) if desired != row[t] else None])
            row[t]=desired
        noise.append(entries)
    return {'base':base,'forks':forks,'noise':noise,'M':M,'starts':list(starts),
            'motif':[values.get(('motif',k),0) for k in range(M)],
            'children':list(children) if with_blocks else [],
            'edit_tokens':[[values.get(('edit',j,k),0) for k in range(p['block_length'])] for j in range(5)] if with_blocks else [],
            'with_blocks':with_blocks}

def check_witness(p, text, w, accepted=True):
    """Literal draw domains and chronological generator replay, no writer map."""
    try:
        assert geometry(p)
        a=p['a']; op=opening(p)
        valid=lambda xs:all(type(x) is int and 0<=x<a for x in xs)
        assert len(w['base'])==max(p['lengths']) and valid(w['base'])
        assert len(w['forks'])==5
        q=[w['base'][:n] for n in p['lengths']]
        for (t,g,ch),xs in zip(p['forks'],w['forks']):
            assert len(xs)==len(ch) and valid(xs) and len(set(xs))==len(xs)
            for rows,x in zip(ch,xs):
                for i in rows:q[i][t]=x
        assert len(w['noise'])==9
        for i,events in enumerate(w['noise']):
            assert [e[0] for e in events]==list(range(op[i]+1,len(q[i])))
            for t,flag,v in events:
                assert type(flag) is bool
                if flag:
                    assert type(v) is int and 0<=v<a-1
                    old=q[i][t]; q[i][t]=v+(v>=old)
                else:assert v is None
        M=w['M']; assert type(M) is int and p['motif_min']<=M<=p['motif_max']
        assert len(w['motif'])==M and valid(w['motif']) and len(w['starts'])==2
        for i,at,off in zip((1,2),w['starts'],p['motif_offsets']):
            assert type(at) is int and op[i]+1<=at<=p['lengths'][i]-M-off
            for start in (at,at+off):q[i][start:start+M]=w['motif']
        if w['with_blocks']:
            assert len(w['children'])==len(w['edit_tokens'])==5
            for (t,g,ch),child,tokens in zip(p['forks'],w['children'],w['edit_tokens']):
                assert type(child) is int and 0<=child<len(ch)
                assert len(tokens)==p['block_length'] and valid(tokens)
                for i in ch[child]:q[i][t+1:t+1+len(tokens)]=tokens
        else:assert not w['children'] and not w['edit_tokens']
        assert q==text
        assert not accepted or tree_reason(p,text) is None
        return True
    except (AssertionError,KeyError,TypeError,IndexError):
        return False

def candidates(p, minimum_only=False, with_blocks=True):
    op=opening(p)
    for M in ([p['motif_min']] if minimum_only else range(p['motif_min'],p['motif_max']+1)):
        starts=[range(op[i]+1,p['lengths'][i]-M-off+1) for i,off in zip((1,2),p['motif_offsets'])]
        for at in product(*starts):
            choices=product(*(range(len(ch)) for t,g,ch in p['forks'])) if with_blocks else [()]
            for children in choices:yield M,at,children

def member(p, text, accepted=True, minimum_only=False, with_blocks=True):
    if not geometry(p):return {'member':None,'reason':{'kind':'invalid_geometry'},'tested':0}
    if len(text)!=9 or any(len(r)!=n for r,n in zip(text,p['lengths'])) or any(type(x) is not int or not 0<=x<p['a'] for r in text for x in r):
        return {'member':False,'reason':{'kind':'shape_or_alphabet'},'tested':0}
    reason=tree_reason(p,text)
    if accepted and reason:return {'member':False,'reason':reason,'tested':0}
    tested=0
    for M,starts,children in candidates(p,minimum_only,with_blocks):
        tested+=1
        writers=writer_map(p,M,starts,children,with_blocks)
        values=visible_values(p,text,writers)
        if values is not None:
            witness=complete(p,text,M,starts,children,values,with_blocks)
            assert check_witness(p,text,witness,accepted)
            return {'member':True,'witness':witness,'tested':tested}
    return {'member':False,'reason':{'kind':'exhausted_latent_geometry','candidate_count':tested},'tested':tested}
