"""Fit summaries with no blind labels. Each vector contains 16 anonymous
features followed by five separate supplied-information scores."""
from math import fsum
from statistics import mean,pstdev
import json
import sys

subsets = {'full':list(range(16)), 'support':[0,1,8,9],
           'collisions':[2,3,4,5,6,10,11,12,13,14], 'frequency':[7,15]}
extras = ['reservedFreq','eligibleV','allV','anonymousV','proxyV']
labels = [k+s for k in subsets for s in ('','Cut')]+extras


def fit(train,cols):
    scales = [pstdev(x[j] for _,x in train) for j in cols]
    means = [[mean(x[j] for a,x in train if a==b) for j in cols] for b in 'DOA']
    def margin(x):
        d,o,a = (fsum(((x[j]-m)/s)**2 for m,s,j in zip(mu,scales,cols) if s)
                 for mu in means)
        return min(o,a)-d
    return margin


def classify(train,blind):
    scores = [fit(train,c) for c in subsets.values()]+[lambda x,j=j:x[j] for j in range(16,21)]
    cuts = [max(sorted((f(x) for a,x in train if a==b),reverse=True)[20] for b in 'OA')
            for f in scores]
    preds = []
    margins = []
    for x in blind:
        vals = [f(x) for f in scores]
        margins.append(vals[0])
        calls = []
        for j,(v,c) in enumerate(zip(vals,cuts)):
            if j<4:
                calls.append(int(v>=0))
            calls.append(int(v>c))
        preds.append(''.join(map(str,calls)))
    return [preds,margins,cuts]


if __name__=='__main__':
    json.dump(classify(*json.load(sys.stdin)),sys.stdout)
