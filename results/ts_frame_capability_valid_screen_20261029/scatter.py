"""Step178 spec-written inverse-site transition and independent score cross-checks."""
import math,collections

def run(key,sequence,h,decode=True):
    # Label -> physical position; update by scattering through inverse slow action.
    locations=[0]*83
    for place,label in enumerate(key['deck']): locations[label]=place
    past=[];previous=None;answer=[];states=[];guards=0
    for tick,value in enumerate(sequence):
        readers=[]
        for place in key['read']:
            for letter in past:
                if key.get('fast'): place=key['fast'][letter][place]
            readers.append(place)
        if previous is not None and locations[previous] in readers:
            occupied=locations[previous]
            free=next(p for p in range(83) if p not in readers and p!=occupied)
            displaced=locations.index(free)
            locations[previous],locations[displaced]=free,occupied
            guards+=1
        letter=readers.index(locations[value]) if decode else value
        emitted=locations.index(readers[letter])
        answer.append(letter if decode else emitted)
        states.append(dict(t=tick,a=letter,c=emitted,sites=readers,
                           deck=[locations.index(p) for p in range(83)],
                           pending=[-1]*4,history=past[:]))
        old_to_new=[0]*83
        for new,old in enumerate(key['actions'][letter]): old_to_new[old]=new
        locations=[old_to_new[p] for p in locations]
        past=(past+[letter])[-h:]
        previous=emitted
    return answer,guards,states

def lag_profile(bodies):
    count=[0]*64;opportunity=[0]*64
    for i in range(9):
        for j in range(i):
            n=min(len(bodies[i]),len(bodies[j]));d=0
            while d<n and bodies[i][d]==bodies[j][d]:d+=1
            if not 0<d<n:continue
            for pos in range(d+1,min(n,d+65)):
                lag=pos-d-1;opportunity[lag]+=1
                count[lag]+=int(bodies[i][pos]==bodies[j][pos])
    return count,opportunity

def marginals(count,opp):
    # Matrix-normal-equation WLS rather than the production scalar formula.
    if not sum(count[:4]) or not all(opp[:4]):return [None]*4
    x=[2.5,6.5,12.5,24.5];y=[math.log((c+.5)/o) for c,o in zip(count[:4],opp[:4])]
    sw=sum(opp[:4]);sx=sum(o*t for o,t in zip(opp,x));sxx=sum(o*t*t for o,t in zip(opp,x));sy=sum(o*v for o,v in zip(opp,y));sxy=sum(o*t*v for o,t,v in zip(opp,x,y));slope=(sw*sxy-sx*sy)/(sw*sxx-sx*sx)
    early=(count[0]/opp[0])/(sum(count[1:4])/sum(opp[1:4])) if sum(count[1:4]) else None
    flat=(count[3]/opp[3])/(sum(count[1:3])/sum(opp[1:3])) if sum(count[1:3]) else None
    ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None)
    return [count[0]/sum(count[:4]),count[3]/sum(count[:4]),slope,ratio]

def bootstrap_audit(rows,arms,trials,production):
    """Separate scalar-loop bootstrap recount on the exact stratified trial draw."""
    import numpy as np
    import hashlib
    lookup={(s['trial'],s['h'],s['control']):s for s in rows}
    groups=[[i for i,t in enumerate(trials) if lookup[t,4,False]['language']==lang] for lang in ['en','fi']]
    rng=np.random.default_rng(205000002)
    draw=np.concatenate([rng.choice(g,size=(9999,len(g)),replace=True) for g in groups if g],axis=1)
    assert hashlib.sha256(draw.astype('<i8').tobytes()).hexdigest()==production['resample_index_sha256']
    def percentile(v,p):
        v=sorted(v);at=p*(len(v)-1);low=math.floor(at);high=math.ceil(at)
        return v[low]+(at-low)*(v[high]-v[low])
    checks=[]
    for h in arms:
        if h==4:continue
        differences=[lookup[t,h,False]['S2']-lookup[t,4,False]['S2'] for t in trials]
        d=[sum(differences[int(i)] for i in row)/len(row) for row in draw]
        reference=production['comparisons'][f'H{h}:False minus H4:False']['S2']
        ci=[percentile(d,p) for p in [.025,.975]]
        assert abs(sum(differences)/len(trials)-reference['mean_difference'])<1e-12
        assert all(abs(a-b)<1e-12 for a,b in zip(ci,reference['central95']))
        checks.append(dict(h=h,statistic='S2',central95=ci,whole_trial_scalar_loop=True))
    return dict(status='PASS',resamples=9999,strata=[len(g) for g in groups],checks=checks,source='independent scalar summation, ordering and linear-percentile interpolation; same declared NumPy random index stream')
