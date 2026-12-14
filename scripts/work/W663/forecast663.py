"""Standardize conditional power and size to exact M frequencies."""
import json, math, time
from trial663 import OUT, save
from loss663 import band


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def batch(p,positive):
    m=range(18,25) if positive else range(3)
    v=math.fsum(math.comb(24,j)*p**j*(1-p)**(24-j) for j in m)
    row=[1.0]
    for _ in range(24):
        row=[(1-p)*a+p*b for a,b in zip(row+[0.], [0.]+row)]
    assert abs(sum(row[j] for j in m)-v)<2e-14
    return v


def inverse(v,positive):
    a,b=0.,1.
    for _ in range(52):
        x=(a+b)/2
        if (batch(x,positive)<v)==positive:a=x
        else:b=x
    return (a+b)/2


def main():
    start=time.monotonic()
    mix=read('exact_incidence')
    D=read('power')['groups']
    G=read('population')
    weights=dict(short=mix['only_short'],long=mix['rate']-mix['only_short'])
    cut=math.log(9/.01)
    oracle=G['mean']+math.sqrt(cut/(2*sum(v['n'] for v in G['rows'].values())))
    rates={}
    probs={}
    bounds={}
    for arm in ('positive','negative'):
        sub={}
        for group in weights:
            h=D[group]
            n=h['n']
            a,b=band(n,h[arm],cut)
            sub[group]=[a,h[arm]/n,b]
        v=[sum(weights[g]*sub[g][i] for g in weights) for i in range(3)]
        if arm=='positive':v[-1]=min(v[-1],oracle)
        assert v[0]<=v[1]<=v[2]
        q=[batch(p,arm=='positive') for p in v]
        for p,t in zip(v,q):assert abs(p-inverse(t,arm=='positive'))<1e-10
        rates[arm]=v
        probs[arm]=q
        bounds[arm]=sub
    joint=[p*q for p,q in zip(probs['positive'],reversed(probs['negative']))]
    result=dict(weights=weights,bounds=bounds,rates=rates,batches=probs,joint=joint,
                perfect=oracle,max_gain=oracle-rates['positive'][0],seconds=time.monotonic()-start)
    save('forecast',result)
    print(result)


if __name__=='__main__':main()
