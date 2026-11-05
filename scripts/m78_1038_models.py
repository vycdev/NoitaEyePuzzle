"""Frozen card motions and reversible source recodings for Marathon78."""
from m78_1038_common import *
MODELS=KEPT+['A4']
def recode(model,text,a):
    out=[]
    for body in text:
        prior=0;row=[]
        for v in body:
            z=(v-prior)%a if model=='PAIRDIFF'else(v+prior)%a if model=='RUNSUM'else v
            row.append(z);prior=v if model=='PAIRDIFF'else z
        out.append(row)
    return out
def uncode(model,text,a):
    out=[]
    for body in text:
        prior=0;row=[]
        for z in body:
            v=(z+prior)%a if model=='PAIRDIFF'else(z-prior)%a if model=='RUNSUM'else z
            row.append(v);prior=v if model=='PAIRDIFF'else z
        out.append(row)
    return out
def readers(a,n):return [3*z for z in range(a)]
def pull(model,n,a,x,k,z,fault=None):
    bank=list(range(0,2*a,2));rest=[p for p in range(n)if p not in bank]
    chart=[-1]*n
    for j,p in enumerate(readers(a,n)):chart[p]=2*((j+k)%a)
    remain=iter(v for v in range(n)if v not in chart)
    for p in range(n):
        if chart[p]<0:chart[p]=next(remain)
    ci=[chart.index(v)for v in range(n)];b=(z+k)%a;perm=list(range(n))
    if b:
        for group,shift in [(bank,b+x),(rest,3*b+x)]:
            route=group
            if model=='GUSSET':
                c=1+(b+x)%(len(group)-1)
                route=list(reversed(group[:c]))+group[c:]if fault=='wrong_fold'else group[:c]+list(reversed(group[c:]))
            for rank,p in enumerate(route):perm[p]=route[(rank+shift)%len(route)]
    if model=='PAIREJECT':
        transport=[p^1 if p<2*a else p for p in range(n)]
        if fault=='wrong_transport':transport=[(p+1)%n for p in range(n)]
    else:transport=[(p+1)%n for p in range(n)]
    out=bytes(ci[perm[transport[chart[p]]]]for p in range(n))
    assert sorted(out)==list(range(n))
    return out
def table(model,n=83,a=27,mutant=None):
    data=bytearray()
    for x,k,z in itertools.product(range(a),repeat=3):
        row=list(pull(model,n,a,x,k,(z+1)%a if mutant=='swapped_letters'else z,mutant))
        if mutant=='inverse_pull':row=[row.index(i)for i in range(n)]
        if mutant=='identity_zero'and(z+k)%a==0:row=list(range(n))
        data.extend(row)
    p=tablepath(model,n,a,mutant);p.write_bytes(data);return p
def crib(model,source,a=27):return recode(model,[b[:s]for b,s in zip(source,SHAPE)],a)
