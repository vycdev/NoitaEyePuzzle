"""Exact source marginal by explicit column factors and overwrite masks.

The tree-conditioned N7 source is the step 142 generator. This separately
written evaluator was developed after exposure to the old likelihood code.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product


def likelihood(p, rows):
    a, lengths = p['a'], p['lengths']
    if len(rows) != 9 or any(len(x) != n for x,n in zip(rows,lengths)):
        raise ValueError('body shape')
    if any(type(v) is not int or v < 0 or v >= a for row in rows for v in row):
        raise ValueError('label')
    pairs=[(i,j) for i in range(9) for j in range(i+1,9)]
    def lcp(x,y):
        return next((k for k,(u,v) in enumerate(zip(x,y)) if u!=v), min(len(x),len(y)))
    if [lcp(rows[i],rows[j]) for i,j in pairs] != p['prefix']:
        return Q(0)
    opens=[max(p['prefix'][k] for k,ij in enumerate(pairs) if i in ij) for i in range(9)]
    forks={t: children for t,group,children in p['forks']}
    block={t+1:children for t,group,children in p['forks']}
    @lru_cache(None)
    def column(t, observed):
        children=forks.get(t,[])
        assigns=list(permutations(range(a),len(children))) if children else [()]
        total=Q(0)
        for base in range(a):
            for labels in assigns:
                vals={i:label for child,label in zip(children,labels) for i in child}
                w=Q(1)
                for i in observed:
                    value=vals.get(i,base)
                    if t<=opens[i]:
                        if rows[i][t]!=value: w=Q(0); break
                    else:
                        w*= Q(22,25) if rows[i][t]==value else Q(3,25*(a-1))
                total+=w
        return total/(a*len(assigns))
    @lru_cache(None)
    def factor(t, motif_cells, child):
        masked=set(motif_cells)
        if child is not None: masked.update(child)
        observed=tuple(i for i in range(9) if t<lengths[i] and i not in masked)
        return column(t,observed)
    # Marginalize all block selections in the early six columns, conditional
    # on the requested opening tree. Matching overwritten cells share one token.
    early=Q(1)
    for t in range(6):
        children=block.get(t)
        if not children:
            early*=factor(t,(),None)
        else:
            early*=sum((factor(t,(),tuple(ch))/a for ch in children
                        if len({rows[i][t] for i in ch})==1),Q(0))/len(children)
    if not early:return Q(0)
    mixture=Q(0)
    for m in range(p['motif_min'],p['motif_max']+1):
        ranges=[range(opens[i]+1,lengths[i]-m-off+1) for i,off in zip((1,2),p['motif_offsets'])]
        if any(len(r)==0 for r in ranges):raise ValueError('motif geometry')
        subtotal=Q(0)
        for starts in product(*ranges):
            bypos={}; tokens=[[] for _ in range(m)]
            for body,start,off in zip((1,2),starts,p['motif_offsets']):
                for shift in (0,off):
                    for k in range(m):
                        bypos[body,start+shift+k]=k
            for (i,t),k in bypos.items():tokens[k].append((i,t))
            for child in block[6]:
                overwritten={(i,6) for i in child}
                if len({rows[i][6] for i in child})!=1:continue
                if any(len({rows[i][t] for i,t in cells if (i,t) not in overwritten})>1 for cells in tokens):continue
                # Motif tokens with no surviving occurrence marginalize to one.
                surviving=sum(bool(set(cells)-overwritten) for cells in tokens)
                w=Q(1,a**(surviving+1)*len(block[6]))
                for t in range(6,max(lengths)):
                    motif=tuple(i for i in (1,2) if (i,t) in bypos)
                    w*=factor(t,motif,tuple(child) if t==6 else None)
                subtotal+=w
        mixture+=subtotal/(len(ranges[0])*len(ranges[1]))
    # The source rejects the tree with probability 5/6; conditioning multiplies by 6.
    return 6*early*mixture/(p['motif_max']-p['motif_min']+1)
