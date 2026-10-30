"""Complete matrix, missing rectangle, sensitivity, bootstrap and table consumers."""
from run679 import *
import fractions
import math
import random
import numpy as np

METRICS=('J5','C5','S2','E8')
VIEWS=('K0','R_6_3','R_minus_K0')
COMP=('total','source','key','interaction')

def decompose(a,exact=False,independent=False):
    n=len(a);m=len(a[0]) if n else 0
    if not n or not m:return None
    assert all(len(r)==m and all(x is not None for x in r) for r in a)
    if exact:
        Q=fractions.Fraction
        a=[[Q(x) for x in row] for row in a]
        grand=sum(map(sum,a),Q())/(n*m)
        r=[sum(row,Q())/m for row in a]
        c=[sum((a[i][j] for i in range(n)),Q())/n for j in range(m)]
        if independent:
            t=sum((x*x for row in a for x in row),Q())/(n*m)-grand*grand
            s=sum((x*x for x in r),Q())/n-grand*grand
            k=sum((x*x for x in c),Q())/m-grand*grand
            it=t-s-k
        else:
            t=sum(((x-grand)**2 for row in a for x in row),Q())/(n*m)
            s=sum(((x-grand)**2 for x in r),Q())/n
            k=sum(((x-grand)**2 for x in c),Q())/m
            it=sum(((a[i][j]-r[i]-c[j]+grand)**2 for i in range(n) for j in range(m)),Q())/(n*m)
        assert t==s+k+it
        vs=dict(zip(COMP,(t,s,k,it)))
        assert all(v>=0 for v in vs.values())
        return dict(mean=float(grand),**{f:float(v) for f,v in vs.items()},
            fractions={f:float(vs[f]/t) if t else None for f in COMP[1:]},
            exact={f:str(v) for f,v in vs.items()},exact_additive_identity=True,
            row_averages=list(map(float,r)),column_averages=list(map(float,c)),
            variation_row_averages=float(s),variation_column_averages=float(k))
    z=np.asarray(a,dtype=float)
    # Exact equality of the serialized cells implies exactly zero variation.
    # A floating reduction of repeated0.1 can otherwise perturb the grand mean.
    if np.all(z==z[0,0]):
        return dict(mean=float(z[0,0]),total=0.,source=0.,key=0.,interaction=0.,
                    fractions={f:None for f in COMP[1:]})
    g=float(z.mean())
    if independent:
        # Orthogonal row/column projection via flattened replicated averages.
        rv=np.repeat(z.sum(axis=1)/m,m)
        cv=np.tile(z.sum(axis=0)/n,n)
        v=z.reshape(-1)-g
        s=float(np.dot(rv-g,rv-g)/(n*m));k=float(np.dot(cv-g,cv-g)/(n*m))
        res=v-(rv-g)-(cv-g)
        it=float(np.dot(res,res)/(n*m));t=float(np.dot(v,v)/(n*m))
    else:
        r=z.mean(axis=1);c=z.mean(axis=0)
        t=float(np.mean((z-g)**2));s=float(np.mean((r-g)**2));k=float(np.mean((c-g)**2))
        it=float(np.mean((z-r[:,None]-c[None,:]+g)**2))
    assert math.isclose(t,s+k+it,abs_tol=1e-9,rel_tol=1e-11)
    if t==0:s=k=it=0.
    return dict(mean=g,total=t,source=s,key=k,interaction=it,
                fractions={f:v/t if t else None for f,v in [('source',s),('key',k),('interaction',it)]})

def select_rectangles(a,independent=False):
    n=len(a);m=len(a[0]) if n else 0
    if independent:
        bad={(i,j) for i,row in enumerate(a) for j,x in enumerate(row) if x is None}
        cols=[j for j in range(m) if not any(j==y for x,y in bad)]
        rows=[i for i in range(n) if not any(i==x for x,y in bad)]
    else:
        cols=[j for j in range(m) if all(a[i][j] is not None for i in range(n))]
        rows=[i for i in range(n) if all(x is not None for x in a[i])]
    return dict(complete_columns=dict(rows=list(range(n)),columns=cols,dimensions=[n,len(cols)]),
                complete_rows=dict(rows=rows,columns=list(range(m)),dimensions=[len(rows),m]))

