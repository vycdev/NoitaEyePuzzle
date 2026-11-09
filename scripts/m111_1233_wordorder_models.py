"""A source-template extension with variable order of three neutral letters."""
from m111_1233_late_models import *

TRIPLE_CELLS = [[(5,51),(5,52),(5,53)],[(7,55),(7,56),(7,57)]]

@lru_cache(None)
def order_choices():
    owner,_,neq,issues=late_grammar(True)
    assert not issues
    choices=[]
    for a in itertools.permutations((23,24,25)):
        for b in itertools.permutations((23,24,25)):
            fixed={};valid=True
            for cells,word in zip(TRIPLE_CELLS,(a,b)):
                for c,v in zip(cells,word):
                    cl=owner[c]
                    if cl in fixed and fixed[cl]!=v:valid=False
                    fixed[cl]=v
            if valid and all(not(x in fixed and y in fixed and fixed[x]==fixed[y])for x,y in neq):choices.append((a,b,fixed))
    assert choices
    return choices

def word_source(d,seed,tied=True,iid=False):
    strings,prov=raw_source('EN',str(seed)+':source')
    owner,_,neq,issues=late_grammar(tied);assert not issues
    choices=[]
    for a,b,_ in order_choices():
        fixed={};valid=True
        for cells,word in zip(TRIPLE_CELLS,(a,b)):
            for c,v in zip(cells,word):
                cl=owner[c]
                if cl in fixed and fixed[cl]!=v:valid=False
                fixed[cl]=v
        if valid:choices.append((a,b,fixed))
    a,b,fixed=random.Random(str(seed)+':order').choice(choices)
    rng=random.Random(str(seed)+':classes');base=[[ABC.index(c)for c in row]for row in strings]
    vals={x:rng.randrange(27)if iid else base[x[0]][x[1]]for x in set(owner.values())};vals.update(fixed);adj=collections.defaultdict(set)
    for x,y in neq:adj[x].add(y);adj[y].add(x)
    for x in sorted(adj):
        if x not in fixed and any(vals[x]==vals[y]for y in adj[x]):vals[x]=rng.choice([v for v in range(27)if all(v!=vals[y]for y in adj[x])])
    assert all(vals[x]!=vals[y]for x,y in neq)
    z=[[vals[owner[b,t]]for t in range(n)]for b,n in enumerate(L)];sig=random.Random(str(seed)+':naming').sample(range(83),83);p=render(d,z);assert render(d,p,True)==z
    return dict(plaintext=p,latent=z,key=0,sigma=sig,seed=seed,source=prov,iid=iid,orders=[list(a),list(b)],prior='variable_neutral_triple_order')
