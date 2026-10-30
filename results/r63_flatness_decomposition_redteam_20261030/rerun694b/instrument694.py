#!/usr/bin/env python3
"""Independent retained-body arithmetic and pre-census instrument, step 694."""
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[x]='1'
import json, math, collections, itertools, fractions, pathlib, time
import numpy as np
D=pathlib.Path(__file__).resolve().parent
G=D/'generated'
OPEN=(24,24,24,5,9,5,20,20,20)
PAIRS=list(itertools.combinations(range(9),2))
def dump(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def counts(bodies, mutation=None):
    opening=list(OPEN)
    if mutation=='opening': opening[0]-=1
    a=np.zeros((9,83),dtype=np.int64); b=np.zeros_like(a)
    for i,(body,o) in enumerate(zip(bodies,opening)):
        for v in body[o:]:
            if not 0<=v<83: raise ValueError('label')
            a[i,v]+=1
        for v,n in collections.Counter(body[o:]).items(): b[i,v]=n
    assert np.array_equal(a,b)
    return a

def terms(c,mutation=None):
    c=np.asarray(c,dtype=np.int64); n=c.sum(axis=1); N=int(n.sum())
    if not N: return None
    y=83*c-n[:,None]; Y=y.sum(axis=0); den=83*N
    if mutation=='zeros':
        keep=c.sum(axis=0)>0; y=y[:,keep];Y=Y[keep]
    lab=Y*Y/den; selfv=(y*y).sum(axis=1)/den
    pairs=np.array([2*np.dot(y[i],y[j])/den for i,j in PAIRS]); alloc=y@Y/den
    b=float(lab.sum())
    if mutation=='cross': pairs[:]=0
    if mutation=='denominator': selfv=np.array([(y[i]@y[i])/(83*max(1,int(n[i]))) for i in range(9)])
    centered=c-n[:,None]/83
    assert abs(float((centered.sum(axis=0)**2).sum()*83/N)-float(((83*c-n[:,None]).sum(axis=0)**2).sum()/(83*N)))<1e-8
    return dict(b=b,labels=lab.tolist(),self=selfv.tolist(),pairs=pairs.tolist(),alloc=alloc.tolist())

def oracle(c):
    c=[list(map(int,row)) for row in c]; n=list(map(sum,c)); N=sum(n)
    if not N:return None
    F=fractions.Fraction; z=[[F(c[i][a])-F(n[i],83) for a in range(83)] for i in range(9)]; g=[sum(z[i][a] for i in range(9)) for a in range(83)]; fac=F(83,N)
    return {'b':float(fac*sum(v*v for v in g)), 'labels':[float(fac*v*v) for v in g], 'self':[float(fac*sum(v*v for v in row)) for row in z], 'pairs':[float(2*fac*sum(z[i][a]*z[j][a] for a in range(83))) for i,j in PAIRS], 'alloc':[float(fac*sum(z[i][a]*g[a] for a in range(83))) for i in range(9)]}
def match(a,b):
    if a is None or b is None:return a is b
    return all(np.allclose(a[k],b[k],rtol=1e-12,atol=1e-10) for k in ('b','labels','self','pairs','alloc'))
def consume(rows,mutation=None):
    seen=set(); groups={}
    for r in rows:
        k=(r['trial'],r['arm'])
        if k in seen or r['arm'] not in ('R','K'):raise ValueError('duplicate or wrong role')
        seen.add(k);groups.setdefault(r['trial'],{})[r['arm']]=r
    if any(set(v)!={'R','K'} for v in groups.values()):raise ValueError('missing role')
    summary={}
    for name in ('all','own','both','Ronly','Konly','neither'):
        arms={a:[] for a in ('R','K')}
        for group in groups.values():
            R,K=group['R'],group['K']; rc,kc=R['corner'],K['corner']
            for a,r in group.items():
                yes={'all':True,'own':r['corner'],'both':rc and kc,'Ronly':rc and not kc,'Konly':kc and not rc,'neither':not rc and not kc}[name]
                if yes: arms[a].append(r['value'])
        summary[name]={}
        for a,v in arms.items():
            if not v: summary[name][a]=None; continue
            v=[x for x in v if x is not None]
            if not v: summary[name][a]=None; continue
            lab=np.array([sorted(x['labels'],reverse=True) for x in v]); bs=np.array([x['b'] for x in v]); good=bs>1e-12
            ranks={str(k):float((lab[good,:k].sum(axis=1)/bs[good]).mean()) if good.any() else None for k in (1,5,10,20)}
            def mean(k):return np.mean([x[k] for x in v],axis=0).tolist()
            b=mean('b'); selfs=mean('self'); pairs=mean('pairs')
            if mutation=='median': selfs=np.median([x['self'] for x in v],axis=0).tolist();pairs=np.median([x['pairs'] for x in v],axis=0).tolist();b=sum(selfs)+sum(pairs)
            summary[name][a]={'n':len(v),'b':b,'self':selfs,'pairs':pairs,'alloc':mean('alloc'),'rank_shares':ranks}
    return summary

def controls():
    fixtures=[]
    fixtures.append(np.zeros((9,83),dtype=int))
    for mode in ('balanced','single','unequal','opposed'):
        c=np.zeros((9,83),dtype=int)
        if mode=='balanced':c[0,:]=1
        if mode=='single':c[0,0]=10
        if mode=='unequal':c[0,0]=3;c[1,0]=5;c[2,1]=7
        if mode=='opposed':c[0,0]=9;c[1,1]=7;c[2,0]=3
        fixtures.append(c)
    # Explicit enumerated rational expectations, including positive and negative pairs.
    same=np.zeros((9,83),dtype=int);same[0,0]=same[1,0]=1
    apart=same.copy();apart[1,0]=0;apart[1,1]=1
    for c,b,self0,pair0 in ((same,164,41,82),(apart,81,41,-1)):
        v=terms(c);assert abs(v['b']-b)<1e-10 and abs(v['self'][0]-self0)<1e-10 and abs(v['self'][1]-self0)<1e-10 and abs(v['pairs'][0]-pair0)<1e-10;assert match(v,oracle(c))
    assert terms(fixtures[0]) is None and terms(fixtures[1])['b']==0 and abs(terms(fixtures[2])['b']-820)<1e-10
    for c in fixtures:
        assert match(terms(c),oracle(c))
        if c.sum():
            assert match(terms(c),oracle(c))
            x=terms(c);assert abs(x['b']-sum(x['self'])-sum(x['pairs']))<1e-9;assert abs(x['b']-sum(x['alloc']))<1e-9
            assert abs(terms(c[:,::-1])['b']-x['b'])<1e-9
            assert abs(terms(c[::-1])['b']-x['b'])<1e-9
    c=fixtures[-1];assert any(x<0 for x in terms(c)['pairs']) and any(x>0 for x in terms(c)['pairs'])
    zero=terms(fixtures[1]); assert zero['b']==0
    rows=[dict(trial=i,arm=a,corner=bool((i+(a=='K'))%3==0),value=terms(fixtures[1+i%4])) for i in range(12) for a in ('R','K')]
    normal=consume(rows);assert normal['own']['R']['n']>0 and normal['both']['R'] is None; assert consume([dict(trial=1,arm=a,corner=True,value=zero) for a in ('R','K')])['all']['R']['rank_shares']['1'] is None
    # Complete-vector rational checks on full-size repeated plants: local redistribution and inter-body relabeling.
    base=np.zeros((9,83),dtype=int)
    for i in range(9):
        for j in range(97+i):base[i,(j*7+i*11)%83]+=1
    local=base.copy();local[0,0]+=5;local[0,1]-=1 if local[0,1] else 0
    align=base.copy();align[1]=np.roll(align[1],17)
    assert np.allclose(terms(base)['self'],terms(align)['self']) and not np.allclose(terms(base)['pairs'],terms(align)['pairs'])
    for x in (base,local,align):assert match(terms(x),oracle(x))
    big=[dict(trial=i,arm=a,corner=(i%7==0 if a=='R' else i%11==0),value=terms((base,local,align)[(i+(a=='K'))%3])) for i in range(4096) for a in ('R','K')]; s=consume(big);assert s['all']['R']['n']==4096
    mutations={}
    for m in ('zeros','cross','denominator'):
        bad=terms(c,m);mutations[m]=not match(bad,oracle(c))
        # Mutant is run through the real consumer.
        badrows=[dict(r,value=bad) for r in rows]; result=consume(badrows);assert result['all']['R'] is not None
    mutations['median']=consume(rows,'median')!=normal
    bds=[[0]*o+[i%83 for i in range(20)] for o in OPEN];bds[0][23]=70
    good=terms(counts(bds));bad=terms(counts(bds,'opening'));consume([dict(trial=0,arm=a,corner=True,value=bad) for a in ('R','K')]);mutations['opening']=not match(good,bad)
    for m,rr in [('missing',rows[:-1]),('duplicate',rows+[rows[0]]),('role',rows+[dict(rows[0],arm='X')])]:
        try:consume(rr);mutations[m]=False
        except ValueError:mutations[m]=True
    assert all(mutations.values());dump(D/'CONTROLS.json',{'status':'PASS','tiny_cases':len(fixtures),'full_size_blocks':4096,'full_vector_rational_oracle':True,'mutants':mutations,'empty_subset':consume([dict(trial=0,arm=a,corner=False,value=zero) for a in ('R','K')])['both'],'timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
if __name__=='__main__':controls()