def submatrix(a,r):
    return [[a[i][j] for j in r['columns']] for i in r['rows']]

def sensitivity(a,independent=False):
    n=len(a);m=len(a[0]) if n else 0
    if not n or not m:return None
    return dict(leave_one_source=[decompose(a[:i]+a[i+1:],independent=independent) for i in range(n)],
        leave_one_key=[decompose([row[:j]+row[j+1:] for row in a],independent=independent) for j in range(m)])

def describe(a,independent=False):
    n=len(a);m=len(a[0]) if n else 0
    missing=[[x is None for x in row] for row in a]
    def avg(v):
        keep=[float(x) for x in v if x is not None]
        return dict(n=len(keep),missing=len(v)-len(keep),mean=math.fsum(keep)/len(keep) if keep else None)
    rect=select_rectangles(a,independent)
    complete=all(not x for row in missing for x in row)
    out=dict(dimensions=[n,m],missingness=missing,missing=sum(map(sum,missing)),
        values=[[float(x) if x is not None else None for x in row] for row in a],
        per_source=[avg(row) for row in a],per_key=[avg([a[i][j] for i in range(n)]) for j in range(m)],
        complete=complete,full=decompose(a,exact=True,independent=independent) if complete else None,
        sensitivity=sensitivity(a,independent) if complete else None,rectangles=rect)
    for name,r in rect.items():
        b=submatrix(a,r)
        r['decomposition']=decompose(b,exact=True,independent=independent)
        r['sensitivity']=None if complete else sensitivity(b,independent)
    return out

def matrices(rs,n=4,m=32):
    by={}
    for r in rs:
        k=(r['language'],r['row'],r['column'],r['arm'])
        assert k not in by,'duplicate cell'
        assert r['language'] in ('en','fi') and r['arm'] in ARMS
        assert 0<=r['row']<n and 0<=r['column']<m
        by[k]=r
    assert set(by)=={(l,i,j,a) for l in ('en','fi') for i in range(n) for j in range(m) for a in ARMS},'empty/missing cell'
    out={}
    for l in ('en','fi'):
        out[l]={}
        for metric in METRICS:
            arms={}
            for arm in ARMS:
                def value(i,j):
                    r=by[l,i,j,arm]
                    return fractions.Fraction(r['E8_numerator'],r['E8_denominator']) if metric=='E8' and r['E8_denominator'] else None if metric=='E8' else r[metric]
                arms[arm]=[[value(i,j) for j in range(m)] for i in range(n)]
            a,b=arms['K0'],arms['R_6_3']
            arms['R_minus_K0']=[[b[i][j]-a[i][j] if a[i][j] is not None and b[i][j] is not None else None for j in range(m)] for i in range(n)]
            out[l][metric]=arms
    return out

def summarize(rs,independent=False,n=4,m=32):
    mat=matrices(rs,n,m)
    z=dict(status='COMPLETE',strata={},pooled_mean_50_50={},language_mean_contrast_fi_minus_en={})
    for l in ('en','fi'):
        z['strata'][l]={}
        for metric in METRICS:
            z['strata'][l][metric]={view:describe(mat[l][metric][view],independent) for view in VIEWS}
    for metric in METRICS:
        z['pooled_mean_50_50'][metric]={};z['language_mean_contrast_fi_minus_en'][metric]={}
        for view in VIEWS:
            a=z['strata']['en'][metric][view]['full'];b=z['strata']['fi'][metric][view]['full']
            z['pooled_mean_50_50'][metric][view]=(a['mean']+b['mean'])/2 if a and b else None
            z['language_mean_contrast_fi_minus_en'][metric][view]=b['mean']-a['mean'] if a and b else None
    return z

def indices(n=4,m=32):
    out={}
    for l,seed in [('en',679040001),('fi',679040002)]:
        r=random.Random(seed)
        out[l]=[dict(rows=[r.randrange(n) for _ in range(n)],columns=[r.randrange(m) for _ in range(m)]) for _ in range(2000)]
    return out

