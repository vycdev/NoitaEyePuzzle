"""Posthoc deductive audit of overlapping-window copy premises; no key fitting."""
from rt1065_common import *
clock('overlap_conflict_cover_start')
write(R/'CONFLICT_COVER_FREEZE1065.json',dict(before_output=True,scope='Additive deterministic explanation, not a new primary threshold or cipher exclusion.',rule='Two genuine equal-context copied windows with same body pair/offset and nonempty overlap have the identical full relative state sigma on the overlap. Their partial label maps must therefore admit one bijective union. Each inconsistent overlapping pair requires at least one false whole-window copy premise. Enumerate every minimum vertex cover of that conflict graph.'))
hits=read(R/'MAPS1065.json');edges=[]
for i,j in itertools.combinations(range(18),2):
    a,b=hits[i],hits[j]
    if (a['i'],a['j'],a['d'])!=(b['i'],b['j'],b['d']) or max(a['s'],b['s'])>=min(a['t'],b['t']):continue
    f,g=dict(a['arrows']),dict(b['arrows']);rf={y:x for x,y in f.items()};rg={y:x for x,y in g.items()}
    forward=[[x,f[x],g[x]] for x in f.keys()&g.keys() if f[x]!=g[x]];backward=[[y,rf[y],rg[y]] for y in rf.keys()&rg.keys() if rf[y]!=rg[y]]
    if forward or backward:edges.append(dict(pair=[i,j],overlap=[max(a['s'],b['s']),min(a['t'],b['t'])],forward_conflicts=sorted(forward),inverse_conflicts=sorted(backward)))
covers=[]
for size in range(19):
    for subset in itertools.combinations(range(18),size):
        chosen=set(subset)
        if all(chosen.intersection(e['pair']) for e in edges):covers.append(list(subset))
    if covers:break
write(R/'CONFLICT_COVER1065.json',dict(edges=edges,minimum_false_whole_window_premises=size,minimum_covers=covers,scope='Conditional only on the constant-sigma copied-span theorem, including matching entering source context. This is a lower bound on false detector-copy interpretations under that model, not an identified Eye plaintext, universal cipher exclusion or significance result. Distinct overlapping copies cannot be assigned independent sigma values at the same physical clock.'))
clock('overlap_conflict_cover_checkpoint',edges=len(edges),minimum_false=size,covers=len(covers))
