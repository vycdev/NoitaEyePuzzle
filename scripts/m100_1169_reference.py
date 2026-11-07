"""Four historically copy-producing references; no target input."""
from m100_1169_common import *
from m100_1169_measure import measures as full_measures,contract as full_checks
from functools import lru_cache
B=tuple(pow(a+1,5,83) for a in range(27))
DESIGNS={'REF_AFFINE17':17,'REF_PROJECTIVE13':13,'REF_COSET17':17,'REF_DICKSON19':19}
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
def phase(name,b,t):return (t if t<49 else t-ALIGN[b])%DESIGNS[name]
def value(name,k,x):
    if name=='REF_AFFINE17':u,w=k;return (u*x+w)%83
    if name=='REF_PROJECTIVE13':p,u,w=k;return (u*(x if p<0 else pow((x-p)%83,81,83))+w)%83
    if name=='REF_COSET17':u,v,w=k;return ((u if pow(x,41,83)==1 else v)*x+w)%83
    a,w=k;return (x**5-5*a*x**3+5*a*a*x+w)%83

def key_draw(name,seed):
    r=random.Random(seed);out=[]
    for _ in range(DESIGNS[name]):
        if name=='REF_AFFINE17':k=[r.randrange(1,83),r.randrange(83)]
        elif name=='REF_PROJECTIVE13':k=[r.choice([-1]+[x for x in range(83) if x not in B]),r.randrange(1,83),r.randrange(83)]
        elif name=='REF_COSET17':
            pairs=[(u,v) for u in range(1,83) for v in range(1,83) if u!=v and pow(u,41,83)==pow(v,41,83)];k=[*r.choice(pairs),r.randrange(83)]
        else:k=[r.randrange(1,83),r.randrange(83)]
        out.append(k)
    return out

def encode(name,key,pt):
    return [[(lambda z:z if t<49 else chart(b)[z])(value(name,key[phase(name,b,t)],B[a])) for t,a in enumerate(row)] for b,row in enumerate(pt)]
def independent_encode(name,key,pt):
    # Deliberately separate table-based physical evaluator.
    tables=[[value(name,k,x) for x in range(83)] for k in key]
    return [[(tables[(t if t<49 else t-ALIGN[b])%DESIGNS[name]][pow(a+1,5,83)] if t<49 else chart(b)[tables[(t-ALIGN[b])%DESIGNS[name]][pow(a+1,5,83)]]) for t,a in enumerate(row)] for b,row in enumerate(pt)]
# Compile the pinned positive finite-table grammar builder into owned globals.
source=ROOT/'scripts/m100_1169_source.py'
defs(source,{'windows','measures','checks','NatCap','construct'},globals())
def copy_free(name,key,pt,seed):
    ct=encode(name,key,pt)
    for b,row in enumerate(ct):
        for t in range(49,len(row)):
            r=random.Random(seed+1000*b+t);q=list(range(83));r.shuffle(q);row[t]=q[row[t]]
    return ct

if __name__=='__main__':
    name,book,seed,output=sys.argv[1:];seed=int(seed);book=int(book);key=key_draw(name,seed);path=G/f'copy_pilot/{name}.json'
    src=construct(name,book,key,seed,90,str(path))
    if src['verdict']!='WITNESS':write(output,dict(name=name,source=src,status='CAPPED_SOURCE'))
    else:
        x=read(path);ct=x['ciphertext'];null=copy_free(name,key,x['plaintext'],seed+10000)
        a,_=full_measures(ct);b,_=full_measures(null);write(G/f'copy_pilot/{name}_null.json',dict(ciphertext=null,seed=seed+10000))
        write(output,dict(name=name,source=src,positive=a,copy_free=b,positive_score=a['S_core'],copy_free_score=b['S_core'],positive_classified=a['S_core']>0,negative_classified=b['S_core']==0,status='MEASURED'))
