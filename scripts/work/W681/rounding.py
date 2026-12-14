"""Structural robustness of the last-row test across the W671 rounding family."""
import ast
from fractions import Fraction as F
import hashlib
from pathlib import Path
import time

from common import S,P,A,pm,rewind,save
from imports import load

START=time.perf_counter()
MAX=4096
MAX_CELLS=200000


def budget():
    if time.perf_counter()-START>=600:
        raise TimeoutError('computation cap')


def load_clip():
    # Use only the pure geometry helpers from the prior source, not its driver.
    p=Path('scripts/work/W671/rounding.py')
    nodes=[v for v in ast.parse(p.read_text()).body
           if isinstance(v,ast.FunctionDef) and v.name in ('clip','area','center')]
    env={'F':F}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),env)
    return env['clip'],env['area'],env['center']


clip,area,center=load_clip()


def line(x,n):
    q,r=divmod((n-1)*x,P)
    return q,(x,P,P-r)


def domain():
    poly=[(F(0),F(0)),(F(1),F(0)),(F(0),F(1))]
    conditions=[]
    x=S
    wanted=load('deal')['first']
    pool=list(range(83))
    for n,card in zip(range(83,74,-1),reversed(wanted)):
        x=pm(x)
        j=pool.index(card)
        pool[j]=pool[-1]
        pool.pop()
        q,l=line(x,n)
        assert j in (q,q+1)
        high=(j>q)
        conditions.append((l[0],l[2],high))
        poly=clip(poly,l,high)
    assert area(poly)>0
    return poly,conditions


DOMAIN,COND=domain()


def split(poly,l):
    # All choices on a tie can also be attained in a positive-area cell.
    # Moving a little toward (0,1) makes *every* tie strict high, without
    # breaking finitely many strict comparisons, then perturb into the interior.
    x,p,c=l
    signs=[x*a+p*b-c for a,b in poly]
    if min(signs)>=0:
        yield 1,poly
    elif max(signs)<=0:
        yield 0,poly
    else:
        for h in (0,1):
            yield h,clip(poly,l,h)


def subdivide(s,n):
    # A leaf is a complete comparison word through the first previous
    # occurrence of the last bin, inclusive. Encode with one sentinel bit.
    active=[(DOMAIN,None,0)]
    paths=set()
    x=s
    for d in range(MAX+1):
        budget()
        q,l=line(x,n)
        new=[]
        for poly,last,word in active:
            for high,child in split(poly,l):
                j=q+high
                code=word|(high<<d)
                if j==last:
                    paths.add(code|(2<<d))
                else:
                    new.append((child,j if last is None else last,code))
        if not new:
            return paths,d
        if len(new)+len(paths)>MAX_CELLS:
            raise TimeoutError('cell cap')
        active=new
        x=rewind(x)
    raise TimeoutError('row cap')


