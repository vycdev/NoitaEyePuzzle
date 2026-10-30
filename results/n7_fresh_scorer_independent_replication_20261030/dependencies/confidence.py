"""Distribution-free finite-alphabet bounds. Pilot sampling is multinomial only.

Entropy: 0<=H-E[Hhat]<=log2(1+(S-1)/m), by the KL identity and
E chi-square=(S-1)/m. Replacing one draw changes Hhat by at most h2(1/m).
McDiarmid supplies the two-sided deviation used below.
Bayes decision value is 1-Lipschitz in TV. The type/union bound gives
Pr(TV>t) <= 2^S exp(-2*m*t^2); use a conservative S including zero cells.
"""
import collections
import math
from fractions import Fraction
import numpy as np
from common import ROOT, clock, save
from regression import metrics

def h2(x): return -x*math.log2(x)-(1-x)*math.log2(1-x) if 0<x<1 else 0.0

def log_support(value):
    if isinstance(value,int):return math.log2(value) if value else 0
    return value['log2']

def entropy_interval(counts,m,S,delta=1e-4):
    vals=[int(x) for x in counts if x]
    estimate=-math.fsum((x/m)*math.log2(x/m) for x in vals)
    logS=log_support(S)
    radius=h2(1/m)*math.sqrt(m*math.log(2/delta)/2)
    # Stable evaluation for support sizes larger than floating point.
    if logS-math.log2(m)>900:bias=logS-math.log2(m)
    elif logS<50:bias=math.log2(1+(2**logS-1)/m)
    else:bias=math.log2(1+2**(logS-math.log2(m)))
    return [max(0.,estimate-radius),min(logS,estimate+radius+bias)]

def intervals(joint,m,sP,sO,sPO,delta=1e-4):
    ps=collections.Counter();os=collections.Counter();rows=collections.defaultdict(dict)
    for (p,o),c in joint.items():
        ps[p]+=int(c);os[o]+=int(c);rows[o][p]=int(c)
    hp=entropy_interval(ps.values(),m,sP,delta)
    ho=entropy_interval(os.values(),m,sO,delta)
    hj=entropy_interval(joint.values(),m,sPO,delta)
    mi=[max(0.,hp[0]+ho[0]-hj[1]),min(hp[1],ho[1],max(0.,hp[1]+ho[1]-hj[0]))]
    logS=log_support(sPO)
    if logS>math.log2(2*m/math.log(2)):tv=1.
    else:tv=min(1.,math.sqrt((2**logS*math.log(2)+math.log(1/delta))/(2*m)))
    success=sum(max(row.values()) for row in rows.values())/m
    return dict(MI=mi,Bayes=[max(0.,success-tv),min(1.,success+tv)],
                empirical_MI=metrics(joint)['I'],empirical_Bayes=success,
                entropy_intervals={'P':hp,'O':ho,'PO':hj},TV_radius=tv,
                failure_probability_upper=4*delta)

def exact_pilot(name,joint):
    m=2**28;total=sum(joint.values());keys=sorted(joint)
    rational=[Fraction(joint[k],total) for k in keys]
    probabilities=np.array([float(x) for x in rational],dtype=np.float64)
    probabilities/=probabilities.sum()
    # np.multinomial treats its last probability as the remainder.
    rounded=[Fraction(float(x)) for x in probabilities[:-1]]
    rounded.append(1-sum(rounded))
    assert rounded[-1]>=0
    exact_TV=sum(abs(p-q) for p,q in zip(rational,rounded))/2
    seed=197000000+sum(name.encode())
    counts=np.random.default_rng(seed).multinomial(m,probabilities)
    sample={k:int(c) for k,c in zip(keys,counts) if c}
    exact=metrics(joint)
    result=intervals(sample,m,exact['support_P'],exact['support_O'],len(joint))
    result.update(name=name,m=m,seed=seed,exact=exact,
                  float_rounding_TV=str(exact_TV),rounding_failure_upper=float(m*exact_TV))
    result['failure_probability_upper']+=float(m*exact_TV)
    mi=result['MI'];bs=result['Bayes']
    result['PASS']=bool(mi[0]<=exact['I']<=mi[1]
        and max(exact['I']-mi[0],mi[1]-exact['I'])<=.05
        and bs[0]<=exact['Bayes']<=bs[1]
        and max(exact['Bayes']-bs[0],bs[1]-exact['Bayes'])<=.005)
    return result

if __name__=='__main__':
    import json
    clock('confidence_binary_before');out={}
    for n in (5,7):
        for mode in ('Q','M'):
            name=f'binary_N{n}_{mode}'
            raw=json.loads((ROOT/f'generated/{name}.json').read_text())
            joint={(tuple(p),tuple(o)):c for p,o,c in raw}
            out[name]=exact_pilot(name,joint)
    save('BINARY_CONFIDENCE.json',out)
    assert all(x['PASS'] for x in out.values())
    save('CONFIDENCE_BINARY_CHECKPOINT.json',clock('confidence_binary_checkpoint'))
    print({k:(v['MI'],v['Bayes'],v['PASS']) for k,v in out.items()})
