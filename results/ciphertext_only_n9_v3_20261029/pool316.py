"""Input-only raw-mass pooling and fixed four-seed bootstrap stability."""
import itertools
from fractions import Fraction as Q
from solver289 import ball_center

def neighborhoods(texts,a,radius):
    import numpy as np
    mat=np.asarray(texts,dtype=np.uint8);length=mat.shape[1]
    indicators=[np.asarray(mat==j,dtype=np.float64) for j in range(a)];out=np.empty((len(texts),len(texts)),dtype=bool)
    for first in range(0,len(texts),32):
        last=min(first+32,len(texts));matches=np.zeros((last-first,len(texts)))
        confusion=[[indicators[j][first:last]@indicators[k].T for k in range(a)] for j in range(a)]
        for perm in itertools.permutations(range(a)):
            np.maximum(matches,sum(confusion[j][perm[j]] for j in range(a)),out=matches)
        out[first:last]=length-matches<=radius
    return out

def pool(results,a,radius):
    import numpy as np
    maps=[{tuple(c['plaintext']):c for c in r['classes']} for r in results]
    texts=sorted(set().union(*(set(m) for m in maps)));draws=[r['stats']['draws'] for r in results];total=sum(draws)
    if not texts:return [],None,dict(bootstrap_win_probability=0.,stable=False,budget_exhausted=True)
    source={t:next(Q(m[t]['source']) for m in maps if t in m) for t in texts}
    masses={t:sum(Q(m[t]['importance_conditional_class_mass'])*d for m,d in zip(maps,draws) if t in m)/total for t in texts}
    weights={t:source[t]*masses[t] for t in texts};positive={t:w for t,w in weights.items() if w}
    selected=ball_center(positive,a,radius) if positive else None
    rows=[dict(plaintext=t,source=str(source[t]),class_mass=str(masses[t]),importance_conditional_class_mass=str(masses[t]),weight=str(weights[t]),hits=sum(m[t]['hits'] for m in maps if t in m)) for t in texts]
    if selected is None:return rows,None,dict(bootstrap_win_probability=0.,stable=False,budget_exhausted=True)
    near=neighborhoods(texts,a,radius);si=texts.index(selected);indices=[i for i,t in enumerate(texts) if weights[t]]
    raw=[[source[t]*Q(m[t]['importance_conditional_class_mass']) if t in m else Q(0) for t in texts] for m in maps]
    scale=max(w for row in raw for w in row);raw=np.asarray([[float(w/scale) for w in row] for row in raw])
    wins=0;count=0
    for sample in itertools.product(range(len(results)),repeat=len(results)):
        ww=sum(raw[i]*draws[i] for i in sample);scores=near@ww
        if not ww.sum():count+=1;continue
        maximum=max(scores[i] for i in indices);winner=next(i for i in indices if scores[i]==maximum)
        wins+=np.array_equal(near[winner],near[si]);count+=1
    probability=float(wins/count)
    return rows,selected,dict(bootstrap_win_probability=probability,bootstrap_resamples=count,stable=probability>=.8,criterion=.8,budget_exhausted=probability<.8,bootstrap_arithmetic='Float64 diagnostic only; final ball selection uses exact Fraction comparisons')
