"""Standard-library Gaussian discriminant and empirical operating bounds."""
import math
from operator import mul


def dot(x,y):
    return sum(map(mul,x,y))


def inverse(matrix):
    n = len(matrix)
    aug = [list(row)+[float(i==j) for j in range(n)] for i,row in enumerate(matrix)]
    ld = 0.
    for j in range(n):
        k = max(range(j,n),key=lambda i:abs(aug[i][j]))
        aug[k],aug[j] = aug[j],aug[k]
        p = aug[j][j]
        ld += math.log(abs(p))
        row = aug[j] = [x/p for x in aug[j]]
        for i in range(n):
            if i!=j:
                v = aug[i][j]
                aug[i] = [x-v*y for x,y in zip(aug[i],row)]
    return [r[n:] for r in aug],ld


def mean(col):
    return sum(col)/len(col)


def scale(rows):
    out = []
    for j,col in enumerate(zip(*rows)):
        if min(col)!=max(col):
            mu = mean(col)
            sd = math.sqrt(sum((x-mu)**2 for x in col)/(len(col)-1))
            out.append((j,mu,sd))
    return out


def fit(train,ridge=.1,shared=False):
    params = scale(sum(train,[]))
    def z(row):
        return [(row[j]-mu)/sd for j,mu,sd in params]
    means = []
    covs = []
    for rows in train:
        cols = list(zip(*map(z,rows)))
        means.append(list(map(mean,cols)))
        centered = [[x-m for x in col] for col,m in zip(cols,means[-1])]
        covs.append([[dot(x,y)/(len(rows)-1)+ridge*(i==j)
                      for j,y in enumerate(centered)] for i,x in enumerate(centered)])
    if shared:
        covs = [[[.5*(x+y) for x,y in zip(a,b)] for a,b in zip(*covs)]]*2
    models = list(map(inverse,covs))
    def score(row):
        vals = z(row)
        parts = []
        for mu,(inv,ld) in zip(means,models):
            d = [x-m for x,m in zip(vals,mu)]
            parts.append(-.5*(ld+dot(d,[dot(r,d) for r in inv])))
        return parts[0]-max(parts[1:])
    return score,len(params)


def report(scores,cut,needed=205,allowed=12):
    pos,neg = scores
    low = sorted(neg,reverse=True)[allowed]
    high = sorted(pos,reverse=True)[needed-1]
    best = sum(x>low for x in pos)
    fewest = sum(x>=high for x in neg)
    assert (best>=needed)==(fewest<=allowed)==(low<high)
    return dict(cut=cut,calls=[sum(v>cut for v in group) for group in scores],
                min_gap=min(abs(x-cut) for x in pos+neg),
                frontier=[best,fewest],interval=[low,high],
                auc=sum((x>y)+.5*(x==y) for x in pos for y in neg)/(len(pos)*len(neg)))
