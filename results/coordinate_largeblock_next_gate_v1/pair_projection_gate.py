"""Sound pair-projection support lower bound for three-coordinate outputs."""
from itertools import permutations

AXES=tuple(permutations(range(3)))
SCHEDULE=("L","R","L","R","L","R","L","R")

def transform(body,axis): return [tuple(token[i] for i in axis) for token in body]
def flatten(tokens): return [d for token in tokens for d in token]

def triples_for(total_digits,width):
    out=[]
    for g in range(0,total_digits,3*width):
        if g+3*width>total_digits: break
        for j in range(width): out.append((g+j,g+width+j,g+2*width+j))
    return out

def literal_decode(stream,width):
    out=[]
    for g in range(0,len(stream),3*width):
        if g+3*width>len(stream): break
        for j in range(width): out.append(25*stream[g+j]+5*stream[g+width+j]+stream[g+2*width+j])
    return out

def pair_projection_bound(triples,digits,left,right,decoded_support):
    """Return max valid pair-projection lower bound and per-pair diagnostics."""
    mandatory=set(decoded_support)
    mandatory_digits={v:(v//25,(v//5)%5,v%5) for v in mandatory}
    pair_bounds={}
    for a,b in ((0,1),(0,2),(1,2)):
        covered={(mandatory_digits[v][a],mandatory_digits[v][b]) for v in mandatory}
        observed=set()
        for triple in triples:
            qa,qb=triple[a],triple[b]
            if (qa<left or qa>=right) and (qb<left or qb>=right):
                observed.add((digits[qa],digits[qb]))
        pair_bounds[f"{a}{b}"]=len(mandatory)+len(observed-covered)
    return max(pair_bounds.values(),default=len(mandatory)),pair_bounds
