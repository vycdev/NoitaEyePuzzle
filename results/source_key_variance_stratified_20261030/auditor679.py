"""Separately expressed complete matrix consumer, including bootstrap selection.

No production decomposition, rectangle, sensitivity, matrix parser or summary
routine is called. Exact arithmetic uses marginal second moments. Shared JSON
serialization/table formatting and constants are not independent instruments.
"""
import fractions
import math
import statistics
from run679 import ARMS

METRICS=('J5','C5','S2','E8')
VIEWS=('K0','R_6_3','R_minus_K0')
COMP=('total','source','key','interaction')

def parse(rs,n=4,m=32):
    table={}
    for r in rs:
        k=(r['language'],r['arm'],r['row'],r['column'])
        if k in table:raise ValueError('duplicate')
        table[k]=r
    expected={(l,a,i,j) for l in ('en','fi') for a in ARMS for i in range(n) for j in range(m)}
    assert set(table)==expected
    result={l:{f:{} for f in METRICS} for l in ('en','fi')}
    for l in result:
        for f in METRICS:
            for a in ARMS:
                vals=[]
                for i in range(n):
                    row=[]
                    for j in range(m):
                        r=table[l,a,i,j]
                        if f=='E8':
                            row.append(fractions.Fraction(r['E8_numerator'],r['E8_denominator']) if r['E8_denominator']!=0 else None)
                        else:row.append(r[f])
                    vals.append(row)
                result[l][f][a]=vals
            k=result[l][f]['K0'];r=result[l][f]['R_6_3']
            result[l][f]['R_minus_K0']=[[None if x is None or y is None else y-x for x,y in zip(kr,rr)] for kr,rr in zip(k,r)]
    return result

def components(a,exact=False):
    nr=len(a);nc=len(a[0]) if nr else 0
    if not nr or not nc:return None
    assert all(x is not None for row in a for x in row)
    if exact:
        a=[[fractions.Fraction(x) for x in row] for row in a]
        g=sum(x for row in a for x in row)/(nr*nc)
        rowmeans=[sum(row)/nc for row in a]
        colmeans=[sum(a[i][j] for i in range(nr))/nr for j in range(nc)]
        t=sum(x*x for row in a for x in row)/(nr*nc)-g*g
        s=sum(x*x for x in rowmeans)/nr-g*g
        k=sum(x*x for x in colmeans)/nc-g*g
        it=t-s-k
        assert t==s+k+it and min(t,s,k,it)>=0
    else:
        a=[[float(x) for x in row] for row in a]
        first=a[0][0]
        if all(x==first for row in a for x in row):
            return dict(mean=first,total=0.,source=0.,key=0.,interaction=0.,
                        fractions={'source':None,'key':None,'interaction':None})
        g=math.fsum(x for row in a for x in row)/(nr*nc)
        rowmeans=[math.fsum(row)/nc for row in a]
        colmeans=[math.fsum(a[i][j] for i in range(nr))/nr for j in range(nc)]
        t=math.fsum((x-g)*(x-g) for row in a for x in row)/(nr*nc)
        s=math.fsum((x-g)*(x-g) for x in rowmeans)/nr
        k=math.fsum((x-g)*(x-g) for x in colmeans)/nc
        it=math.fsum((a[i][j]-rowmeans[i]-colmeans[j]+g)**2 for i in range(nr) for j in range(nc))/(nr*nc)
        assert math.isclose(t,s+k+it,abs_tol=1e-9,rel_tol=1e-11)
    z=dict(mean=float(g),total=float(t),source=float(s),key=float(k),interaction=float(it),
        fractions={name:float(v/t) if t else None for name,v in [('source',s),('key',k),('interaction',it)]})
    if exact:z.update(exact=dict(zip(COMP,map(str,(t,s,k,it)))),exact_additive_identity=True,
        row_averages=list(map(float,rowmeans)),column_averages=list(map(float,colmeans)),
        variation_row_averages=float(s),variation_column_averages=float(k))
    return z