def boot_draw(a,ix,independent=False):
    if independent:
        b=[]
        for i in ix['rows']:b.append([a[i][j] for j in ix['columns']])
    else:b=[[a[i][j] for j in ix['columns']] for i in ix['rows']]
    rect=select_rectangles(b,independent)
    out={}
    for name,r in rect.items():
        out[name]=dict(dimensions=r['dimensions'],decomposition=decompose(submatrix(b,r),independent=independent))
    return out

def bootstrap(mat,ix,independent=False):
    out={}
    for l in ('en','fi'):
        out[l]={}
        for metric in METRICS:
            out[l][metric]={}
            for view in VIEWS:
                a=mat[l][metric][view]
                out[l][metric][view]=[boot_draw(a,draw,independent) for draw in ix[l]]
    return out

def quant(v,p):
    v=sorted(x for x in v if x is not None)
    return v[max(0,math.ceil(len(v)*p)-1)] if v else None

def boot_summary(z):
    out={}
    for l in ('en','fi'):
        out[l]={}
        for metric in METRICS:
            out[l][metric]={}
            for view in VIEWS:
                out[l][metric][view]={}
                for rect in ('complete_columns','complete_rows'):
                    samples=[x[rect] for x in z[l][metric][view]]
                    get=lambda s,f:s['decomposition'][f] if s['decomposition'] else None
                    v={f:[get(s,f) for s in samples] for f in ('mean',*COMP)}
                    for f in COMP[1:]:v['fraction_'+f]=[s['decomposition']['fractions'][f] if s['decomposition'] else None for s in samples]
                    out[l][metric][view][rect]=dict(draws=len(samples),
                        dimensions_counts=dict(collections_counter_dimensions(samples)),
                        estimates={f:dict(defined=sum(x is not None for x in vals),undefined=sum(x is None for x in vals),
                            percentile95=[quant(vals,.025),quant(vals,.975)]) for f,vals in v.items()})
    return out

def collections_counter_dimensions(samples):
    import collections
    return sorted(collections.Counter('x'.join(map(str,s['dimensions'])) for s in samples).items())

def close(a,b,path='',errors=None):
    if errors is None:errors=[]
    if isinstance(a,dict):
        assert isinstance(b,dict) and set(a)==set(b),(path,'keys')
        for k in a:close(a[k],b[k],path+'/'+str(k),errors)
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),(path,'length')
        for i,(x,y) in enumerate(zip(a,b)):close(x,y,path+'/'+str(i),errors)
    elif isinstance(a,float):
        assert math.isclose(a,b,abs_tol=2e-9,rel_tol=2e-10),(path,a,b)
        errors.append(abs(a-b))
    else:assert a==b,(path,a,b)
    return errors

def markdown(z):
    if z['status']!='COMPLETE':return 'Status: '+z['status']+'\nReason: '+z.get('reason','')+'\n'
    lines=['|Language|Metric|Arm/contrast|Mean|Total|Source / key / interaction|Fractions S / K / I|Missing|',
           '|---|---|---|---:|---:|---|---|---:|']
    fmt=lambda x:'undefined' if x is None else f'{x:.9g}'
    for l in ('en','fi'):
        for metric in METRICS:
            for view in VIEWS:
                a=z['strata'][l][metric][view];d=a['full']
                lines.append('|'+ '|'.join([l,metric,view,fmt(d['mean']) if d else 'incomplete',fmt(d['total']) if d else 'undefined',
                    ' / '.join(fmt(d[f]) for f in COMP[1:]) if d else 'see rectangles',
                    ' / '.join(fmt(d['fractions'][f]) for f in COMP[1:]) if d else 'see rectangles',str(a['missing'])])+'|')
    return '\n'.join(lines)+'\n'

def report(rs,destination=D,independent=False,with_bootstrap=True,n=4,m=32):
    z=summarize(rs,independent,n,m)
    save(destination/'SUMMARY.json',z)
    (destination/'TABLES.md').write_text(markdown(z))
    if with_bootstrap:
        ix=indices(n,m);save(destination/'BOOTSTRAP_INDICES.json',ix)
        b=bootstrap(matrices(rs,n,m),ix,independent)
        save(destination/'BOOTSTRAP.json',boot_summary(b))
        return z,b
    return z,None
