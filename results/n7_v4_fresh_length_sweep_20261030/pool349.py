"""Input-only Fraction pooling; multinomial compression of seed bootstrap.

At eight seeds, 8**8 ordered bootstrap resamples collapse to 6435 count
vectors. Their integer multinomial multiplicities retain the same law.
"""
import itertools,math
from fractions import Fraction as Q
from solver_single349 import ball_center

def neighborhoods(texts,a,radius):
    import numpy as np
    if not texts:return np.zeros((0,0),dtype=bool)
    mat=np.asarray(texts,dtype=np.uint8);length=mat.shape[1]
    indicators=[np.asarray(mat==j,dtype=np.float64) for j in range(a)]
    out=np.empty((len(texts),len(texts)),dtype=bool)
    for first in range(0,len(texts),32):
        last=min(first+32,len(texts));matches=np.zeros((last-first,len(texts)))
        confusion=[[indicators[j][first:last]@indicators[k].T for k in range(a)] for j in range(a)]
        for perm in itertools.permutations(range(a)):
            np.maximum(matches,sum(confusion[j][perm[j]] for j in range(a)),out=matches)
        out[first:last]=length-matches<=radius
    return out

def count_vectors(total,parts):
    if parts==1:
        yield (total,);return
    for first in range(total+1):
        for tail in count_vectors(total-first,parts-1):yield (first,*tail)

def bootstrap(raw,draws,near,positive):
    import numpy as np
    m=len(draws);counts=np.asarray(list(count_vectors(m,m)),dtype=np.int64)
    multiplicities=np.asarray([math.factorial(m)//math.prod(math.factorial(int(k)) for k in row) for row in counts],dtype=np.int64)
    assert int(multiplicities.sum())==m**m
    # Each bootstrap draw is a whole seed, pooled by native base-draw count.
    weighted=counts*np.asarray(draws)[None,:]
    per_seed_ball=raw@near.T
    balls=weighted@per_seed_ball;z=weighted@raw.sum(axis=1)
    balls=np.divide(balls,z[:,None],out=np.zeros_like(balls),where=z[:,None]!=0)
    winners=[]
    for row,denom in zip(balls,z):
        if not denom:winners.append(None);continue
        maximum=max(row[i] for i in positive)
        winners.append(next(i for i in positive if row[i]==maximum))
    return balls,multiplicities,winners

def quantile(values,multiplicities,q):
    import numpy as np
    order=np.argsort(values,kind='stable');v=np.asarray(values)[order];counts=multiplicities[order]
    cumul=np.cumsum(counts);position=q*(int(cumul[-1])-1);lo=math.floor(position);hi=math.ceil(position)
    left=v[np.searchsorted(cumul,lo,side='right')];right=v[np.searchsorted(cumul,hi,side='right')]
    return float(left+(right-left)*(position-lo))

def pooled_data(results):
    maps=[{tuple(c['plaintext']):c for c in r['classes']} for r in results]
    texts=sorted(set().union(*(set(m) for m in maps)));draws=[r['stats'].get('draws',0) for r in results];total=sum(draws)
    source={t:next(Q(m[t]['source']) for m in maps if t in m) for t in texts}
    masses={t:sum(Q(m[t]['importance_conditional_class_mass'])*d for m,d in zip(maps,draws) if t in m)/total for t in texts}
    weights={t:source[t]*masses[t] for t in texts}
    rows=[dict(plaintext=t,source=str(source[t]),class_mass=str(masses[t]),importance_conditional_class_mass=str(masses[t]),weight=str(weights[t]),hits=sum(m[t]['hits'] for m in maps if t in m)) for t in texts]
    return maps,texts,draws,source,masses,weights,rows

def pool(results,a,radius):
    import numpy as np
    maps,texts,draws,source,masses,weights,rows=pooled_data(results)
    positive={t:w for t,w in weights.items() if w}
    selected=ball_center(positive,a,radius) if positive else None
    if selected is None:return rows,None,dict(bootstrap_win_probability=0.,stable=False,bootstrap_resamples=len(results)**len(results))
    near=neighborhoods(texts,a,radius);si=texts.index(selected);indices=[i for i,t in enumerate(texts) if weights[t]]
    rr=[[source[t]*Q(m[t]['importance_conditional_class_mass']) if t in m else Q(0) for t in texts] for m in maps]
    scale=max(w for row in rr for w in row);raw=np.asarray([[float(w/scale) for w in row] for row in rr])
    balls,multiplicities,winners=bootstrap(raw,draws,near,indices)
    wins=sum(int(k) for k,w in zip(multiplicities,winners) if w is not None and np.array_equal(near[w],near[si]))
    probability=wins/len(results)**len(results)
    return rows,selected,dict(bootstrap_win_probability=probability,bootstrap_resamples=len(results)**len(results),compressed_resamples=len(multiplicities),stable=probability>=.8,criterion=.8,bootstrap_arithmetic='Float64 diagnostic; final ball comparison exact Fraction')

def check_bootstrap():
    import numpy as np
    raw=np.asarray([[.11,.22,.67],[.42,.18,.4],[.4,.4,.2],[.01,.89,.1]])
    near=np.asarray([[1,1,0],[1,1,0],[0,0,1]],dtype=bool);draws=[13,17,11,19]
    compact,mult,_=bootstrap(raw,draws,near,[0,1,2]);expanded=[]
    for sample in itertools.product(range(4),repeat=4):
        ww=sum(raw[i]*draws[i] for i in sample);expanded.append(near@(ww/ww.sum()))
    expanded=np.asarray(expanded)
    for i in range(3):
        for q in [0,.025,.5,.975,1]:assert abs(quantile(compact[:,i],mult,q)-float(np.quantile(expanded[:,i],q)))<1e-12
    assert math.comb(15,7)==len(list(count_vectors(8,8)))==6435
    return dict(status='PASS',ordered_four_seed_resamples=256,compressed_four_seed_resamples=len(mult),compressed_eight_seed_resamples=6435,ordered_eight_seed_resamples=8**8)
