"""Fresh head-bank-only control and independent marginalization over visited signs."""
from collections import Counter, defaultdict
from functools import lru_cache
import json, math, time
from screen import L, ARMS, OUT, draw, eye
from likelihood import tables
from bounds import parse

N=4096

@lru_cache(None)
def visit(a,b,k,w):
    # State: number of returns, last was 66, distinct other aliases seen.
    d={(0,True,0):1.}
    for block,n in enumerate((a,)+b):
        for i in range(int(block==0),n):
            nd=defaultdict(float)
            for (count,last,t),p in d.items():
                first=w if not i or not last else 0
                repeat=t-int(i>0 and not last)
                fresh=k-1-t
                z=first+repeat+fresh
                if first: nd[count+1,True,t]+=p*first/z
                if repeat: nd[count,False,t]+=p*repeat/z
                if fresh: nd[count,False,t+1]+=p*fresh/z
            d=nd
    result=Counter()
    for (count,_,t),p in d.items(): result[count,t]+=p
    assert abs(sum(result.values())-1)<1e-10
    return result

def components(d,k,arm):
    if arm=='rotate':
        a=[[0.]*136 for _ in range(2)]
        for (u,b),n in d.items():
            m=u+sum(b)
            a[0][(m-1)//k]+=n
            if m<k: a[1][0]+=n
    else:
        v=Counter()
        for (u,b),n in d.items():
            for state,p in visit(u,b,k,1 if arm=='uniform' else 9*(k-1)).items():
                v[state]+=p*n
        a=[[0.]*136 for _ in range(k)]
        for (x,t),p in v.items():
            for j in range(k-t):
                a[j][x]+=p*math.comb(k-1-j,t)/math.comb(k-1,t)
    return [[x/sum(d.values()) for x in row] for row in a]

def model(heads,tab,arm,ref,check_eye=True):
    size=len(heads)
    low,m=divmod(83,size)
    terms=[]
    for h in heads:
        for k,r in [(low,size-m),(low+1,m)]:
            parts=list(zip(*(components(d,k,arm) for d in tab[h])))
            for j,row in enumerate(parts):
                coef=(-1)**j*math.comb(len(parts)-1,j)
                terms.append((coef*r/size*heads[h]/sum(heads.values()),*row))
    norm=math.fsum(w*math.prod(map(sum,row)) for w,*row in terms)
    assert abs(norm-ref['coverage'])<1e-10
    def likelihood(x):
        i,j,l,m,n,o,p,q,r=x
        v=math.fsum(w*a[i]*b[j]*c[l]*d[m]*e[n]*f[o]*g[p]*y[q]*z[r]
                    for w,a,b,c,d,e,f,g,y,z in terms)/norm
        assert v>=-1e-14
        return max(v,0.)
    if check_eye: assert math.isclose(likelihood(eye()),ref['eye_vector'],rel_tol=1e-10)
    return likelihood

def samples(lang,arm,runs,study="head",odds=9):
    offsets=defaultdict(list)
    pool=[]
    for s in runs:
        for i,c in enumerate(s[:-97]):
            offsets[c].append((s,i))
            if i+136<=len(s): pool.append(c)
    low,r=divmod(83,len(offsets))
    hist=Counter()
    accepted=0
    for i in range(50000):
        rng=draw(lang+'-'+study+'-'+(str(odds) if study=='detect' and arm=='prefer' else arm),i)
        h=rng.choice(pool)
        rows=[]
        for n in L:
            while True:
                s,x=rng.choice(offsets[h])
                if x+n<=len(s):
                    rows.append(s[x:x+n])
                    break
        k=low+int(rng.randrange(len(offsets))<r)
        bag=[0]*(odds*(k-1) if arm=='prefer' else 1)+list(range(1,k))
        seen={0}
        counts=[]
        for s in rows:
            last=0
            rank=1
            count=0
            for c in s[1:]:
                if c!=h:
                    last=None
                    continue
                if arm=='rotate':
                    last=rank%k
                    rank+=1
                else:
                    last=rng.choice(bag if last is None else [x for x in bag if x!=last])
                seen.add(last)
                count+=last==0
            counts.append(count)
        if len(seen)==k:
            hist[tuple(counts)]+=1
            accepted+=1
            if accepted==N: return i+1,hist
    raise RuntimeError('head-only cap')

def main(lang):
    t=time.monotonic()
    runs=parse(lang)
    heads,tab=tables(runs)
    ref=json.loads((OUT/(lang+'-coverage.json')).read_text())
    models=[model(heads,tab,a,ref[a]) for a in ARMS]
    out={'attempts':[],'recall_halfwidth':math.sqrt(math.log(400)/(2*N))}
    matrices={k:[[0]*k for _ in range(3)] for k in (2,3)}
    scores=Counter()
    for i,arm in enumerate(ARMS):
        n,hist=samples(lang,arm,runs)
        out['attempts'].append(n)
        for x,m in hist.items():
            probs=[f(x) for f in models]
            assert probs[i]>0
            for k,mat in matrices.items():
                best=max(probs[:k])
                mat[i][probs.index(best)]+=m
                if i<k: scores[k]+=m*best/sum(probs[:k])
    for k,mat in matrices.items():
        avg=scores[k]/(k*N)
        out[k]=dict(matrix=mat,posterior=avg,upper=min(1.,avg+(1-1/k)*math.sqrt(math.log(80)/(2*k*N))))
    out['seconds']=time.monotonic()-t
    (OUT/(lang+'-head-test.json')).write_text(json.dumps(out,indent=2)+'\n')
    print(lang,out,flush=True)

if __name__=='__main__':
    for lang in ('EN','FI'): main(lang)