def sweep(s,n,D,deal_constraints=True):
    # Independently enumerate vertical slabs of the arrangement in (a, z=p*b).
    # All arithmetic is integer after choosing a rational slab midpoint.
    lower=[(0,0)]
    upper=[(P,P)]
    x=S
    indices=load('deal')['post_advance_and_index'][:9] if deal_constraints else []
    for i,(_,j) in enumerate(indices):
        x=A*x%P
        lower.append((x,j*P-(82-i)*x))
        upper.append((x,(j+1)*P-(82-i)*x))
    def band(v,w):
        return max(b*w-m*v for m,b in lower), min(b*w-m*v for m,b in upper)
    # Determine the feasible vertices from the nine pairs of inequalities.
    edges=lower+upper
    def intersections(lines):
        for i,(m,b) in enumerate(lines):
            for m2,b2 in lines[:i]:
                if m==m2:
                    continue
                v,w=b-b2,m-m2
                if w<0:
                    v,w=-v,-w
                if 0<=v<=w:
                    z=b*w-m*v
                    l,h=band(v,w)
                    if l<=z<=h:
                        yield v,w,z
    vertices=list(intersections(edges))
    for a in (0,1):
        l,h=band(a,1)
        if l<=h:
            vertices.extend([(a,1,l),(a,1,h)])
    bits=0
    variable=[]
    low_mask,high_mask={},{}
    for d in range(D+1):
        x=s*pow(A,-d,P)%P
        j=(n-1)*x//P
        b=(j+1)*P-(n-1)*x
        if d==0:
            floor0=j
        else:
            low_mask[j]=low_mask.get(j,0)|(1<<d)
            high_mask[j+1]=high_mask.get(j+1,0)|(1<<d)
        signs=[v*x+z-w*b for v,w,z in vertices]
        if min(signs)>=0:
            bits|=1<<d
        elif max(signs)>0:
            variable.append((x,b,d))
    cuts=sorted({F(v,w) for v,w,z in vertices} |
                {F(v,w) for v,w,z in intersections(edges+[(m,b) for m,b,d in variable])})
    paths=set()
    probes=0
    def emit(word):
        j=floor0+(word&1)
        same=(low_mask.get(j,0)&~word)|(high_mask.get(j,0)&word)
        assert same
        marker=(same&-same)<<1
        paths.add(marker|(word&(marker-1)))
    for a,b in zip(cuts,cuts[1:]):
        budget()
        midpoint=(a+b)/2
        v,w=midpoint.numerator,midpoint.denominator
        lo,hi=band(v,w)
        if lo>=hi:
            continue
        lines=[]
        word=bits
        for m,c,d in variable:
            z=c*w-m*v
            if z<=lo:
                word|=1<<d
            elif z<hi:
                lines.append((z,d))
        emit(word)
        probes+=1
        for _,d in sorted(lines):
            word|=1<<d
            emit(word)
            probes+=1
    return paths,probes


def certificate(s,n):
    paths,longest=subdivide(s,n)
    other,probes=sweep(s,n,longest)
    assert paths==other
    starts=set()
    ordinary=set()
    peak=-1
    for code in paths:
        x=s
        seen=set()
        final=((n-1)*x)//P+(code&1)
        for d in range(1,code.bit_length()-1):
            x=x*pow(A,-1,P)%P
            if len(seen)>=80:
                starts.add(d)
            if len(seen)>=n-2:
                ordinary.add(d)
            j=(n-1)*x//P+((code>>d)&1)
            assert (j==final)==(d==code.bit_length()-2)
            seen.add(j)
        peak=max(peak,len(seen)-1)
    return dict(end=s,bins=n,paths=len(paths),probes=probes,max_gap=longest,
                max_intervening=peak,ordinary=sorted(ordinary),allow_held=sorted(starts),
                digest=hashlib.sha256(','.join(map(str,sorted(paths))).encode()).hexdigest())


def controls():
    out=[]
    for n in (82,83):
        for i,(a,b) in enumerate([(F(0),F(1,2)),center(DOMAIN)]):
            x=seed=1387+n*107+i
            seen=set()
            d=0
            while len(seen)<n:
                x=x*A%P
                seen.add(int((n-1+a)*x/P+b))
                d+=1
                assert d<=MAX
            row=certificate(x,n)
            assert d in row['ordinary']
            out.append([seed,n,d,x,row['paths'],row['probes']])
    return out


if __name__=='__main__':
    result=dict(area_fraction=str(2*area(DOMAIN)),vertices=[[str(v) for v in point] for point in DOMAIN])
    try:
        result['plants']=controls()
        print('plants',result['plants'],flush=True)
        result['one']=[certificate(S,n) for n in (82,83)]
        print('first',result['one'],flush=True)
        before=sorted({d for item in result['one'] for d in item['allow_held']})
        if len(before)>100:
            raise TimeoutError('boundary cap')
        result['two']=[certificate(S*pow(A,-d,P)%P,n) for d in before for n in (82,83)]
        result['status']='complete'
        print('second',len(result['two']),sum(bool(t['allow_held']) for t in result['two']))
    except TimeoutError as e:
        result.update(status='UNKNOWN',reason=str(e))
    result['seconds']=time.perf_counter()-START
    save('rounding.json',result)
    print(result['status'],result['seconds'])