def rectangle_specs(a):
    n=len(a);m=len(a[0]) if n else 0
    forbidden_rows=set();forbidden_cols=set()
    for i,row in enumerate(a):
        for j,x in enumerate(row):
            if x is None:forbidden_rows.add(i);forbidden_cols.add(j)
    cols=[j for j in range(m) if j not in forbidden_cols]
    rows=[i for i in range(n) if i not in forbidden_rows]
    return {'complete_columns':dict(rows=list(range(n)),columns=cols,dimensions=[n,len(cols)]),
            'complete_rows':dict(rows=rows,columns=list(range(m)),dimensions=[len(rows),m])}

def selected(a,q):
    return [[a[r][c] for c in q['columns']] for r in q['rows']]

def sensitivity(a):
    if not a or not a[0]:return None
    sr=[];sk=[]
    for omitted in range(len(a)):
        sr.append(components([row for i,row in enumerate(a) if i!=omitted]))
    for omitted in range(len(a[0])):
        sk.append(components([[x for j,x in enumerate(row) if j!=omitted] for row in a]))
    return dict(leave_one_source=sr,leave_one_key=sk)

def describe(a):
    n=len(a);m=len(a[0]) if n else 0
    missing=[]
    for row in a:missing.append([value is None for value in row])
    all_complete=not any(flag for row in missing for flag in row)
    stats=lambda v:dict(n=len([x for x in v if x is not None]),missing=sum(x is None for x in v),
        mean=statistics.mean(float(x) for x in v if x is not None) if any(x is not None for x in v) else None)
    z=dict(dimensions=[n,m],missingness=missing,missing=sum(flag for row in missing for flag in row),
        values=[[float(x) if x is not None else None for x in row] for row in a],
        per_source=[stats(row) for row in a],per_key=[stats([a[i][j] for i in range(n)]) for j in range(m)],
        complete=all_complete,full=components(a,True) if all_complete else None,
        sensitivity=sensitivity(a) if all_complete else None,rectangles=rectangle_specs(a))
    for q in z['rectangles'].values():
        b=selected(a,q);q['decomposition']=components(b,True)
        q['sensitivity']=None if all_complete else sensitivity(b)
    return z

def summary(rs,n=4,m=32):
    mat=parse(rs,n,m)
    out=dict(status='COMPLETE',strata={},pooled_mean_50_50={},language_mean_contrast_fi_minus_en={})
    for lang in ('en','fi'):
        out['strata'][lang]={}
        for metric in METRICS:
            out['strata'][lang][metric]={view:describe(mat[lang][metric][view]) for view in VIEWS}
    for f in METRICS:
        out['pooled_mean_50_50'][f]={};out['language_mean_contrast_fi_minus_en'][f]={}
        for view in VIEWS:
            en=out['strata']['en'][f][view]['full'];fi=out['strata']['fi'][f][view]['full']
            out['pooled_mean_50_50'][f][view]=.5*(en['mean']+fi['mean']) if en and fi else None
            out['language_mean_contrast_fi_minus_en'][f][view]=fi['mean']-en['mean'] if en and fi else None
    return out

def bootstrap(rs,indices,n=4,m=32):
    mat=parse(rs,n,m);result={}
    for lang in ('en','fi'):
        result[lang]={}
        for f in METRICS:
            result[lang][f]={}
            for view in VIEWS:
                a=mat[lang][f][view];draws=[]
                for draw in indices[lang]:
                    b=[]
                    for row in draw['rows']:
                        line=[]
                        for col in draw['columns']:line.append(a[row][col])
                        b.append(line)
                    z={}
                    for name,q in rectangle_specs(b).items():
                        z[name]=dict(dimensions=q['dimensions'],decomposition=components(selected(b,q)))
                    draws.append(z)
                result[lang][f][view]=draws
    return result
