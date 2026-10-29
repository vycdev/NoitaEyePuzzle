"""Independent saved-only primitives, written before consultation of step172 code."""
import math
from itertools import combinations

def lag(messages):
    c=[0]*64; o=[0]*64
    for a,b in combinations(messages,2):
        d=0
        while d<min(len(a),len(b)) and a[d]==b[d]: d+=1
        if d==0 or d==min(len(a),len(b)): continue
        for k in range(1,min(64,len(a)-d-1,len(b)-d-1)+1):
            o[k-1]+=1; c[k-1]+=a[d+k]==b[d+k]
    spans=((0,4),(4,8),(8,16),(16,32),(32,64))
    return c,o,[sum(c[a:b]) for a,b in spans],[sum(o[a:b]) for a,b in spans]

def marginals(c,o):
    c=c[:4]; o=o[:4]; s=sum(c)
    if not s or not all(o): return [None]*4
    x=[2.5,6.5,12.5,24.5]; y=[math.log((a+.5)/b) for a,b in zip(c,o)]
    w=sum(o); xm=sum(a*b for a,b in zip(x,o))/w; ym=sum(a*b for a,b in zip(y,o))/w
    slope=sum(wi*(xi-xm)*(yi-ym) for wi,xi,yi in zip(o,x,y))/sum(wi*(xi-xm)**2 for wi,xi in zip(o,x))
    den1=sum(c[1:])/sum(o[1:]); den2=sum(c[1:3])/sum(o[1:3])
    early=c[0]/o[0]/den1 if den1 else None
    flat=c[3]/o[3]/den2 if den2 else None
    r=None if early is None or flat is None else early/flat if flat else math.inf if early>0 else None
    return [c[0]/s,c[3]/s,slope,r]

def rank(values,reference):
    v=sorted(x for x in values if x is not None); n=len(v)
    if not n: return None
    lo=v[math.ceil(.025*n)-1]; hi=v[math.ceil(.975*n)-1]
    return {'n':n,'missing':len(values)-n,'infinity':sum(math.isinf(x) for x in v),'low':lo,'high':hi,'lower_count':sum(x<=reference for x in v),'upper_count':sum(x>=reference for x in v),'contains':lo<=reference<=hi}

def maximal_windows(a,b):
    """All inclusion-maximal bijective contiguous windows on one alignment."""
    if len(a)!=len(b): raise ValueError('unequal alignment')
    windows=[]
    for start in range(len(a)):
        forward={}; reverse={}; end=start
        while end<len(a) and (a[end] not in forward or forward[a[end]]==b[end]) and (b[end] not in reverse or reverse[b[end]]==a[end]):
            forward[a[end]]=b[end]; reverse[b[end]]=a[end]; end+=1
        if start and (a[start-1] not in forward or forward[a[start-1]]==b[start-1]) and (b[start-1] not in reverse or reverse[b[start-1]]==a[start-1]): continue
        if end>start: windows.append((start,end))
    return windows
