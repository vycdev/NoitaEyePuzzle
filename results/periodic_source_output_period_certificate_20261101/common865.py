"""Shared literal recipes, author/schema and strict parser; no physics kernels."""
import itertools, json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
GENERATED=ROOT/'generated'
START='2026-11-01T23:25:27+00:00'
RAW_GIT='3ceefb7b55fa5ffddac5118113261833c43517f2'
CAPS=dict(cpu=2000,records=5000000,coordinates=320000000,scalar=500000000,bytes=4000000000)
UNIT=dict(cpu=80,records=299000,coordinates=17500000,scalar=28000000,bytes=180000000)
FIXED=dict(cpu=600,records=200000,coordinates=30000000,scalar=40000000,bytes=900000000)
PARSES=3
REPORT_CAP=12000000
STREAMS=('domain','cycle','physical','inverse','observer','decision','report','parsed','C','witness','tags','summary')

def canon(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()

def strict(raw):
    def pairs(ps):
        d={}
        for k,v in ps:
            if k in d: raise ValueError('duplicate-key')
            d[k]=v
        return d
    def constant(x): raise ValueError('nonfinite')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)

def primitive(w):
    return bool(w) and not any(len(w)%d==0 and w==w[:d]*(len(w)//d) for d in range(1,len(w)))

def validate_source(w,A):
    if not w: return 'NO_INFINITE_SOURCE'
    if any(type(a) is not int or not 0<=a<A for a in w): return 'REJECT_SOURCE'
    return 'PRIMITIVE' if primitive(tuple(w)) else 'REJECT_NONPRIMITIVE'

def named(N,A,R,U,D,family,base,name):
    if name:
        rr=[None]*A; uu=[None]*A; dd=[None]*N
        for a in range(A):
            aa=(a+1)%A; rr[aa]=(R[a]+1)%N
            arr=[None]*N
            for x in range(N): arr[(x+1)%N]=(U[a][x]+1)%N
            uu[aa]=arr
        for x in range(N): dd[(x+1)%N]=(D[x]+1)%N
        R,U,D=rr,uu,dd
    return dict(N=N,A=A,R=list(R),U=[list(u) for u in U],D=list(D),family=family,base=base,name=name)

def words():
    return [tuple(w) for k in range(1,4) for w in itertools.product(range(2),repeat=k) if primitive(w)]

def recipes(domain):
    """Literal domain only; naming transport is the disclosed shared recipe."""
    out=[]
    if domain=='empty': return out
    if domain in ('full','cap0'):
        pp=list(itertools.permutations(range(4)))
        for name in (0,1):
            for i,u in enumerate(pp):
                for j,v in enumerate(pp):
                    base=f'tiny-{i:02d}-{j:02d}'
                    key=named(4,2,[0,2],[u,v],[3,2,1,0],'tiny',base,name)
                    out.append((base+f'-n{name}',key,words()))
        for name in (0,1):
            for A in (27,30):
                for e in (1,3):
                    base=f'native-{A}-{e}'
                    u=[(x+e)%83 for x in range(83)]
                    key=named(83,A,[2*a for a in range(A)],[u]*A,list(range(83)),'native',base,name)
                    out.append((base+f'-n{name}',key,[(0,),(0,1),(0,0,1)]))
            base='unobserved'
            key=named(5,2,[0,2],[[1,0,3,4,2]]*2,list(range(5)),'fixture',base,name)
            out.append((base+f'-n{name}',key,[(0,)]))
        return out
    if domain in ('alias','zero','phase'):
        for name in (0,1):
            U=[[1,0,3,2],[0,2,3,1]]
            if domain=='zero': U=[[1,0,3,2]]*2
            for phase in ((0,1) if domain=='phase' else (0,)):
                D=[2,3,0,1] if phase else [3,2,1,0]
                base=domain+f'-p{phase}'
                key=named(4,2,[0,2],U,D,'control',base,name)
                ww=[(1,0)] if phase else ([(0,1)] if domain in ('zero','phase') else [(0,),(0,1),(0,0,1)])
                out.append((base+f'-n{name}',key,ww))
        return out
    raise ValueError('unknown domain')

def source_for(key,w):
    return [(a+key['name'])%key['A'] for a in w]

def legal(key):
    return all(key['U'][a][key['R'][b]]!=key['R'][a] for a in range(key['A']) for b in range(key['A']))

def summary(menus,epsilon,rows,status,expected):
    counts={}
    for row in rows:
        p=row['observer']['least']; counts[str(p)]=counts.get(str(p),0)+1
    return dict(status=status,expected_menus=expected[0],expected_physical=expected[1],menus=len(menus),
        legal=sum(m['legal'] for m in menus),rejected=sum(not m['legal'] for m in menus),epsilon=len(epsilon),
        physical=len(rows),events=sum(len(r['physical']['wire']) for r in rows),
        original_failure_cases=sum(r['physical']['failures']>0 for r in rows),
        original_failure_events=sum(r['physical']['failures'] for r in rows),
        inverse_failure_cases=sum(not r['inverse']['valid'] or not r['inverse']['source_equal'] for r in rows),
        double_cases=sum(r['physical']['doubles']>0 for r in rows),
        period_agreements=sum(r['observer']['least']==r['orbit']['least'] for r in rows),
        nonaligned=sum(r['orbit']['least']%len(r['source'])!=0 for r in rows),
        unobserved_order=sum(r['orbit']['L']<r['orbit']['order'] for r in rows),least_distribution=counts)

def assemble(kernel,domain,rule='ORIGINAL'):
    specs=recipes(domain)
    expected=(len(specs),sum(len(ww) for _,key,ww in specs if legal(key)))
    menus=[]; eps=[]; rows=[]
    if domain!='cap0':
        for mid,key,ww in specs:
            ok=legal(key)
            menus.append(dict(id=mid,key=key,legal=ok,tag='LEGAL' if ok else 'REJECT_UNIVERSAL_DOUBLES'))
            eps.append(dict(id=mid+'/epsilon',tag='NO_INFINITE_SOURCE',least=None))
            if ok:
                for w in ww:
                    src=source_for(key,w)
                    rid=mid+'/'+''.join(map(str,w))
                    rows.append(dict(id=rid,menu=mid,source=src,**kernel(key,src,rule)))
    status='INCOMPLETE' if domain=='cap0' else 'COMPLETE'
    return dict(schema='period865-v1',domain=domain,rule=rule,status=status,menus=menus,epsilon=eps,rows=rows,
        summary=summary(menus,eps,rows,status,expected))

def projections(report,c_receipt):
    rr=report['rows']
    return dict(domain=report['menus'],cycle=[dict(id=r['id'],orbit=r['orbit']) for r in rr],
        physical=[dict(id=r['id'],physical=r['physical'],copy=r['copy'],reset=r['reset']) for r in rr],
        inverse=[dict(id=r['id'],inverse=r['inverse']) for r in rr],observer=[dict(id=r['id'],observer=r['observer']) for r in rr],
        decision=[dict(id=r['id'],decision=r['decision']) for r in rr],report=report,parsed=report,C=c_receipt,
        witness=[dict(id=r['id'],certificate=r['orbit']['certificate']) for r in rr],
        tags=dict(menus=[(m['id'],m['tag']) for m in report['menus']],epsilon=report['epsilon']),summary=report['summary'])
